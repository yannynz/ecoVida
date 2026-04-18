#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DIRS = [
    "backend/app/core",
    "backend/app/db/models",
    "backend/app/schemas",
    "backend/app/api/routes",
    "backend/app/services",
    "backend/app/workers",
    "frontend/src/app",
    "frontend/src/pages",
    "frontend/src/components",
    "frontend/src/services",
    "frontend/src/hooks",
    "frontend/src/domain",
    "frontend/src/utils",
    "infra/compose",
    "infra/db",
    "infra/scripts",
    "storage/uploads",
    "storage/annotated",
    "storage/reports",
    "storage/models",
    "tests/backend/unit",
    "tests/backend/integration",
    "tests/frontend/unit",
    "tests/frontend/integration",
    "tests/e2e",
    "tests/smoke",
]

REQUIRED_FILES = [
    "backend/requirements.txt",
    "docs/PHASE0_DECISIONS.md",
    "docs/HOME.md",
    "docs/INDEX.md",
    "README.md",
]

REFERENCE_PATHS = [
    "legacy/flask-web",
    "frontend/frontend-simple",
]


def validate_repo_structure(root: Path = ROOT) -> list[str]:
    errors: list[str] = []

    for rel_path in REQUIRED_DIRS:
        path = root / rel_path
        if not path.is_dir():
            errors.append(f"Diretorio obrigatorio ausente: {rel_path}")

    for rel_path in REQUIRED_FILES:
        path = root / rel_path
        if not path.is_file():
            errors.append(f"Arquivo obrigatorio ausente: {rel_path}")

    for rel_path in REFERENCE_PATHS:
        path = root / rel_path
        if not path.exists():
            errors.append(f"Caminho de referencia ausente: {rel_path}")

    return errors


def main() -> int:
    errors = validate_repo_structure()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: estrutura minima da fase 1 validada com sucesso.")
    for rel_path in REQUIRED_DIRS:
        print(f"- {rel_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
