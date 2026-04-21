$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "Starting CodeSage AI..." -ForegroundColor Cyan

$pythonExe = if (Test-Path ".venv\Scripts\python.exe") {
    ".venv\Scripts\python.exe"
} else {
    "python"
}

Write-Host "Checking Python dependencies..." -ForegroundColor DarkCyan
try {
    & $pythonExe -c "import flask, dotenv" | Out-Null
} catch {
    Write-Host "Installing required packages..." -ForegroundColor Yellow
    & $pythonExe -m pip install -r requirements.txt
}

Start-Process "http://127.0.0.1:5000/"
Write-Host "Launching local server on http://127.0.0.1:5000/" -ForegroundColor Green
& $pythonExe app.py
