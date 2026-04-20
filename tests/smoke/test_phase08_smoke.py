from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class Phase08SmokeTests(unittest.TestCase):
    def test_phase08_acceptance_smoke(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/run_phase08_acceptance.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_phase08_report_exists(self) -> None:
        self.assertTrue((ROOT / "docs" / "reports" / "phase-08.md").is_file())


if __name__ == "__main__":
    unittest.main()
