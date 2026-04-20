from __future__ import annotations

from datetime import datetime, timezone

try:
    from ..db.session import open_connection
    from ..schemas.onboarding import CompleteOnboardingInput, UserOnboardingState
    from ..schemas.user import UpdateProfileInput, UserProfile
except ImportError:
    from db.session import open_connection
    from schemas.onboarding import CompleteOnboardingInput, UserOnboardingState
    from schemas.user import UpdateProfileInput, UserProfile


class OnboardingServiceError(Exception):
    pass


class UserProfileNotFoundError(OnboardingServiceError):
    pass


class InvalidProfileError(OnboardingServiceError):
    pass


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class OnboardingService:
    def __init__(self, *, database_url: str) -> None:
        self.database_url = database_url

    def get_profile(self, user_id: int) -> UserProfile:
        with open_connection(self.database_url) as connection:
            row = connection.execute(
                """
                SELECT id, email, full_name, is_active
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()

        if not row:
            raise UserProfileNotFoundError("Usuario nao encontrado.")

        return UserProfile(
            id=int(row["id"]),
            email=row["email"],
            full_name=row["full_name"],
            is_active=bool(row["is_active"]),
        )

    def update_profile(self, user_id: int, data: UpdateProfileInput) -> UserProfile:
        full_name = data.full_name.strip()
        if not full_name:
            raise InvalidProfileError("Nome nao pode ficar vazio.")

        with open_connection(self.database_url) as connection:
            cursor = connection.execute(
                """
                UPDATE users
                SET full_name = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (full_name, user_id),
            )
            connection.commit()

        if cursor.rowcount == 0:
            raise UserProfileNotFoundError("Usuario nao encontrado.")

        return self.get_profile(user_id)

    def get_onboarding_state(self, user_id: int) -> UserOnboardingState:
        with open_connection(self.database_url) as connection:
            self._ensure_onboarding_row(connection, user_id)
            row = connection.execute(
                """
                SELECT user_id, completed, completed_at, version
                FROM user_onboarding
                WHERE user_id = ?
                """,
                (user_id,),
            ).fetchone()

        if not row:
            raise UserProfileNotFoundError("Estado de onboarding nao encontrado.")

        return UserOnboardingState(
            user_id=int(row["user_id"]),
            completed=bool(row["completed"]),
            completed_at=row["completed_at"],
            version=row["version"],
        )

    def complete_onboarding(
        self,
        user_id: int,
        data: CompleteOnboardingInput | None = None,
    ) -> UserOnboardingState:
        payload = data or CompleteOnboardingInput()
        completed_at = _utc_now_iso()

        with open_connection(self.database_url) as connection:
            self._ensure_onboarding_row(connection, user_id)
            connection.execute(
                """
                UPDATE user_onboarding
                SET completed = 1,
                    completed_at = ?,
                    version = ?
                WHERE user_id = ?
                """,
                (completed_at, payload.version, user_id),
            )
            connection.commit()

        return self.get_onboarding_state(user_id)

    def _ensure_onboarding_row(self, connection, user_id: int) -> None:
        user_row = connection.execute(
            "SELECT id FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        if not user_row:
            raise UserProfileNotFoundError("Usuario nao encontrado.")

        connection.execute(
            """
            INSERT OR IGNORE INTO user_onboarding (user_id, completed, version)
            VALUES (?, 0, 'v1')
            """,
            (user_id,),
        )
        connection.commit()
