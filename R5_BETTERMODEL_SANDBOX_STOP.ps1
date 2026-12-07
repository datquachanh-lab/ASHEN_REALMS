$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SandboxDir = Join-Path $RepoRoot ".runtime_sandbox\m3_ux_r5_bettermodel"
$PidFile = Join-Path $SandboxDir "server.pid"

$targetPid = $null
if (Test-Path $PidFile) {
    $raw = (Get-Content -Path $PidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
    if ($raw -and ($raw.Trim() -match '^\d+$')) {
        $targetPid = [int]$raw.Trim()
    }
}

if (-not $targetPid) {
    $conn = Get-NetTCPConnection -LocalAddress "127.0.0.1" -LocalPort 25575 -State Listen -ErrorAction SilentlyContinue
    if ($conn) {
        $targetPid = $conn.OwningProcess
    }
}

if (-not $targetPid) {
    Write-Host "No running R5 BetterModel sandbox found on 127.0.0.1:25575."
    if (Test-Path $PidFile) { Remove-Item $PidFile -Force }
    exit 0
}

$proc = Get-Process -Id $targetPid -ErrorAction SilentlyContinue
if ($proc) {
    Stop-Process -Id $targetPid -Force
    $proc.WaitForExit(15000) | Out-Null
    Write-Host "Stopped R5 BetterModel sandbox (PID $targetPid)."
} else {
    Write-Host "Process PID $targetPid is not running."
}

if (Test-Path $PidFile) {
    Remove-Item $PidFile -Force
}
