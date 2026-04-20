from __future__ import annotations

try:
    from ...schemas.onboarding import UserOnboardingState
    from ...schemas.user import UserProfile
except ImportError:
    from schemas.onboarding import UserOnboardingState
    from schemas.user import UserProfile


def serialize_profile(profile: UserProfile) -> dict[str, object]:
    return {
        "perfil": {
            "id": profile.id,
            "nome": profile.display_name,
            "email": profile.email,
            "ativo": profile.is_active,
        }
    }


def serialize_onboarding(state: UserOnboardingState) -> dict[str, object]:
    return {
        "onboarding": {
            "concluido": state.completed,
            "concluido_em": state.completed_at,
            "versao": state.version,
            "mostrar_tutorial": state.should_show,
        }
    }
