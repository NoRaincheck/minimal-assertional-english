"""WordNet access facade required by SPEC."""

from __future__ import annotations

from ..lexical import (
    WORDNET_LEXICON,
    _english_wordnet,  # internal cached accessor
    is_english_verb_lemma,
    is_english_word,
    require_english_word,
    wordnet_pos,
)


def lookup(word: str, pos: str | None = None) -> dict:
    wn = _english_wordnet()
    senses = wn.words(word, pos=pos)
    return {
        "word": word,
        "pos": pos,
        "lemmas": sorted({w.lemma() for w in senses}),
        "senses": [get_sense(w) for w in senses],
    }


def get_sense(word_obj) -> dict:
    syn = word_obj.synset()
    return {
        "id": syn.id,
        "pos": word_obj.pos,
        "lemma": word_obj.lemma(),
        "definition": syn.definition() or "",
        "lexfile": syn.lexfile() or "",
    }


def get_senses(word: str, pos: str | None = None) -> list[dict]:
    return lookup(word, pos=pos)["senses"]


def get_synonyms(sense_id: str) -> list[str]:
    wn = _english_wordnet()
    syn = wn.synset(sense_id)
    return sorted({lemma for w in syn.words() for lemma in [w.lemma()]})


def get_hypernyms(sense_id: str) -> list[str]:
    wn = _english_wordnet()
    return [s.id for s in wn.synset(sense_id).hypernyms()]


def get_hyponyms(sense_id: str) -> list[str]:
    wn = _english_wordnet()
    return [s.id for s in wn.synset(sense_id).hyponyms()]


def is_a(sense_id: str, category: str) -> bool:
    wn = _english_wordnet()
    syn = wn.synset(sense_id)
    target = category.lower()
    if syn.id.lower() == target:
        return True
    seen = set()
    stack = list(syn.hypernyms())
    while stack:
        cur = stack.pop()
        if cur.id in seen:
            continue
        seen.add(cur.id)
        if cur.id.lower() == target or any(
            w.lemma().lower() == target for w in cur.words()
        ):
            return True
        stack.extend(cur.hypernyms())
    return False


def lemmatize(word: str, pos: str | None = None) -> list[str]:
    wn = _english_wordnet()
    lemmatizer = getattr(wn, "lemmatizer", None)
    if lemmatizer is not None:
        try:
            lemmas = lemmatizer.lemmatize(word, pos)
        except (AttributeError, TypeError):
            lemmas = []
        if lemmas:
            return list(dict.fromkeys(lemmas))
    words = wn.words(word, pos=pos)
    return list(dict.fromkeys([w.lemma() for w in words])) or [word]


__all__ = [
    "WORDNET_LEXICON",
    "get_hypernyms",
    "get_hyponyms",
    "get_senses",
    "get_synonyms",
    "is_a",
    "is_english_verb_lemma",
    "is_english_word",
    "lemmatize",
    "lookup",
    "require_english_word",
    "wordnet_pos",
]
