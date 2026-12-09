# 4-сценарий, 2-бөлім: соңғы дұрыс нұсқаға қайтару (rollback).
# Қолдану:  .\scripts\rollback.ps1 -Version 1.1.0
param([string]$Version = "1.1.0")

$env:APP_VERSION = $Version
docker compose up -d --no-build app
Remove-Item Env:APP_VERSION

Start-Sleep -Seconds 5
Write-Host "`nRollback -> $Version. Тексеру:" -ForegroundColor Green
curl.exe -s http://localhost:8080/health
