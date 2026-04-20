#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.workers.training import (
    BEST_MODEL_PATH,
    DATASET_METADATA_PATH,
    DATASET_YAML_PATH,
    PROCESSED_DATASET_ROOT,
    count_materialized_files,
    load_dataset_metadata,
    model_artifact_exists,
)


def main() -> int:
    errors: list[str] = []

    if not DATASET_YAML_PATH.is_file():
        errors.append(f"Arquivo ausente: {DATASET_YAML_PATH.relative_to(ROOT)}")
    if not DATASET_METADATA_PATH.is_file():
        errors.append(f"Arquivo ausente: {DATASET_METADATA_PATH.relative_to(ROOT)}")
    if not PROCESSED_DATASET_ROOT.is_dir():
        errors.append(f"Diretorio ausente: {PROCESSED_DATASET_ROOT.relative_to(ROOT)}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    metadata = load_dataset_metadata()
    counts = count_materialized_files()
    if metadata.get("prepared") and not any(counts.values()):
        errors.append("prepared=true no metadata, mas nao ha arquivos materializados.")
    if not metadata.get("prepared") and model_artifact_exists():
        errors.append("Modelo treinado existe, mas datasets/active_dataset.json ainda marca prepared=false.")

    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: validacao da fase 08 concluida.")
    print(f"- metadata: {DATASET_METADATA_PATH.relative_to(ROOT)}")
    print(f"- counts: {counts}")
    print(f"- best_model_exists: {model_artifact_exists(BEST_MODEL_PATH)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
