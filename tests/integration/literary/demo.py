"""Parse the live NCE example and show structured output."""

from __future__ import annotations

import json
from pathlib import Path

from natural_controlled_english import ControlledEnglish

HERE = Path(__file__).parent

EXAMPLES = [
    ("pride-and-prejudice", "pride-and-prejudice-chapter1.nce"),
]


def main() -> None:
    for domain, name in EXAMPLES:
        text = (HERE / name).read_text(encoding="utf-8")
        # Literary NCE is a document-level mode, not the assertion grammar
        # used by the removed domain fixtures.
        document = ControlledEnglish().parse(text)
        print(f"===== {domain.upper()} ({len(document.sentences)} paragraphs) =====")
        print(json.dumps(document.to_dict(), indent=2))
        print()


if __name__ == "__main__":
    main()
