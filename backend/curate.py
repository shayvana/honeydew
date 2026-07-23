"""Nightly curation: fetch Guardian candidates, pick one, write today.json.

Usage:
    python curate.py            # real run; requires GUARDIAN_API_KEY
    python curate.py --sample   # write a synthetic today.json for local app dev
                                # (clearly fake content; no network, no key)
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

from guardian import Candidate, fetch_candidates, first_paragraph
from picker import pick_best
from schema import build_today, validate

OUT_DIR = Path(__file__).parent / "out"


def write_outputs(doc: dict, out_dir: Path) -> None:
    validate(doc)
    archive_dir = out_dir / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(doc, ensure_ascii=False, indent=2)
    (out_dir / "today.json").write_text(payload, encoding="utf-8")
    (archive_dir / f"{doc['date']}.json").write_text(payload, encoding="utf-8")


def run(api_key: str, *, now: datetime | None = None, out_dir: Path = OUT_DIR, http_get=requests.get) -> dict:
    now = now or datetime.now(timezone.utc)
    candidates = fetch_candidates(api_key, now=now, http_get=http_get)
    winner = pick_best(candidates)
    # quiz deferred (human decision 2026-07-23): empty quiz = free-text
    # reflection prompt in the app
    doc = build_today(winner, quiz=[], date=now.date())
    write_outputs(doc, out_dir)
    return doc


def sample_doc(now: datetime) -> dict:
    body = "<p>[SAMPLE ARTICLE — not real news; generated for local development.]</p>" + "".join(
        f"<p>Paragraph {i}: this placeholder text exists so the reader screen has "
        f"something long enough to scroll through while the feed has no real data.</p>"
        for i in range(1, 41)
    )
    article = Candidate(
        id="sample/local-dev",
        headline="[SAMPLE] Honeydew local development article",
        byline="Honeydew Dev",
        url="https://www.theguardian.com/",
        body_html=body,
        wordcount=1200,
        first_paragraph=first_paragraph(body),
        section="science",
        published_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    return build_today(article, quiz=[], date=now.date())


def main(argv: list[str]) -> None:
    now = datetime.now(timezone.utc)
    if "--sample" in argv:
        doc = sample_doc(now)
        write_outputs(doc, OUT_DIR)
        print(f"Wrote SAMPLE feed for {doc['date']} to {OUT_DIR / 'today.json'}")
        return

    api_key = os.environ.get("GUARDIAN_API_KEY")
    if not api_key:
        sys.exit("GUARDIAN_API_KEY is not set (use --sample for a synthetic feed)")
    doc = run(api_key)
    print(f"Picked for {doc['date']}: {doc['headline']}")
    print(f"  {doc['byline']} — {doc['wordCount']} words (~{doc['estReadMinutes']} min)")
    print(f"  {doc['sourceUrl']}")
    print(f"Wrote {OUT_DIR / 'today.json'} and archive/{doc['date']}.json")


if __name__ == "__main__":
    main(sys.argv[1:])
