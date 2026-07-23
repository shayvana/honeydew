# Honeydew — working rules

## Environment (verified 2026-07-23, Phase 0)

The Android SDK lives at `~/Library/Android/sdk` and is NOT on PATH. Every shell
that touches Android tooling must first run:

```sh
export ANDROID_HOME="$HOME/Library/Android/sdk"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

Java: PATH has Zulu JDK 22; Android Studio bundles JDK 21 at
`/Applications/Android Studio.app/Contents/jbr/Contents/Home`. Gradle builds
should use the Studio JDK 21 (set `org.gradle.java.home` in
`app/gradle.properties` or `JAVA_HOME` when invoking gradlew).

Existing AVDs: `Medium_Phone_API_36.1` (use this one), `Pixel_3a`.

## Commands (verified during Phase 0; assume the exports above)
- Backend tests:        cd backend && pytest
- Backend run:          cd backend && python curate.py
- Build APK:            cd app && ./gradlew assembleDebug
- Unit tests:           cd app && ./gradlew test
- Instrumented tests:   cd app && ./gradlew connectedAndroidTest   (emulator must be running)
- Boot emulator:        emulator -avd Medium_Phone_API_36.1 -no-window -no-audio &  then  adb wait-for-device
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
10. Never modify .claude/settings.json permissions yourself; ask the human.
