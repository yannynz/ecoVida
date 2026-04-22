#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def validate_phase09_compose() -> list[str]:
    errors: list[str] = []

    root_compose = ROOT / "compose.yml"
    infra_compose = ROOT / "infra" / "compose" / "compose.yml"
    backend_dockerfile = ROOT / "backend" / "Dockerfile"
    frontend_dockerfile = ROOT / "frontend" / "Dockerfile"
    frontend_nginx = ROOT / "frontend" / "nginx.conf"
    env_example = ROOT / ".env.example"

    for path in (
        root_compose,
        infra_compose,
        backend_dockerfile,
        frontend_dockerfile,
        frontend_nginx,
        env_example,
    ):
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente para a fase 9: {path.relative_to(ROOT)}")

    if errors:
        return errors

    root_compose_source = root_compose.read_text(encoding="utf-8")
    infra_compose_source = infra_compose.read_text(encoding="utf-8")

    for service_name in ("trainer:", "api:", "web:"):
        if service_name not in root_compose_source:
            errors.append(f"Servico ausente na Compose da fase 9: {service_name.removesuffix(':')}")
        if service_name not in infra_compose_source:
            errors.append(f"Servico ausente na Compose espelhada da fase 9: {service_name.removesuffix(':')}")

    for required_marker in (
        "service_completed_successfully",
        "service_healthy",
        "healthcheck:",
        "/app/infra/scripts/train_model.py",
        "./storage:/app/storage",
        "./datasets:/app/datasets",
        "VITE_API_BASE_URL",
    ):
        if required_marker not in root_compose_source:
            errors.append(f"Marcador obrigatorio ausente na Compose da fase 9: {required_marker}")

    for infra_required_marker in (
        "../../storage:/app/storage",
        "../../datasets:/app/datasets",
        "../../frontend",
    ):
        if infra_required_marker not in infra_compose_source:
            errors.append(f"Marcador obrigatorio ausente na Compose espelhada da fase 9: {infra_required_marker}")

    backend_source = backend_dockerfile.read_text(encoding="utf-8")
    for backend_marker in ("COPY backend /app/backend", "COPY infra/scripts /app/infra/scripts", "PYTHONPATH="):
        if backend_marker not in backend_source:
            errors.append(f"backend/Dockerfile nao contem o marcador obrigatorio: {backend_marker}")

    frontend_source = frontend_dockerfile.read_text(encoding="utf-8")
    for frontend_marker in ("ARG VITE_API_BASE_URL=/api", "COPY nginx.conf", "npm run build"):
        if frontend_marker not in frontend_source:
            errors.append(f"frontend/Dockerfile nao contem o marcador obrigatorio: {frontend_marker}")

    nginx_source = frontend_nginx.read_text(encoding="utf-8")
    for nginx_marker in ("location /api/", "proxy_pass http://api:8000/", "try_files $uri $uri/ /index.html;"):
        if nginx_marker not in nginx_source:
            errors.append(f"frontend/nginx.conf nao contem o marcador obrigatorio: {nginx_marker}")

    env_source = env_example.read_text(encoding="utf-8")
    for env_marker in ("DATABASE_URL=", "SECRET_KEY=", "TRAIN_EPOCHS=", "VITE_API_BASE_URL="):
        if env_marker not in env_source:
            errors.append(f".env.example nao contem a chave obrigatoria: {env_marker.removesuffix('=')}")

    return errors


def main() -> int:
    errors = validate_phase09_compose()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 09 validada estruturalmente com sucesso.")
    print("- compose raiz presente")
    print("- compose espelhada em infra/compose presente")
    print("- Dockerfiles e nginx do frontend presentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
