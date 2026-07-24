$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot
$webRoot = Join-Path $projectRoot "frontend\web"

& (Join-Path $PSScriptRoot "test.ps1")
if ($LASTEXITCODE -ne 0) { throw "Python quality checks failed." }

if (-not (Test-Path (Join-Path $webRoot "node_modules"))) {
    throw "Web dependencies are missing. Run scripts\setup_web.ps1 first."
}

Push-Location $webRoot
try {
    foreach ($command in @("typecheck", "lint", "build", "test")) {
        npm run $command
        if ($LASTEXITCODE -ne 0) { throw "Web quality check failed: $command" }
    }
}
finally {
    Pop-Location
}
