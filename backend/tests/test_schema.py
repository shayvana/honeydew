from datetime import date

import pytest
from conftest import fake_http_get, make_item

from datetime import datetime, timezone

from guardian import fetch_candidates
from schema import build_today, est_read_minutes, validate

NOW = datetime(2026, 7, 23, 8, 0, tzinfo=timezone.utc)


def valid_doc(quiz=None):
    (c,) = fetch_candidates("k", now=NOW, http_get=fake_http_get([[make_item("world/a", wordcount=1240)]]))
    return build_today(c, quiz=quiz if quiz is not None else [], date=date(2026, 7, 23))


def valid_quiz_item():
    return {"question": "What?", "options": ["a", "b", "c", "d"], "answerIndex": 2}


def test_build_today_matches_spec_shape():
    doc = valid_doc()
    assert doc["schemaVersion"] == 1
    assert doc["date"] == "2026-07-23"
    assert doc["source"] == "The Guardian"
    assert doc["attribution"] == "Supported by the Guardian Open Platform"
    assert doc["wordCount"] == 1240
    assert doc["estReadMinutes"] == 5
    assert doc["quiz"] == []


def test_est_read_minutes():
    assert est_read_minutes(100) == 1
    assert est_read_minutes(250) == 1
    assert est_read_minutes(1500) == 6


def test_valid_doc_passes():
    validate(valid_doc())
    validate(valid_doc(quiz=[valid_quiz_item()] * 3))


@pytest.mark.parametrize("key", [
    "schemaVersion", "date", "headline", "byline", "source", "sourceUrl",
    "attribution", "bodyHtml", "wordCount", "estReadMinutes", "quiz",
])
def test_missing_key_raises(key):
    doc = valid_doc()
    del doc[key]
    with pytest.raises(ValueError):
        validate(doc)


def test_extra_key_raises():
    doc = valid_doc()
    doc["surprise"] = 1
    with pytest.raises(ValueError):
        validate(doc)


@pytest.mark.parametrize("mutation", [
    {"schemaVersion": 2},
    {"date": "07/23/2026"},
    {"headline": "   "},
    {"sourceUrl": "http://insecure.example.com"},
    {"source": "Some Other Paper"},
    {"wordCount": 0},
    {"wordCount": "1240"},
    {"estReadMinutes": 0},
    {"quiz": "not a list"},
])
def test_bad_values_raise(mutation):
    doc = valid_doc()
    doc.update(mutation)
    with pytest.raises(ValueError):
        validate(doc)


@pytest.mark.parametrize("bad_item", [
    {"question": "Q?", "options": ["a", "b", "c", "d"]},                       # missing answerIndex
    {"question": "Q?", "options": ["a", "b", "c"], "answerIndex": 0},          # 3 options
    {"question": "Q?", "options": ["a", "b", "c", "d"], "answerIndex": 4},     # out of range
    {"question": "Q?", "options": ["a", "b", "c", "d"], "answerIndex": True},  # bool
    {"question": "", "options": ["a", "b", "c", "d"], "answerIndex": 0},       # empty question
])
def test_bad_quiz_items_raise(bad_item):
    doc = valid_doc(quiz=[bad_item])
    with pytest.raises(ValueError):
        validate(doc)
