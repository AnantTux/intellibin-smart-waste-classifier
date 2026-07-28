$ErrorActionPreference = "Stop"
$projectDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExecutable = Join-Path $projectDirectory ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $pythonExecutable)) {
    throw "Python environment not found. Create .venv and install requirements first."
}

Set-Location -LiteralPath $projectDirectory
Write-Host "Starting IntelliBin at http://127.0.0.1:5000"
& $pythonExecutable "app.py"
