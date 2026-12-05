"""Deterministic lexical ranking over registry metadata."""
from collections import Counter
from math import log
import re
import unicodedata

_BASE_STOP = frozenset(
    "a an and are as at be by do for from how i in is it of on or the to use when with "
    "me my can want help need tôi bạn cho cần với và các một để nhưng".split()
)
STOP = _BASE_STOP | frozenset(
    "what which who where why into onto about just say hello hi thanks thank please "
    "one two three plus minus yes no not dont does did have has had "
    "this that these those there here".split()
)
_NEGATION_HEAD_RE = re.compile(
    r"(?i)(?:\b(?:no\s+need\s+(?:for|to)|do\s+not|don['’]?t|without|skip|avoid|never)\b|\bkhông\s+(?:dùng|cần)\b)"
)
_NEGATION_PARENTHETICAL_RE = re.compile(
    r"(?i)\b(no\s+need\s+(?:for|to)|do\s+not|don['’]?t|without|skip|avoid|never)\s*,\s*[^,.;:!?\n]{1,40},\s*"
)
_NEGATION_SPAN_RE = re.compile(
    r"(?i)(?:\b(?:no\s+need\s+(?:for|to)|do\s+not|don['’]?t|without|skip|avoid|never)\b|\bkhông\s+(?:dùng|cần)\b)"
    r"(?:[,\s]+please\b)?"
    r"(?:(?!(?:\b(?:but|however|instead|please|nhưng)\b|,\s*only\b|[.;:!?\n])).)*"
)
_ES_ENDINGS = ("ches", "shes", "xes", "ses", "zes")
_DEDUPE_CONSONANTS = frozenset("bdgmnprt")


def _stem(word):
    if len(word) <= 4 or not word.isascii():
        return word
    if word.endswith("ies") and len(word) > 5:
        return word[:-3] + "y"
    if word.endswith("ing"):
        root = word[:-3]
        if len(root) >= 4:
            if len(root) >= 5 and root[-1] == root[-2] and root[-1] in _DEDUPE_CONSONANTS:
                root = root[:-1]
            return root
    if word.endswith("ed"):
        root = word[:-2]
        if len(root) >= 4:
            if len(root) >= 5 and root[-1] == root[-2] and root[-1] in _DEDUPE_CONSONANTS:
                root = root[:-1]
            return root
    if word.endswith(_ES_ENDINGS) and len(word) >= 6:
        return word[:-2]
    if word.endswith("s") and not word.endswith(("ss", "us", "is")) and len(word) >= 5:
        return word[:-1]
    return word


def _raw_words(value):
    normalized = unicodedata.normalize("NFKC", value or "").casefold()
    return re.findall(r"[^\W_]+", normalized)


def words(value):
    return [_stem(word) for word in _raw_words(value) if word not in STOP]


def positive_query(query):
    normalized = _NEGATION_PARENTHETICAL_RE.sub(r"\1 ", query or "")
    return _NEGATION_SPAN_RE.sub(" ", normalized)


_positive_query = positive_query


def phrase_in(phrase, text):
    needle = " ".join(_raw_words(phrase))
    return bool(needle and f" {needle} " in f" {' '.join(_raw_words(text))} ")


def search(items, query):
    positive_q = _positive_query(query)
    terms = set(words(positive_q))
    if not terms:
        return []
    docs = []
    for item in items:
        title = words(item["id"]) + words(item.get("name"))
        description = words(item.get("description"))
        triggers = [word for trigger in item.get("positive_triggers", []) for word in words(trigger)]
        docs.append(Counter(title * 2 + description + triggers))
    lengths = [sum(doc.values()) for doc in docs]
    average = sum(lengths) / max(1, len(docs)) or 1
    weights = {}
    for word in sorted(terms):
        df = sum(word in doc for doc in docs)
        weights[word] = max(0.55, log(1 + (len(docs) - df + 0.5) / (df + 0.5)))
    hits = []
    for item, doc, length in zip(items, docs, lengths):
        matched = sorted(terms.intersection(doc))
        trigger = next((value for value in item.get("positive_triggers", []) if phrase_in(value, positive_q)), None)
        if not matched and not trigger:
            continue
        scale = 1.2 * (0.25 + 0.75 * length / average)
        score = sum(weights[word] * doc[word] * 2.2 / (doc[word] + scale) for word in matched)
        if trigger:
            score += 6
        strong = bool(
            trigger
            or (len(matched) >= 2 and len(matched) / len(terms) >= 0.5 and score >= 1.45)
            or (len(matched) >= 3 and score >= 5.0)
        )
        hits.append({"item": item, "score": round(score, 6), "matched": matched, "trigger": trigger,
                     "strong": strong})
    return sorted(hits, key=lambda hit: (-hit["score"], hit["item"]["id"]))
