#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def validate_phase12_homologation() -> list[str]:
    errors: list[str] = []

    required_files = (
        ROOT / "scripts" / "run_phase12_live_homologation.py",
        ROOT / "scripts" / "validate_phase12_homologation.py",
        ROOT / "scripts" / "run_phase12_acceptance.py",
        ROOT / "tests" / "backend" / "unit" / "test_phase12_live_homologation.py",
        ROOT / "tests" / "backend" / "integration" / "test_phase12_homologation.py",
        ROOT / "tests" / "e2e" / "test_phase12_acceptance.py",
        ROOT / "tests" / "smoke" / "test_phase12_smoke.py",
        ROOT / "docs" / "reports" / "phase-12.md",
    )
    for path in required_files:
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente para a fase 12: {path.relative_to(ROOT)}")

    if errors:
        return errors

    live_script = (ROOT / "scripts" / "run_phase12_live_homologation.py").read_text(encoding="utf-8")
    for marker in (
        "create",
        "verify",
        "/auth/register",
        "/auth/login",
        "/users/me/onboarding",
        "/analyses",
        "/report",
        "wait_for_url",
        "build_sample_png_bytes",
    ):
        if marker not in live_script:
            errors.append(f"scripts/run_phase12_live_homologation.py nao contem o marcador obrigatorio: {marker}")

    gate_source = (ROOT / "scripts" / "run_quality_gate.py").read_text(encoding="utf-8")
    for marker in (
        "phase12-validator",
        "phase12-acceptance",
    ):
        if marker not in gate_source:
            errors.append(f"scripts/run_quality_gate.py nao contem o marcador obrigatorio: {marker}")

    return errors


def main() -> int:
    errors = validate_phase12_homologation()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 12 validada estruturalmente com sucesso.")
    print("- trilha de homologacao ao vivo presente")
    print("- testes e relatorio da fase presentes")
    print("- quality gate contempla a fase 12")
    return 0


if __name__ == "__main__":
    sys.exit(main())
