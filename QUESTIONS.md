# Open questions for the human

## HUMAN GATE — M2 publishing (do these, then tell me)

The workflow (`.github/workflows/curate.yml`) is written and syntax-checked;
`act`/`actionlint` aren't installed locally, so verification is by manual
dispatch — steps 5–6 below:

1. Create a GitHub repo named `honeydew`. **Must be public** unless you're on
   a paid plan — GitHub Pages isn't available on free-plan private repos.
2. Add the remote and push `main` yourself (`git push` is deny-listed for me
   by design): `git remote add origin git@github.com:<you>/honeydew.git &&
   git push -u origin main`
3. Repo Settings → Pages → "Build and deployment" → Source: **GitHub Actions**.
4. Repo Settings → Secrets and variables → Actions → new secret
   `GUARDIAN_API_KEY` (free key: https://open-platform.theguardian.com/access/).
   No Anthropic secret needed for now.
5. Actions tab → "Nightly curation" → **Run workflow** (manual dispatch).
6. Confirm `https://<you>.github.io/honeydew/today.json` loads in a browser.
7. Also export `GUARDIAN_API_KEY` in your local shell so I can run M1's real
   `python backend/curate.py` verification.

Report back: the feed URL, whether the dispatch succeeded, and any red ✗ in
the Actions log if it didn't.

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
