# Expense Tracker API

A REST API for managing personal income, expenses, categories, monthly budgets, and financial summaries. Built with FastAPI, PostgreSQL, SQLAlchemy 2, Alembic, Pydantic v2, and JWT bearer authentication.

## Features

- User registration and OAuth2 password login with Argon2 password hashes and expiring JWTs.
- User-scoped category, transaction, and budget CRUD; data ownership is enforced on every resource query.
- Transaction filtering by category, type, amount, and date, with bounded limit/offset pagination.
- Monthly budget uniqueness and aggregate analytics computed in SQL.
- OpenAPI docs at `/docs` and `/redoc`; liveness at `/health`.

## Architecture

```mermaid
flowchart LR
  Client --> Routes[FastAPI routes]
  Routes --> Services[Business services]
  Services --> Repositories[SQLAlchemy queries]
  Repositories --> PostgreSQL
  Routes --> Auth[JWT dependency]
  Auth --> Services
```

Routes handle HTTP concerns, service functions apply business rules, and SQLAlchemy models define persistence. UUIDs identify users and resources; foreign keys cascade user deletion and restrict deletion of referenced categories.

## Run locally

Use Python 3.12+. Create an environment and install dependencies:

```sh
python -m venv .venv
# Activate the environment, then:
pip install -r requirements.txt
cp .env.example .env
```

Set `DATABASE_URL` to a running PostgreSQL database and replace `JWT_SECRET_KEY` with a securely generated random secret. The development example credentials are not suitable for deployment. Apply migrations and run the server:

```sh
alembic upgrade head
uvicorn app.main:app --reload
```

## Docker Compose

Copy `.env.example` to `.env`, choose a strong JWT secret, then start services:

```sh
docker compose up --build
docker compose exec api alembic upgrade head
```

The API is available at `http://localhost:8000`. Compose waits for PostgreSQL health; it does not create application tables automatically. Set `POSTGRES_PASSWORD` in your deployment environment and use a secret manager.

## Configuration

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection URL |
| `JWT_SECRET_KEY` | Signing secret for access tokens |
| `JWT_ALGORITHM` | JWT algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime |
| `CORS_ORIGINS` | Comma-separated allowed browser origins |
| `APP_ENV` | Deployment environment label |

Compose also supports `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` for its database container.

## API overview

All routes below are prefixed with `/api/v1`.

| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Create account |
| POST | `/auth/login` | OAuth2 form login; returns bearer token |
| GET | `/auth/me` | Current user |
| GET/POST | `/categories` | List or create categories |
| PUT/DELETE | `/categories/{id}` | Update or delete category |
| GET/POST | `/transactions` | Filter/list or create transaction |
| GET/PUT/DELETE | `/transactions/{id}` | Read, replace, or delete transaction |
| GET/POST | `/budgets` | List or create monthly budgets |
| GET/PUT/DELETE | `/budgets/{id}` | Read, replace, or delete budget |
| GET | `/analytics/summary` | Income, expenses, balance, count |
| GET | `/analytics/category-breakdown` | Expense totals by category |
| GET | `/analytics/monthly` | Monthly income and expenses |
| GET | `/analytics/budget-status` | Spend against each budget |

Transaction filters: `category_id`, `transaction_type`, `min_amount`, `max_amount`, `start_date`, `end_date`, `limit` (1–100), and `offset`. Analytics summary/breakdown/monthly accept `start_date` and `end_date`.

## Example flow

```sh
curl -X POST http://localhost:8000/api/v1/auth/register -H 'Content-Type: application/json' \
  -d '{"name":"Sam","email":"sam@example.com","password":"a-long-unique-password"}'
curl -X POST http://localhost:8000/api/v1/auth/login -H 'Content-Type: application/x-www-form-urlencoded' \
  -d 'username=sam%40example.com&password=a-long-unique-password'
```

Use the returned `access_token` as `Authorization: Bearer <token>`. Create a category, then create transactions and budgets using its UUID. Registration and resource creation return documented JSON schemas in Swagger.

## Migrations, tests, and quality

```sh
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
pytest
ruff check .
ruff format --check .
```

Tests use an isolated in-memory SQLite database. GitHub Actions installs dependencies, runs Ruff checks and pytest, and builds the Docker image on pushes and pull requests.


