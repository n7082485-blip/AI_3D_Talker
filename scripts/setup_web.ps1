$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$webRoot = Join-Path $projectRoot "frontend\web"

if (-not (Get-Command node -ErrorAction SilentlyContinue)) {
    throw "Node.js 22.13 or newer is required for the Web/PWA client."
}

$nodeVersion = [version]((node --version).TrimStart("v"))
if ($nodeVersion -lt [version]"22.13.0") {
    throw "Node.js 22.13 or newer is required. Current version: $nodeVersion"
}

Push-Location $webRoot
try {
    npm ci --ignore-scripts --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw "Web dependency installation failed." }
}
finally {
    Pop-Location
}
