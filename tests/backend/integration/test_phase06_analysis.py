from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class Phase06AnalysisIntegrationTests(unittest.TestCase):
    def test_phase06_analysis_validator_script(self) -> None:
        result = subprocess.run(
            ["python3", "scripts/validate_phase06_analysis.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
