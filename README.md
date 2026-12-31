<div align="center">

<img src="docs/images/logo.png" alt="Macro Recorder" width="120">

# Macro Recorder

### Record. Replay. Free, forever.

**English** · [Français](README.fr.md)

[![Version](https://img.shields.io/badge/version-2.2.0-E8541F)](CHANGELOG.md)
![Windows 11](https://img.shields.io/badge/Windows-11-0078D4)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/UI-PySide6-41CD52?logo=qt&logoColor=white)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
![100% local](https://img.shields.io/badge/100%25-local-555555)

[![Download for Windows](https://img.shields.io/badge/Download-Windows-2F81F7?style=for-the-badge)](../../releases/latest)

<img src="docs/images/main.png" alt="Macro Recorder main window" width="900">

</div>

> **A word from the author**
> "I want to be clear: I use AI, but every technical, design and feature decision is mine; the AI only does the coding." — rpmn0ise

## Overview

Macro Recorder records clicks and keystrokes on Windows 11, lets you edit them, and replays them as many
times as you need. No account, no network, no telemetry, no ads.

> The application interface, guide and tutorial are currently **in French only**.

## Features

| | |
|---|---|
| 🔴 **Recording** | Clicks, scroll wheel, keys, held keys, real delays, "clicks only" mode |
| ▶️ **Playback** | Repeat count or endless loop, adjustable speed, scheduled start |
| 🎯 **Wait for color** | The macro clicks only once the menu is actually on screen |
| ✏️ **Editing** | Line-by-line and group editing, repeat blocks, chained macros, "speed up" tool |
| 🗂️ **Organizing** | Folders, favorites, per-macro hotkey, full backup, trash |
| 🎓 **Onboarding** | Interactive tutorial and built-in user guide |
| 🛑 **Safety** | Emergency stop; keys and buttons are released when playback stops |

## Screenshots

### Interactive tutorial
<img src="docs/images/tutorial.png" alt="Interactive tutorial" width="800">

### Built-in guide
<img src="docs/images/guide.png" alt="User guide" width="800">

### Settings
<img src="docs/images/settings.png" alt="Settings" width="800">

## Installation

**Easiest:** download `MacroRecorder.exe` from the [latest release](../../releases/latest).
The executable is unsigned and installs keyboard hooks, so SmartScreen or your antivirus may warn about it.

**From source:** install Python 3.12, then double-click `lancer.bat`.
To build the executable yourself, run `build.bat`.

## Hotkeys

| Key (configurable) | Action |
|---|---|
| F6 | Start / stop recording |
| F7 | Play |
| F8 | Pause / resume |
| F9 | Emergency stop |
| F10 | While recording: wait for the color under the mouse |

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

## Development

```
macro_recorder/
  core/   model, storage, recorder, player, engine (no Qt, no Windows)
  win/    hooks, Raw Input, SendInput
  ui/     PySide6 interface, guide, tutorial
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
