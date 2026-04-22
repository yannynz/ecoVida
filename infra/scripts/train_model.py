#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.workers.training import (
    BEST_MODEL_PATH,
    DEFAULT_RUN_NAME,
    TrainingError,
    TrainingSettings,
    load_dataset_metadata,
    parse_bool_env,
    run_training,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Executa o treino do modelo ECO Vida.")
    parser.add_argument("--force-retrain", action="store_true", help="Forca novo treino mesmo se o modelo ja existir.")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--device", default="cpu")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    metadata = load_dataset_metadata()
    print(json.dumps({"dataset_prepared": metadata.get("prepared"), "dataset_id": metadata.get("dataset_id")}))
    force_retrain = args.force_retrain or parse_bool_env(__import__("os").environ.get("FORCE_RETRAIN"))
    base_model = os.environ.get("TRAIN_BASE_MODEL")
    if not base_model:
        base_model = str(BEST_MODEL_PATH if BEST_MODEL_PATH.is_file() else ROOT / "backend" / "app" / "yolov8n.pt")
    data_yaml = Path(os.environ.get("TRAIN_DATA_YAML") or str(ROOT / "data.yaml"))
    dataset_root = Path(
        os.environ.get("TRAIN_DATASET_ROOT") or str(ROOT / "datasets" / "processed" / "ecovida-material-v1")
    )
    run_name = os.environ.get("TRAIN_RUN_NAME") or DEFAULT_RUN_NAME

    settings = TrainingSettings(
        data_yaml=data_yaml,
        dataset_root=dataset_root,
        base_model=base_model,
        run_name=run_name,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        device=args.device,
    )

    try:
        best_model = run_training(settings, force_retrain=force_retrain)
    except TrainingError as exc:
        print(f"ERROR: {exc}")
        return 1

    print(f"OK: treino concluido ou reutilizado com sucesso.")
    print(f"- modelo: {Path(best_model).relative_to(ROOT)}")
    print(f"- artifact_exists: {BEST_MODEL_PATH.exists()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
