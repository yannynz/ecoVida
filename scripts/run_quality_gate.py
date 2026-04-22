#!/usr/bin/env python3
from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True, slots=True)
class GateStep:
    name: str
    command: tuple[str, ...]
    workdir: Path


def build_steps(*, with_compose_smoke: bool) -> list[GateStep]:
    steps = [
        GateStep("validate-docs", (sys.executable, "scripts/validate_docs.py"), ROOT),
        GateStep("phase11-validator", (sys.executable, "scripts/validate_phase11_docs.py"), ROOT),
        GateStep("phase11-acceptance", (sys.executable, "scripts/run_phase11_acceptance.py"), ROOT),
        GateStep("phase12-validator", (sys.executable, "scripts/validate_phase12_homologation.py"), ROOT),
        GateStep("phase12-acceptance", (sys.executable, "scripts/run_phase12_acceptance.py"), ROOT),
        GateStep("validate-phase09-compose", (sys.executable, "scripts/validate_phase09_compose.py"), ROOT),
        GateStep("phase09-acceptance", (sys.executable, "scripts/run_phase09_acceptance.py"), ROOT),
        GateStep("phase10-validator", (sys.executable, "scripts/validate_phase10_test_gate.py"), ROOT),
        GateStep("phase10-acceptance", (sys.executable, "scripts/run_phase10_acceptance.py"), ROOT),
        GateStep("python-suite", (sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py", "-v"), ROOT),
        GateStep("frontend-unit", ("npm", "run", "test:unit"), ROOT / "frontend"),
        GateStep("frontend-build", ("npm", "run", "build"), ROOT / "frontend"),
    ]

    if with_compose_smoke:
        steps.extend(
            [
                GateStep("compose-up", ("docker", "compose", "up", "-d", "--build"), ROOT),
                GateStep("compose-ps", ("docker", "compose", "ps", "-a"), ROOT),
                GateStep("compose-down", ("docker", "compose", "down"), ROOT),
            ]
        )

    return steps


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa o quality gate consolidado do ECO Vida.")
    parser.add_argument("--plan", action="store_true", help="Mostra os passos sem executar comandos.")
    parser.add_argument(
        "--with-compose-smoke",
        action="store_true",
        help="Inclui subida e teardown da stack Compose no gate.",
    )
    return parser.parse_args()


def format_step(step: GateStep) -> str:
    command = " ".join(shlex.quote(part) for part in step.command)
    return f"{step.name}: ({step.workdir}) {command}"


def run_steps(steps: list[GateStep]) -> int:
    completed: list[str] = []
    for step in steps:
        print(f"STEP {step.name}")
        result = subprocess.run(step.command, cwd=step.workdir, check=False)
        if result.returncode != 0:
            print(f"ERROR: quality gate falhou em {step.name} com codigo {result.returncode}.")
            if completed:
                print("STEPS_OK:")
                for item in completed:
                    print(f"- {item}")
            return result.returncode
        completed.append(step.name)

    print("OK: quality gate executado com sucesso.")
    print("STEPS_OK:")
    for item in completed:
        print(f"- {item}")
    return 0


def main() -> int:
    args = parse_args()
    steps = build_steps(with_compose_smoke=args.with_compose_smoke)

    if args.plan:
        print("QUALITY_GATE_PLAN")
        for step in steps:
            print(f"- {format_step(step)}")
        return 0

    return run_steps(steps)


if __name__ == "__main__":
    raise SystemExit(main())
