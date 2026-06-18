@echo off
echo Starting AI Status Light...
echo.
echo Features:
echo   - Red light = AI tool is running
echo   - Green light = AI tool completed
echo   - Yellow light = warning/error
echo   - Drag to reposition
echo   - System tray icon for minimize
echo   - Right-click tray for settings
echo.
py -3.14 "%~dp0status_light.py"
if errorlevel 1 (
    echo.
    echo Error: Make sure Python 3.14 and PyQt5 are installed.
    echo Run: py -3.14 -m pip install PyQt5 keyboard
    pause
)
