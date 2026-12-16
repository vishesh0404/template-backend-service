# template-backend-service

Reusable Python backend skeleton for an independently deployable Business Technology API.

This repository is a GitHub template. Generate a new private repository from it, then rename the service. It does not contain procurement, inventory, grading, or any other business domain.

## Stack

Python 3.11, FastAPI, Pydantic, SQLAlchemy 2, Alembic, PostgreSQL, pytest, Ruff, mypy.

Direct dependencies are constrained in `pyproject.toml`. Install the lock-equivalent set you verify in CI rather than floating to untested major versions. After a dependency change, run the test, lint, and `pip-audit` commands below.

## Local run

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
# Edit .env and replace USER and PASSWORD with a local database role.
uvicorn app.main:app --reload
```

Probes:

- `GET /health/live` returns 200 when the process is up.
- `GET /health/ready` returns 200 only when PostgreSQL accepts `SELECT 1`, and 503 otherwise.
- `GET /api/v1/info` is public.
- `GET /api/v1/session` and `GET /api/v1/tenant` fail closed until a product registers an OIDC token validator.

Apply migrations once a database exists:

```bash
alembic upgrade head
```

The initial revision creates no tables.

## Checks

```bash
ruff check .
ruff format --check .
mypy app
pytest
pip-audit
```

Docker, when Docker is installed:

```bash
docker build -t template-backend-service:local .
```

The container starts with `APP_ENV=local` unless you override it. Production startup refuses a wildcard CORS list, debug logging, and placeholder identity settings. Setting issuer values does not enable token validation. See [SECURITY.md](./SECURITY.md).

## After generating a repository

1. Create the repository from this template. Do not keep deploying this template repository itself.
2. Run `python scripts/rename_service.py <new-repo-name>`.
3. Replace the module documentation, image name, and database name.
4. Add product tables through new Alembic revisions.
5. Register an OIDC validator by replacing `TokenValidator` in `app/core/auth.py`.
6. Remove or replace `/api/v1/tenant` when real tenant-scoped resources exist. Keep the fail-closed behavior.

Runtime and build do not clone or import this template repository.

## Related repositories

- Architecture: `platform-docs`
- HTTP contracts: `platform-contracts`
- Index: `Business-Project`
