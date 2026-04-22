from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class Phase09SmokeTests(unittest.TestCase):
    def test_phase09_acceptance_smoke(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/run_phase09_acceptance.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_phase09_report_exists(self) -> None:
        self.assertTrue((ROOT / "docs" / "reports" / "phase-09.md").is_file())


if __name__ == "__main__":
    unittest.main()

