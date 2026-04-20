from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.base import REQUIRED_TABLES, TABLE_COLUMNS, TABLE_DEFINITIONS


class DatabaseModelDefinitionTests(unittest.TestCase):
    def test_phase02_table_registry_is_complete(self) -> None:
        self.assertEqual(
            REQUIRED_TABLES,
            ("users", "refresh_tokens", "user_onboarding", "analyses", "reports"),
        )

    def test_all_tables_define_columns(self) -> None:
        for table in TABLE_DEFINITIONS:
            self.assertTrue(table.columns, msg=f"Tabela sem colunas: {table.name}")

    def test_reports_and_analyses_have_expected_foreign_keys(self) -> None:
        report_definition = next(table for table in TABLE_DEFINITIONS if table.name == "reports")
        analysis_definition = next(table for table in TABLE_DEFINITIONS if table.name == "analyses")
        self.assertIn(("analysis_id", "analyses.id"), report_definition.foreign_keys)
        self.assertIn(("user_id", "users.id"), analysis_definition.foreign_keys)

    def test_users_table_columns_align_with_product_expectations(self) -> None:
        self.assertEqual(
            TABLE_COLUMNS["users"],
            (
                "id",
                "email",
                "password_hash",
                "full_name",
                "created_at",
                "updated_at",
                "is_active",
            ),
        )


if __name__ == "__main__":
    unittest.main()
