#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.config import load_auth_settings
from app.db.session import bootstrap_database
from app.schemas.auth import LoginInput, RegisterInput
from app.schemas.onboarding import CompleteOnboardingInput
from app.schemas.user import UpdateProfileInput
from app.services.auth_service import AuthService
from app.services.onboarding_service import OnboardingService


def validate_phase04_onboarding() -> list[str]:
    errors: list[str] = []
    main_source = (ROOT / "backend" / "app" / "main.py").read_text(encoding="utf-8")

    for route_path in (
        "/users/me/profile",
        "/users/me/onboarding",
        "/users/me/onboarding/complete",
    ):
        if route_path not in main_source:
            errors.append(f"Rota ausente em backend/app/main.py: {route_path}")

    with tempfile.TemporaryDirectory(prefix="ecovida-phase04-") as temp_dir:
        database_url = f"sqlite:///{Path(temp_dir) / 'phase04.db'}"
        bootstrap_database(database_url)

        settings = load_auth_settings(
            {
                "DATABASE_URL": database_url,
                "SECRET_KEY": "phase04-validation-secret",
                "ACCESS_TOKEN_TTL_MINUTES": "30",
                "REFRESH_TOKEN_TTL_DAYS": "7",
            }
        )
        auth_service = AuthService(settings=settings, database_url=database_url)
        onboarding_service = OnboardingService(database_url=database_url)

        user = auth_service.register_user(
            RegisterInput(
                full_name="Phase 04 Validator",
                email="validator.phase04@ecovida.local",
                password="123456",
            )
        )
        auth_service.login_user(LoginInput(email=user.email, password="123456"))

        profile = onboarding_service.get_profile(user.id)
        if profile.email != user.email:
            errors.append("Perfil retornou email incorreto.")

        updated = onboarding_service.update_profile(
            user.id,
            UpdateProfileInput(full_name="Validator Updated"),
        )
        if updated.display_name != "Validator Updated":
            errors.append("Atualizacao de perfil nao persistiu o nome.")

        onboarding = onboarding_service.get_onboarding_state(user.id)
        if onboarding.completed:
            errors.append("Onboarding inicial nao deveria estar concluido.")

        completed = onboarding_service.complete_onboarding(
            user.id,
            CompleteOnboardingInput(version="v1"),
        )
        if not completed.completed or completed.should_show:
            errors.append("Conclusao de onboarding nao persistiu corretamente.")

    return errors


def main() -> int:
    errors = validate_phase04_onboarding()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: onboarding e perfil da fase 4 validados com sucesso.")
    print("- rotas de profile/onboarding presentes no backend")
    print("- consulta e atualizacao de perfil validadas")
    print("- conclusao do onboarding validada")
    return 0


if __name__ == "__main__":
    sys.exit(main())
