$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonPath)) {
    throw "Virtual environment not found. Run scripts\setup.ps1 first."
}

Write-Warning "The API will be reachable by devices on the same local network. Do not expose this development server to the public internet."
$env:AI3D_API_HOST = "0.0.0.0"
Set-Location $projectRoot
& $pythonPath -m ai_3d_talker.presentation.api.server
