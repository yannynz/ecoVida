#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_dataset_contract import main as dataset_main
from scripts.validate_docs import main as docs_main
from scripts.validate_repo_structure import main as structure_main


def main() -> int:
    checks = [
        ("docs", docs_main),
        ("dataset", dataset_main),
        ("structure", structure_main),
    ]
    failed = False

    for label, fn in checks:
        print(f"[phase01] running {label} validation")
        code = fn()
        if code != 0:
            failed = True

    if failed:
        print("ERROR: phase 0/1 acceptance checks failed.")
        return 1

    print("OK: phase 0/1 acceptance checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
