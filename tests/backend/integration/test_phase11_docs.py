from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class Phase11DocsIntegrationTests(unittest.TestCase):
    def test_phase11_validator_script(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/validate_phase11_docs.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("OK: fase 11 validada estruturalmente com sucesso.", result.stdout)

    def test_phase11_acceptance_script(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/run_phase11_acceptance.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("OK: aceite da fase 11 validado com sucesso.", result.stdout)


if __name__ == "__main__":
    unittest.main()
