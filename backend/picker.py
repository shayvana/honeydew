"""Article selection strategy.

Interim heuristic (human decision 2026-07-23: no LLM usage yet): pick the
candidate whose word count is closest to TARGET_WORDS, tie-broken by article id
for determinism. When LLM scoring is un-deferred, replace the body of
pick_best while keeping its signature.
"""
from __future__ import annotations

from guardian import Candidate

TARGET_WORDS = 1200


def pick_best(candidates: list[Candidate]) -> Candidate:
    if not candidates:
        raise ValueError("no candidates to pick from")
    return min(candidates, key=lambda c: (abs(c.wordcount - TARGET_WORDS), c.id))
