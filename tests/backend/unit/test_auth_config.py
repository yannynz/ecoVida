from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.config import (
    DEFAULT_ACCESS_TOKEN_TTL_MINUTES,
    DEFAULT_JWT_AUDIENCE,
    DEFAULT_JWT_ISSUER,
    load_auth_settings,
)


class AuthConfigTests(unittest.TestCase):
    def test_load_auth_settings_uses_defaults(self) -> None:
        settings = load_auth_settings({})
        self.assertEqual(settings.access_token_ttl_minutes, DEFAULT_ACCESS_TOKEN_TTL_MINUTES)
        self.assertEqual(settings.jwt_issuer, DEFAULT_JWT_ISSUER)
        self.assertEqual(settings.jwt_audience, DEFAULT_JWT_AUDIENCE)

    def test_load_auth_settings_respects_environment_overrides(self) -> None:
        settings = load_auth_settings(
            {
                "SECRET_KEY": "override-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "45",
                "REFRESH_TOKEN_TTL_DAYS": "14",
                "JWT_ISSUER": "issuer-x",
                "JWT_AUDIENCE": "audience-x",
                "DATABASE_URL": "sqlite:////tmp/auth-config.db",
            }
        )
        self.assertEqual(settings.secret_key, "override-secret")
        self.assertEqual(settings.access_token_ttl_minutes, 45)
        self.assertEqual(settings.refresh_token_ttl_days, 14)
        self.assertEqual(settings.jwt_issuer, "issuer-x")
        self.assertEqual(settings.jwt_audience, "audience-x")
        self.assertEqual(settings.database_url, "sqlite:////tmp/auth-config.db")


if __name__ == "__main__":
    unittest.main()

