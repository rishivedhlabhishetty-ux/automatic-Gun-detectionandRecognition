Write-Host "Installing dependencies..." -ForegroundColor Cyan
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to install dependencies." -ForegroundColor Red
    Pause
    exit $LASTEXITCODE
}

Write-Host ""
Write-Host "Starting Gun Detection Web Application..." -ForegroundColor Green
Write-Host ""
Write-Host "The web app will be available at: http://localhost:5000" -ForegroundColor Yellow
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python app.py

Pause
