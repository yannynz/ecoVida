#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run_phase12_acceptance() -> list[str]:
    errors: list[str] = []

    validator_result = subprocess.run(
        [sys.executable, "scripts/validate_phase12_homologation.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if validator_result.returncode != 0:
        return [validator_result.stdout + validator_result.stderr]

    docs_result = subprocess.run(
        [sys.executable, "scripts/validate_docs.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if docs_result.returncode != 0:
        return [docs_result.stdout + docs_result.stderr]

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
        "phase12-validator",
        "phase12-acceptance",
    ):
        if step_name not in plan_output:
            errors.append(f"O quality gate nao contem o passo obrigatorio: {step_name}")

    report_text = (ROOT / "docs" / "reports" / "phase-12.md").read_text(encoding="utf-8")
    for marker in (
        "docker compose up -d --build",
        "scripts/run_phase12_live_homologation.py create",
        "scripts/run_phase12_live_homologation.py verify",
        "Aceita localmente.",
    ):
        if marker not in report_text:
            errors.append(f"O relatorio da fase 12 nao contem o marcador obrigatorio: {marker}")

    return errors


def main() -> int:
    errors = run_phase12_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 12 validado com sucesso.")
    print("- trilha de homologacao final registrada")
    print("- quality gate inclui a fase 12")
    return 0


if __name__ == "__main__":
    sys.exit(main())
