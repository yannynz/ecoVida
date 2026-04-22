from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class Phase10QualityGateIntegrationTests(unittest.TestCase):
    def test_phase10_validator_script(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/validate_phase10_test_gate.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("OK: fase 10 validada estruturalmente com sucesso.", result.stdout)

    def test_phase10_acceptance_script(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/run_phase10_acceptance.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("OK: aceite da fase 10 validado com sucesso.", result.stdout)


if __name__ == "__main__":
    unittest.main()

