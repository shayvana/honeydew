"""Guardian Open Platform client: fetch and filter candidate articles."""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import requests

SEARCH_URL = "https://content.guardianapis.com/search"
SECTIONS = ["world", "us-news", "science", "technology", "business", "environment"]
MIN_WORDS = 600
MAX_WORDS = 2500
PAGE_SIZE = 50

_P_TAG = re.compile(r"<p[^>]*>(.*?)</p>", re.IGNORECASE | re.DOTALL)
_HTML_TAG = re.compile(r"<[^>]+>")


@dataclass
class Candidate:
    id: str
    headline: str
    byline: str
    url: str
    body_html: str
    wordcount: int
    first_paragraph: str
    section: str
    published_at: str


def first_paragraph(body_html: str) -> str:
    match = _P_TAG.search(body_html)
    text = match.group(1) if match else body_html
    return _HTML_TAG.sub("", text).strip()


def fetch_candidates(api_key: str, *, now: datetime | None = None, http_get=requests.get) -> list[Candidate]:
    """Fetch last-24h articles from the configured sections, filtered per spec.

    Excludes liveblogs (anything whose type is not "article") and pieces under
    MIN_WORDS or over MAX_WORDS. Paginates until the API reports no more pages.
    """
    now = now or datetime.now(timezone.utc)
    from_date = (now - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")

    candidates: list[Candidate] = []
    page = 1
    while True:
        response = http_get(
            SEARCH_URL,
            params={
                "api-key": api_key,
                "section": "|".join(SECTIONS),
                "from-date": from_date,
                "show-fields": "headline,byline,body,wordcount",
                "page-size": PAGE_SIZE,
                "order-by": "newest",
                "page": page,
            },
            timeout=30,
        )
        response.raise_for_status()
        body = response.json()["response"]

        for item in body.get("results", []):
            if item.get("type") != "article":
                continue
            fields = item.get("fields", {})
            try:
                wordcount = int(fields.get("wordcount", 0))
            except (TypeError, ValueError):
                continue
            if not (MIN_WORDS <= wordcount <= MAX_WORDS):
                continue
            body_html = fields.get("body", "")
            if not body_html:
                continue
            candidates.append(
                Candidate(
                    id=item["id"],
                    headline=fields.get("headline") or item.get("webTitle", ""),
                    byline=fields.get("byline", ""),
                    url=item["webUrl"],
                    body_html=body_html,
                    wordcount=wordcount,
                    first_paragraph=first_paragraph(body_html),
                    section=item.get("sectionId", ""),
                    published_at=item.get("webPublicationDate", ""),
                )
            )

        if page >= int(body.get("pages", 1)):
            return candidates
        page += 1
