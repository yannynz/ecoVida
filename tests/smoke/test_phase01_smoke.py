from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class Phase01SmokeTests(unittest.TestCase):
    def test_documentation_validator_smoke(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/validate_docs.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_phase_reports_exist(self) -> None:
        for phase in ("phase-00.md", "phase-01.md"):
            self.assertTrue((ROOT / "docs" / "reports" / phase).is_file())


if __name__ == "__main__":
    unittest.main()
