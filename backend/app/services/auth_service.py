from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone
import sqlite3

try:
    from ..core.config import AuthSettings, load_auth_settings
    from ..core.security import (
        TokenValidationError,
        create_access_token,
        decode_access_token,
        generate_refresh_token,
        hash_password,
        hash_refresh_token,
        utc_now,
        verify_password,
    )
    from ..db.session import open_connection
    from ..schemas.auth import AuthSession, LoginInput, PublicUser, RegisterInput
except ImportError:
    from core.config import AuthSettings, load_auth_settings
    from core.security import (
        TokenValidationError,
        create_access_token,
        decode_access_token,
        generate_refresh_token,
        hash_password,
        hash_refresh_token,
        utc_now,
        verify_password,
    )
    from db.session import open_connection
    from schemas.auth import AuthSession, LoginInput, PublicUser, RegisterInput


class AuthServiceError(Exception):
    pass


class DuplicateEmailError(AuthServiceError):
    pass


class InvalidCredentialsError(AuthServiceError):
    pass


class InvalidRefreshTokenError(AuthServiceError):
    pass


class InvalidAccessTokenError(AuthServiceError):
    pass


def _normalize_email(email: str) -> str:
    return email.strip().lower()


def _normalize_name(full_name: str) -> str | None:
    cleaned = full_name.strip()
    return cleaned or None


def _isoformat_utc(value: datetime) -> str:
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _parse_utc(value: str) -> datetime:
    normalized = value.replace("Z", "+00:00")
    return datetime.fromisoformat(normalized).astimezone(timezone.utc)


