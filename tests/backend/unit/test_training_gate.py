from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.workers.training import (
    TrainingSettings,
    build_yolo_train_command,
    count_materialized_files,
    dataset_is_prepared,
    load_dataset_metadata,
    model_artifact_exists,
    parse_bool_env,
    should_run_training,
)


class TrainingGateTests(unittest.TestCase):
    def test_load_dataset_metadata_reads_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "active_dataset.json"
            path.write_text(json.dumps({"prepared": False}), encoding="utf-8")
            self.assertEqual(load_dataset_metadata(path)["prepared"], False)

    def test_count_materialized_files_ignores_gitkeep(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            for kind in ("images", "labels"):
                for split in ("train", "val", "test"):
                    split_dir = root / kind / split
                    split_dir.mkdir(parents=True, exist_ok=True)
                    (split_dir / ".gitkeep").write_text("", encoding="utf-8")
            (root / "images" / "train" / "sample.jpg").write_text("x", encoding="utf-8")
            counts = count_materialized_files(root)
            self.assertEqual(counts["images_train"], 1)
            self.assertEqual(counts["labels_train"], 0)

    def test_dataset_is_prepared_requires_metadata_and_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            for kind in ("images", "labels"):
                for split in ("train", "val", "test"):
                    (root / kind / split).mkdir(parents=True, exist_ok=True)
            self.assertFalse(dataset_is_prepared({"prepared": True}, root))
            (root / "images" / "train" / "sample.jpg").write_text("x", encoding="utf-8")
            self.assertTrue(dataset_is_prepared({"prepared": True}, root))

    def test_should_run_training_honors_force_retrain(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            model_path = root / "best.pt"
            self.assertTrue(
                should_run_training(
                    force_retrain=True,
                    metadata={"prepared": False},
                    best_model_path=model_path,
                    dataset_root=root,
                )
            )

    def test_should_run_training_skips_when_model_exists(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            for kind in ("images", "labels"):
                for split in ("train", "val", "test"):
                    (root / kind / split).mkdir(parents=True, exist_ok=True)
            (root / "images" / "train" / "sample.jpg").write_text("x", encoding="utf-8")
            model_path = root / "best.pt"
            model_path.write_text("x", encoding="utf-8")
            self.assertFalse(
                should_run_training(
                    force_retrain=False,
                    metadata={"prepared": True},
                    best_model_path=model_path,
                    dataset_root=root,
                )
            )
            self.assertTrue(model_artifact_exists(model_path))

    def test_build_yolo_train_command_prefers_virtualenv_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = Path(tmpdir)
            bin_dir = root / "bin"
            bin_dir.mkdir(parents=True, exist_ok=True)
            python_executable = bin_dir / "python"
            yolo_executable = bin_dir / "yolo"
            python_executable.write_text("", encoding="utf-8")
            yolo_executable.write_text("", encoding="utf-8")

            command = build_yolo_train_command(
                TrainingSettings(
                    python_executable=str(python_executable),
                )
            )

            self.assertEqual(command[0], str(yolo_executable))
            self.assertEqual(command[1], "train")

    def test_parse_bool_env_accepts_true_like_values(self) -> None:
        self.assertTrue(parse_bool_env("true"))
        self.assertTrue(parse_bool_env("1"))
        self.assertFalse(parse_bool_env("false"))
        self.assertFalse(parse_bool_env(None))


if __name__ == "__main__":
    unittest.main()
