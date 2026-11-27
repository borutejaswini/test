$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$logDir = Join-Path $root 'data\logs'
$pidFile = Join-Path $root 'data\runtime\services.json'

function Get-ListenerPid {
    param([int]$Port)
    $lines = netstat -ano -p tcp | Select-String (":$Port\s+.*LISTENING\s+(\d+)\s*$")
    foreach ($line in $lines) { if ($line.Line -match '\s(\d+)\s*$') { return [int]$Matches[1] } }
    return $null
}

# Stop old retrieval and backend if running
foreach ($port in 8004, 8000) {
    $p = Get-ListenerPid -Port $port
    if ($p) {
        Write-Host "Stopping process on port $port (PID $p)"
        Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
    }
}
Start-Sleep -Seconds 1

# Start retrieval
$retProc = Start-Process -FilePath (Join-Path $root 'vector_store\.venv\Scripts\python.exe') -ArgumentList @('vector_store\server.py') -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logDir 'retrieval.out.log') -RedirectStandardError (Join-Path $logDir 'retrieval.err.log') -PassThru
Write-Host "Started retrieval (PID $($retProc.Id))"

# Start backend
$backProc = Start-Process -FilePath (Join-Path $root 'backend\.venv\Scripts\python.exe') -ArgumentList @('-m','uvicorn','app.main:app','--app-dir','backend','--host','127.0.0.1','--port','8000') -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput (Join-Path $logDir 'backend.out.log') -RedirectStandardError (Join-Path $logDir 'backend.err.log') -PassThru
Write-Host "Started backend (PID $($backProc.Id))"

# Wait for retrieval readiness
$retReady = $false
for ($i=0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $h = Invoke-RestMethod -Uri 'http://127.0.0.1:8004/health' -TimeoutSec 2
        if ($h.status -eq 'ok') { $retReady = $true; break }
    } catch {}
}

# Wait for backend readiness
$backReady = $false
for ($i=0; $i -lt 30; $i++) {
    Start-Sleep -Seconds 1
    try {
        $h = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/health' -TimeoutSec 2
        if ($h.status -eq 'ok') { $backReady = $true; break }
    } catch {}
}

Write-Host "Retrieval ready: $retReady"
Write-Host "Backend ready: $backReady"

# Update services.json
if (Test-Path $pidFile) {
    $svcs = Get-Content $pidFile -Raw | ConvertFrom-Json
    foreach ($s in $svcs) {
        if ($s.name -eq 'retrieval') { $s.pid = $retProc.Id }
        if ($s.name -eq 'backend') { $s.pid = $backProc.Id }
    }
    $svcs | ConvertTo-Json | Set-Content $pidFile -Encoding utf8
}
