# Camera Control – Sony SRG-120GH

A Python desktop app for controlling a Sony SRG-120GH PTZ camera over a serial COM port.

![Python](https://img.shields.io/badge/Python-3.8+-blue) ![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey) ![License](https://img.shields.io/badge/License-MIT-green)

## Features

- Pan, tilt, and zoom control via on-screen buttons or keyboard
- 6 customisable preset positions (recall, save, rename)
- Speed slider
- COM port selector with auto-detect
- Settings saved automatically between sessions

## Requirements

- Windows 10 or 11
- Python 3.8 or later
- pyserial

## Installation

1. Install Python from https://www.python.org/downloads/
   - Check **"Add Python to PATH"** during installation
2. Install the dependency:
   ```
   pip install pyserial
   ```
3. Clone or download this repository

## Usage

Double-click `run.bat`, or run from the command line:

```
python main.py
```

On first launch, select the COM port for your camera and click **Connect**.

> To find your COM port: Device Manager → Ports (COM & LPT) → look for *USB Serial Port (COMx)*

## Keyboard shortcuts

| Key | Action |
|-----|--------|
| ← ↑ → ↓ | Pan / tilt (hold) |
| W / S | Zoom in / out (hold) |
| Space | Stop |
| 1 – 6 | Recall preset |

## Preset buttons

| Action | Result |
|--------|--------|
| Left-click | Recall preset |
| Right-click | Save current position to preset |
| Double-click | Rename preset |

## Camera connection

The SRG-120GH communicates over serial using the **VISCA protocol** at 9600 baud. Connect the camera to your PC via a USB-to-serial adapter and select the corresponding COM port in the app.

## Project structure

```
main.py          # GUI application (tkinter)
visca.py         # VISCA protocol command builder
requirements.txt # Python dependencies
run.bat          # Windows launcher
```
