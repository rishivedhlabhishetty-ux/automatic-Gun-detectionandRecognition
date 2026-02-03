@echo off
echo Installing dependencies...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Failed to install dependencies.
    pause
    exit /b %errorlevel%
)

echo.
echo Starting Gun Detection Web Application...
echo.
echo The web app will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

python app.py

pause
