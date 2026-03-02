@echo off
python "%~dp0main.py"
if %errorlevel% neq 0 (
    echo.
    echo Error launching app. Make sure Python is installed and pyserial is installed:
    echo   pip install pyserial
    pause
)
