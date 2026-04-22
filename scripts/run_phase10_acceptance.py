#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run_phase10_acceptance() -> list[str]:
    errors: list[str] = []

    plan_result = subprocess.run(
        [sys.executable, "scripts/run_quality_gate.py", "--plan"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if plan_result.returncode != 0:
        return [plan_result.stdout + plan_result.stderr]

    plan_output = plan_result.stdout
    for step_name in (
        "validate-docs",
        "validate-phase09-compose",
        "phase09-acceptance",
        "phase10-validator",
        "phase10-acceptance",
        "python-suite",
        "frontend-unit",
        "frontend-build",
    ):
        if step_name not in plan_output:
            errors.append(f"O quality gate nao contem o passo obrigatorio: {step_name}")

    integration_test = (ROOT / "tests" / "backend" / "integration" / "test_authenticated_main_flow.py").read_text(encoding="utf-8")
    for marker in (
        "register_user",
        "login_user",
        "get_current_user",
        "complete_onboarding",
        "create_analysis",
        "get_or_create_report",
    ):
        if marker not in integration_test:
            errors.append(f"O fluxo autenticado principal nao cobre o marcador esperado: {marker}")

    return errors


def main() -> int:
    errors = run_phase10_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 10 validado com sucesso.")
    print("- quality gate inclui suites obrigatorias")
    print("- fluxo autenticado principal esta coberto")
    return 0


if __name__ == "__main__":
    sys.exit(main())

