"""today.json construction and strict validation."""
from __future__ import annotations

import re
from datetime import date as date_type

from guardian import Candidate

SCHEMA_VERSION = 1
WORDS_PER_MINUTE = 250
ATTRIBUTION = "Supported by the Guardian Open Platform"
SOURCE = "The Guardian"

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

REQUIRED_KEYS = {
    "schemaVersion": int,
    "date": str,
    "headline": str,
    "byline": str,
    "source": str,
    "sourceUrl": str,
    "attribution": str,
    "bodyHtml": str,
    "wordCount": int,
    "estReadMinutes": int,
    "quiz": list,
}


def est_read_minutes(word_count: int) -> int:
    return max(1, round(word_count / WORDS_PER_MINUTE))


def build_today(article: Candidate, quiz: list[dict], date: date_type) -> dict:
    return {
        "schemaVersion": SCHEMA_VERSION,
        "date": date.isoformat(),
        "headline": article.headline,
        "byline": article.byline,
        "source": SOURCE,
        "sourceUrl": article.url,
        "attribution": ATTRIBUTION,
        "bodyHtml": article.body_html,
        "wordCount": article.wordcount,
        "estReadMinutes": est_read_minutes(article.wordcount),
        "quiz": quiz,
    }


def validate(doc: dict) -> None:
    """Raise ValueError on any deviation from the today.json schema."""
    if not isinstance(doc, dict):
        raise ValueError("document must be an object")

    missing = REQUIRED_KEYS.keys() - doc.keys()
    if missing:
        raise ValueError(f"missing keys: {sorted(missing)}")
    extra = doc.keys() - REQUIRED_KEYS.keys()
    if extra:
        raise ValueError(f"unexpected keys: {sorted(extra)}")

    for key, expected in REQUIRED_KEYS.items():
        value = doc[key]
        if not isinstance(value, expected) or isinstance(value, bool):
            raise ValueError(f"{key}: expected {expected.__name__}, got {type(value).__name__}")

    if doc["schemaVersion"] != SCHEMA_VERSION:
        raise ValueError(f"schemaVersion must be {SCHEMA_VERSION}")
    if not _DATE_RE.match(doc["date"]):
        raise ValueError("date must be YYYY-MM-DD")
    for key in ("headline", "bodyHtml", "sourceUrl"):
        if not doc[key].strip():
            raise ValueError(f"{key} must be non-empty")
    if not doc["sourceUrl"].startswith("https://"):
        raise ValueError("sourceUrl must be https")
    if doc["source"] != SOURCE:
        raise ValueError(f'source must be "{SOURCE}"')
    if doc["wordCount"] <= 0:
        raise ValueError("wordCount must be positive")
    if doc["estReadMinutes"] < 1:
        raise ValueError("estReadMinutes must be >= 1")

    for i, item in enumerate(doc["quiz"]):
        if not isinstance(item, dict):
            raise ValueError(f"quiz[{i}] must be an object")
        if item.keys() != {"question", "options", "answerIndex"}:
            raise ValueError(f"quiz[{i}] must have exactly question/options/answerIndex")
        if not isinstance(item["question"], str) or not item["question"].strip():
            raise ValueError(f"quiz[{i}].question must be a non-empty string")
        options = item["options"]
        if (
            not isinstance(options, list)
            or len(options) != 4
            or not all(isinstance(o, str) and o.strip() for o in options)
        ):
            raise ValueError(f"quiz[{i}].options must be 4 non-empty strings")
        answer = item["answerIndex"]
        if not isinstance(answer, int) or isinstance(answer, bool) or not 0 <= answer <= 3:
            raise ValueError(f"quiz[{i}].answerIndex must be an int in 0..3")
