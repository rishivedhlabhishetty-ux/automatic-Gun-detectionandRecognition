Write-Host "Installing dependencies..."
pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install dependencies." -ForegroundColor Red
    Pause
    exit $LASTEXITCODE
}

Write-Host "Starting Gun Detection..."
python gun_detection_haarcascade.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "Application exited with error." -ForegroundColor Red
    Pause
    exit $LASTEXITCODE
}

Pause
