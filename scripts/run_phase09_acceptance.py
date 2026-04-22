#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent


def run_phase09_acceptance() -> list[str]:
    errors: list[str] = []

    if not shutil.which("docker"):
        return ["Docker CLI nao encontrado no ambiente atual."]

    result = subprocess.run(
        ["docker", "compose", "config", "--services"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return [f"docker compose config falhou: {(result.stderr or result.stdout).strip()}"]

    services = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    expected = {"trainer", "api", "web"}
    missing = expected - services
    if missing:
        errors.append(f"Servicos ausentes em docker compose config: {', '.join(sorted(missing))}")

    compose_source = (ROOT / "compose.yml").read_text(encoding="utf-8")
    for marker in (
        "condition: service_completed_successfully",
        "condition: service_healthy",
        "http://127.0.0.1:8000/health",
        "http://127.0.0.1/",
    ):
        if marker not in compose_source:
            errors.append(f"Compose sem marcador operacional esperado: {marker}")

    return errors


def main() -> int:
    errors = run_phase09_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 09 validado com sucesso.")
    print("- docker compose config reconheceu trainer, api e web")
    print("- gating de treino e healthchecks confirmados")
    return 0


if __name__ == "__main__":
    sys.exit(main())

