from __future__ import annotations

try:
    from ..schemas.auth import PublicUser
    from ..services.auth_service import AuthService
except ImportError:
    from schemas.auth import PublicUser
    from services.auth_service import AuthService


class AuthorizationError(ValueError):
    pass


def extract_bearer_token(authorization_header: str | None) -> str:
    if not authorization_header:
        raise AuthorizationError("Cabecalho Authorization ausente.")

    scheme, _, token = authorization_header.partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise AuthorizationError("Cabecalho Authorization invalido.")

    return token.strip()


def get_current_user_from_header(
    auth_service: AuthService,
    authorization_header: str | None,
) -> PublicUser:
    return auth_service.get_current_user(extract_bearer_token(authorization_header))
