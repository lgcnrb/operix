---
name: schema-migration
description: Add a database column/table or a data migration the project's way (model + _NEW_COLUMNS + MIGRATIONS + test). Use whenever a change needs a new field in the database.
---

# Schema change

1. **Model** (`operix/models.py`): `Mapped[...] = mapped_column(..., default=..., server_default=...)` — text columns
   `String(n)` with `default="", server_default=""`.
2. **Old databases** (`operix/db.py`):
   - add `("table", "column", "SQL DDL with NOT NULL DEFAULT …")` to `_NEW_COLUMNS`;
   - a new table is created by `create_all`; still add a step so the version moves;
   - append the step **after the last one**, next number, English description:
     `MIGRATIONS.append((N, "Short English description", lambda e: _add_missing_columns(e)))`
     (`SCHEMA_VERSION = MIGRATIONS[-1][0]` stays last).
   - data migration: a function `_name(engine)` that first calls `_add_missing_columns(engine)`, works with plain SQL
     on `engine.begin()`, and is safe to run on a database that already has the change.
   - a new rule the database must enforce → a trigger in `GUARDS` (message starts with `OPERIX:`), plus a test that
     the raw SQL is refused (`tests/test_architecture.py`).
3. **Services / UI / web**: read and write the field through the service layer only (`services/tasks.py` writes the
   history); the web gets it via `services/web_pages.py`.
4. **Test** (`tests/`): the new field saves and reads back; for data migrations build the old state on a fresh DB and
   call the migration function directly.
5. Run the `test` skill. Mention "veritabanı N. sürüme yükselir, ilk açılışta kendiliğinden" in the report.

Never edit or renumber existing steps: installed databases have already run them.
