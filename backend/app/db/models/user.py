from __future__ import annotations

from dataclasses import dataclass

from ..contracts import TableDefinition


@dataclass(frozen=True, slots=True)
class UserRecord:
    id: int | None
    email: str
    password_hash: str
    full_name: str | None = None
    is_active: bool = True
    created_at: str | None = None
    updated_at: str | None = None


USER_TABLE = TableDefinition(
    name="users",
    columns=(
        "id",
        "email",
        "password_hash",
        "full_name",
        "created_at",
        "updated_at",
        "is_active",
    ),
    unique_columns=("email",),
)
