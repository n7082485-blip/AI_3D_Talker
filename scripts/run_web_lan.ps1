$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$webRoot = Join-Path $projectRoot "frontend\web"

if (-not (Test-Path (Join-Path $webRoot "node_modules"))) {
    throw "Web dependencies are missing. Run scripts\setup_web.ps1 first."
}

Write-Warning "The Web client will be reachable by devices on the same local network. Do not expose this development server to the public internet."
Set-Location $webRoot
npm run dev -- --hostname 0.0.0.0
