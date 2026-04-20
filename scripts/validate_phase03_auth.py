#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.api.deps import extract_bearer_token, get_current_user_from_header
from app.api.routes.auth import serialize_auth_session, serialize_register_response
from app.core.config import load_auth_settings
from app.db.session import bootstrap_database, open_connection
from app.schemas.auth import LoginInput, RegisterInput
from app.services.auth_service import (
    AuthService,
    DuplicateEmailError,
    InvalidCredentialsError,
)


def validate_phase03_auth() -> list[str]:
    errors: list[str] = []
    main_source = (ROOT / "backend" / "app" / "main.py").read_text(encoding="utf-8")

    for route_path in (
        "/auth/register",
        "/auth/login",
        "/auth/refresh",
        "/auth/logout",
        "/auth/me",
    ):
        if route_path not in main_source:
            errors.append(f"Rota ausente em backend/app/main.py: {route_path}")

    with tempfile.TemporaryDirectory(prefix="ecovida-phase03-") as temp_dir:
        database_url = f"sqlite:///{Path(temp_dir) / 'phase03.db'}"
        bootstrap_database(database_url)

        settings = load_auth_settings(
            {
                "DATABASE_URL": database_url,
                "SECRET_KEY": "phase03-validation-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "30",
                "REFRESH_TOKEN_TTL_DAYS": "7",
            }
        )
        auth_service = AuthService(settings=settings, database_url=database_url)

        user = auth_service.register_user(
            RegisterInput(
                full_name="Phase 03 Validator",
                email="validator@ecovida.local",
                password="123456",
            )
        )
        serialized_register = serialize_register_response(user)
        if serialized_register["usuario"]["email"] != "validator@ecovida.local":
            errors.append("Serializacao de cadastro retornou email incorreto.")

        try:
            auth_service.register_user(
                RegisterInput(
                    full_name="Duplicado",
                    email="validator@ecovida.local",
                    password="123456",
                )
            )
            errors.append("Cadastro duplicado deveria falhar.")
        except DuplicateEmailError:
            pass

        try:
            auth_service.login_user(LoginInput(email="validator@ecovida.local", password="senha-errada"))
            errors.append("Login invalido deveria falhar.")
        except InvalidCredentialsError:
            pass

        session = auth_service.login_user(
            LoginInput(email="validator@ecovida.local", password="123456")
        )
        serialized_session = serialize_auth_session(session, "Login OK")
        if serialized_session["token_type"] != "bearer":
            errors.append("Token type inesperado na serializacao da sessao.")

        current_user = get_current_user_from_header(
            auth_service,
            f"Bearer {extract_bearer_token(f'Bearer {session.access_token}')}",
        )
        if current_user.email != "validator@ecovida.local":
            errors.append("Falha ao resolver usuario atual a partir do token.")

        with open_connection(database_url) as connection:
            token_row = connection.execute(
                "SELECT token_hash FROM refresh_tokens WHERE user_id = ? ORDER BY id DESC LIMIT 1",
                (current_user.id,),
            ).fetchone()
            if not token_row:
                errors.append("Refresh token nao foi persistido.")
            elif token_row["token_hash"] == session.refresh_token:
                errors.append("Refresh token foi persistido sem hash.")

    return errors


def main() -> int:
    errors = validate_phase03_auth()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: autenticacao da fase 3 validada com sucesso.")
    print("- rotas de auth presentes no backend")
    print("- cadastro com unicidade validado")
    print("- login valido/invalido validado")
    print("- bearer token e refresh token validados")
    return 0


if __name__ == "__main__":
    sys.exit(main())

