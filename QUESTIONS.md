# Open questions for the human

## Blocking (needed before M1's real run)

1. **API keys are not set in the environment.** Please set both, e.g. in your
   shell profile or an `.env` you export before running me:
   - `GUARDIAN_API_KEY` — free key from https://open-platform.theguardian.com/access/
   - `ANTHROPIC_API_KEY` — from https://console.anthropic.com/
   Note: M1's *mocked* test suite can be built and run without them; only the
   final real `python backend/curate.py` verification run is blocked.

## Non-blocking (answer when convenient — I'll proceed with the ASSUMED defaults)

2. **Nightly cron time for the curation job (M2).** The article must be
   published before your morning window opens (default 05:00 local). ASSUMED
   default: **08:00 UTC** (≈ 4:00 AM ET / 1:00 AM PT), which lands before a US
   morning for both coasts. If you're not in a US timezone, tell me yours and
   I'll shift it.

3. **Publishing mechanism (M2).** ASSUMED default: GitHub Pages via the
   official actions (`upload-pages-artifact` + `deploy-pages`) serving
   `backend/out/`, so the feed URL becomes
   `https://<your-user>.github.io/honeydew/today.json`. The alternative (commit
   to a `feed` branch, serve via raw.githubusercontent.com) has no CDN caching
   guarantees and uglier URLs. Object if you prefer the branch approach.

4. **Meaning of the `date` field in today.json.** ASSUMED default: the UTC date
   at the moment the curation job runs. Since the job runs at 08:00 UTC, that
   equals the US-local date of the morning it serves. The app-side gate (M4)
   will treat an article as "today's" if its date matches the device's local
   date OR the day before (so a UTC/local mismatch never bricks the morning).
