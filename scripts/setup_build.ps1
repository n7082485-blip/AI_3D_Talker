$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw "Virtual environment not found. Run scripts\setup.ps1 first."
}

Push-Location $projectRoot
try {
    & $pythonPath -m pip install --requirement requirements-build.lock
    if ($LASTEXITCODE -ne 0) { throw "Build dependency installation failed." }
}
finally {
    Pop-Location
}
