# Changelog

## v1.0.4 — 2026-12-16

- Start in English on a fresh installation. Restore the saved choice of English or Vietnamese at the next launch.
- Test first-run defaults and language persistence in the UI, storage and packaged smoke tests.

## v1.0.3 — 2026-12-16

- Simplified dropdowns, profile tables and the status area across light and dark themes.
- Reduced the default window height. The task engine still counts completed presses internally.

## v1.0.2 — 2026-12-15

- Added an optional Windows scan code mode per profile and kept virtual keys as the default.
- Preserved the original scan code for key release and distinguished navigation keys from the numeric keypad.
- Added version-specific build folders to protect previous builds.

## v1.0.1 — 2026-12-15

- Fixed startup failures on systems where Windows reserves F12. The worker checks the current state of F12 during active sessions. Hold F12 to stop.
- Added the conflicting key and Windows error code to shortcut registration failures.

## v1.0.0 — 2026-12-15

- Initial Windows x64 portable application for repeating one press and release.
- Added timing, repeat limits, countdown, foreground window handling, global shortcuts, JSON profiles, tray controls, two languages and two themes.

See the [development and test log](docs/08-progress.md) for historical builds and outstanding manual checks.
