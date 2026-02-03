@echo off
echo Installing dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies.
    pause
    exit /b %errorlevel%
)

echo Starting Gun Detection...
python gun_detection_haarcascade.py
if %errorlevel% neq 0 (
    echo Application exited with error.
    pause
    exit /b %errorlevel%
)

pause
