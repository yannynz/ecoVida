from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone


class TokenValidationError(ValueError):
    pass


PBKDF2_ITERATIONS = 240_000
ALGORITHM = "pbkdf2_sha256"
JWT_ALGORITHM = "HS256"


def hash_password(password: str, *, iterations: int = PBKDF2_ITERATIONS) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    encoded_salt = base64.b64encode(salt).decode("ascii")
    encoded_digest = base64.b64encode(digest).decode("ascii")
    return f"{ALGORITHM}${iterations}${encoded_salt}${encoded_digest}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        algorithm, iterations_text, encoded_salt, encoded_digest = password_hash.split("$", 3)
        if algorithm != ALGORITHM:
            return False
        iterations = int(iterations_text)
        salt = base64.b64decode(encoded_salt.encode("ascii"))
        expected_digest = base64.b64decode(encoded_digest.encode("ascii"))
    except (ValueError, TypeError):
        return False

    provided_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        iterations,
    )
    return hmac.compare_digest(provided_digest, expected_digest)


def hash_refresh_token(refresh_token: str) -> str:
    return hashlib.sha256(refresh_token.encode("utf-8")).hexdigest()


def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode("ascii"))


def _json_bytes(payload: dict[str, object]) -> bytes:
    return json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")


def create_access_token(
    *,
    secret_key: str,
    subject: str,
    user_id: int,
    issuer: str,
    audience: str,
    expires_in_seconds: int,
    now: datetime | None = None,
) -> tuple[str, int]:
    current_time = now or utc_now()
    expires_at = current_time + timedelta(seconds=expires_in_seconds)

    header = {"alg": JWT_ALGORITHM, "typ": "JWT"}
    payload = {
        "sub": subject,
        "user_id": user_id,
        "type": "access",
        "iat": int(current_time.timestamp()),
        "exp": int(expires_at.timestamp()),
        "iss": issuer,
        "aud": audience,
        "jti": secrets.token_hex(8),
    }

    encoded_header = _b64url_encode(_json_bytes(header))
    encoded_payload = _b64url_encode(_json_bytes(payload))
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = hmac.new(secret_key.encode("utf-8"), signing_input, hashlib.sha256).digest()
    encoded_signature = _b64url_encode(signature)
    return f"{encoded_header}.{encoded_payload}.{encoded_signature}", int(expires_at.timestamp())


def decode_access_token(
    token: str,
    *,
    secret_key: str,
    issuer: str,
    audience: str,
    now: datetime | None = None,
) -> dict[str, object]:
    parts = token.split(".")
    if len(parts) != 3:
        raise TokenValidationError("Token malformado.")

    encoded_header, encoded_payload, encoded_signature = parts
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    expected_signature = hmac.new(
        secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()

    try:
        provided_signature = _b64url_decode(encoded_signature)
        header = json.loads(_b64url_decode(encoded_header))
        payload = json.loads(_b64url_decode(encoded_payload))
    except (ValueError, TypeError, json.JSONDecodeError) as exc:
        raise TokenValidationError("Token invalido.") from exc

    if header.get("alg") != JWT_ALGORITHM:
        raise TokenValidationError("Algoritmo JWT invalido.")
    if not hmac.compare_digest(provided_signature, expected_signature):
        raise TokenValidationError("Assinatura JWT invalida.")
    if payload.get("type") != "access":
        raise TokenValidationError("Tipo de token invalido.")
    if payload.get("iss") != issuer:
        raise TokenValidationError("Issuer invalido.")
    if payload.get("aud") != audience:
        raise TokenValidationError("Audience invalida.")

    current_timestamp = int((now or utc_now()).timestamp())
    try:
        expires_at = int(payload["exp"])
        user_id = int(payload["user_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise TokenValidationError("Claims obrigatorias ausentes.") from exc

    if expires_at <= current_timestamp:
        raise TokenValidationError("Token expirado.")
    if not payload.get("sub"):
        raise TokenValidationError("Subject ausente.")

    payload["user_id"] = user_id
    payload["exp"] = expires_at
    return payload
