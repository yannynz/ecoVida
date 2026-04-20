from __future__ import annotations

try:
    from ...schemas.auth import AuthSession, PublicUser
except ImportError:
    from schemas.auth import AuthSession, PublicUser


def serialize_user(user: PublicUser) -> dict[str, object]:
    return {
        "id": user.id,
        "nome": user.display_name,
        "email": user.email,
        "ativo": user.is_active,
    }


def serialize_auth_session(session: AuthSession, message: str) -> dict[str, object]:
    return {
        "mensagem": message,
        "usuario": serialize_user(session.user),
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
        "token_type": session.token_type,
        "expires_in": session.expires_in,
        "refresh_expires_in": session.refresh_expires_in,
    }


def serialize_register_response(user: PublicUser) -> dict[str, object]:
    return {
        "mensagem": "Usuario cadastrado com sucesso",
        "usuario": serialize_user(user),
    }


def serialize_me_response(user: PublicUser) -> dict[str, object]:
    return {
        "usuario": serialize_user(user),
    }


def serialize_logout_response() -> dict[str, str]:
    return {"mensagem": "Logout OK"}
