#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.api.deps import get_current_user_from_header
from app.core.config import load_auth_settings
from app.db.session import bootstrap_database
from app.schemas.auth import LoginInput, RegisterInput
from app.schemas.onboarding import CompleteOnboardingInput
from app.schemas.user import UpdateProfileInput
from app.services.auth_service import AuthService
from app.services.onboarding_service import OnboardingService


def run_phase04_acceptance() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase04-acceptance-") as temp_dir:
        database_url = f"sqlite:///{Path(temp_dir) / 'phase04-acceptance.db'}"
        bootstrap_database(database_url)

        settings = load_auth_settings(
            {
                "DATABASE_URL": database_url,
                "SECRET_KEY": "phase04-acceptance-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "30",
                "REFRESH_TOKEN_TTL_DAYS": "7",
            }
        )
        auth_service = AuthService(settings=settings, database_url=database_url)
        onboarding_service = OnboardingService(database_url=database_url)

        user = auth_service.register_user(
            RegisterInput(
                full_name="Acceptance User",
                email="acceptance.phase04@ecovida.local",
                password="123456",
            )
        )

        session = auth_service.login_user(
            LoginInput(email=user.email, password="123456")
        )
        current_user = get_current_user_from_header(
            auth_service,
            f"Bearer {session.access_token}",
        )

        onboarding_before = onboarding_service.get_onboarding_state(current_user.id)
        if onboarding_before.completed:
            errors.append("Primeiro login deveria exigir onboarding.")

        updated_profile = onboarding_service.update_profile(
            current_user.id,
            UpdateProfileInput(full_name="Acceptance Updated"),
        )
        if updated_profile.display_name != "Acceptance Updated":
            errors.append("Perfil nao foi atualizado no fluxo de aceite.")

        onboarding_after = onboarding_service.complete_onboarding(
            current_user.id,
            CompleteOnboardingInput(version="v1"),
        )
        if not onboarding_after.completed:
            errors.append("Onboarding deveria ficar concluido apos o tutorial.")

        onboarding_second_login = onboarding_service.get_onboarding_state(current_user.id)
        if onboarding_second_login.should_show:
            errors.append("Segundo acesso nao deveria reapresentar o onboarding.")

    return errors


def main() -> int:
    errors = run_phase04_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 4 validado com sucesso.")
    print("- primeiro acesso exige onboarding")
    print("- perfil do usuario atualizado")
    print("- conclusao do tutorial persiste entre acessos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
