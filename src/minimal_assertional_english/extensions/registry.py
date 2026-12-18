"""Declarative extension registry (minimal initial implementation)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from ..errors import ExtensionConflictError, ExtensionError


@dataclass
class ExtensionRegistry:
    lexicon: dict[str, dict] = field(default_factory=dict)
    relationships: dict[str, dict] = field(default_factory=dict)
    units: dict[str, dict] = field(default_factory=dict)
    phrases: dict[str, dict] = field(default_factory=dict)
    loaded: list[str] = field(default_factory=list)

    def load(self, source: str | dict | Path) -> ExtensionRegistry:
        data = self._read(source)
        name = str(data.get("name") or data.get("id") or source)
        if name in self.loaded:
            return self
        self._merge_map(
            self.lexicon, data.get("lexicon", {}), kind="lexicon", source=name
        )
        self._merge_map(
            self.relationships,
            data.get("relationships", {}),
            kind="relationship",
            source=name,
        )
        self._merge_map(self.units, data.get("units", {}), kind="unit", source=name)
        self._merge_map(
            self.phrases, data.get("phrases", {}), kind="phrase", source=name
        )
        # list forms
        for item in data.get("lexicon_entries", []) or []:
            self._merge_item(self.lexicon, item, kind="lexicon", source=name)
        self.loaded.append(name)
        return self

    def _read(self, source: str | dict | Path) -> dict:
        if isinstance(source, dict):
            return source
        path = Path(source)
        if path.exists():
            text = path.read_text(encoding="utf-8")
            if path.suffix.lower() == ".json":
                return json.loads(text)
            raise ExtensionError(f"Unsupported extension format: {path.suffix}")
        # built-in by name
        builtin = Path(__file__).with_name("builtin") / f"{source}.json"
        if builtin.exists():
            return json.loads(builtin.read_text(encoding="utf-8"))
        raise ExtensionError(f"Extension not found: {source}")

    def _merge_map(
        self, target: dict[str, dict], incoming: dict, *, kind: str, source: str
    ) -> None:
        for key, value in incoming.items():
            item = dict(value) if isinstance(value, dict) else {"value": value}
            item.setdefault("id", key)
            self._merge_item(target, item, kind=kind, source=source, key=key)

    def _merge_item(
        self,
        target: dict[str, dict],
        item: dict,
        *,
        kind: str,
        source: str,
        key: str | None = None,
    ) -> None:
        item = dict(item)
        item.setdefault("_source", source)
        k = str(key or item.get("id") or item.get("lemma") or item.get("name") or "")
        if not k:
            raise ExtensionError(f"Extension {source} has {kind} entry without id/name")
        if k in target and target[k] != item:
            # Allow identical redefinition; otherwise conflict.
            raise ExtensionConflictError(
                f"Conflicting {kind} extension for '{k}' ({target[k].get('_source')} vs {source})"
            )
        target.setdefault(k, item)


def load_extensions(names: list[str] | tuple[str, ...] | None) -> ExtensionRegistry:
    reg = ExtensionRegistry()
    for name in names or ():
        reg.load(name)
    return reg
