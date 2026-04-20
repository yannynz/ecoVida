from __future__ import annotations

from dataclasses import dataclass

from ..contracts import TableDefinition


@dataclass(frozen=True, slots=True)
class UserOnboardingRecord:
    user_id: int
    completed: bool = False
    completed_at: str | None = None
    version: str = "v1"


USER_ONBOARDING_TABLE = TableDefinition(
    name="user_onboarding",
    columns=(
        "user_id",
        "completed",
        "completed_at",
        "version",
    ),
    foreign_keys=(("user_id", "users.id"),),
)
