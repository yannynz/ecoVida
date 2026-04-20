#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.base import REQUIRED_TABLES, TABLE_COLUMNS
from app.db.session import (
    MIGRATION_TABLE,
    applied_migrations,
    bootstrap_database,
    list_tables,
    open_connection,
    table_columns,
)
INITIAL_MIGRATION = "0001_initial_schema.sql"


def validate_phase02_database() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase02-") as temp_dir:
        database_path = Path(temp_dir) / "phase02.db"
        database_url = f"sqlite:///{database_path}"
        bootstrap_database(database_url)

        with open_connection(database_url) as connection:
            existing_tables = set(list_tables(connection))
            expected_tables = set(REQUIRED_TABLES) | {MIGRATION_TABLE}

            missing_tables = sorted(expected_tables - existing_tables)
            if missing_tables:
                errors.append(f"Tabelas ausentes apos migracao: {', '.join(missing_tables)}")

            for table_name, columns in TABLE_COLUMNS.items():
                existing_columns = set(table_columns(connection, table_name))
                missing_columns = [column for column in columns if column not in existing_columns]
                if missing_columns:
                    errors.append(
                        f"Colunas ausentes em {table_name}: {', '.join(missing_columns)}"
                    )

            migrations = applied_migrations(connection)
            if INITIAL_MIGRATION not in migrations:
                errors.append(f"Migracao inicial nao aplicada: {INITIAL_MIGRATION}")

    return errors


def main() -> int:
    errors = validate_phase02_database()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: schema da fase 2 validado com sucesso.")
    for table_name in REQUIRED_TABLES:
        print(f"- {table_name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
