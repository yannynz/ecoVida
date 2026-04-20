from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.session import (
    default_database_url,
    migration_files,
    parse_database_url,
    resolve_database_url,
    sqlite_path_from_url,
)


class DatabaseSessionTests(unittest.TestCase):
    def test_default_database_url_points_to_storage(self) -> None:
        self.assertTrue(default_database_url().endswith("/storage/ecovida.db"))

    def test_resolve_database_url_prefers_environment(self) -> None:
        url = resolve_database_url({"DATABASE_URL": "sqlite:////tmp/custom.db"})
        self.assertEqual(url, "sqlite:////tmp/custom.db")

    def test_parse_database_url_supports_sqlite_and_postgresql(self) -> None:
        sqlite_settings = parse_database_url("sqlite:////tmp/test.db")
        postgres_settings = parse_database_url("postgresql+psycopg://eco:eco@db:5432/ecovida")
        self.assertEqual((sqlite_settings.dialect, sqlite_settings.driver), ("sqlite", "sqlite3"))
        self.assertEqual((postgres_settings.dialect, postgres_settings.driver), ("postgresql", "psycopg"))

    def test_sqlite_path_from_url_returns_real_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            database_url = f"sqlite:///{Path(temp_dir) / 'phase02.db'}"
            self.assertTrue(str(sqlite_path_from_url(database_url)).endswith("phase02.db"))

    def test_initial_migration_exists(self) -> None:
        migration_names = [path.name for path in migration_files()]
        self.assertIn("0001_initial_schema.sql", migration_names)


if __name__ == "__main__":
    unittest.main()
