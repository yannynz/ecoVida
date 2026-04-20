from __future__ import annotations

from dataclasses import dataclass
import os

try:
    from ..db.session import resolve_database_url
except ImportError:
    from db.session import resolve_database_url


DEFAULT_SECRET_KEY = "ecovida-dev-secret-key-phase03-please-override"
DEFAULT_JWT_ISSUER = "ecoVida"
DEFAULT_JWT_AUDIENCE = "ecovida-users"
DEFAULT_ACCESS_TOKEN_TTL_MINUTES = 30
DEFAULT_REFRESH_TOKEN_TTL_DAYS = 7


@dataclass(frozen=True, slots=True)
class AuthSettings:
    secret_key: str
    access_token_ttl_minutes: int
    refresh_token_ttl_days: int
    jwt_issuer: str
    jwt_audience: str
    database_url: str

    @property
    def access_token_ttl_seconds(self) -> int:
        return self.access_token_ttl_minutes * 60

    @property
    def refresh_token_ttl_seconds(self) -> int:
        return self.refresh_token_ttl_days * 24 * 60 * 60


def load_auth_settings(env: dict[str, str] | None = None) -> AuthSettings:
    source = os.environ if env is None else env

    return AuthSettings(
        secret_key=source.get("SECRET_KEY", DEFAULT_SECRET_KEY),
        access_token_ttl_minutes=int(
            source.get("ACCESS_TOKEN_TTL_MINUTES", str(DEFAULT_ACCESS_TOKEN_TTL_MINUTES))
        ),
        refresh_token_ttl_days=int(
            source.get("REFRESH_TOKEN_TTL_DAYS", str(DEFAULT_REFRESH_TOKEN_TTL_DAYS))
        ),
        jwt_issuer=source.get("JWT_ISSUER", DEFAULT_JWT_ISSUER),
        jwt_audience=source.get("JWT_AUDIENCE", DEFAULT_JWT_AUDIENCE),
        database_url=resolve_database_url(source),
    )
