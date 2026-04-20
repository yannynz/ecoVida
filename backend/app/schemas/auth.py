from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RegisterInput:
    full_name: str
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class LoginInput:
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class RefreshInput:
    refresh_token: str


@dataclass(frozen=True, slots=True)
class LogoutInput:
    refresh_token: str


@dataclass(frozen=True, slots=True)
class PublicUser:
    id: int
    email: str
    full_name: str | None
    is_active: bool

    @property
    def display_name(self) -> str:
        return self.full_name or self.email


@dataclass(frozen=True, slots=True)
class AuthSession:
    user: PublicUser
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    refresh_expires_in: int

