from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.security import (
    TokenValidationError,
    create_access_token,
    decode_access_token,
    hash_refresh_token,
)


class SecurityTokenTests(unittest.TestCase):
    def test_create_and_decode_access_token_round_trip(self) -> None:
        token, _ = create_access_token(
            secret_key="unit-test-secret",
            subject="user@eco.local",
            user_id=7,
            issuer="ecoVida",
            audience="ecovida-users",
            expires_in_seconds=1800,
        )
        payload = decode_access_token(
            token,
            secret_key="unit-test-secret",
            issuer="ecoVida",
            audience="ecovida-users",
        )
        self.assertEqual(payload["sub"], "user@eco.local")
        self.assertEqual(payload["user_id"], 7)
        self.assertEqual(payload["type"], "access")

    def test_decode_access_token_rejects_tampered_token(self) -> None:
        token, _ = create_access_token(
            secret_key="unit-test-secret",
            subject="user@eco.local",
            user_id=7,
            issuer="ecoVida",
            audience="ecovida-users",
            expires_in_seconds=1800,
        )
        encoded_header, encoded_payload, encoded_signature = token.split(".")
        tampered_payload = encoded_payload[:-1] + ("a" if encoded_payload[-1] != "a" else "b")
        tampered = ".".join((encoded_header, tampered_payload, encoded_signature))
        with self.assertRaises(TokenValidationError):
            decode_access_token(
                tampered,
                secret_key="unit-test-secret",
                issuer="ecoVida",
                audience="ecovida-users",
            )

    def test_hash_refresh_token_is_deterministic(self) -> None:
        token_hash = hash_refresh_token("refresh-token-x")
        self.assertEqual(token_hash, hash_refresh_token("refresh-token-x"))
        self.assertNotEqual(token_hash, hash_refresh_token("refresh-token-y"))


if __name__ == "__main__":
    unittest.main()
