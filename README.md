<div align="center">

<img src="docs/images/logo.png" alt="Macro Recorder" width="120">

# Macro Recorder

### Record. Replay. Free, forever.

**English** · [Français](README.fr.md)

[![Version](https://img.shields.io/badge/version-2.3.0-E8541F)](CHANGELOG.md)
![Windows 11](https://img.shields.io/badge/Windows-11-0078D4)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/UI-PySide6-41CD52?logo=qt&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![100% local](https://img.shields.io/badge/100%25-local-555555)

[![Download for Windows](https://img.shields.io/badge/Download-Windows-2F81F7?style=for-the-badge)](../../releases/latest)

<img src="docs/images/en/main.png" alt="Macro Recorder main window" width="900">

</div>

> **A word from the author**
> "I want to be clear: I use AI, but every technical, design and feature decision is mine; the AI only does the coding." — rpmn0ise

## Overview

Macro Recorder records clicks and keystrokes on Windows 11, lets you edit them, and replays them as many
times as you need. No account, no network, no telemetry, no ads.

## Features

| | |
|---|---|
| 🔴 **Recording** | Clicks, scroll wheel, keys, held keys, real delays, "clicks only" mode |
| ▶️ **Playback** | Repeat count or endless loop, adjustable speed, scheduled start |
| 🎯 **Wait for color** | The macro clicks only once the menu is actually on screen |
| ✏️ **Editing** | Line-by-line and group editing, repeat blocks, chained macros, "speed up" tool |
| 🗂️ **Organizing** | Folders, favorites, per-macro hotkey, full backup, trash |
| 🎓 **Onboarding** | Interactive tutorial and built-in user guide |
| 🌐 **Languages** | French and English, switched instantly |
| 🛑 **Safety** | Emergency stop; keys and buttons are released when playback stops |

## Screenshots

### Interactive tutorial
<img src="docs/images/en/tutorial.png" alt="Interactive tutorial" width="800">

### Built-in guide
<img src="docs/images/en/guide.png" alt="User guide" width="800">

### Settings
<img src="docs/images/en/settings.png" alt="Settings" width="800">

## Installation

### Download the executable (easiest)

1. Open the [latest release](../../releases/latest).
2. Under **Assets**, download `MacroRecorder.exe` (and `MacroRecorder.exe.sha256` to check it).
   Nothing to install: put the file in any folder.
3. Check the checksum (optional but recommended) in PowerShell, from the download folder:
   ```powershell
   (Get-FileHash .\MacroRecorder.exe -Algorithm SHA256).Hash.ToLower()
   Get-Content .\MacroRecorder.exe.sha256
   ```
   Both checksums must match.

### First launch and SmartScreen

The executable is unsigned and installs keyboard and mouse hooks, so Windows or your antivirus may warn
about it. If "Windows protected your PC" appears, click **More info**, then **Run anyway**. Only do this for
a file downloaded from this repository. If **Smart App Control** blocks the file without offering that
button, run the tool from source.

The interface starts in French. Switch to English in **Paramètres > Confort > Langue**
(Settings > Comfort > Language); the tutorial can then be restarted from the user guide.

### From source

Install [Python 3.12](https://www.python.org/downloads/) (with the `py` launcher), download the repository
(**Code > Download ZIP**), extract it, then double-click `lancer.bat`. If a `.venv` folder created with
another Python version already exists, delete it first.
To build the executable and its checksum, run `build.bat`.

## Hotkeys

| Key (configurable) | Action |
|---|---|
| F6 | Start / stop recording |
| F7 | Play |
| F8 | Pause / resume |
| F9 | Emergency stop |
| F10 | While recording: wait for the color under the mouse |

A single letter cannot be used as a global hotkey.

## Limits and rules

- Many online games restrict macros. Roblox forbids cheating and disruptive automation
  ([Community Standards](https://about.roblox.com/community-standards)). Check the rules before
  automating anything; you use this tool at your own risk.
- No anti-cheat or anti-idle bypass, no code injection, no memory manipulation.
- Playback is blind: keep the same window size and starting point of view.
- Ctrl+Alt+Del, Win+L and Windows permission prompts can be neither captured nor replayed.
- If the target application runs as administrator, run Macro Recorder as administrator too.

## Privacy

Everything stays on your PC, in `%APPDATA%\MacroRecorder`. Anything typed while recording is stored as is
in the macro: never record a password.
Errors are written to `macro-recorder.log` in the same folder (no keystrokes, no macro content).

## Development

```
macro_recorder/
  core/   model, storage, recorder, player, engine (no Qt, no Windows)
  win/    hooks, Raw Input, SendInput
  ui/     PySide6 interface, guide, tutorial
  i18n/   French and English strings (no Qt)
tests/    pytest, with a fake backend
```

```
pip install -r requirements-dev.txt
python -m pytest -q
```

To publish a version: update `__version__`, `CHANGELOG.md` and both READMEs, then push a `vX.Y.Z` tag.
GitHub runs the tests, builds the executable and publishes it in Releases.

## License

[MIT](LICENSE) © rpmn0ise. The interface uses Qt through PySide6, distributed under the LGPLv3.
