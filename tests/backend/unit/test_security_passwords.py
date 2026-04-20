from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.security import hash_password, verify_password


class PasswordSecurityTests(unittest.TestCase):
    def test_hash_password_changes_plaintext(self) -> None:
        password_hash = hash_password("123456")
        self.assertNotEqual(password_hash, "123456")
        self.assertTrue(password_hash.startswith("pbkdf2_sha256$"))

    def test_verify_password_accepts_valid_secret(self) -> None:
        password_hash = hash_password("segredo-forte")
        self.assertTrue(verify_password("segredo-forte", password_hash))

    def test_verify_password_rejects_invalid_secret(self) -> None:
        password_hash = hash_password("segredo-forte")
        self.assertFalse(verify_password("segredo-errado", password_hash))


if __name__ == "__main__":
    unittest.main()
