# Backend

FastAPI modular monolith backend for the Multi-Tenant Service Management Platform.

## Local Commands

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```

Run seed data after migrations:

```bash
python scripts/seed_data.py
```
