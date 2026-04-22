from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import shutil as shutil_lib
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[3]
DATASET_METADATA_PATH = ROOT / "datasets" / "active_dataset.json"
DATASET_YAML_PATH = ROOT / "data.yaml"
PROCESSED_DATASET_ROOT = ROOT / "datasets" / "processed" / "ecovida-material-v1"
MODEL_OUTPUT_DIR = ROOT / "storage" / "models" / "ecovida-material-v1"
BEST_MODEL_PATH = MODEL_OUTPUT_DIR / "weights" / "best.pt"
TRAINING_RUNS_DIR = ROOT / "storage" / "training-runs"
BASE_MODEL_PATH = ROOT / "backend" / "app" / "yolov8n.pt"
DEFAULT_RUN_NAME = "ecovida-material-v1"


class TrainingError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class TrainingSettings:
    data_yaml: Path = DATASET_YAML_PATH
    dataset_metadata: Path = DATASET_METADATA_PATH
    dataset_root: Path = PROCESSED_DATASET_ROOT
    model_output_dir: Path = MODEL_OUTPUT_DIR
    best_model_path: Path = BEST_MODEL_PATH
    runs_dir: Path = TRAINING_RUNS_DIR
    run_name: str = DEFAULT_RUN_NAME
    base_model: str = str(BASE_MODEL_PATH)
    epochs: int = 10
    imgsz: int = 640
    batch: int = 8
    workers: int = 2
    device: str = "cpu"
    python_executable: str = sys.executable


def parse_bool_env(value: str | None) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "y", "on"}


def load_dataset_metadata(path: Path = DATASET_METADATA_PATH) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def count_materialized_files(dataset_root: Path = PROCESSED_DATASET_ROOT) -> dict[str, int]:
    counts: dict[str, int] = {}
    for kind in ("images", "labels"):
        for split in ("train", "val", "test"):
            split_dir = dataset_root / kind / split
            counts[f"{kind}_{split}"] = sum(
                1 for file_path in split_dir.iterdir() if file_path.is_file() and file_path.name != ".gitkeep"
            ) if split_dir.exists() else 0
    return counts


def dataset_is_prepared(metadata: dict[str, object], dataset_root: Path = PROCESSED_DATASET_ROOT) -> bool:
    if not metadata.get("prepared"):
        return False
    counts = count_materialized_files(dataset_root)
    return any(counts.values())


def model_artifact_exists(best_model_path: Path = BEST_MODEL_PATH) -> bool:
    return best_model_path.is_file() and best_model_path.stat().st_size > 0


def should_run_training(
    *,
    force_retrain: bool,
    metadata: dict[str, object],
    best_model_path: Path = BEST_MODEL_PATH,
    dataset_root: Path = PROCESSED_DATASET_ROOT,
) -> bool:
    if force_retrain:
        return True
    if not dataset_is_prepared(metadata, dataset_root):
        return False
    return not model_artifact_exists(best_model_path)


def ensure_training_prerequisites(settings: TrainingSettings, metadata: dict[str, object]) -> None:
    if not settings.data_yaml.is_file():
        raise TrainingError(f"Arquivo ausente: {settings.data_yaml}")
    if not settings.dataset_metadata.is_file():
        raise TrainingError(f"Arquivo ausente: {settings.dataset_metadata}")
    if not dataset_is_prepared(metadata, settings.dataset_root):
        raise TrainingError("Dataset ativo ainda nao esta preparado para treino.")


def build_yolo_train_command(settings: TrainingSettings) -> list[str]:
    python_dir = Path(settings.python_executable).parent
    yolo_executable = python_dir / "yolo"
    if yolo_executable.is_file():
        command = [str(yolo_executable)]
    else:
        resolved_yolo = shutil_lib.which("yolo")
        if not resolved_yolo:
            raise TrainingError("CLI do Ultralytics nao encontrada no ambiente atual.")
        command = [resolved_yolo]

    return [
        *command,
        "train",
        f"model={settings.base_model}",
        f"data={settings.data_yaml}",
        f"epochs={settings.epochs}",
        f"imgsz={settings.imgsz}",
        f"batch={settings.batch}",
        f"workers={settings.workers}",
        f"device={settings.device}",
        f"project={settings.runs_dir}",
        f"name={settings.run_name}",
        "exist_ok=True",
    ]


def run_training(settings: TrainingSettings, *, force_retrain: bool = False) -> Path:
    metadata = load_dataset_metadata(settings.dataset_metadata)
    ensure_training_prerequisites(settings, metadata)

    if not should_run_training(
        force_retrain=force_retrain,
        metadata=metadata,
        best_model_path=settings.best_model_path,
        dataset_root=settings.dataset_root,
    ):
        return settings.best_model_path

    settings.runs_dir.mkdir(parents=True, exist_ok=True)
    settings.model_output_dir.mkdir(parents=True, exist_ok=True)

    command = build_yolo_train_command(settings)
    env = os.environ.copy()
    env.setdefault("YOLO_CONFIG_DIR", str(ROOT / "storage" / "ultralytics"))

    result = subprocess.run(
        command,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise TrainingError(result.stdout + result.stderr)

    trained_best = settings.runs_dir / settings.run_name / "weights" / "best.pt"
    if not trained_best.is_file():
        raise TrainingError(f"Modelo treinado nao encontrado em {trained_best}.")

    settings.best_model_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(trained_best, settings.best_model_path)
    return settings.best_model_path
