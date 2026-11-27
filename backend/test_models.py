
from sqlalchemy import inspect

from apps.database import engine, Base
import apps.models  # Import all 16 models


def verify_models():
    inspector = inspect(engine)
    database_tables = set(inspector.get_table_names())
    model_tables = set(Base.metadata.tables.keys())

    print("\n========== DISPATCHIQ MODEL VERIFICATION ==========")

    missing_tables = model_tables - database_tables

    if missing_tables:
        print("\nTables missing from PostgreSQL:", missing_tables)
    else:
        print("\nAll model tables exist in PostgreSQL!")

    has_errors = bool(missing_tables)

    for table_name in sorted(model_tables & database_tables):
        db_columns = {
            column["name"]
            for column in inspector.get_columns(table_name)
        }

        model_columns = set(
            Base.metadata.tables[table_name].columns.keys()
        )

        missing_columns = model_columns - db_columns

        if missing_columns:
            has_errors = True
            print(f"\n{table_name}: MISSING COLUMNS {missing_columns}")
        else:
            print(f"OK: {table_name}")

    print("\n===================================================")

    if has_errors:
        print("Verification completed with mismatches.")
    else:
        print("SUCCESS: All model tables and columns match!")

    print(f"Models registered: {len(model_tables)}")
    print(f"Database tables: {len(database_tables)}")


if __name__ == "__main__":
    verify_models()
