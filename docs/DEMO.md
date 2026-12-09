# Қорғау демонстрациясы (7–10 минут)

Барлық команда VS Code терминалында (PowerShell), жоба папкасында орындалады.
Алдын ала ашып қойыңыз: **Postman**, **Grafana** (http://localhost:3000, дашборд «Автосервис API»), терминал.

> `.ps1` скрипт іске қоспаса (execution policy): `powershell -ExecutionPolicy Bypass -File .\scripts\<аты>.ps1`

Ыңғайлы болу үшін кілтті айнымалыға салып алыңыз:
```powershell
$K = "admin-key-ChangeMe-123"     # .env ішіндегі ADMIN_API_KEY
```

---

## 0. Кіріспе (1 мин)
```powershell
docker compose ps
curl.exe -s http://localhost:8080/health
```
Архитектура диаграммасын көрсету (`docs/architecture.md`), Swagger: http://localhost:8080/docs

---

## 1. Қосымша контейнерін өшіру → жүйе өздігінен қалпына келеді
```powershell
# 1-терминал: үзіліссіз сұраныс жіберіп тұрамыз
while ($true) { curl.exe -s -o NUL -w "%{http_code} " -H "X-API-Key: $K" http://localhost:8080/cars; Start-Sleep -Milliseconds 300 }
```
```powershell
# 2-терминал: app-1 ішіндегі процесті өлтіреміз
docker compose exec --index 1 app sh -c "kill 1"
docker compose ps app                      # app-1 қайта іске қосылып жатыр (restart: unless-stopped)
```
**Не көрінеді:** 1-терминалда кодтар `200` болып қала береді — Nginx сұранысты app-2-ге бағыттайды
(`proxy_next_upstream`). Бірнеше секундтан кейін app-1 қайта `healthy`.
Grafana-да «Жұмыс істеп тұрған даналар» 2 → 1 → 2.

---

## 2. DB контейнерін қайта іске қосу → деректер сақталады
```powershell
curl.exe -s -H "X-API-Key: $K" http://localhost:8080/cars      # деректер бар
docker compose restart db
Start-Sleep -Seconds 5
curl.exe -s -H "X-API-Key: $K" http://localhost:8080/cars      # сол деректер орнында
```
Тіпті толық өшіріп-қосу: `docker compose down` → `docker compose up -d` — деректер `pgdata` volume-да сақталады.
(**`down -v` жасамаңыз** — ол volume-ды өшіреді.)

---

## 3. Жүктеме → масштабтау және метрикалар
```powershell
# Жүктеме (60 сек, 30 ағын)
python scripts\load_test.py --url http://localhost:8080/cars --workers 30 --seconds 60 --key $K
```
Python жоқ болса — Docker ішінде:
```powershell
docker run --rm -v ${PWD}/scripts:/s python:3.12-slim python /s/load_test.py --url http://host.docker.internal:8080/cars --workers 30 --seconds 60 --key $K
```
Жүктеме жүріп тұрғанда — 2-терминалда қолмен scale:
```powershell
docker compose up -d --no-recreate --scale app=4
docker compose ps app
```
**Grafana-да көрсету:** сұраныс/сек өседі, CPU өседі, даналар саны 2 → 4, CPU 4 данаға бөлінеді.
Кейін қайтару: `docker compose up -d --no-recreate --scale app=2`

---

## 4. Қате нұсқаны шығарып, rollback жасау
```powershell
curl.exe -s http://localhost:8080/health          # "version": "1.1.0"
.\scripts\broken-release.ps1                       # 1.2.0 — әдейі сынық
docker compose ps app                              # Restarting
curl.exe -s -o NUL -w "%{http_code}" http://localhost:8080/health   # 502
.\scripts\rollback.ps1 -Version 1.1.0              # rollback
```
**Не көрінеді:** 1.2.0 іске қосылмайды (жоқ модуль), Nginx 502 қайтарады, Grafana-да даналар 0.
Rollback-тан кейін `/health` → `"version": "1.1.0"`, 200.

---

## 5. DB қолжетімсіз → 503, ал /health тірі
```powershell
docker compose stop db
curl.exe -s -w "`n%{http_code}`n" -H "X-API-Key: $K" http://localhost:8080/cars    # 503 + түсінікті хабар
curl.exe -s http://localhost:8080/health                                           # 200, "db": "down"
docker compose start db
Start-Sleep -Seconds 5
curl.exe -s http://localhost:8080/health                                           # "db": "up"
```

---

## Қосымша көрсетуге болатындар
- **Audit log:**
  `docker compose exec db psql -U autoservice -d autoservice -c "SELECT actor, action, entity, entity_id, created_at FROM audit_log ORDER BY id DESC LIMIT 10;"`
- **Рөлдер:** Postman → «4. Статистика және аутентификация» (401, 403, 200).
- **MinIO:** http://localhost:9001 → `repair-files` bucket ішіндегі файл.
- **Trivy нәтижесі:** `docs/trivy-1.1.0.txt`
- **Terraform:** `cd terraform; terraform plan`
- **CI:** GitHub → Actions → соңғы жасыл run.
