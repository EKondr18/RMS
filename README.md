# RMS — Airport Resource Management System

Собственная система управления ресурсами аэропорта, спроектированная по
аналогии с GroundStar (INFORM GmbH). Покрывает планирование и реальное время
для ключевых модулей: стоянки/гейты, стойки регистрации, A-CDM вехи (M1–M16),
наземный флот (GFM/телематика) и персонал.

## Архитектура

- **Backend**: FastAPI + PostgreSQL (SQLAlchemy), оптимизационные модели на
  Google OR-Tools (CP-SAT):
  - `ASAP` — распределение мест стоянок ВС (целевая функция: минимизация
    Σ p_i·w_s·x_is с ограничениями по перекрытию времени, буферу 25 мин и
    совместимости ВС/МВЛ-ВВЛ).
  - `DACCAP` — динамическое распределение стоек регистрации по 30-минутным
    интервалам (баланс штрафа за очередь и стоимости открытых стоек, SLA
    очереди α).
  - Геозоны и контроль скорости/инцидентов для наземного флота (GFM).
- **Frontend**: React + TypeScript + Vite — дашборд, суточный план полетов,
  таймлайн стоянок, распределение стоек, трекер вех A-CDM, монитор наземного
  флота.
- **БД**: PostgreSQL (реляционная модель для НСИ, рейсов, ресурсов и их
  назначений).

## Запуск локально

Требуется Docker и Docker Compose.

```bash
docker compose up --build
```

После старта:

- Backend API: http://localhost:8000 (Swagger UI: http://localhost:8000/docs)
- Frontend: http://localhost:5173
- PostgreSQL: localhost:5432 (rms/rms)

При первом запуске backend-контейнер автоматически выполняет
`python -m app.seed`, создавая демонстрационный аэропорт: 10 стоянок, 8
гейтов, 20 стоек регистрации, 18 единиц спецтехники, 15 сотрудников и суточный
план из 60 рейсов. Учётная запись администратора: `admin` / `admin123`.

## Структура проекта

```
backend/
  app/
    models/        # SQLAlchemy ORM-модели (Flight, Stand, CheckInDesk, Milestone, Vehicle, Staff, ...)
    schemas/        # Pydantic-схемы запросов/ответов
    api/            # FastAPI-роутеры (flights, stands, checkin, milestones, gates, gfm, staff, auth)
    services/       # Оптимизационные движки (OR-Tools) и бизнес-логика GFM
    seed.py         # Генератор демо-данных
  tests/            # pytest-тесты для решателей
frontend/
  src/
    api/            # HTTP-клиент и типы
    pages/          # Dashboard, Flights, Stands, CheckIn, Milestones, Gfm
    components/      
docker-compose.yml
```

## Ключевые API-эндпоинты

| Метод | Путь | Назначение |
|---|---|---|
| GET/POST | `/api/flights` | Суточный план полетов (AODB-аналог) |
| PATCH | `/api/flights/{id}` | Обновление статуса/расчетных времен рейса |
| GET/POST | `/api/stands` | Справочник стоянок |
| POST | `/api/stands/optimize` | Запуск ASAP-оптимизации (CP-SAT) |
| POST | `/api/stands/assignments/manual` | Ручная фиксация назначения стоянки |
| GET/POST | `/api/checkin/desks` | Справочник стоек регистрации |
| POST | `/api/checkin/optimize` | Запуск DACCAP-оптимизации стоек |
| GET/PUT | `/api/flights/{id}/milestones` | Контроль вех A-CDM (M1–M16) |
| GET | `/api/milestones/catalog` | Справочник всех 16 вех |
| GET/POST | `/api/gfm/vehicles` | Парк спецтехники |
| POST | `/api/gfm/vehicles/{id}/positions` | Прием телематических данных (GPS/BLE) |
| GET | `/api/gfm/positions/latest` | Текущие позиции всей техники |
| GET | `/api/gfm/alerts` | Журнал нарушений (геозоны, скорость, удары) |
| POST | `/api/auth/login` | JWT-авторизация |

## Математические модели

Подробное описание моделей `ASAP` (Airport Stand Assignment Problem) и
`DACCAP` (Dynamic Available Check-in Counter Allocation Problem) реализовано
в `backend/app/services/stand_optimizer.py` и
`backend/app/services/checkin_optimizer.py` — включая целевые функции,
ограничения и буферы безопасности, описанные в техническом задании.

## Тесты

```bash
cd backend
pip install -r requirements.txt
pytest
```

## Дальнейшее развитие

- Интеграция AIDX (XML) для обмена данными с авиакомпаниями.
- Импорт сезонного расписания SSIM.
- Модуль ростеринга персонала с учетом трудового законодательства.
- BLE-меточная подсистема позиционирования несамоходной техники.
- Lakehouse/Medallion слой (Bronze/Silver/Gold) для аналитики и биллинга.
