from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.base import REQUIRED_TABLES
from app.db.session import bootstrap_database, list_tables, open_connection


class Phase02DatabaseIntegrationTests(unittest.TestCase):
    def test_phase02_database_validator_script(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/validate_phase02_database.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_bootstrap_database_creates_required_tables(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ecovida-phase02-int-") as temp_dir:
            database_url = f"sqlite:///{Path(temp_dir) / 'integration.db'}"
            bootstrap_database(database_url)

            with open_connection(database_url) as connection:
                tables = set(list_tables(connection))

            for table_name in REQUIRED_TABLES:
                self.assertIn(table_name, tables)


if __name__ == "__main__":
    unittest.main()
