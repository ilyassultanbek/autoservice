<img width="1918" height="827" alt="image" src="https://github.com/user-attachments/assets/37172e7a-4363-4956-9cb1-756794242ccc" /># FinOps: жүйенің бұлттағы баламасының айлық бағасы

> **Маңызды:** бағаларды өздеріңіз **AWS Pricing Calculator** (https://calculator.aws, аккаунтсыз)
> арқылы есептеп, төмендегі кестеге жазыңыздар. Ойдан жазуға болмайды.
> Калькулятордың скриншотын `docs/finops-calculator.png` деп сақтап, есептеу күнін көрсетіңіздер.

**Есептеу күні:** ____.____.2026  **Аймақ (Region):** EU (Frankfurt) eu-central-1  **Валюта:** USD

## 1. Калькуляторға енгізетін параметрлер

| Локальді компонент | AWS қызметі | Калькуляторға не енгізу керек |
|---|---|---|
| app (FastAPI, 2 дана) | **Amazon EC2** | Linux, `t3.small`, 2 instance, On-Demand, 730 сағ/ай, EBS gp3 20 GB әрқайсысына |
| PostgreSQL | **Amazon RDS for PostgreSQL** | `db.t3.micro`, Single-AZ, On-Demand, Storage gp3 20 GB, Backup 20 GB |
| MinIO (файлдар) | **Amazon S3** | S3 Standard, 10 GB, PUT 10 000 / GET 100 000 сұраныс айына |
| Nginx (LB) | **Application Load Balancer** | 1 ALB, 1 LCU шамасында, 730 сағ |
| Prometheus + Grafana | **Amazon CloudWatch** | 10 custom metrics, 5 GB logs ingestion |
| Docker Hub | **Amazon ECR** | 1 GB storage |

## 2. Нәтиже кестесі (калькулятордан)

| Локальді компонент | Cloud қызметі | Айлық баға (USD) |
|---|---|---|
| app × 2 | EC2 t3.small × 2 + EBS | 19.42 USD|
| PostgreSQL | RDS db.t3.micro | 64.66 USD|
| MinIO | S3 Standard | 0.35 USD|
| Nginx | ALB | 40.15 USD|
| Мониторинг | CloudWatch | 3.00 USD|
| Registry | ECR | 0.10 USD|
| **Барлығы** | | 1,532.16 USD|

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/9894300c-b3a3-47ca-afa8-33ca9ab18fc0" />


## 3. Шығынды азайту шаралары

1. **Reserved Instances / Savings Plans (1 жыл).** Жүйе тәулік бойы жұмыс істейді, жүктемесі тұрақты.
   Калькуляторда EC2 мен RDS үшін «1-year reserved, no upfront» таңдап, айырмасын жазыңыз: ____ USD үнем.
2. **Түнде және демалыста автоматты тоқтату.** Автосервис 09:00–20:00 жұмыс істейді. Тест/dev ортасын
   айына 11 сағ × 22 күн = ~242 сағ жұмыс істетсек, 730 сағатпен салыстырғанда ~67% аз.
   (AWS Instance Scheduler немесе Lambda + EventBridge арқылы.)
3. **Instance өлшемін дұрыстау (rightsizing).** Grafana-дағы CPU графигі бойынша жүктеме төмен болса,
   `t3.small` → `t3.micro` немесе `t4g.small` (ARM, Graviton — арзанырақ). Калькулятордағы айырма: ____ USD.
4. **S3 сақтау класы (Lifecycle).** 90 күннен асқан жабық тапсырыстардың актілері сирек ашылады —
   S3 Lifecycle ережесімен S3 Standard-IA, 1 жылдан кейін Glacier Instant Retrieval класына көшіру.
5. **Spot Instances.** Stateless `app` даналарының бір бөлігін Spot-та ұстау (ALB артында, біреуі
   үзілсе де жүйе жұмыс істейді — 1-сценарийдегідей).

## 4. Қорытынды
Ең қымбат компонент: ________. Ұсынылған шаралармен айлық баға ____ USD-тан ____ USD-қа дейін
төмендеуі мүмкін (калькулятор бойынша).
