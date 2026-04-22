#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run_phase11_acceptance() -> list[str]:
    errors: list[str] = []

    for command in (
        [sys.executable, "scripts/validate_docs.py"],
        [sys.executable, "scripts/validate_phase11_docs.py"],
        [sys.executable, "scripts/run_quality_gate.py", "--plan"],
    ):
        result = subprocess.run(
            command,
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            return [result.stdout + result.stderr]
        output = result.stdout
        if "validate_phase11_docs.py" in " ".join(command) and "OK: fase 11 validada estruturalmente com sucesso." not in output:
            errors.append("A validacao estrutural da fase 11 nao retornou a mensagem esperada.")
        if "--plan" in command and "phase11-validator" not in output:
            errors.append("O quality gate nao contem o passo phase11-validator.")
        if "--plan" in command and "phase11-acceptance" not in output:
            errors.append("O quality gate nao contem o passo phase11-acceptance.")

    report_text = (ROOT / "docs" / "reports" / "phase-11.md").read_text(encoding="utf-8")
    for marker in (
        "README.md",
        "PRD.md",
        "SDS.md",
        "IMPLEMENTATION_PLAN.md",
        "Aceita localmente.",
    ):
        if marker not in report_text:
            errors.append(f"O relatorio da fase 11 nao contem o marcador obrigatorio: {marker}")

    return errors


def main() -> int:
    errors = run_phase11_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 11 validado com sucesso.")
    print("- documentacao principal alinhada ao runtime atual")
    print("- quality gate inclui a trilha documental da fase 11")
    return 0


if __name__ == "__main__":
    sys.exit(main())
