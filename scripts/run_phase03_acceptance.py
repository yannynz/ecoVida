#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.api.deps import AuthorizationError, get_current_user_from_header
from app.core.config import load_auth_settings
from app.db.session import bootstrap_database
from app.schemas.auth import LoginInput, RegisterInput
from app.services.auth_service import (
    AuthService,
    InvalidAccessTokenError,
    InvalidRefreshTokenError,
)


def run_phase03_acceptance() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase03-acceptance-") as temp_dir:
        database_url = f"sqlite:///{Path(temp_dir) / 'phase03-acceptance.db'}"
        bootstrap_database(database_url)

        settings = load_auth_settings(
            {
                "DATABASE_URL": database_url,
                "SECRET_KEY": "phase03-acceptance-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "30",
                "REFRESH_TOKEN_TTL_DAYS": "7",
            }
        )
        auth_service = AuthService(settings=settings, database_url=database_url)

        auth_service.register_user(
            RegisterInput(
                full_name="Acceptance User",
                email="acceptance@ecovida.local",
                password="123456",
            )
        )

        session = auth_service.login_user(
            LoginInput(email="acceptance@ecovida.local", password="123456")
        )
        current_user = get_current_user_from_header(
            auth_service,
            f"Bearer {session.access_token}",
        )
        if current_user.email != "acceptance@ecovida.local":
            errors.append("Falha ao carregar usuario autenticado via access token.")

        refreshed_session = auth_service.refresh_session(session.refresh_token)
        if refreshed_session.refresh_token == session.refresh_token:
            errors.append("Refresh token deveria ser rotacionado.")

        try:
            auth_service.refresh_session(session.refresh_token)
            errors.append("Refresh token antigo deveria ter sido revogado.")
        except InvalidRefreshTokenError:
            pass

        auth_service.logout(refreshed_session.refresh_token)

        try:
            auth_service.refresh_session(refreshed_session.refresh_token)
            errors.append("Refresh token revogado no logout nao deveria ser aceito.")
        except InvalidRefreshTokenError:
            pass

        try:
            get_current_user_from_header(auth_service, None)
            errors.append("Acesso sem Authorization deveria falhar.")
        except AuthorizationError:
            pass

        try:
            get_current_user_from_header(auth_service, "Bearer token-invalido")
            errors.append("Access token invalido deveria falhar.")
        except InvalidAccessTokenError:
            pass

    return errors


def main() -> int:
    errors = run_phase03_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 3 validado com sucesso.")
    print("- registro e login confirmados")
    print("- acesso autenticado via /auth/me confirmado")
    print("- refresh token rotacionado e revogado corretamente")
    print("- acesso sem token negado")
    return 0


if __name__ == "__main__":
    sys.exit(main())

