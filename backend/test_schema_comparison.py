
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import inspect
from apps.database import engine, Base
from apps import models

inspector = inspect(engine)

database_tables = set(inspector.get_table_names())
model_tables = set(Base.metadata.tables.keys())

print("\n========== TABLE COMPARISON ==========")

print("Tables in database:", len(database_tables))
print("Tables in models:", len(model_tables))

print("\nMissing from SQLAlchemy models:")
for table in sorted(database_tables - model_tables):
    print(" -", table)

print("\nMissing from database:")
for table in sorted(model_tables - database_tables):
    print(" -", table)

print("\n========== COLUMN COMPARISON ==========")

for table in sorted(database_tables & model_tables):
    db_columns = {
        column["name"]
        for column in inspector.get_columns(table)
    }

    model_columns = set(
        Base.metadata.tables[table].columns.keys()
    )

    missing_in_model = db_columns - model_columns
    missing_in_database = model_columns - db_columns

    if missing_in_model or missing_in_database:
        print(f"\nTable: {table}")

        for column in sorted(missing_in_model):
            print(" Missing from model:", column)

        for column in sorted(missing_in_database):
            print(" Missing from database:", column)

print("\nSchema comparison completed.")
