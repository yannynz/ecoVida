#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent


def validate_phase10_test_gate() -> list[str]:
    errors: list[str] = []

    required_files = (
        ROOT / "scripts" / "run_quality_gate.py",
        ROOT / "scripts" / "run_phase10_acceptance.py",
        ROOT / "tests" / "backend" / "integration" / "test_authenticated_main_flow.py",
        ROOT / "tests" / "backend" / "integration" / "test_phase10_quality_gate.py",
        ROOT / "tests" / "e2e" / "test_phase10_acceptance.py",
        ROOT / "tests" / "smoke" / "test_phase10_smoke.py",
        ROOT / "docs" / "reports" / "phase-10.md",
    )
    for path in required_files:
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente para a fase 10: {path.relative_to(ROOT)}")

    gate_source = (ROOT / "scripts" / "run_quality_gate.py").read_text(encoding="utf-8")
    for marker in (
        "validate-docs",
        "validate-phase09-compose",
        "phase10-validator",
        "phase10-acceptance",
        "python-suite",
        "frontend-unit",
        "frontend-build",
        "--with-compose-smoke",
        "compose-up",
        "compose-down",
    ):
        if marker not in gate_source:
            errors.append(f"scripts/run_quality_gate.py nao contem o marcador obrigatorio: {marker}")

    return errors


def main() -> int:
    errors = validate_phase10_test_gate()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 10 validada estruturalmente com sucesso.")
    print("- quality gate consolidado presente")
    print("- fluxo autenticado coberto por teste integrado")
    print("- suites de aceite e smoke da fase presentes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
