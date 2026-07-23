# Honeydew — Roadmap

Work strictly top to bottom. A milestone is DONE only when its verification
passes — run the verification, never assume it. Check the box, commit with the
milestone ID, then continue. HUMAN GATE milestones stop you: write what the
human must do into QUESTIONS.md and end your turn.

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
