"""Deterministic lexical ranking over registry metadata."""
from collections import Counter
from math import log
import re
import unicodedata

STOP = set("a an and are as at be by do for from how i in is it of on or the to use when with me my can want help need tôi bạn cho cần với và các một để".split())

def words(value):
    normalized = unicodedata.normalize("NFKC", value or "").casefold()
    return [word for word in re.findall(r"[^\W_]+", normalized) if word not in STOP]

def phrase_in(phrase, text):
    needle = " ".join(words(phrase))
    return bool(needle and f" {needle} " in f" {' '.join(words(text))} ")

def search(items, query):
    terms = set(words(query))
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
        trigger = next((value for value in item.get("positive_triggers", []) if phrase_in(value, query)), None)
        if not matched and not trigger:
            continue
        scale = 1.2 * (0.25 + 0.75 * length / average)
        score = sum(weights[word] * doc[word] * 2.2 / (doc[word] + scale) for word in matched)
        if trigger:
            score += 6
        hits.append({"item":item, "score":round(score, 6), "matched":matched, "trigger":trigger,
                     "strong":bool(trigger or (len(matched) >= 2 and len(matched) / len(terms) >= 0.5 and score >= 1.45))})
    return sorted(hits, key=lambda hit: (-hit["score"], hit["item"]["id"]))
