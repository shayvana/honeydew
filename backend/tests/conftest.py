"""Shared fakes: Guardian API responses and a stub http_get."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def make_body(word_count: int) -> str:
    words_per_para = 100
    paras = []
    remaining = word_count
    i = 0
    while remaining > 0:
        n = min(words_per_para, remaining)
        paras.append("<p>" + " ".join(f"word{i}n{j}" for j in range(n)) + "</p>")
        remaining -= n
        i += 1
    return "".join(paras)


def make_item(item_id: str, *, wordcount: int = 1000, item_type: str = "article",
              section: str = "world", headline: str | None = None,
              byline: str | None = "A Reporter") -> dict:
    fields = {
        "headline": headline if headline is not None else f"Headline for {item_id}",
        "body": make_body(wordcount),
        "wordcount": str(wordcount),
    }
    if byline is not None:
        fields["byline"] = byline
    return {
        "id": item_id,
        "type": item_type,
        "sectionId": section,
        "webPublicationDate": "2026-07-23T02:00:00Z",
        "webTitle": f"Web title for {item_id}",
        "webUrl": f"https://www.theguardian.com/{item_id}",
        "fields": fields,
    }


class FakeResponse:
    def __init__(self, payload: dict, status: int = 200):
        self._payload = payload
        self.status_code = status

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self) -> dict:
        return self._payload


def fake_http_get(pages: list[list[dict]], calls: list[dict] | None = None):
    """Return an http_get stub serving `pages` (a list of result lists)."""

    def _get(url, params=None, timeout=None):
        if calls is not None:
            calls.append({"url": url, "params": dict(params or {}), "timeout": timeout})
        page = int((params or {}).get("page", 1))
        return FakeResponse({
            "response": {
                "status": "ok",
                "currentPage": page,
                "pages": len(pages),
                "results": pages[page - 1],
            }
        })

    return _get
