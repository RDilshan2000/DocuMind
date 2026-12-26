
import re

from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    TfidfVectorizer
)
from sklearn.metrics.pairwise import cosine_similarity

from local_ai import embed


STOP = ENGLISH_STOP_WORDS.union({
    "tell", "please", "could", "would",
    "get", "like", "does", "did",
    "can", "do", "we", "you", "i",
    "they"
})

# Weekdays are conditions, not ordinary stop words.
WEEKDAYS = {
    "monday", "tuesday", "wednesday",
    "thursday", "friday", "saturday",
    "sunday"
}

SYNONYMS = {
    "vacation": "leave",
    "holiday": "leave",
    "holidays": "leave",
    "yearly": "annual",
    "annually": "annual",
    "entitlement": "leave",

    "opening": "open",
    "opens": "open",
    "opened": "open",

    "closing": "close",
    "closes": "close",
    "closed": "close",

    "borrowing": "borrow",
    "borrowed": "borrow",

    "reserved": "reserve",
    "reserving": "reserve",

    "remotely": "remote",
    "working": "work",
    "worked": "work",

    "permitted": "permit",
    "allowing": "allow",
    "allowed": "allow",

    "employees": "employee",
    "students": "student",
    "books": "book",
    "rooms": "room",
}


def normalize_word(word):
    word = SYNONYMS.get(word, word)

    if len(word) > 3 and word.endswith("ies"):
        word = word[:-3] + "y"

    elif (
        len(word) > 3
        and word.endswith("s")
        and not word.endswith("ss")
    ):
        word = word[:-1]

    return word


def keywords(text):
    words = re.findall(r"[a-zA-Z]+", text.lower())

    return [
        normalize_word(word)
        for word in words
        if word not in STOP
    ]


def build_index(chunks, use_ai=False):
    texts = [chunk["text"] for chunk in chunks]

    if not texts:
        raise ValueError("No document passages found.")

    vectorizer = TfidfVectorizer(
        analyzer=keywords
    )

    matrix = vectorizer.fit_transform(texts)

    token_sets = [
        set(keywords(text))
        for text in texts
    ]

    vectors = []

    if use_ai:
        for start in range(0, len(texts), 12):
            vectors.extend(
                embed(texts[start:start + 12])
            )

    return {
        "chunks": chunks,
        "model": vectorizer,
        "matrix": matrix,
        "vectors": vectors,
        "tokens": token_sets
    }


def retrieve(index, question):
    query_terms = set(keywords(question))

    if not query_terms:
        return []

    query = index["model"].transform([question])

    scores = cosine_similarity(
        query,
        index["matrix"]
    )[0]

    minimum = 0.12

    if index["vectors"]:
        semantic = cosine_similarity(
            embed([question]),
            index["vectors"]
        )[0]

        scores = (
            0.25 * scores
            + 0.75 * semantic
        )

        minimum = 0.32

    # Exclude weekday conditions from coverage only.
    # Keep them in search scoring.
    coverage_terms = query_terms - WEEKDAYS

    if not coverage_terms:
        coverage_terms = query_terms

    matches = []

    ranked_positions = scores.argsort()[::-1]

    for position in ranked_positions:
        score = float(scores[position])

        if score < minimum:
            continue

        document_terms = index["tokens"][position]

        coverage = (
            len(coverage_terms & document_terms)
            / len(coverage_terms)
        )

        if coverage < 0.60:
            continue

        item = index["chunks"][position].copy()

        item["score"] = round(score, 3)
        item["coverage"] = round(coverage, 3)

        matches.append(item)

        if len(matches) == 3:
            break

    return matches
