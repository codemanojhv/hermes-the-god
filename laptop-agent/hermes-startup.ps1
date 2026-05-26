<#
.SYNOPSIS
  Hermes Co-Founder — Local Laptop Startup Script for Windows
.DESCRIPTION
  Run this when you POWER ON your laptop. It:
  1. Creates SSH tunnel to cloud VM
  2. Syncs memory from cloud brain
  3. Checks for pending Kanban tasks
  4. Runs them using Codex/OpenCode/Antigravity
  5. Pushes results back
  6. Shuts down cleanly
.NOTES
  Save this as: C:\Users\<you>\hermes-startup.ps1
  Add to Windows Task Scheduler or run manually.
#>

param(
    [string]$CloudIP = "40.82.138.94",
    [string]$CloudUser = "azureuser",
    [string]$SyncPort = "9120",
    [switch]$RunOnce,
    [switch]$NoTunnel
)

Write-Host "🤖 Hermes Co-Founder — Laptop Agent Startup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

# 1. Ensure Python + packages
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "✗ Python not found. Install Python 3.10+ first." -ForegroundColor Red
    exit 1
}

$AgentDir = Join-Path $env:USERPROFILE "hermes-the-god"
if (-not (Test-Path $AgentDir)) {
    Write-Host "📥 Cloning hermes-the-god repo..."
    git clone "https://github.com/codemanojhv/hermes-the-god.git" $AgentDir
}

# Install Python deps
pip install httpx -q

# 2. SSH Tunnel to cloud VM
if (-not $NoTunnel) {
    Write-Host "🔗 Opening SSH tunnel to cloud VM ($CloudIP)..." -ForegroundColor Yellow
    $TunnelJob = Start-Job -ScriptBlock {
        param($ip, $user, $port)
        ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 `
            -L "${port}:localhost:${port}" "${user}@${ip}" -N
    } -ArgumentList $CloudIP, $CloudUser, $SyncPort
    
    Start-Sleep -Seconds 3
    Write-Host "  ✓ Tunnel established (localhost:$SyncPort)" -ForegroundColor Green
}

# 3. Sync memory and check tasks
Write-Host "`n🔄 Syncing with cloud brain..." -ForegroundColor Yellow
$ApiUrl = "http://localhost:$SyncPort"

try {
    $Health = Invoke-RestMethod -Uri "$ApiUrl/health" -TimeoutSec 10
    Write-Host "  ✓ Connected — status: $($Health.hermes)" -ForegroundColor Green
} catch {
    Write-Host "✗ Cannot reach cloud VM. Check:" -ForegroundColor Red
    Write-Host "  1. SSH access: ssh ${CloudUser}@${CloudIP}" -ForegroundColor Red
    Write-Host "  2. Sync API running on VM: systemctl status hermes-sync-api" -ForegroundColor Red
    exit 1
}

# Pull latest memory
$Memory = Invoke-RestMethod -Uri "$ApiUrl/memory" -TimeoutSec 10
Write-Host "  ✓ Memory synced" -ForegroundColor Green

# Check pending tasks
$Tasks = Invoke-RestMethod -Uri "$ApiUrl/tasks" -TimeoutSec 10
if ($Tasks.tasks) {
    Write-Host "`n📋 Pending tasks found!" -ForegroundColor Yellow
    Write-Host $Tasks.tasks
} else {
    Write-Host "`n📭 No pending tasks — all caught up!" -ForegroundColor Green
}

# 4. Run agent (single pass or watch mode)
$AgentScript = Join-Path $AgentDir "laptop-agent\agent.py"
if (Test-Path $AgentScript) {
    if ($RunOnce) {
        Write-Host "`n🚀 Running agent (single pass)..." -ForegroundColor Green
        python $AgentScript --api-url $ApiUrl --run-once --agent-name "laptop-$env:USERNAME"
    } else {
        Write-Host "`n👁️  Starting agent in watch mode..." -ForegroundColor Green
        Write-Host "  Checks every 30s. Press Ctrl+C to stop." -ForegroundColor DarkGray
        python $AgentScript --api-url $ApiUrl --watch --agent-name "laptop-$env:USERNAME"
    }
}

# 5. Cleanup: close tunnel on exit
if (-not $NoTunnel -and $TunnelJob) {
    Write-Host "`n🔌 Closing SSH tunnel..."
    Stop-Job $TunnelJob -ErrorAction SilentlyContinue
    Remove-Job $TunnelJob -ErrorAction SilentlyContinue
}

Write-Host "`n✅ Agent shutdown complete." -ForegroundColor Cyan