#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.workers.training import (
    BEST_MODEL_PATH,
    TrainingError,
    TrainingSettings,
    load_dataset_metadata,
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

    settings = TrainingSettings(
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        workers=args.workers,
        device=args.device,
    )

    try:
        best_model = run_training(settings, force_retrain=args.force_retrain)
    except TrainingError as exc:
        print(f"ERROR: {exc}")
        return 1

    print(f"OK: treino concluido ou reutilizado com sucesso.")
    print(f"- modelo: {Path(best_model).relative_to(ROOT)}")
    print(f"- artifact_exists: {BEST_MODEL_PATH.exists()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
