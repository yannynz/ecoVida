from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class PhaseValidatorIntegrationTests(unittest.TestCase):
    def run_script(self, script: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["python3", script],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dataset_validator_script(self) -> None:
        result = self.run_script("scripts/validate_dataset_contract.py")
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)

    def test_structure_validator_script(self) -> None:
        result = self.run_script("scripts/validate_repo_structure.py")
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
