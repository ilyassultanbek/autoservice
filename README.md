# Автосервис — жөндеу тапсырыстарын есепке алу жүйесі

Семинар №15 қорытынды жобасы. Көліктер мен оларға жасалатын жөндеу тапсырыстарын есепке алатын,
контейнерленген REST API: PostgreSQL, MinIO, Nginx LB, Prometheus + Grafana, Terraform, CI.

## Іске қосу (Windows, Docker Desktop)

```powershell
copy .env.example .env          # кейін .env ішіндегі парольдерді өзгертіңіз
docker compose up -d --build
```

| Не | Адрес |
|---|---|
| API (Swagger) | http://localhost:8080/docs |
| Grafana (admin / .env-тегі пароль) | http://localhost:3000 → дашборд «Автосервис API» |
| Prometheus | http://localhost:9090 |
| MinIO консолі | http://localhost:9001 |

Барлық сұранысқа `X-API-Key` тақырыбы керек (`.env` → `ADMIN_API_KEY` / `VIEWER_API_KEY`).
Дайын сұраныстар: `postman/autoservice.postman_collection.json` (Postman → Import).

Тоқтату: `docker compose down` (деректер сақталады). Деректерді де өшіру: `docker compose down -v`.

## 10 міндетті компонент

| № | Компонент | Қайда |
|---|---|---|
| 1 | REST API: 2 ресурс CRUD, `/health`, `/metrics`, валидация, multi-stage, non-root | `app/`, `Dockerfile` |
| 2 | PostgreSQL: `cars` ↔ `repair_orders` (FK), `audit_log`, volume | `app/models.py`, `docs/er-diagram.md` |
| 3 | MinIO: файлдар, DB-да кілті мен аты | `app/storage.py`, `POST /orders/{id}/file` |
| 4 | Registry: 1.0.0 және 1.1.0 | `scripts/push.ps1`, CI (`v*` тегі) |
| 5 | Orchestration — Жол B: docker-compose + Nginx LB | `docker-compose.yml`, `nginx/` |
| 6 | IaC: Terraform — желі, volume, DB және MinIO контейнерлері | `terraform/` |
| 7 | Мониторинг: Prometheus + Grafana дашборды | `monitoring/` |
| 8 | Қауіпсіздік: `.env`, DB жабық, бір кіру нүктесі, Trivy, MinIO жеке user + policy | `docs/architecture.md`, `scripts/scan.ps1` |
| 9 | FinOps | `docs/FINOPS.md` |
| 10 | Құжаттама: README, архитектура, ER | осы файл, `docs/` |

**Қосымша (жоғары балл):** CI (GitHub Actions: build → test → scan → push), API-кілт + рөлдер
(admin / viewer), pytest (13 тест).

## Эндпоинттер

| Әдіс | Жол | Сипаттама |
|---|---|---|
| POST / GET | `/cars` | Көлік қосу / тізім |
| GET / PUT / DELETE | `/cars/{id}` | Бір көлік |
| POST / GET | `/orders` | Тапсырыс қосу / тізім (`?car_id=`, `?status=`) |
| GET / PUT / DELETE | `/orders/{id}` | Бір тапсырыс |
| POST / GET | `/orders/{id}/file` | Файл жүктеу / жүктеп алу (MinIO) |
| GET | `/stats` | Статистика (1.1.0 нұсқасында қосылды) |
| GET | `/health` | Қосымша күйі (DB өшсе де 200, `db: down`) |
| GET | `/metrics` | Prometheus метрикалары |

`X-User` тақырыбы арқылы кім өзгерткені `audit_log`-қа жазылады.

## Нұсқалар

| Нұсқа | Өзгеріс |
|---|---|
| 1.0.0 | CRUD, MinIO, /health, /metrics |
| 1.1.0 | `/stats`, API-кілт және рөлдер |
| 1.2.0 | **әдейі сынық** — rollback демосы үшін (`scripts/broken-release.ps1`) |

## Terraform

```powershell
cd terraform
copy terraform.tfvars.example terraform.tfvars
terraform init
terraform plan
terraform apply
terraform destroy      # тазалау
```
Terraform өз желісін (`autoservice-tf-net`), volume-дарын, PostgreSQL және MinIO контейнерлерін құрады
(compose-пен соқтығыспайды, MinIO консолі — :9101).

## Тесттер

```powershell
docker run --rm -v ${PWD}:/src -w /src python:3.12-slim sh -c "pip install -q -r requirements.txt -r requirements-dev.txt && pytest -v"
```

## Қорғау
5 сценарийдің командалары: [`docs/DEMO.md`](docs/DEMO.md). Рефлексия: [`docs/REFLECTION.md`](docs/REFLECTION.md).

## Ескерту
- MinIO 2026 ж. қыркүйекте Docker Hub-тан кескіндерін алып тастады, сондықтан оның форкы
  **Silo** (`pgsty/silo`) қолданылады — API мен баптаулары бірдей.
- Bucket аты `repair-files` — `minio/app-policy.json` ішінде де осы ат. Өзгертсеңіз, екі жерде де.
