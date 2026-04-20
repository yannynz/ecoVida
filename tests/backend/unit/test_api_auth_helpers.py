from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.api.deps import AuthorizationError, extract_bearer_token
from app.api.routes.auth import serialize_auth_session
from app.schemas.auth import AuthSession, PublicUser


class ApiAuthHelperTests(unittest.TestCase):
    def test_extract_bearer_token_accepts_valid_header(self) -> None:
        self.assertEqual(extract_bearer_token("Bearer abc.def"), "abc.def")

    def test_extract_bearer_token_rejects_invalid_header(self) -> None:
        with self.assertRaises(AuthorizationError):
            extract_bearer_token("Token abc.def")

    def test_serialize_auth_session_contains_expected_contract(self) -> None:
        session = AuthSession(
            user=PublicUser(id=1, email="user@eco.local", full_name="Eco User", is_active=True),
            access_token="access-token",
            refresh_token="refresh-token",
            token_type="bearer",
            expires_in=1800,
            refresh_expires_in=604800,
        )
        payload = serialize_auth_session(session, "Login OK")
        self.assertEqual(payload["mensagem"], "Login OK")
        self.assertEqual(payload["usuario"]["nome"], "Eco User")
        self.assertEqual(payload["access_token"], "access-token")
        self.assertEqual(payload["refresh_token"], "refresh-token")


if __name__ == "__main__":
    unittest.main()

