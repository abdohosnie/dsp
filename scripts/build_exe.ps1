# Build standalone Windows executable (SpeechEnhancementDSP.exe)
# Bundles the static Next.js UI inside the FastAPI PyInstaller binary so it runs
# on a clean Windows PC with NO Python, Node.js, or packages installed.
$ErrorActionPreference = "Stop"

$RepoRoot = (Resolve-Path "$PSScriptRoot\..").Path
$FrontendDir = Join-Path $RepoRoot "frontend"
$BackendDir = Join-Path $RepoRoot "backend"
$ReleaseDir = Join-Path $RepoRoot "dist_release"
$ApiRouteDir = Join-Path $FrontendDir "src\app\api"
$ApiBackupDir = Join-Path $FrontendDir ".api_route_backup"
$PythonExe = Join-Path $BackendDir ".venv\Scripts\python.exe"

if (-not (Test-Path $PythonExe)) {
    throw "Backend virtualenv not found at $PythonExe. Create it first: cd backend; python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt"
}

Write-Host "[1/4] Exporting static Next.js frontend..." -ForegroundColor Cyan
$movedApi = $false
try {
    # Next.js output: "export" does not allow dynamic Route Handlers; FastAPI serves /api/health directly in standalone mode.
    if (Test-Path $ApiRouteDir) {
        if (Test-Path $ApiBackupDir) { Remove-Item -Recurse -Force $ApiBackupDir }
        Move-Item -Path $ApiRouteDir -Destination $ApiBackupDir
        $movedApi = $true
    }

    Push-Location $FrontendDir
    if (Test-Path ".next") { Remove-Item -Recurse -Force ".next" }
    if (Test-Path "out") { Remove-Item -Recurse -Force "out" }
    $env:STATIC_EXPORT = "true"
    $env:NEXT_PUBLIC_STATIC_EXPORT = "true"
    pnpm build
    if ($LASTEXITCODE -ne 0) { throw "Next.js static export failed." }
    Pop-Location
}
finally {
    Remove-Item Env:\STATIC_EXPORT -ErrorAction SilentlyContinue
    Remove-Item Env:\NEXT_PUBLIC_STATIC_EXPORT -ErrorAction SilentlyContinue
    if ($movedApi -and (Test-Path $ApiBackupDir)) {
        Move-Item -Path $ApiBackupDir -Destination $ApiRouteDir
    }
}

Write-Host "[2/4] Ensuring PyInstaller is installed in backend/.venv..." -ForegroundColor Cyan
$PyInstallerExe = Join-Path $BackendDir ".venv\Scripts\pyinstaller.exe"
if (-not (Test-Path $PyInstallerExe)) {
    & $PythonExe -m pip install pyinstaller
    if ($LASTEXITCODE -ne 0) { throw "Failed to install pyinstaller." }
}

Write-Host "[3/4] Building SpeechEnhancementDSP.exe with PyInstaller..." -ForegroundColor Cyan
Push-Location $BackendDir
& $PythonExe -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --name SpeechEnhancementDSP `
    --add-data "$FrontendDir\out;frontend_dist" `
    --hidden-import uvicorn.logging `
    --hidden-import uvicorn.loops `
    --hidden-import uvicorn.loops.auto `
    --hidden-import uvicorn.protocols `
    --hidden-import uvicorn.protocols.http `
    --hidden-import uvicorn.protocols.http.auto `
    --hidden-import uvicorn.protocols.websockets `
    --hidden-import uvicorn.protocols.websockets.auto `
    --hidden-import uvicorn.lifespan `
    --hidden-import uvicorn.lifespan.on `
    --hidden-import multipart `
    --hidden-import scipy.io.wavfile `
    run_desktop.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller build failed." }
Pop-Location

Write-Host "[4/4] Assembling dist_release/ folder..." -ForegroundColor Cyan
if (Test-Path $ReleaseDir) { Remove-Item -Recurse -Force $ReleaseDir }
New-Item -ItemType Directory -Path $ReleaseDir | Out-Null
Copy-Item (Join-Path $BackendDir "dist\SpeechEnhancementDSP.exe") -Destination $ReleaseDir
Copy-Item -Recurse (Join-Path $RepoRoot "samples") -Destination (Join-Path $ReleaseDir "samples")

@"
Single-Channel Speech Enhancement (DSP Milestone 1)
===================================================
How to run (no Python, Node.js, or packages required):

1. Double-click SpeechEnhancementDSP.exe
2. Wait ~2 seconds — your browser opens automatically at http://127.0.0.1:8000
3. Drop samples\commentary_noisy_fan.wav (real speech + stationary fan noise) or samples\noisy_fan_speech_sample.wav into Audio Input (.wav)
4. (Optional) Expand "Optional Clean Reference (.wav)" and select samples\commentary_clean.wav (or samples\clean_speech_sample.wav) to see Input/Output SNR & Segmental SNR
5. Pick Spectral Subtraction (or Wiener Filter) + Frame Size 2048 / Hop Size 1024 (for 44.1 kHz commentary) or click "Load Schema Defaults" (for 16 kHz sample), then click "Enhance Audio"
6. Visit http://127.0.0.1:8000/health to inspect all 15 live DSP & API probes.

Close the console window to stop the app.
"@ | Set-Content -Encoding UTF8 (Join-Path $ReleaseDir "RUN_ME.txt")

Write-Host "DONE! Release package ready at: $ReleaseDir" -ForegroundColor Green
