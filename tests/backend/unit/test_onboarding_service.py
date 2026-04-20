from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.session import bootstrap_database, open_connection
from app.schemas.auth import RegisterInput
from app.schemas.onboarding import CompleteOnboardingInput
from app.schemas.user import UpdateProfileInput
from app.services.auth_service import AuthService
from app.services.onboarding_service import InvalidProfileError, OnboardingService


class OnboardingServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory(prefix="ecovida-onboarding-unit-")
        database_path = Path(self._temp_dir.name) / "phase04.db"
        self.database_url = f"sqlite:///{database_path}"
        bootstrap_database(self.database_url)

        auth_service = AuthService(database_url=self.database_url)
        self.user = auth_service.register_user(
            RegisterInput(
                full_name="Eco Tester",
                email="tester@ecovida.local",
                password="123456",
            )
        )
        self.service = OnboardingService(database_url=self.database_url)

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def test_get_profile_returns_registered_user(self) -> None:
        profile = self.service.get_profile(self.user.id)
        self.assertEqual(profile.email, "tester@ecovida.local")
        self.assertEqual(profile.display_name, "Eco Tester")

    def test_update_profile_requires_non_empty_name(self) -> None:
        with self.assertRaises(InvalidProfileError):
            self.service.update_profile(self.user.id, UpdateProfileInput(full_name="   "))

    def test_update_profile_persists_name(self) -> None:
        updated = self.service.update_profile(self.user.id, UpdateProfileInput(full_name="Novo Nome"))
        self.assertEqual(updated.full_name, "Novo Nome")

    def test_get_onboarding_state_recreates_missing_row(self) -> None:
        with open_connection(self.database_url) as connection:
            connection.execute("DELETE FROM user_onboarding WHERE user_id = ?", (self.user.id,))
            connection.commit()

        state = self.service.get_onboarding_state(self.user.id)
        self.assertFalse(state.completed)
        self.assertTrue(state.should_show)

    def test_complete_onboarding_persists_completed_state(self) -> None:
        state = self.service.complete_onboarding(
            self.user.id,
            CompleteOnboardingInput(version="v1"),
        )
        self.assertTrue(state.completed)
        self.assertFalse(state.should_show)
        self.assertEqual(state.version, "v1")


if __name__ == "__main__":
    unittest.main()
