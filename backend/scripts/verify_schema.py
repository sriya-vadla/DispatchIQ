"""Read-only verification of the live database against SQLAlchemy metadata."""

import sys
from pathlib import Path

from sqlalchemy import CheckConstraint, ForeignKeyConstraint, UniqueConstraint, inspect


BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from apps import models  # noqa: F401 - registers all models with Base.metadata
from apps.database import Base, engine


def _column_names(constraint):
    return tuple(sorted(column.name for column in constraint.columns))


def _expected_unique_constraints(table):
    constraints = {
        _column_names(constraint)
        for constraint in table.constraints
        if isinstance(constraint, UniqueConstraint)
    }
    constraints.update(
        (column.name,)
        for column in table.columns
        if column.unique
    )
    return constraints


def _expected_foreign_keys(table):
    foreign_keys = []
    for constraint in table.constraints:
        if not isinstance(constraint, ForeignKeyConstraint):
            continue
        foreign_keys.append(
            (
                tuple(sorted(element.parent.name for element in constraint.elements)),
                tuple(
                    sorted(
                        (element.column.table.name, element.column.name)
                        for element in constraint.elements
                    )
                ),
            )
        )
    return foreign_keys


def verify_schema() -> list[str]:
    """Return discrepancies between model-declared and live schema objects."""
    inspector = inspect(engine)
    actual_tables = set(inspector.get_table_names())
    discrepancies = []

    for table_name, table in sorted(Base.metadata.tables.items()):
        if table_name not in actual_tables:
            discrepancies.append(f"Missing table: {table_name}")
            continue

        actual_columns = {column["name"] for column in inspector.get_columns(table_name)}
        for column_name in sorted(set(table.columns.keys()) - actual_columns):
            discrepancies.append(f"{table_name}: missing column {column_name}")

        index_metadata = inspector.get_indexes(table_name)
        actual_indexes = {
            tuple(sorted(index["column_names"]))
            for index in index_metadata
        }
        for index in table.indexes:
            columns = _column_names(index)
            if columns not in actual_indexes:
                discrepancies.append(f"{table_name}: missing index on {columns}")

        actual_unique = {
            tuple(sorted(constraint["column_names"]))
            for constraint in inspector.get_unique_constraints(table_name)
        }
        actual_unique.update(
            tuple(sorted(index["column_names"]))
            for index in index_metadata
            if index.get("unique")
        )
        for columns in _expected_unique_constraints(table):
            if columns not in actual_unique:
                discrepancies.append(
                    f"{table_name}: missing unique constraint on {columns}"
                )

        actual_foreign_keys = {
            (
                tuple(sorted(foreign_key["constrained_columns"])),
                tuple(
                    sorted(
                        (foreign_key["referred_table"], column)
                        for column in foreign_key["referred_columns"]
                    )
                ),
            )
            for foreign_key in inspector.get_foreign_keys(table_name)
        }
        for foreign_key in _expected_foreign_keys(table):
            if foreign_key not in actual_foreign_keys:
                discrepancies.append(
                    f"{table_name}: missing foreign key {foreign_key}"
                )

        actual_checks = {
            constraint.get("name")
            for constraint in inspector.get_check_constraints(table_name)
        }
        for constraint in table.constraints:
            if isinstance(constraint, CheckConstraint) and constraint.name not in actual_checks:
                discrepancies.append(
                    f"{table_name}: missing check constraint {constraint.name}"
                )

    return discrepancies


if __name__ == "__main__":
    errors = verify_schema()
    if errors:
        print("Schema verification failed:")
        print("\n".join(f"- {error}" for error in errors))
        raise SystemExit(1)

    print("Schema verification passed.")
