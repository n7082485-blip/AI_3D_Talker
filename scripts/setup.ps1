$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPath = Join-Path $projectRoot ".venv"
$venvPython = Join-Path $venvPath "Scripts\python.exe"
$env:PIP_INDEX_URL = "https://pypi.org/simple"

function Invoke-PythonCommand {
    param([Parameter(Mandatory = $true)][string[]]$Arguments)

    & $venvPython @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Python command failed with exit code ${LASTEXITCODE}: $($Arguments -join ' ')"
    }
}

$systemPython = & py -3.10 -c "import sys; print(sys.executable)"
$exactVersion = & py -3.10 -c "import sys; print('.'.join(map(str, sys.version_info[:3])))"
if ($exactVersion.Trim() -ne "3.10.10") {
    throw "AI_3D_Talker requires Python 3.10.10; found $exactVersion at $systemPython"
}

if (-not (Test-Path -LiteralPath $venvPython)) {
    & py -3.10 -m venv $venvPath
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to create virtual environment (exit code $LASTEXITCODE)."
    }
}

$pipVersion = & $venvPython -c "import pip; print(pip.__version__)"
if ([version]$pipVersion.Trim() -lt [version]"24.2") {
    & "$PSScriptRoot\bootstrap-pip.ps1"
    if ($LASTEXITCODE -ne 0) {
        throw "Secure pip bootstrap failed with exit code $LASTEXITCODE."
    }
}

Invoke-PythonCommand -Arguments @(
    "-m", "pip", "install", "pip-tools>=7.4,<8", "typing-extensions>=4.12,<5"
)

Push-Location $projectRoot
try {
    Invoke-PythonCommand -Arguments @(
        "-m", "piptools", "compile",
        "--extra", "dev",
        "--strip-extras",
        "--index-url", "https://pypi.org/simple",
        "--output-file", "requirements.lock",
        "pyproject.toml"
    )
    Invoke-PythonCommand -Arguments @(
        "-m", "pip", "install", "--requirement", "requirements.lock"
    )
    Invoke-PythonCommand -Arguments @(
        "-m", "pip", "install", "--editable", ".", "--no-deps"
    )
}
finally {
    Pop-Location
}

Write-Host "AI_3D_Talker environment is ready: $venvPython"
