# 4-сценарий, 1-бөлім: ӘДЕЙІ қате нұсқа (1.2.0) шығару.
# Бұл нұсқада uvicorn жоқ модульді іздейді -> контейнер іске қосылмайды.
docker build --build-arg APP_MODULE=app.main:does_not_exist -t autoservice-api:1.2.0 .

$env:APP_VERSION = "1.2.0"
docker compose up -d --no-build app
Remove-Item Env:APP_VERSION

Write-Host "`n1.2.0 шықты. Тексеріңіз:" -ForegroundColor Yellow
Write-Host "  docker compose ps app          (Restarting / unhealthy)"
Write-Host "  docker compose logs app --tail 20"
Write-Host "  curl.exe http://localhost:8080/health   (502 Bad Gateway)"
Write-Host "Rollback:  .\scripts\rollback.ps1 -Version 1.1.0"
