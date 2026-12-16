**English** | [Tiếng Việt](README.vi.md)

<h1 align="center">
  <img src="docs/images/keyboard.png" width="56" alt=""><br>
  Auto Keyboard
</h1>

<p align="center">Repeat a single key at your own pace. Pause automatically when you leave the selected window.</p>

<p align="center">
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/download/v1.0.4/AutoKeyboard.exe"><img src="docs/images/exe-en.svg" alt="Download EXE" width="168"></a>
  &nbsp;
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/download/v1.0.4/AutoKeyboard-v1.0.4-Windows-x64.zip"><img src="docs/images/zip-en.svg" alt="Download ZIP" width="168"></a>
</p>

<p align="center">
  <a href="https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4">v1.0.4</a> &nbsp;·&nbsp; Windows 10/11 x64 &nbsp;·&nbsp; Portable &nbsp;·&nbsp; No Python required
</p>

![Auto Keyboard in dark mode, set to press A five times at one-second intervals](docs/images/editor-en.png)

## Download and run

The app opens idle with your last saved profile. Press <kbd>F6</kbd> to start or stop. Hold <kbd>F12</kbd> for an emergency stop.

1. Open [GitHub Releases](https://github.com/chungcb4444-alt/AutoKeyboard/releases/tag/v1.0.4) and expand **Assets**.
2. Download **AutoKeyboard.exe** for the standalone app, or **AutoKeyboard-v1.0.4-Windows-x64.zip** for the app, both guides and an EXE checksum. Extract the ZIP before running.
3. Put the EXE in a writable folder. Compare its SHA-256 with the release notes using `Get-FileHash .\AutoKeyboard.exe -Algorithm SHA256` in PowerShell.
4. Run **AutoKeyboard.exe** as a regular user. No Python installation, administrator rights, account or internet connection is required to run it. Only one instance opens. If already open, check the taskbar or tray.

## First run with a blank document

1. Open a blank Notepad document. Close sensitive documents and keep the computer unlocked.
2. In **Auto Keyboard**, click **Choose key** and press **A** on your physical keyboard. The dialog closes on a valid key. **Cancel** or **X** keeps the old key. Esc is selectable.
3. Set **Press** to 50 ms, **Interval** to 1 second, **Count** to 5 and **Countdown** to 3 seconds.
4. Choose **Target foreground**, click **Refresh** and select the Notepad window. If you saved a profile, reselect the target whenever it reloads.
5. Click **Start** or press **F6**, then bring Notepad to the front. Expect five presses, one second apart. Press **F6** again to stop early, or **hold F12** until the task stops.
6. Check the status and elapsed time. Click **Save** to keep the task settings before changing profiles or applying other settings.

## Keys, timing and focus

- Select one supported letter, digit, function, navigation or numpad key. Use Num Lock for numpad digits. Left/right distinction depends on Windows. Separate numpad Enter, key combinations, mouse actions and macros are unsupported.
- **Scan code** uses the key position through Windows. Layouts can change the resulting character. Leave it off for virtual-key input. Both modes send software-generated events.
- The interval runs from one press to the next. Set hours, minutes, seconds and milliseconds from 10 ms to 23:59:59.999. Press duration must be at least 1 ms and shorter than the interval. Timing is approximate.
- **Count** runs a positive number of times. **Unlimited** continues until stopped. The first press follows the countdown.

| Destination | What happens |
| --- | --- |
| Target foreground | Sends only while the selected window has focus. Switching away pauses the task. Returning resumes it. Closing the target stops it. |
| Active window | Follows focus across apps after confirmation. Switching to a browser or document can type there. |

Focus changes can race with a press. Use only where automation is allowed, stay present and stop before switching to sensitive work. Background targeting is unavailable.

## Shortcuts and preferences

| Profiles | Settings |
| :---: | :---: |
| [![Saved key and timing presets in light mode](docs/images/profiles-en.png)](docs/images/profiles-en.png) | [![Language, shortcuts and tray preferences](docs/images/settings-en.png)](docs/images/settings-en.png) |

| Default | Action |
| --- | --- |
| <kbd>F6</kbd> | Toggle start/stop |
| <kbd>F6</kbd> / <kbd>F7</kbd> | Start / stop when separate shortcuts are enabled |
| Hold <kbd>F12</kbd> | Emergency stop during countdown, running or pause |

Open **Settings** to choose separate shortcuts or override shortcuts for the current profile. Click the shortcut button, press a physical key and click **Apply**. Avoid conflicts with the task key or other applications. If registration fails, change the conflicting shortcut and apply again. F12 may also reach the active application. A very short tap may be missed.

- **Profiles** lets you create, edit, copy, rename, delete, import and export JSON profiles. Keep at least one profile. Import with a unique name.
- English is the default. Under **Settings**, select **Tiếng Việt** or **English** and apply. The choice persists. Switch between dark and light mode in the sidebar.
- Settings also include always on top and minimize to tray. The tray offers **Show**, **Stop** and **Exit**. Closing the main window stops the task and exits.

## Data and limitations

Saved profiles and preferences are in `data\library.json` beside the EXE. If the folder is unwritable, the app reports the fallback to `%LOCALAPPDATA%\AutoKeyboard\data`. Back up the data folder before upgrading. With the app closed, copy the saved library to a new installation only if it will not overwrite needed profiles. The rotating `app.log` records lifecycle events and cleanup errors. It does not record typed content.

The project owner reported success with Roblox on their own v1.0.4 setup. Other experiences, configurations and versions remain unverified. Background operation in Roblox is unsupported. A successful Windows send does not prove that the destination accepted it. The app does not bypass protection mechanisms. Stop if the destination rejects input. Locking or suspending the system stops the task. Restart it manually.

## Development from source

<details>
<summary>Set up Python, run tests and build the portable EXE</summary>

Use 64-bit Python on Windows. The release environment used Python 3.13.14, PySide6 Essentials 6.12.1, pytest 9.2.0 and PyInstaller 6.22.3. From the repository root in PowerShell, install the dependencies and launch the app.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Close the app before packaging. The automated tests use fake input. The smoke test uses temporary data and sends no keys.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe main.py --smoke-test
.\scripts\build.ps1
```

The build script runs tests, packages a single EXE with `AutoKeyboard.spec`, smoke-tests it and prints its SHA-256. The output is `dist\1.0.4\AutoKeyboard.exe`. If the directory exists, the build uses a timestamped sibling directory.

| Project path | Contents |
| --- | --- |
| `main.py`, `src/autokeyboard/` | Entry point, app, UI, core engine, models and Windows services |
| `tests/`, `pytest.ini` | Unit and integration tests |
| `scripts/`, `AutoKeyboard.spec`, `requirements.txt` | Build and dependencies |
| `docs/` | [Architecture](docs/architecture.md) and [testing and release checks](docs/testing.md) |

</details>

## Report an issue

Check the [changelog](CHANGELOG.md) and [open an issue](https://github.com/chungcb4444-alt/AutoKeyboard/issues/new) with your Windows version, app version, focus mode, Scan code setting, steps, expected result, actual result and any error code. Mention whether the Notepad test worked. Remove personal information from screenshots. Do not attach your profile library, tokens or private documents.
