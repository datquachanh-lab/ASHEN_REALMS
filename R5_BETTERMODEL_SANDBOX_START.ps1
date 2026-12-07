param(
    [switch]$Foreground
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$SandboxDir = Join-Path $RepoRoot ".runtime_sandbox\m3_ux_r5_bettermodel"
$PidFile = Join-Path $SandboxDir "server.pid"
$JarPath = Join-Path $SandboxDir "paper-1.21.4.jar"

if (-not (Test-Path $JarPath)) {
    throw "Paper jar not found at $JarPath"
}

$existingConn = Get-NetTCPConnection -LocalAddress "127.0.0.1" -LocalPort 25575 -State Listen -ErrorAction SilentlyContinue
if ($existingConn) {
    Write-Host "BetterModel sandbox is already listening on 127.0.0.1:25575 (PID $($existingConn.OwningProcess))."
    exit 0
}

if ($Foreground) {
    Push-Location $SandboxDir
    try {
        & java -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui
    } finally {
        Pop-Location
    }
    exit $LASTEXITCODE
}

$LogsDir = Join-Path $SandboxDir "logs"
if (-not (Test-Path $LogsDir)) {
    New-Item -ItemType Directory -Path $LogsDir | Out-Null
}
$StdOut = Join-Path $LogsDir "r5_stdout.log"
$StdErr = Join-Path $LogsDir "r5_stderr.log"

$proc = Start-Process -FilePath "java" `
    -ArgumentList "-Xms1G", "-Xmx2G", "-jar", "paper-1.21.4.jar", "--nogui" `
    -WorkingDirectory $SandboxDir `
    -RedirectStandardOutput $StdOut `
    -RedirectStandardError $StdErr `
    -PassThru `
    -WindowStyle Hidden

$proc.Id | Out-File -FilePath $PidFile -Encoding ascii -Force
Write-Host "Started R5 BetterModel sandbox (PID $($proc.Id)) on 127.0.0.1:25575."
Write-Host "Logs: $StdOut"
