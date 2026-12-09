# Деректер қорының ER-диаграммасы

```mermaid
erDiagram
    CARS ||--o{ REPAIR_ORDERS : "1 көлік — көп тапсырыс"

    CARS {
        int id PK
        varchar plate_number UK "мемлекеттік нөмір"
        varchar brand
        varchar model
        int year
        varchar owner_name
        varchar owner_phone
        timestamp created_at
    }

    REPAIR_ORDERS {
        int id PK
        int car_id FK "→ cars.id, ON DELETE CASCADE"
        text description
        varchar status "new | in_progress | done | cancelled"
        numeric price
        varchar file_key "MinIO-дағы объект кілті"
        varchar file_name "файлдың бастапқы аты"
        timestamp created_at
        timestamp updated_at
    }

    AUDIT_LOG {
        int id PK
        varchar actor "кім (X-User)"
        varchar action "CREATE | UPDATE | DELETE | UPLOAD"
        varchar entity "қай кесте"
        int entity_id
        text details "JSON"
        timestamp created_at "қашан"
    }
```

- `repair_orders.car_id` → `cars.id` — **FOREIGN KEY**. Көлік өшірілсе, оның тапсырыстары да өшеді.
- Файлдың өзі MinIO-да сақталады, ал DB-да тек оның **кілті** (`file_key`) мен **аты** (`file_name`) тұрады.
- `audit_log` кестесіне әр өзгеріс жазылады: кім, не істеді, қай жазбаға, қашан.
