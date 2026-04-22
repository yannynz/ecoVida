from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class Phase11SmokeTests(unittest.TestCase):
    def test_phase11_validator_smoke(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/validate_phase11_docs.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_phase11_report_exists(self) -> None:
        self.assertTrue((ROOT / "docs" / "reports" / "phase-11.md").is_file())


if __name__ == "__main__":
    unittest.main()
