# Honeydew — Product Spec (v1)

Honeydew is an Android app that intercepts the user's FIRST phone unlock each
morning and requires them to read one shared daily news article (with a short
comprehension quiz) before the phone can be used. One article per day, same for
all users, selected and published nightly by a backend script.

## Product requirements

### Daily article (shared)

Every user gets the same article each day. Source: The Guardian Open Platform
API (free tier, requires attribution — display "Source: The Guardian" with a
link to the original article in the reader UI).

### Backend curation job

`backend/curate.py`, plain Python, runnable locally:

1. Fetch articles from the last 24h from the Guardian API
   (`show-fields=headline,byline,body,wordcount`), from sections: world,
   us-news, science, technology, business, environment. Exclude liveblogs and
   pieces under 600 or over 2,500 words.
2. Pick the day's article. **Interim (human decision 2026-07-23): no Anthropic
   usage yet.** Selection is a deterministic heuristic (word count closest to
   ~1,200; stable tie-break) implemented behind a `pick_best(candidates)`
   strategy function, so the LLM scorer below can be slotted in later without
   restructuring.
   *Deferred LLM version:* single Anthropic call (model `claude-sonnet-4-6`),
   candidate headlines + first paragraphs, scored on (a) substantive and
   self-contained, (b) still relevant tomorrow morning, (c) informative rather
   than alarming, (d) broad general-interest appeal. Strict JSON output.
3. Quiz. **Interim (same decision): no generated quiz.** `today.json` ships
   `"quiz": []`; an empty quiz means the app's post-reader step is a single
   free-text reflection prompt — "What did you learn today?" — requiring a
   non-empty answer (see Gate UI).
   *Deferred LLM version:* second Anthropic call with the winner's full text →
   exactly 3 multiple-choice comprehension questions (4 options each, one
   correct), answerable only by someone who actually read the article. Strict
   JSON output.
4. Write `backend/out/today.json` AND `backend/out/archive/YYYY-MM-DD.json`.

### today.json schema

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
    { "question": "...", "options": ["...", "...", "...", "..."], "answerIndex": 2 }
  ]
}
```

### Android app

Kotlin, Jetpack Compose, minSdk 26, targetSdk = current latest.

**Trigger.** Detect `ACTION_USER_PRESENT` (user unlocked the phone). Check
current platform docs for whether manifest registration is permitted for this
broadcast on the target API level; if not reliable, use a lightweight foreground
service that runtime-registers the receiver. Request POST_NOTIFICATIONS at
runtime; declare the correct foregroundServiceType. During onboarding,
deep-link the user to the battery-optimization exemption screen
(`ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS` flow) and explain why.

**Gate decision logic.** Fire the gate when ALL are true:

- current local time is inside the user's morning window (default 05:00–10:00,
  configurable), AND
- the gate has not been completed today (local-date flag in DataStore), AND
- today's article is cached.

Implement this as a PURE FUNCTION
`shouldFireGate(now, windowStart, windowEnd, lastCompletedDate, articleCachedDate): Boolean`
in its own class with zero Android dependencies, so it is exhaustively
unit-testable with a fake clock. The BroadcastReceiver must be a thin shell
around it.

**Gate UI (Compose), three screens:**

1. *Reader:* renders `bodyHtml`, headline, byline, source attribution link,
   estimated read time. Completion requires BOTH scroll-to-bottom AND a minimum
   dwell time of `max(90s, wordCount / 250 words-per-minute * 60 * 0.6)`.
   A subtle progress indicator is fine; no skip button in v1.
2. *Quiz:* if `quiz` is non-empty: the 3 questions, one at a time; a wrong
   answer returns the user to the reader (scroll position preserved) with a
   gentle message; all 3 correct → complete. If `quiz` is empty (current
   interim mode): a single free-text prompt — "What did you learn today?" —
   completion requires a non-empty answer (stored locally only).
3. *Done:* "You're set for the morning" + current streak count. Sets today's
   completed flag. Auto-dismisses after a few seconds or on tap.

The gate Activity: launches over whatever the user was opening
(FLAG_ACTIVITY_NEW_TASK), excluded from recents, back-press and predictive-back
disabled while incomplete. Home button escape is ACCEPTED in v1 (re-unlock
re-triggers the gate; do not fight the launcher). Phone/dialer use is never
blocked.

**Content sync.** WorkManager periodic job (nightly, unmetered-preferred but
not required) fetches today.json from a configurable HTTPS URL and caches it in
app storage, so the morning gate works fully offline. If no article is cached
for today, the gate silently does not fire (never brick the morning on a failed
fetch).

**Streak.** Consecutive completed days, stored in DataStore, shown on Done
screen and in the app's main screen.

**Settings screen (minimal).** Morning window start/end, pause-for-today toggle
(hidden behind a long-press to add friction), article feed URL (dev setting).

**Main screen when opened normally.** Today's headline + completed/not state,
streak, settings entry point.

## Explicit non-goals for v1

No accounts, no iOS, no multiple articles, no personalization, no social
features, no strict-mode Accessibility blocking, no Play Store prep. Do not
build any of these even if easy.
