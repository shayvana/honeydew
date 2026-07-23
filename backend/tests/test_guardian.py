from datetime import datetime, timezone

from conftest import fake_http_get, make_item

from guardian import SECTIONS, fetch_candidates, first_paragraph

NOW = datetime(2026, 7, 23, 8, 0, tzinfo=timezone.utc)


def test_filters_liveblogs_and_word_bounds():
    pages = [[
        make_item("world/keep-me", wordcount=1200),
        make_item("world/liveblog", wordcount=1200, item_type="liveblog"),
        make_item("world/too-short", wordcount=599),
        make_item("world/too-long", wordcount=2501),
        make_item("science/exactly-min", wordcount=600),
        make_item("science/exactly-max", wordcount=2500),
    ]]
    got = fetch_candidates("k", now=NOW, http_get=fake_http_get(pages))
    assert [c.id for c in got] == ["world/keep-me", "science/exactly-min", "science/exactly-max"]


def test_candidate_mapping():
    pages = [[make_item("world/a", wordcount=800, headline="The Headline")]]
    (c,) = fetch_candidates("k", now=NOW, http_get=fake_http_get(pages))
    assert c.headline == "The Headline"
    assert c.byline == "A Reporter"
    assert c.url == "https://www.theguardian.com/world/a"
    assert c.wordcount == 800
    assert c.section == "world"
    assert c.first_paragraph.startswith("word0n0")
    assert "<p>" not in c.first_paragraph


def test_missing_byline_defaults_empty():
    pages = [[make_item("world/nobyline", byline=None)]]
    (c,) = fetch_candidates("k", now=NOW, http_get=fake_http_get(pages))
    assert c.byline == ""


def test_pagination_collects_all_pages():
    pages = [
        [make_item("world/p1")],
        [make_item("world/p2")],
    ]
    got = fetch_candidates("k", now=NOW, http_get=fake_http_get(pages))
    assert [c.id for c in got] == ["world/p1", "world/p2"]


def test_request_params():
    calls: list[dict] = []
    fetch_candidates("secret-key", now=NOW, http_get=fake_http_get([[make_item("world/a")]], calls))
    params = calls[0]["params"]
    assert params["api-key"] == "secret-key"
    assert params["section"] == "|".join(SECTIONS)
    assert params["from-date"] == "2026-07-22T08:00:00Z"
    assert params["show-fields"] == "headline,byline,body,wordcount"


def test_first_paragraph_strips_tags():
    html = '<p>Hello <a href="x">linked</a> world.</p><p>Second.</p>'
    assert first_paragraph(html) == "Hello linked world."
