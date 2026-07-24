$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$webRoot = Join-Path $projectRoot "frontend\web"

if (-not (Test-Path (Join-Path $webRoot "node_modules"))) {
    throw "Web dependencies are missing. Run npm install in frontend\web first."
}

Set-Location $webRoot
npm run dev
