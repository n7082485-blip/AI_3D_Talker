$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
    throw "Virtual environment not found. Run .\scripts\setup.ps1 first."
}

function Invoke-QualityCheck {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)

    & $venvPython @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Quality check failed with exit code ${LASTEXITCODE}: $($Arguments -join ' ')"
    }
}

Push-Location $projectRoot
try {
    Invoke-QualityCheck -Arguments @("-m", "ruff", "check", "src", "tests")
    Invoke-QualityCheck -Arguments @("-m", "ruff", "format", "--check", "src", "tests")
    Invoke-QualityCheck -Arguments @("-m", "mypy", "src", "tests")
    Invoke-QualityCheck -Arguments @(
        "-m", "pytest", "-m", "not live_api",
        "--cov=ai_3d_talker", "--cov-branch", "--cov-report=term-missing:skip-covered"
    )
}
finally {
    Pop-Location
}
