# Архитектура

```mermaid
flowchart LR
    user([Пайдаланушы / Postman])

    subgraph host["Docker хост (docker-compose)"]
        direction LR
        nginx["Nginx<br/>Load Balancer<br/>:8080 — жалғыз кіру нүктесі"]

        subgraph apps["app (FastAPI, 2+ дана)"]
            app1["app-1<br/>non-root"]
            app2["app-2<br/>non-root"]
        end

        db[("PostgreSQL 16<br/>cars, repair_orders,<br/>audit_log<br/>volume: pgdata")]
        minio[("MinIO (Silo)<br/>bucket: repair-files<br/>volume: miniodata")]
        init["minio-init<br/>bucket + жеке user + policy"]

        prom["Prometheus<br/>127.0.0.1:9090"]
        graf["Grafana<br/>127.0.0.1:3000"]
    end

    reg[("Docker Hub<br/>autoservice-api:1.0.0, 1.1.0")]
    tf["Terraform<br/>желі, volume,<br/>DB + MinIO контейнерлері"]

    user -->|HTTP :8080<br/>X-API-Key| nginx
    nginx --> app1 & app2
    app1 & app2 -->|SQL| db
    app1 & app2 -->|S3 API, шектеулі user| minio
    init -.-> minio
    prom -->|/metrics әр данадан| app1 & app2
    graf --> prom
    reg -.->|image pull| apps
    tf -.->|IaC| db & minio
```

## Қауіпсіздік шешімдері

| Талап | Қалай орындалды |
|---|---|
| Құпиялар кескінде/Git-те жоқ | Барлық пароль `.env` және `terraform.tfvars` ішінде, екеуі де `.gitignore`-да. Кескінге тек `app/` көшіріледі (`.dockerignore`). |
| DB сыртқа ашылмаған | `db` сервисінде `ports` жоқ — тек ішкі `backend` желісінен қолжетімді. |
| Тек бір кіру нүктесі | Сыртқа тек Nginx `:8080` ашық. MinIO консолі, Prometheus, Grafana — тек `127.0.0.1` (басқа компьютерден ашылмайды). |
| Ең аз құқық | Контейнер `appuser` (uid 10001) атынан жүреді. MinIO-да қосымшаның жеке пайдаланушысы бар, оның policy-і тек `repair-files` bucket-іне Get/Put/Delete рұқсат береді. Қосымшаға MinIO root пароль берілмейді. |
| Сканер | Trivy: `scripts/scan.ps1`, CI-да да іске қосылады. |
| Аутентификация | `X-API-Key`: `admin` — барлығы, `viewer` — тек GET. |
