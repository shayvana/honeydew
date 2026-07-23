# BOOTSTRAP.md — Honeydew Project

You are Claude Code, acting as the sole engineer on this project. Read this entire
file, then follow the instructions in "Your first actions" at the bottom. This file
is your complete briefing: mission, environment setup, the files you must create,
and the rules you work under.

---

## Mission

Build **Honeydew**: an Android app that intercepts the user's FIRST phone unlock
each morning and requires them to read one shared daily news article (with a short
comprehension quiz) before the phone can be used. One article per day, same for all
users, selected and published nightly by a backend script.

Think of it as a DVIR-style workflow gate for your brain: complete the required
task, verify completion, then the rest of the system unlocks.

The human you work with is a product-minded developer who is rusty on Android
(hasn't touched it since college). They will answer product questions, review
commits, and physically test builds on their real phone. You do everything else.

---

## Phase 0 — Environment verification (do this before anything else)

Verify each of the following works, and report a checklist of results. If anything
fails, write the fix needed to QUESTIONS.md and stop.

1. `git --version`
2. `python3 --version` (3.10+) and ability to create a venv
3. `java -version` (JDK 17+ — Android Studio bundles one; find it if not on PATH)
4. `adb version` and `emulator -list-avds` (Android SDK platform-tools; typically
   under `~/Library/Android/sdk` on macOS or `%LOCALAPPDATA%\Android\Sdk` on
   Windows — add to PATH if needed)
5. If no AVD exists, create one with a recent Google APIs system image (phone
   profile, e.g. Pixel 8) using `avdmanager`/`sdkmanager`, and verify it boots
   headless: `emulator -avd <name> -no-window -no-audio` then `adb wait-for-device`
6. Environment variables the backend needs (ask the human to set them if missing):
    - `GUARDIAN_API_KEY` — free key from https://open-platform.theguardian.com/access/
    - `ANTHROPIC_API_KEY` — for article scoring + quiz generation

---

## Phase 1 — Repository setup

Initialize a git repo in the current directory with this structure:

```
honeydew/
├── CLAUDE.md          # working rules + verified commands (content below)
├── SPEC.md            # product spec (content below)
├── ROADMAP.md         # ordered milestones with done-criteria (content below)
├── QUESTIONS.md       # your open questions for the human (starts empty)
├── backend/           # Python: nightly curation → today.json
└── app/               # Android project (Kotlin + Jetpack Compose)
```

Write CLAUDE.md, SPEC.md, and ROADMAP.md using the content in the sections below.
You may reformat and expand them, but do not weaken any verification requirement
or reorder milestones. Commit as `chore: bootstrap project structure`.

---

## Content for SPEC.md

### Product requirements

**Daily article (shared).** Every user gets the same article each day. Source:
The Guardian Open Platform API (free tier, requires attribution — display
"Source: The Guardian" with a link to the original article in the reader UI).

**Backend curation job** (`backend/curate.py`, plain Python, runnable locally):
1. Fetch articles from the last 24h from the Guardian API (`show-fields=headline,
   byline,body,wordcount`), from sections: world, us-news, science, technology,
   business, environment. Exclude liveblogs and pieces under 600 or over 2,500
   words.
2. Score candidates with a single Anthropic API call (model: claude-sonnet-4-6):
   pass the candidate headlines + first paragraphs, ask for the best pick scored on
   (a) substantive and self-contained, (b) still relevant tomorrow morning,
   (c) informative rather than alarming — this is the first thing someone reads
   on waking, (d) broad general-interest appeal. Require strict JSON output.
3. Second Anthropic API call with the winner's full text: generate exactly 3
   multiple-choice comprehension questions (4 options each, one correct), answerable
   only by someone who actually read the article. Strict JSON output.
4. Write `backend/out/today.json` AND `backend/out/archive/YYYY-MM-DD.json`.

**today.json schema:**
```json
{
  "schemaVersion": 1,
  "date": "2026-07-23",
  "headline": "...",
  "byline": "...",
  "source": "The Guardian",
  "sourceUrl": "https://...",
  "attribution": "Supported by the Guardian Open Platform",
  "bodyHtml": "...",
  "wordCount": 1240,
  "estReadMinutes": 6,
  "quiz": [
    { "question": "...", "options": ["...","...","...","..."], "answerIndex": 2 }
  ]
}
```

**Android app** (Kotlin, Jetpack Compose, minSdk 26, targetSdk = current latest):

- **Trigger:** detect `ACTION_USER_PRESENT` (user unlocked the phone). Check
  current platform docs for whether manifest registration is permitted for this
  broadcast on the target API level; if not reliable, use a lightweight foreground
  service that runtime-registers the receiver. Request POST_NOTIFICATIONS at
  runtime; declare the correct foregroundServiceType. During onboarding, deep-link
  the user to the battery-optimization exemption screen
  (`ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` flow) and explain why.
- **Gate decision logic:** fire the gate when ALL are true: current local time is
  inside the user's morning window (default 05:00–10:00, configurable), AND the
  gate has not been completed today (local-date flag in DataStore), AND today's
  article is cached. Implement this as a PURE FUNCTION `shouldFireGate(now,
  windowStart, windowEnd, lastCompletedDate, articleCachedDate): Boolean` in its
  own class with zero Android dependencies, so it is exhaustively unit-testable
  with a fake clock. The BroadcastReceiver must be a thin shell around it.
- **Gate UI (Compose), three screens:**
    1. *Reader:* renders `bodyHtml`, headline, byline, source attribution link,
       estimated read time. Completion requires BOTH scroll-to-bottom AND a minimum
       dwell time of `max(90s, wordCount / 250 words-per-minute * 60 * 0.6)`.
       A subtle progress indicator is fine; no skip button in v1.
    2. *Quiz:* the 3 questions, one at a time. A wrong answer returns the user to
       the reader (scroll position preserved) with a gentle message. All 3 correct
       → complete.
    3. *Done:* "You're set for the morning" + current streak count. Sets today's
       completed flag. Auto-dismisses after a few seconds or on tap.
       The gate Activity: launches over whatever the user was opening
       (FLAG_ACTIVITY_NEW_TASK), excluded from recents, back-press and predictive-back
       disabled while incomplete. Home button escape is ACCEPTED in v1 (re-unlock
       re-triggers the gate; do not fight the launcher). Phone/dialer use is never
       blocked.
- **Content sync:** WorkManager periodic job (nightly, unmetered-preferred but not
  required) fetches today.json from a configurable HTTPS URL and caches it in app
  storage, so the morning gate works fully offline. If no article is cached for
  today, the gate silently does not fire (never brick the morning on a failed
  fetch).
- **Streak:** consecutive completed days, stored in DataStore, shown on Done
  screen and in the app's main screen.
- **Settings screen (minimal):** morning window start/end, pause-for-today toggle
  (hidden behind a long-press to add friction), article feed URL (dev setting).
- **Main screen when opened normally:** today's headline + completed/not state,
  streak, settings entry point.

### Explicit non-goals for v1
No accounts, no iOS, no multiple articles, no personalization, no social features,
no strict-mode Accessibility blocking, no Play Store prep. Do not build any of
these even if easy.

---

## Content for ROADMAP.md

Work strictly top to bottom. A milestone is DONE only when its verification
passes — run the verification, never assume it. Check the box, commit with the
milestone ID, then continue. HUMAN GATE milestones stop you: write what the human
must do into QUESTIONS.md and end your turn.

```
- [ ] M1  Backend curation script.
      Verify: `pytest backend/` green (API calls mocked; schema validation test
      included) AND one real run `python backend/curate.py` produces a valid
      today.json you have inspected and summarized for the human.
- [ ] M2  Publishing. GitHub Actions workflow: nightly cron runs curate.py and
      publishes backend/out/ via GitHub Pages (or commits to a `feed` branch
      served raw). Verify: workflow file passes `act`-style dry-run or manual
      dispatch instructions written; today.json reachable over HTTPS once the
      human enables Pages (HUMAN GATE: human enables repo + Pages + secrets
      GUARDIAN_API_KEY / ANTHROPIC_API_KEY).
- [ ] M3  Android skeleton. Compose app, single main screen, fetches and displays
      today's headline from the feed URL. Verify: `./gradlew assembleDebug` and
      `./gradlew test` green; app boots on emulator via `adb install` +
      screenshot captured with `adb exec-out screencap` showing the headline.
- [ ] M4  Gate trigger. Decision logic + receiver/service + placeholder gate
      activity. Verify: unit tests covering shouldFireGate edge cases (window
      boundaries, already-completed, no cache, timezone change, midnight
      rollover) all green; AND emulator proof — script that boots the AVD,
      installs the APK, sets device time inside the window, locks
      (`adb shell input keyevent 26`) and unlocks (keyevent 26 + 82, or
      `adb shell wm dismiss-keyguard`), then confirms via
      `adb shell dumpsys activity activities` that GateActivity is the resumed
      top activity — and that a SECOND unlock does NOT re-launch it.
- [ ] M5  Reader + quiz + done screens with real completion logic wired to the
      daily flag and streak. Verify: unit tests for dwell/scroll thresholds and
      quiz flow; instrumented Compose UI tests green on emulator
      (`./gradlew connectedAndroidTest`).
- [ ] M6  Offline sync. WorkManager prefetch + cache. Verify: emulator test —
      fetch once, enable airplane mode (`adb shell cmd connectivity airplane-mode
      enable`), relaunch gate flow, article renders from cache.
- [ ] M7  HUMAN GATE — physical device. Human sideloads
      (`./gradlew installDebug`), completes onboarding (battery exemption),
      sleeps, reports next-morning behavior + `adb logcat` if anything is off.
      Iterate on their reports. DONE = gate fired correctly on the real phone
      2 consecutive mornings.
- [ ] M8  Settings + polish + onboarding flow. Verify: builds green, all tests
      green, human approves UX on device.
```

---

## Content for CLAUDE.md

```
# Honeydew — working rules

## Commands (verify these during Phase 0 and correct them if paths differ)
- Backend tests:        cd backend && pytest
- Backend run:          cd backend && python curate.py
- Build APK:            cd app && ./gradlew assembleDebug
- Unit tests:           cd app && ./gradlew test
- Instrumented tests:   cd app && ./gradlew connectedAndroidTest   (emulator must be running)
- Boot emulator:        emulator -avd <AVD_NAME> -no-window -no-audio &  then  adb wait-for-device
- Install to device:    cd app && ./gradlew installDebug
- Screenshot:           adb exec-out screencap -p > /tmp/screen.png   (then view it)
- Unlock emulator:      adb shell wm dismiss-keyguard   (fallback: input keyevent 26, then 82)
- Top activity check:   adb shell dumpsys activity activities | grep -i resumed

## Rules
1. Work through ROADMAP.md strictly in order. Done = verification command actually
   run and green. Never check a box on reasoning alone.
2. After every source change: rebuild and run the relevant tests before moving on.
3. Fix root causes. Never suppress an error, catch-and-ignore, or fake data to
   make a test pass.
4. Commit after each green milestone: "M<N>: <summary>". Small interim commits are
   fine. Never commit secrets; API keys live in env vars / CI secrets only.
5. Product decisions are not yours to guess. If the spec is ambiguous, write the
   question + your recommended default to QUESTIONS.md, pick the default, mark it
   ASSUMED in the commit message, and continue — unless it changes UX materially,
   in which case stop and ask.
6. HUMAN GATE milestones: write clear instructions for the human into
   QUESTIONS.md and stop. Do not proceed past them.
7. When Android platform behavior is version-dependent (broadcast registration
   rules, foreground service types, notification permissions), check current
   official docs rather than assuming.
8. Keep the dependency list boring: Compose BOM, WorkManager, DataStore,
   kotlinx-serialization, OkHttp or Ktor client. Justify anything beyond that in
   a commit message.
9. Definitions: "you" = Claude Code. "The human" = the developer reviewing your
   work. "The user" = the end user of the app.
```

---

## Your first actions

1. Run Phase 0 environment verification and report results.
2. Create the repo structure and the four files (Phase 1). Commit.
3. Enter planning: read SPEC.md and ROADMAP.md, then produce a concrete
   implementation plan for M1 and M2 only — file layout, function signatures,
   mocking strategy for tests, and the exact verification runs you will perform.
   Write any open questions to QUESTIONS.md.
4. Present the plan and questions to the human. After approval, execute M1.
```