from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class Phase07ReportsIntegrationTests(unittest.TestCase):
    def test_phase07_reports_validator_script(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/validate_phase07_reports.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
