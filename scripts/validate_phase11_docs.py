#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def read_text(relative_path: str) -> str:
    return (ROOT / relative_path).read_text(encoding="utf-8")


def validate_phase11_docs() -> list[str]:
    errors: list[str] = []

    required_files = (
        ROOT / "README.md",
        ROOT / "docs" / "HOME.md",
        ROOT / "docs" / "INDEX.md",
        ROOT / "docs" / "TEST_STRATEGY.md",
        ROOT / "PRD.md",
        ROOT / "SDS.md",
        ROOT / "IMPLEMENTATION_PLAN.md",
        ROOT / "docs" / "reports" / "phase-11.md",
        ROOT / "scripts" / "run_quality_gate.py",
    )
    for path in required_files:
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente para a fase 11: {path.relative_to(ROOT)}")

    if errors:
        return errors

    readme = read_text("README.md")
    for marker in (
        "## Como Subir A Aplicacao",
        "## Como Usar A Plataforma",
        "## Troubleshooting",
        "docker compose up --build",
        "docker compose ps -a",
        "docker compose logs trainer",
        "python3 scripts/run_quality_gate.py",
        "python3 scripts/validate_phase11_docs.py",
    ):
        if marker not in readme:
            errors.append(f"README.md nao contem o marcador operacional obrigatorio: {marker}")

    home = read_text("docs/HOME.md")
    for marker in (
        "Fase 11 concluida e validada",
        "index",
        "dashboard",
        "homologacao ponta a ponta",
    ):
        if marker.lower() not in home.lower():
            errors.append(f"docs/HOME.md nao contem o marcador obrigatorio: {marker}")

    index_doc = read_text("docs/INDEX.md")
    for marker in (
        "scripts/validate_phase11_docs.py",
        "scripts/run_phase11_acceptance.py",
        "compose.yml",
        "frontend/nginx.conf",
    ):
        if marker not in index_doc:
            errors.append(f"docs/INDEX.md nao contem o marcador obrigatorio: {marker}")

    prd = read_text("PRD.md")
    for stale_marker in (
        "ainda nao existe orquestracao completa via Compose",
        "ainda nao existe treino automatizado no primeiro boot",
        "ainda nao ha protecao de sessao baseada em token",
    ):
        if stale_marker in prd:
            errors.append(f"PRD.md ainda contem afirmacao desatualizada: {stale_marker}")
    for marker in (
        "ja existe orquestracao completa local via Compose",
        "ja existe treino automatizado no primeiro boot",
        "bearer token JWT",
        "Fase 12",
    ):
        if marker not in prd:
            errors.append(f"PRD.md nao contem o marcador de estado obrigatorio: {marker}")

    sds = read_text("SDS.md")
    for marker in (
        "primeiro boot e pesado",
        "SQLite persistido no runtime atual e PostgreSQL como evolucao transacional futura",
        "scripts/validate_phase11_docs.py",
        "compose.yml",
    ):
        if marker not in sds:
            errors.append(f"SDS.md nao contem o marcador obrigatorio: {marker}")

    plan = read_text("IMPLEMENTATION_PLAN.md")
    for marker in (
        "Fase 11: concluida e aceita localmente",
        "| 11 | concluida |",
        "scripts/validate_phase11_docs.py",
        "consolidada como base documental final do projeto homologado localmente",
    ):
        if marker not in plan:
            errors.append(f"IMPLEMENTATION_PLAN.md nao contem o marcador obrigatorio: {marker}")

    report = read_text("docs/reports/phase-11.md")
    for marker in (
        "`phase-11`",
        "Aceita localmente.",
        "python3 scripts/validate_phase11_docs.py",
        "python3 scripts/run_phase11_acceptance.py",
    ):
        if marker not in report:
            errors.append(f"docs/reports/phase-11.md nao contem o marcador obrigatorio: {marker}")

    gate = read_text("scripts/run_quality_gate.py")
    for marker in (
        "phase11-validator",
        "phase11-acceptance",
    ):
        if marker not in gate:
            errors.append(f"scripts/run_quality_gate.py nao contem o marcador obrigatorio: {marker}")

    return errors


def main() -> int:
    errors = validate_phase11_docs()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 11 validada estruturalmente com sucesso.")
    print("- documentacao operacional final presente")
    print("- contradicoes documentais principais removidas")
    print("- quality gate contempla a fase 11")
    return 0


if __name__ == "__main__":
    sys.exit(main())
