param([switch]$SkipSmokeTest)

$ErrorActionPreference = "Stop"
$projectRoot = [IO.Path]::GetFullPath((Split-Path -Parent $PSScriptRoot))
$pythonPath = Join-Path $projectRoot ".venv\Scripts\python.exe"
$releaseRoot = [IO.Path]::GetFullPath((Join-Path $projectRoot "release"))
$workRoot = [IO.Path]::GetFullPath((Join-Path $projectRoot "work\pyinstaller"))
$expectedPrefix = $projectRoot.TrimEnd([IO.Path]::DirectorySeparatorChar) + [IO.Path]::DirectorySeparatorChar

foreach ($target in @($releaseRoot, $workRoot)) {
    if (-not $target.StartsWith($expectedPrefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Refusing to clean a packaging path outside the project: $target"
    }
}

if (-not (Test-Path -LiteralPath $pythonPath)) {
    throw "Virtual environment not found. Run scripts\setup.ps1 first."
}
& $pythonPath -m PyInstaller --version *> $null
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller is missing. Run scripts\setup_build.ps1 first."
}

if (Test-Path -LiteralPath $releaseRoot) {
    Remove-Item -LiteralPath $releaseRoot -Recurse -Force
}
if (Test-Path -LiteralPath $workRoot) {
    Remove-Item -LiteralPath $workRoot -Recurse -Force
}

Push-Location $projectRoot
try {
    & $pythonPath -m PyInstaller `
        --clean `
        --noconfirm `
        --distpath $releaseRoot `
        --workpath $workRoot `
        "packaging\windows\AI_3D_Talker.spec"
    if ($LASTEXITCODE -ne 0) { throw "Windows package build failed." }

    $bundleRoot = Join-Path $releaseRoot "AI_3D_Talker"
    Copy-Item -LiteralPath (Join-Path $projectRoot "README.md") -Destination $bundleRoot
    Copy-Item -LiteralPath (Join-Path $projectRoot "LICENSE") -Destination $bundleRoot
    Copy-Item `
        -LiteralPath (Join-Path $projectRoot "docs\USER_GUIDE.md") `
        -Destination (Join-Path $bundleRoot "使用说明.md")

    if (-not $SkipSmokeTest) {
        $smokeData = Join-Path $projectRoot "work\package-smoke-data"
        $env:AI3D_DATA_DIR = $smokeData
        $env:AI3D_LLM_PROVIDER = "mock"
        $process = Start-Process `
            -FilePath (Join-Path $bundleRoot "AI_3D_Talker.exe") `
            -PassThru `
            -WindowStyle Hidden
        Start-Sleep -Seconds 3
        if ($process.HasExited) {
            throw "Packaged application exited during startup smoke testing."
        }
        Stop-Process -Id $process.Id
        $process.WaitForExit()
    }

    $version = (& $pythonPath -c "from ai_3d_talker import __version__; print(__version__)").Trim()
    $archivePath = Join-Path $releaseRoot "AI_3D_Talker-v$version-windows-x64.zip"
    Compress-Archive -LiteralPath $bundleRoot -DestinationPath $archivePath -CompressionLevel Optimal
    $checksum = (Get-FileHash -LiteralPath $archivePath -Algorithm SHA256).Hash.ToLowerInvariant()
    $checksumPath = "$archivePath.sha256"
    "$checksum  $(Split-Path -Leaf $archivePath)" | Set-Content -LiteralPath $checksumPath -Encoding ascii
    Write-Host "Windows package created: $archivePath"
    Write-Host "SHA256 checksum created: $checksumPath"
}
finally {
    Remove-Item Env:AI3D_DATA_DIR -ErrorAction SilentlyContinue
    Remove-Item Env:AI3D_LLM_PROVIDER -ErrorAction SilentlyContinue
    Pop-Location
}
