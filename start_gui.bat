@echo off
echo Starting AI Desktop Assistant GUI...
cd /d "%~dp0"
python run_gui.py
if errorlevel 1 (
    echo.
    echo Error starting the application. Make sure Python and required packages are installed.
    echo Required packages: pip install PySide6 openai speechrecognition pyttsx3 pyautogui
    pause
)