# How Auto Keyboard works

Auto Keyboard is a single-process Windows desktop app. It uses PySide6 for the interface and Python's standard library for scheduling, JSON storage and calls to Windows.

## From profile to key press

1. [Startup](../src/autokeyboard/app/__init__.py) loads the last profile and opens an idle window. The [desktop integration](../src/autokeyboard/app/desktop.py) owns the single-instance mutex, tray, session notifications and global shortcuts.
2. The [editor](../src/autokeyboard/ui/window.py) builds a [task](../src/autokeyboard/models/config.py) with a single key, interval, press duration, repeat limit and destination. Starting requires valid settings, available shortcuts and either an explicit target or confirmation for active-window mode.
3. The [engine](../src/autokeyboard/core/engine.py) runs one worker per session. It waits through the countdown, checks the desktop and target, presses the key and releases it in a cleanup block. Qt signals return status updates to the UI thread.
4. The [Windows adapter](../src/autokeyboard/services/windows.py) sends virtual-key or scan-code events through SendInput. It tracks the key it pressed so a stop can release it. An accepted event does not prove that the destination acted on it.

## Timing and cancellation

Intervals start at key-down. A monotonic clock and interruptible waits keep stop requests responsive. Missed intervals do not produce catch-up bursts. The repeat count increases after a successful release.

Target mode checks the window handle and process ID. Losing focus pauses the task. Closing the target ends it. Active-window mode follows focus, so changing applications during a press can redirect input.

Start and stop shortcuts use RegisterHotKey. Windows reserves F12, so the worker checks its current state during a session. Hold F12 until the task stops. A short tap can be missed.

## Storage

[Storage](../src/autokeyboard/services/storage.py) validates versioned JSON and replaces the library atomically. The app stores preferences and profiles beside the EXE when possible, with a LocalAppData fallback. Window handles are session-specific and are never restored from a profile.

See [testing and release checks](testing.md) for ways to verify this behavior.
