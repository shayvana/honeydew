import pytest
from conftest import fake_http_get, make_item

from datetime import datetime, timezone

from guardian import fetch_candidates
from picker import pick_best

NOW = datetime(2026, 7, 23, 8, 0, tzinfo=timezone.utc)


def candidates(*items):
    return fetch_candidates("k", now=NOW, http_get=fake_http_get([list(items)]))


def test_picks_closest_to_target():
    got = pick_best(candidates(
        make_item("world/far", wordcount=2400),
        make_item("world/close", wordcount=1150),
        make_item("world/medium", wordcount=700),
    ))
    assert got.id == "world/close"


def test_tie_breaks_by_id():
    got = pick_best(candidates(
        make_item("world/b", wordcount=1250),
        make_item("world/a", wordcount=1150),
    ))
    assert got.id == "world/a"


def test_empty_raises():
    with pytest.raises(ValueError):
        pick_best([])
