# Open questions for the human

## Blocking (needed before M1's real run)

1. **API keys are not set in the environment.** Please set both, e.g. in your
   shell profile or an `.env` you export before running me:
   - `GUARDIAN_API_KEY` — free key from https://open-platform.theguardian.com/access/
   - `ANTHROPIC_API_KEY` — from https://console.anthropic.com/
   Note: M1's *mocked* test suite can be built and run without them; only the
   final real `python backend/curate.py` verification run is blocked.

## Non-blocking (answer when convenient)
(none yet)
