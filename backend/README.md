# DispatchIQ backend database setup

## Supported database bootstrap

The Alembic history begins from an existing DispatchIQ schema. It is not safe
to run `upgrade head` against an empty PostgreSQL database: the first revision
is a baseline marker, and later revisions expect pre-existing tables.

For local development, obtain the supported baseline snapshot from a trusted
project backup source, then apply the remaining Alembic revisions. The snapshot
is maintained separately from this Git repository because it contains
development data. Its expected `alembic_version` is `00e8011117c3`.

1. Create a new, empty database. Do not use an existing database.

   ```powershell
   createdb -U postgres dispatchiq_dev
   ```

2. Restore the baseline snapshot without restoring ownership or privileges.

   ```powershell
   pg_restore --no-owner --no-privileges --dbname=dispatchiq_dev `
     dispatchiq_before_password_hash_migration.dump
   ```

3. Create `backend/.env` with a connection string for that database. Keep
   credentials out of source control.

   ```dotenv
   DATABASE_URL=postgresql://USER:PASSWORD@localhost:5432/dispatchiq_dev
   JWT_SECRET_KEY=replace-with-a-secret-at-least-32-characters-long
   ```

4. Apply the remaining migrations from the repository root.

   ```powershell
   .\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
   ```

5. Run the read-only schema verification command.

   ```powershell
   .\.venv\Scripts\python.exe backend/scripts/verify_schema.py
   ```

The baseline dump contains development data as well as schema. Do not use it
to provision production. Production restores must use an approved, sanitized
baseline artifact that is stamped at the expected Alembic revision.

## Migration workflow

Alembic receives `DATABASE_URL` from `backend/.env`. Check the active
revision before and after an upgrade:

```powershell
.\.venv\Scripts\python.exe -m alembic -c alembic.ini current
.\.venv\Scripts\python.exe -m alembic -c alembic.ini heads
```

Do not use `Base.metadata.create_all()` for an application database. It is
only used by isolated test fixtures and does not record an Alembic revision.

## Schema verification scope

`verify_schema.py` is read-only. It checks that the connected database
contains every SQLAlchemy-model table and column, plus model-declared indexes,
unique constraints, foreign keys, and named check constraints. It does not
report extra database objects or replace migration integration testing.
