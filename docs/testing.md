# Testing and release checks

## Automated checks

Use the [development setup](../README.md#development-from-source), then run these commands in PowerShell from the repository root.

```powershell
.\.venv\Scripts\python.exe -m compileall -q main.py src tests
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --smoke-test
.\scripts\build.ps1
```

The [unit tests](../tests/unit/) cover validation, scheduling, cancellation, key release, Windows event construction and JSON storage. The [integration tests](../tests/integration/) exercise Qt offscreen, profile editing, settings, shortcut handling, tray actions and shutdown. Automated tests use fake keystroke output.

The build runs tests and starts both the source and packaged app in smoke mode. The [smoke test](../src/autokeyboard/app/smoke.py) uses temporary data and an inert adapter. It checks idle startup, window rendering, tray menu entries, English defaults and restored Vietnamese preferences.

## Supervised checks

- Use a blank Notepad tab and the [five-press example](../README.md#first-run-with-a-blank-document). Confirm five characters and automatic stop.
- Check that cancelling key selection leaves the previous key unchanged. Test F6, separate start and stop keys, and holding F12 during countdown, a press and a focus pause.
- Switch away from the target and back, then close it. Check pause, resume and stop. Confirm no key remains held after stopping or closing the app.
- Check tray restore, stop and exit. Reopen the app to confirm saved profiles, theme, language and idle state. Locking or suspending the computer should end a running task.
- On a clean Windows x64 machine, check standalone startup, persistence in a writable folder and the LocalAppData fallback in a read-only folder.

## v1.0.4 verification record

The [release](https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4) was built on Windows 11 x64 with Python 3.13.14 and PyInstaller 6.22.3. All 77 automated tests passed. Source and EXE smoke checks passed. Both uploaded files matched the SHA-256 hashes below.

```text
758dbfc764e17b435bec8f3ef5fec5005914d0b621ceb38ba61df92242379b04  AutoKeyboard.exe
4b4018b2f395e398df81f48e719c03221ee6994cf98fe47bcfe690e24c54e699  AutoKeyboard-v1.0.4-Windows-x64.zip
```

Windows 10, a clean machine without Python and an eight-hour soak remain unverified. The owner's Roblox test applies only to their setup. No background game support is claimed.
