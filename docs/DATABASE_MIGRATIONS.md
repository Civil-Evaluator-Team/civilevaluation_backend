# Database migrations and local SQLite lifecycle

Civil Evaluator uses Alembic as the schema lifecycle manager. FastAPI startup calls `initialize_database()` in `main.py`, which applies `alembic upgrade head` to the database selected by `DATABASE_URL` (or the default SQLite path from `database/connection.py`). Do not use `Base.metadata.create_all()` as the application startup path; model metadata is used for migration comparison and isolated unit-test fixtures.

## New installations

An empty database can be initialized by running the migration chain from `0000_initial_users` through the current head. This is also exercised by the live Playwright profile:

```bash
.venv/bin/alembic upgrade head
```

If it already contains the complete current schema, compare it against a clean migration-built database and the ORM metadata first. Only after exact schema parity is established, stamp `head` directly; do not replay table-creation migrations over existing tables.

The application applies pending migrations automatically on startup. Running the command manually is useful for checking or preparing a database before starting the app.

## Existing unversioned databases

Do not run `alembic upgrade head` directly against an unversioned database that already contains application tables. First back it up and verify its schema. If it contains only the original user table, stamp that legacy baseline and then upgrade:

```bash
.venv/bin/alembic stamp 0000_initial_users
.venv/bin/alembic upgrade head
```

The active development database was checked against a clean migration-built schema, backed up to `database/civil_evaluator_pre_alembic_stamp_20261221.db`, and stamped at `0011_rate_analyses`. The stamp added migration metadata only; it did not execute schema migrations or rewrite application records. Its integrity check passed and foreign-key check returned no violations.

## Adding future migrations

Create a new revision and review the generated operations before applying them:

```bash
.venv/bin/alembic revision --autogenerate -m "describe schema change"
.venv/bin/alembic upgrade head
.venv/bin/alembic check
```

SQLite-specific operations should be tested on an isolated temporary database. Use batch mode for SQLite column alterations, and never point migration tests at `database/civil_evaluator.db`.