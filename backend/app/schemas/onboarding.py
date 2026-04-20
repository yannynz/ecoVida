from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserOnboardingState:
    user_id: int
    completed: bool
    completed_at: str | None
    version: str

    @property
    def should_show(self) -> bool:
        return not self.completed


@dataclass(frozen=True, slots=True)
class CompleteOnboardingInput:
    version: str = "v1"
