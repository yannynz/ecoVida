from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ComposeBootSmokeTests(unittest.TestCase):
    def test_compose_config_boot_contract(self) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/run_phase09_acceptance.py"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        self.assertIn("gating de treino", result.stdout)


if __name__ == "__main__":
    unittest.main()
