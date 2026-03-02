# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python/tkinter GUI application for controlling a **Sony SRG-120GH** PTZ camera over a serial COM port using the **VISCA protocol** (9600 baud). Used in a church setting with 6 named preset positions.

This is a rewrite of a previous .NET 4.6.1 binary (`controller.exe`) that stopped launching after a Windows 11 upgrade. The Python version replaces it entirely.

GitHub repo: https://github.com/sccavroom/camera-control

## Preset names (church use)

| # | Default name | Scene |
|---|-------------|-------|
| 1 | 全景 | Panoramic |
| 2 | 讲台+投影 | Podium + projection |
| 3 | 讲台 | Podium |
| 4 | 讲台+翻译 | Podium + interpreter |
| 5 | 圣餐 | Communion |
| 6 | 浸池 | Baptismal pool |

Names are user-editable (double-click a preset button) and saved to `config.json`.

## Serial debugging

The original `串口调试助手/WPFSerialAssistant.exe` (Windows, .NET 4.5) is still in the folder and useful for sending raw VISCA hex commands to the camera to test the connection independently of this app. Last used command: `81 09 06 12 FF` (pan/tilt position inquiry).

## Running the app

```
pip install pyserial
python main.py
```

## Architecture

Two files:

- **`visca.py`** — Pure VISCA command builder. Stateless functions that return `bytes` objects. No serial I/O here. Functions: `pan_tilt()`, `zoom()`, `home()`, `preset_recall()`, `preset_save()`.
- **`main.py`** — `App(tk.Tk)` class containing all GUI, serial connection management, and camera action methods. Config is persisted to `config.json` (auto-created).

## Key behaviours

- **Hold-to-move**: Pan/tilt and zoom buttons send a start command on press and a stop command on release (`<ButtonPress-1>` / `<ButtonRelease-1>`).
- **Key-repeat suppression**: `_ptz_pressed` and `_zoom_pressed` sets track which keys are currently held so OS key-repeat events don't re-send commands.
- **Presets**: Left-click = recall, right-click = save (with confirmation), double-click = rename. Names are saved in `config.json`.
- **Speed slider**: Maps 1–24 to VISCA pan speed; tilt speed scales proportionally (max 23); zoom speed maps to 1–7.

## VISCA command reference

Pan/tilt: `81 01 06 01 VV WW PP TT FF` (VV=pan speed, WW=tilt speed, PP=pan dir, TT=tilt dir)
Zoom: `81 01 04 07 [2p|3p|00] FF` (2p=tele, 3p=wide, 00=stop, p=speed 0–7)
Preset recall: `81 01 04 3F 02 0N FF` (N=0–5)
Preset save: `81 01 04 3F 01 0N FF`
Home: `81 01 06 04 FF`

## Keyboard shortcuts

| Key | Action |
|-----|--------|
| Arrow keys | Pan/tilt (hold) |
| W / S | Zoom in / out (hold) |
| Space | Stop |
| 1–6 | Recall preset |
