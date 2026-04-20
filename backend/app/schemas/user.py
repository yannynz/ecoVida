from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserProfile:
    id: int
    email: str
    full_name: str | None
    is_active: bool

    @property
    def display_name(self) -> str:
        return self.full_name or self.email


@dataclass(frozen=True, slots=True)
class UpdateProfileInput:
    full_name: str
