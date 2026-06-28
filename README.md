# Multi-Tenant Service Management Platform

Production-style modular monolith for managing tenants, users, roles, business services, SLAs, incidents, audit logs, and dashboard metrics.

## Features

- Tenant registration and tenant-isolated data access.
- JWT login with bcrypt password hashing.
- Role-based access control for `ADMIN`, `MANAGER`, `ANALYST`, and `VIEWER`.
- Service catalog with owners, criticality, and SLA targets.
- Incident workflow with assignment, response/resolution due dates, and SLA breach tracking.
- Audit logs for important user, service, and incident actions.
- Dashboard summary and grouped incident metrics.
- Structured JSON request logging with request IDs.
- Prometheus metrics and health checks.
- Docker Compose stack for backend, frontend, PostgreSQL, Redis, Prometheus, and Grafana.
- GitHub Actions CI for linting, tests, and Docker/frontend builds.

## Why This Project Exists

This project demonstrates backend engineering practices expected in enterprise consulting work: tenant-isolated REST APIs, RBAC, secure authentication, PostgreSQL schema design, auditability, observability, automated tests, Dockerized local development, and CI/CD.

## Project Structure

```text
service-management-platform/
|-- backend/
|   |-- app/
|   |   |-- core/
|   |   |-- db/
|   |   |-- modules/
|   |   `-- tests/
|   |-- alembic/
|   |-- scripts/
|   |-- Dockerfile
|   `-- pyproject.toml
|-- frontend/
|   |-- app/
|   |-- components/
|   |-- lib/
|   `-- Dockerfile
|-- prometheus/
|-- .github/workflows/ci.yml
|-- docker-compose.yml
`-- README.md
```

## Architecture

```text
Next.js Frontend
      |
      v
FastAPI Modular Monolith
  |-- Auth Module
  |-- Tenant Module
  |-- User Management Module
  |-- Service Catalog Module
  |-- Incident + SLA Module
  |-- Audit Logging Module
  |-- Dashboard Module
  |-- Observability Module
      |
      v
PostgreSQL + Alembic
```

The backend is intentionally a modular monolith, not microservices. Each module has models, schemas, routers, and services with clear ownership boundaries so the system can evolve without premature distributed-system complexity.

## Backend Modules

- Auth: tenant registration, login, JWT generation, bcrypt password hashing, current user.
- Tenants and users: organization boundary, role assignment, activation state.
- Services: service catalog, owners, criticality, SLA response and resolution targets.
- Incidents: creation, assignment, status workflow, SLA due times, breach flags.
- Audit: tenant-scoped action trail with actor, entity, timestamp, and JSON metadata.
- Dashboard: aggregate metrics for services, incidents, priorities, statuses, and SLA breaches.
- Observability: JSON logs, request IDs, Prometheus metrics, health endpoint, OpenTelemetry instrumentation hook.

## Tech Stack

Backend: Python 3.11+, FastAPI, SQLAlchemy 2.0, Pydantic v2, Alembic, PostgreSQL, JWT, bcrypt, Pytest, HTTPX/TestClient, Prometheus, OpenTelemetry, Docker.

Frontend: Next.js, React, TypeScript, Tailwind CSS, Fetch API.

## Database Schema

Core tables:

- `tenants`: organization identity and slug.
- `users`: tenant-scoped user accounts with `ADMIN`, `MANAGER`, `ANALYST`, `VIEWER` roles.
- `business_services`: tenant-scoped services with owner, criticality, and SLA minutes.
- `incidents`: tenant-scoped incident workflow with priority, status, assignee, due timestamps, and breach flags.
- `audit_logs`: tenant-scoped immutable-style action log with JSON metadata.

## API Overview

Authentication:

```text
POST /api/v1/auth/register-tenant
POST /api/v1/auth/login
GET  /api/v1/auth/me
```

Main APIs:

```text
/api/v1/users
/api/v1/services
/api/v1/incidents
/api/v1/audit-logs
/api/v1/dashboard/*
/health
/metrics
```

## Multi-Tenancy

Every business entity includes `tenant_id`. Protected routes derive tenant context from the authenticated JWT and current user. Service-layer lookups always filter by `tenant_id`, so cross-tenant record IDs return `404` rather than leaking data or existence. Tests prove isolation for services, incidents, users, and audit logs.

## RBAC

- `ADMIN`: manage users, services, incidents, audit logs.
- `MANAGER`: manage services and incidents.
- `ANALYST`: create/update incidents and view dashboards.
- `VIEWER`: read services, incidents, dashboards, and audit logs.

## Audit Logging

Important actions write audit records: user changes, service changes, incident creation, assignment, status changes, resolution, and closure. Logs include tenant ID, actor user ID, action, entity type, entity ID, metadata, and timestamp.

## Observability

The backend emits structured JSON request logs with method, path, status code, duration, and request ID. `/metrics` exposes Prometheus counters and histograms for request count and latency. `/health` is a lightweight readiness endpoint. FastAPI OpenTelemetry instrumentation is enabled when the optional package is available and `OTEL_ENABLED=true`.

## Local Setup

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Docker Setup

```bash
docker compose up --build
```

Seed the demo tenant after the stack is running:

```bash
docker compose exec backend python scripts/seed_data.py
```

Services:

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`
- PostgreSQL: `localhost:5432`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3001`

## Tests

```bash
cd backend
pytest
```

The suite includes 27 backend tests covering authentication, JWT protection, RBAC, tenant isolation, services, incidents, SLA breach detection, audit logging, and dashboards.

## Example API Requests

```bash
curl -X POST http://localhost:8000/api/v1/auth/register-tenant \
  -H "Content-Type: application/json" \
  -d '{"tenant_name":"Acme Operations","tenant_slug":"acme","admin_email":"admin@acme.example","admin_full_name":"Acme Admin","admin_password":"ChangeMe123!"}'
```

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"tenant_slug":"acme","email":"admin@acme.example","password":"ChangeMe123!"}'
```

Use the returned token:

```bash
curl http://localhost:8000/api/v1/dashboard/summary \
  -H "Authorization: Bearer <token>"
```

## Seed Data

After migrations:

```bash
cd backend
python scripts/seed_data.py
```

Seed login:

```text
tenant: acme
email: admin@acme.example
password: ChangeMe123!
```

## Verification

The project has been verified locally with:

```bash
cd backend
ruff check app scripts
pytest
```

```bash
cd frontend
npm run lint
npm run build
npm audit --omit=dev
```

Docker verification:

```bash
docker compose up --build -d
docker compose ps
curl http://localhost:8000/health
docker compose exec backend python scripts/seed_data.py
```

Expected health response:

```json
{"status":"ok"}
```

## Screenshots

Placeholder for dashboard, services, incidents, and audit logs screenshots.

## How This Modular Monolith Can Evolve Into Microservices

The current module boundaries can later be split into independent services:

- Auth Service
- Tenant/User Service
- Service Catalog Service
- Incident Management Service
- Audit/Notification Service
- Dashboard/Reporting Service

Possible future communication patterns:

- REST for synchronous service-to-service requests.
- RabbitMQ or Kafka for asynchronous domain events.
- API Gateway for routing, authentication handoff, and rate limiting.
- Separate databases per service to enforce ownership boundaries.
- Distributed tracing with OpenTelemetry.
- Centralized logging and metrics aggregation.
- Service-level CI/CD pipelines with independent deployment gates.

Microservices are intentionally not implemented now. The modular monolith keeps delivery simple while preserving a credible migration path.
