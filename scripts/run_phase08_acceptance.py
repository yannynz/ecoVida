#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def run(command: list[str]) -> tuple[int, str]:
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout + result.stderr


def main() -> int:
    steps = [
        (["python3", "scripts/validate_dataset_contract.py"], "dataset-contract"),
        (["python3", "scripts/validate_phase08_training.py"], "phase08-validator"),
    ]
    for command, label in steps:
        return_code, output = run(command)
        if return_code != 0:
            print(f"ERROR: {label} falhou.")
            print(output)
            return 1
        print(f"OK: {label}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
