$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"
$bootstrapDirectory = Join-Path $projectRoot "work\bootstrap"

if (-not (Test-Path -LiteralPath $venvPython)) {
    throw "Virtual environment not found: $venvPython"
}

New-Item -ItemType Directory -Force -Path $bootstrapDirectory | Out-Null

# Windows HTTPS succeeds on machines where old pip's bundled TLS stack can fail.
# PyPI's signed metadata hash is checked before the wheel is installed.
$metadata = Invoke-RestMethod -Uri "https://pypi.org/pypi/pip/json" -TimeoutSec 30
$version = [string]$metadata.info.version
$release = $metadata.releases.PSObject.Properties[$version].Value
$wheel = $release |
    Where-Object { $_.packagetype -eq "bdist_wheel" -and $_.filename -match "py3-none-any\.whl$" } |
    Select-Object -First 1

if ($null -eq $wheel) {
    throw "No universal pip wheel was published for pip $version."
}

$wheelPath = Join-Path $bootstrapDirectory $wheel.filename
Invoke-WebRequest -UseBasicParsing -Uri $wheel.url -OutFile $wheelPath -TimeoutSec 120

$actualHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $wheelPath).Hash.ToLowerInvariant()
$expectedHash = ([string]$wheel.digests.sha256).ToLowerInvariant()
if ($actualHash -ne $expectedHash) {
    throw "Downloaded pip wheel failed SHA256 verification."
}

& $venvPython -m pip install --upgrade $wheelPath
if ($LASTEXITCODE -ne 0) {
    throw "Verified pip wheel installation failed with exit code $LASTEXITCODE."
}

Write-Host "Installed verified pip $version from official PyPI metadata."
