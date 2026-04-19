# === DeerFlow Local No-Docker Launch Script ===
# This script starts all services and captures logs to the logs/ directory.

$NGINX_PATH = "C:\Users\hp739\AppData\Local\Microsoft\WinGet\Packages\nginxinc.nginx_Microsoft.Winget.Source_8wekyb3d8bbwe\nginx-1.29.8\nginx.exe"

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Starting DeerFlow Local Services" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# 1. Kill any existing processes
Write-Host "Cleaning up old processes..."
Get-Process -Name "nginx", "uv", "node", "uvicorn", "python" -ErrorAction SilentlyContinue | Stop-Process -Force
taskkill /F /IM nginx.exe /T 2>$null

# 2. Ensure logs directory exists
New-Item -ItemType Directory -Force -Path "$PWD\logs" | Out-Null

# 3. Start Nginx
Write-Host "Starting Nginx (port 2026)..."
$origDir = Get-Location
Set-Location (Split-Path $NGINX_PATH)
Start-Process -FilePath $NGINX_PATH -ArgumentList "-p `"$origDir`" -c `"$origDir\nginx.local.conf`"" -WindowStyle Hidden
Set-Location $origDir

# 4. Start Gateway
Write-Host "Starting Gateway (port 8001)..."
Start-Process -FilePath "uv" -ArgumentList "run", "uvicorn", "app.gateway.app:app", "--port", "8001" -WorkingDirectory "$PWD\backend" -WindowStyle Hidden -RedirectStandardOutput "$PWD\logs\gateway.log" -RedirectStandardError "$PWD\logs\gateway_error.log"

# 5. Start LangGraph
Write-Host "Starting LangGraph (port 2024)..."
Start-Process -FilePath "uv" -ArgumentList "run", "langgraph", "dev", "--port", "2024", "--no-browser", "--allow-blocking" -WorkingDirectory "$PWD\backend" -WindowStyle Hidden -RedirectStandardOutput "$PWD\logs\langgraph.log" -RedirectStandardError "$PWD\logs\langgraph_error.log"

# 6. Start Frontend
Write-Host "Starting Frontend (port 3000)..."
# Using cmd.exe /c to handle pnpm command properly on Windows
Start-Process -FilePath "cmd.exe" -ArgumentList "/c pnpm dev" -WorkingDirectory "$PWD\frontend" -WindowStyle Hidden -RedirectStandardOutput "$PWD\logs\frontend.log" -RedirectStandardError "$PWD\logs\frontend_error.log"

Write-Host ""
Write-Host "All services launched. Capturing logs to logs/ directory." -ForegroundColor Green
Write-Host "Access URL: http://localhost:2026" -ForegroundColor Yellow
Write-Host ""
Write-Host "Waiting 30 seconds for full initialization..."
Start-Sleep -Seconds 30

Write-Host "Verifying port status:"
$ports = Get-NetTCPConnection -LocalPort 2024, 2026, 3000, 8001 -ErrorAction SilentlyContinue 
if ($ports) {
    $ports | Select-Object LocalPort, State
} else {
    Write-Host "No ports listening yet. Checking gateway log:" -ForegroundColor Red
    Get-Content "$PWD\logs\gateway_error.log" -Tail 10
}
