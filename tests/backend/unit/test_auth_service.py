from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.config import load_auth_settings
from app.db.session import bootstrap_database, open_connection
from app.schemas.auth import LoginInput, RegisterInput
from app.services.auth_service import (
    AuthService,
    DuplicateEmailError,
    InvalidCredentialsError,
    InvalidRefreshTokenError,
)


class AuthServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory(prefix="ecovida-auth-service-")
        self.database_url = f"sqlite:///{Path(self.temp_dir.name) / 'auth-service.db'}"
        bootstrap_database(self.database_url)
        self.settings = load_auth_settings(
            {
                "DATABASE_URL": self.database_url,
                "SECRET_KEY": "auth-service-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "30",
                "REFRESH_TOKEN_TTL_DAYS": "7",
            }
        )
        self.auth_service = AuthService(settings=self.settings, database_url=self.database_url)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_register_user_creates_user_and_onboarding_row(self) -> None:
        user = self.auth_service.register_user(
            RegisterInput(
                full_name="Auth Service User",
                email="user@eco.local",
                password="123456",
            )
        )
        with open_connection(self.database_url) as connection:
            onboarding_row = connection.execute(
                "SELECT completed FROM user_onboarding WHERE user_id = ?",
                (user.id,),
            ).fetchone()
        self.assertEqual(user.email, "user@eco.local")
        self.assertIsNotNone(onboarding_row)
        self.assertEqual(onboarding_row["completed"], 0)

    def test_register_user_rejects_duplicate_email(self) -> None:
        payload = RegisterInput(
            full_name="Duplicado",
            email="duplicate@eco.local",
            password="123456",
        )
        self.auth_service.register_user(payload)
        with self.assertRaises(DuplicateEmailError):
            self.auth_service.register_user(payload)

    def test_login_user_rejects_invalid_password(self) -> None:
        self.auth_service.register_user(
            RegisterInput(
                full_name="Login User",
                email="login@eco.local",
                password="123456",
            )
        )
        with self.assertRaises(InvalidCredentialsError):
            self.auth_service.login_user(
                LoginInput(email="login@eco.local", password="senha-errada")
            )

    def test_refresh_rotates_token_and_logout_revokes_latest_token(self) -> None:
        self.auth_service.register_user(
            RegisterInput(
                full_name="Refresh User",
                email="refresh@eco.local",
                password="123456",
            )
        )
        session = self.auth_service.login_user(
            LoginInput(email="refresh@eco.local", password="123456")
        )
        refreshed_session = self.auth_service.refresh_session(session.refresh_token)

        self.assertNotEqual(refreshed_session.refresh_token, session.refresh_token)

        with self.assertRaises(InvalidRefreshTokenError):
            self.auth_service.refresh_session(session.refresh_token)

        self.auth_service.logout(refreshed_session.refresh_token)

        with self.assertRaises(InvalidRefreshTokenError):
            self.auth_service.refresh_session(refreshed_session.refresh_token)

    def test_get_current_user_returns_public_user(self) -> None:
        self.auth_service.register_user(
            RegisterInput(
                full_name="Current User",
                email="current@eco.local",
                password="123456",
            )
        )
        session = self.auth_service.login_user(
            LoginInput(email="current@eco.local", password="123456")
        )
        current_user = self.auth_service.get_current_user(session.access_token)
        self.assertEqual(current_user.email, "current@eco.local")
        self.assertEqual(current_user.display_name, "Current User")


if __name__ == "__main__":
    unittest.main()

