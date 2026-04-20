from __future__ import annotations

import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]


class FrontendAuthSessionNodeTests(unittest.TestCase):
    def test_auth_session_node_suite(self) -> None:
        result = subprocess.run(
            ["node", "--test", "tests/frontend/unit/auth-session.test.mjs", "tests/frontend/unit/labels.test.mjs"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
