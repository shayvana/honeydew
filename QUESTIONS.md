# Open questions for the human

## Blocking

1. **`GUARDIAN_API_KEY` still needed to finish M1.** (2026-07-23) You said
   you'd add tokens later — noted. Everything in M1 is built and tested against
   mocks; the roadmap box stays unchecked until one real
   `python backend/curate.py` run succeeds with your key. Get a free key at
   https://open-platform.theguardian.com/access/ and tell me when it's set.
   `ANTHROPIC_API_KEY` is no longer needed for now (LLM scoring + quiz
   deferred by your 2026-07-23 decision).

## Decisions log

- (2026-07-23, human) Defer all Anthropic usage. Article selection = simple
  deterministic heuristic; quiz = single free-text "What did you learn today?"
  prompt (backend ships `quiz: []`). SPEC.md updated; LLM versions kept in
  spec as *Deferred*.
- (2026-07-23, human) Approved assumed defaults: cron 08:00 UTC; GitHub Pages
  via actions; `date` = UTC run date with app accepting today-or-yesterday.

## Non-blocking

(none open)
