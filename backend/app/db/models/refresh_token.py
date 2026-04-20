from __future__ import annotations

from dataclasses import dataclass

from ..contracts import TableDefinition


@dataclass(frozen=True, slots=True)
class RefreshTokenRecord:
    id: int | None
    user_id: int
    token_hash: str
    expires_at: str
    revoked_at: str | None = None
    created_at: str | None = None


REFRESH_TOKEN_TABLE = TableDefinition(
    name="refresh_tokens",
    columns=(
        "id",
        "user_id",
        "token_hash",
        "expires_at",
        "revoked_at",
        "created_at",
    ),
    unique_columns=("token_hash",),
    foreign_keys=(("user_id", "users.id"),),
)
