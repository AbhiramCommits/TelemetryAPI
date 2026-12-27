# Device Telemetry API

REST API for ingesting and querying industrial sensor readings. Built with FastAPI, SQLAlchemy and SQLite.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check |
| POST | `/readings/` | Ingest a single sensor reading |
| GET | `/readings/` | List readings (optional filters by device_id, sensor_type, limit) |
| GET | `/readings/{device_id}/latest` | Get the most recent reading for a device |
| POST | `/readings/bulk` | Ingest up to 500 readings concurrently |

## Local Setup

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Docker Setup

```bash
docker-compose up --build
```

## Running Tests

```bash
pytest tests/ -v
```

## Load Test

| Clients | Readings per request | Readings per minute | Average latency | 95th percentile |
|--------:|--------:|--------:|--------:|--------:|
| 10 | 1 | 96,432 | 6.2 ms | 8 ms |
| 4 | 100 | 141,432 | 168.7 ms | 180 ms |

Middle of three 10-second runs, with no failed requests. The API ran as a single
process on a MacBook Air (M3, 16 GB) with an empty SQLite file. The load
generator ran on the same laptop, so no network is included.

```bash
pip install locust
uvicorn app.main:app --port 8077 --log-level warning
# in a second terminal
locust -f loadtest/locustfile.py --headless -u 10 -r 10 -t 10s --host http://127.0.0.1:8077
BULK_SIZE=100 locust -f loadtest/locustfile.py --headless -u 4 -r 4 -t 10s --host http://127.0.0.1:8077
```

## Architecture

- **FastAPI** — async REST framework with automatic OpenAPI docs at `/docs`
- **SQLAlchemy ORM + SQLite** — persistent storage with declarative ORM models
- **Pydantic** — request/response schema validation and serialization
