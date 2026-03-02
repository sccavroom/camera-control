# Install Guide

## Requirements

- Windows 10 or 11
- Python 3.8 or later — https://www.python.org/downloads/
  - During installation, check **"Add Python to PATH"**

## Install steps

Open Command Prompt (`Win + R`, type `cmd`, press Enter) and run:

```
pip install pyserial
```

## Run the app

Double-click `run.bat`, or from Command Prompt:

```
python "C:\path\to\camera_control\main.py"
```

## First use

1. Plug in the USB-to-serial cable connected to the camera
2. Launch the app
3. Select the correct COM port from the dropdown (click **Refresh** if nothing appears)
4. Click **Connect**
5. Use the arrow buttons or keyboard to control the camera

## Finding the right COM port

If you are unsure which COM port to use:

1. Open **Device Manager** (`Win + X` → Device Manager)
2. Expand **Ports (COM & LPT)**
3. Look for a device like *USB Serial Port (COM3)* — the number is your COM port
