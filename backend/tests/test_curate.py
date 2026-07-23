import json
from datetime import datetime, timezone

from conftest import fake_http_get, make_item

from curate import run, sample_doc, write_outputs
from schema import validate

NOW = datetime(2026, 7, 23, 8, 0, tzinfo=timezone.utc)


def test_run_end_to_end(tmp_path):
    pages = [[
        make_item("world/winner", wordcount=1200, headline="Winner"),
        make_item("world/liveblog", wordcount=1200, item_type="liveblog"),
        make_item("science/runner-up", wordcount=2000),
    ]]
    doc = run("k", now=NOW, out_dir=tmp_path, http_get=fake_http_get(pages))

    assert doc["headline"] == "Winner"
    assert doc["date"] == "2026-07-23"
    assert doc["quiz"] == []
    validate(doc)

    today = json.loads((tmp_path / "today.json").read_text(encoding="utf-8"))
    archive = json.loads((tmp_path / "archive" / "2026-07-23.json").read_text(encoding="utf-8"))
    assert today == doc
    assert archive == doc


def test_write_outputs_rejects_invalid(tmp_path):
    import pytest

    with pytest.raises(ValueError):
        write_outputs({"schemaVersion": 1}, tmp_path)
    assert not (tmp_path / "today.json").exists()


def test_sample_doc_is_valid_and_clearly_fake():
    doc = sample_doc(NOW)
    validate(doc)
    assert "[SAMPLE]" in doc["headline"]
    assert doc["quiz"] == []
