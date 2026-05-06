# EcoSmart – Smart Energy Monitoring & Control System

Cloud-ready smart sustainability dashboard for monitoring and controlling energy usage, environmental conditions, and smart devices.

## Tech stack

- **Backend**: Django (MVT), Django REST Framework
- **Frontend**: Bootstrap 5, Chart.js, AJAX polling
- **DB**: PostgreSQL (Docker / Azure Database for PostgreSQL ready)
- **IoT**: MQTT (Mosquitto + paho-mqtt) and REST ingestion
- **DevOps**: Docker, docker-compose, GitHub Actions CI

## Project structure

```
EcoSmart/
├── users/
├── dashboard/
├── devices/
├── sensors/
├── alerts/
├── api/
├── templates/
├── static/
├── media/
├── config/
├── scripts/
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── manage.py
```

## Setup (local, virtualenv)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open:
- App: `http://localhost:8000`
- Admin: `http://localhost:8000/admin`
- API health: `http://localhost:8000/api/health/`

## Authentication & RBAC

- **Groups** are auto-created on migrate: `Admin`, `User`.
- **Registration** (`/users/register/`) assigns new users to `User`.
- **Admins** (superusers or members of `Admin`) can create/update/delete domain objects and access admin-only API routes.

## Docker (Postgres + Mosquitto + Web)

```bash
cp .env.example .env
docker compose up --build
```

The `web` container will run migrations and serve Django via Gunicorn on `:8000`.

## REST API

Base path: `/api/`

- **Devices**: `/api/devices/` (admin can CRUD; users get assigned devices only)
- **Rooms**: `/api/rooms/` (admin)
- **Sensor data** (read-only): `/api/sensors/`
- **Alerts**: `/api/alerts/` (admin)
- **Users**: `/api/users/` (admin)
- **Command logs**: `/api/command-logs/` (admin)
- **Ingest telemetry**: `POST /api/ingest/` (token-protected with `X-INGEST-TOKEN`)
- **Send command**: `POST /api/devices/<id>/command/` (admin)

### Example: ingest sensor telemetry

```bash
export INGEST_TOKEN=change-me-ingest-token
curl -X POST http://localhost:8000/api/ingest/ \
  -H "Content-Type: application/json" \
  -H "X-INGEST-TOKEN: $INGEST_TOKEN" \
  -d '{
    "device": 1,
    "temperature_c": 25.2,
    "humidity_pct": 55.0,
    "air_quality_index": 80,
    "water_usage_lpm": 1.1,
    "energy_kw": 3.2,
    "timestamp": "2026-05-05T10:00:00+00:00"
  }'
```

## MQTT

### Telemetry listener (stores MQTT telemetry into DB)

Run with Docker (mosquitto service) or any MQTT broker:

```bash
export MQTT_BROKER_HOST=localhost
export MQTT_BROKER_PORT=1883
export MQTT_TELEMETRY_TOPIC=ecosmart/telemetry
python manage.py mqtt_listener
```

### Publish commands (optional)

Enable command publish from the API:

```bash
export MQTT_ENABLE_COMMANDS=true
```

Or publish manually:

```bash
python manage.py mqtt_publish_command --device-id 1 --command TURN_ON
```

## Sensor simulation scripts

### REST simulator

```bash
export ECOSMART_DEVICE_ID=1
export ECOSMART_API_BASE=http://localhost:8000
export INGEST_TOKEN=change-me-ingest-token
python scripts/simulate_rest.py
```

### MQTT simulator

```bash
export ECOSMART_DEVICE_ID=1
export MQTT_BROKER_HOST=localhost
python scripts/simulate_mqtt.py
```

## Azure deployment notes (App Service / Container Apps)

- **Use env vars** (recommended):
  - `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS`
  - `DATABASE_URL` pointing to **Azure Database for PostgreSQL**
- **Static files**:
  - This project uses **WhiteNoise** for container deployment simplicity.
- **Container deployment**:
  - Build/push the Docker image to **Azure Container Registry (ACR)** and deploy to **Azure App Service for Containers** or **Azure Container Apps**.
- **Database**:
  - Create Azure PostgreSQL instance, update `DATABASE_URL`, run migrations at deploy time.

## GitHub Actions

Workflow: `.github/workflows/ci.yml`
- Spins up PostgreSQL service
- Installs deps, runs migrations, `python manage.py check`, and Django tests