class AuthService:
    def __init__(
        self,
        *,
        settings: AuthSettings | None = None,
        database_url: str | None = None,
    ) -> None:
        base_settings = settings or load_auth_settings()
        self.settings = replace(
            base_settings,
            database_url=database_url or base_settings.database_url,
        )
        self.database_url = self.settings.database_url

    def register_user(self, data: RegisterInput) -> PublicUser:
        email = _normalize_email(data.email)
        full_name = _normalize_name(data.full_name)
        password_hash = hash_password(data.password)

        try:
            with open_connection(self.database_url) as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO users (email, password_hash, full_name, is_active)
                    VALUES (?, ?, ?, 1)
                    """,
                    (email, password_hash, full_name),
                )
                user_id = cursor.lastrowid
                connection.execute(
                    """
                    INSERT OR IGNORE INTO user_onboarding (user_id, completed, version)
                    VALUES (?, 0, 'v1')
                    """,
                    (user_id,),
                )
                connection.commit()
                user_row = connection.execute(
                    """
                    SELECT id, email, full_name, is_active
                    FROM users
                    WHERE id = ?
                    """,
                    (user_id,),
                ).fetchone()
        except sqlite3.IntegrityError as exc:
            raise DuplicateEmailError("Email ja cadastrado.") from exc

        if not user_row:
            raise AuthServiceError("Falha ao recuperar usuario recem-criado.")
        return self._public_user(user_row)

    def login_user(self, data: LoginInput) -> AuthSession:
        user_row = self._load_user_by_email(data.email)
        if not user_row or not verify_password(data.password, user_row["password_hash"]):
            raise InvalidCredentialsError("Credenciais invalidas.")
        if not bool(user_row["is_active"]):
            raise InvalidCredentialsError("Usuario inativo.")

        user = self._public_user(user_row)
        return self._create_session_for_user(user)

    def refresh_session(self, refresh_token: str) -> AuthSession:
        token_hash = hash_refresh_token(refresh_token)
        current_time = utc_now()

        with open_connection(self.database_url) as connection:
            token_row = connection.execute(
                """
                SELECT
                    rt.id,
                    rt.user_id,
                    rt.expires_at,
                    rt.revoked_at,
                    u.email,
                    u.full_name,
                    u.is_active
                FROM refresh_tokens rt
                JOIN users u ON u.id = rt.user_id
                WHERE rt.token_hash = ?
                """,
                (token_hash,),
            ).fetchone()

            if not token_row:
                raise InvalidRefreshTokenError("Refresh token invalido.")
            if token_row["revoked_at"]:
                raise InvalidRefreshTokenError("Refresh token revogado.")
            if _parse_utc(token_row["expires_at"]) <= current_time:
                raise InvalidRefreshTokenError("Refresh token expirado.")
            if not bool(token_row["is_active"]):
                raise InvalidRefreshTokenError("Usuario inativo.")

            connection.execute(
                """
                UPDATE refresh_tokens
                SET revoked_at = ?
                WHERE id = ?
                """,
                (_isoformat_utc(current_time), token_row["id"]),
            )
            connection.commit()

        user = PublicUser(
            id=int(token_row["user_id"]),
            email=token_row["email"],
            full_name=token_row["full_name"],
            is_active=bool(token_row["is_active"]),
        )
        return self._create_session_for_user(user)

    def logout(self, refresh_token: str) -> None:
        token_hash = hash_refresh_token(refresh_token)
        revoked_at = _isoformat_utc(utc_now())

        with open_connection(self.database_url) as connection:
            cursor = connection.execute(
                """
                UPDATE refresh_tokens
                SET revoked_at = ?
                WHERE token_hash = ?
                  AND revoked_at IS NULL
                """,
                (revoked_at, token_hash),
            )
            connection.commit()

        if cursor.rowcount == 0:
            raise InvalidRefreshTokenError("Refresh token invalido ou ja revogado.")

    def get_current_user(self, access_token: str) -> PublicUser:
        try:
            payload = decode_access_token(
                access_token,
                secret_key=self.settings.secret_key,
                issuer=self.settings.jwt_issuer,
                audience=self.settings.jwt_audience,
            )
        except TokenValidationError as exc:
            raise InvalidAccessTokenError(str(exc)) from exc

        with open_connection(self.database_url) as connection:
            user_row = connection.execute(
                """
                SELECT id, email, full_name, is_active
                FROM users
                WHERE id = ? AND is_active = 1
                """,
                (payload["user_id"],),
            ).fetchone()

        if not user_row:
            raise InvalidAccessTokenError("Usuario do token nao encontrado.")
        return self._public_user(user_row)

    def _load_user_by_email(self, email: str):
        normalized_email = _normalize_email(email)
        with open_connection(self.database_url) as connection:
            return connection.execute(
                """
                SELECT id, email, full_name, password_hash, is_active
                FROM users
                WHERE email = ?
                """,
                (normalized_email,),
            ).fetchone()

    def _create_session_for_user(self, user: PublicUser) -> AuthSession:
        access_token, _ = create_access_token(
            secret_key=self.settings.secret_key,
            subject=user.email,
            user_id=user.id,
            issuer=self.settings.jwt_issuer,
            audience=self.settings.jwt_audience,
            expires_in_seconds=self.settings.access_token_ttl_seconds,
        )
        refresh_token = generate_refresh_token()
        refresh_expires_at = utc_now() + timedelta(seconds=self.settings.refresh_token_ttl_seconds)

        with open_connection(self.database_url) as connection:
            connection.execute(
                """
                INSERT INTO refresh_tokens (user_id, token_hash, expires_at)
                VALUES (?, ?, ?)
                """,
                (
                    user.id,
                    hash_refresh_token(refresh_token),
                    _isoformat_utc(refresh_expires_at),
                ),
            )
            connection.commit()

        return AuthSession(
            user=user,
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=self.settings.access_token_ttl_seconds,
            refresh_expires_in=self.settings.refresh_token_ttl_seconds,
        )

    def _public_user(self, row) -> PublicUser:
        return PublicUser(
            id=int(row["id"]),
            email=row["email"],
            full_name=row["full_name"],
            is_active=bool(row["is_active"]),
        )
