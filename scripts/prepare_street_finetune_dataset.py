#!/usr/bin/env python3
from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SOURCE_ROOT = ROOT / "datasets" / "processed" / "ecovida-material-v1"
TARGET_ROOT = ROOT / "datasets" / "processed" / "ecovida-street-v1"
TARGET_YAML = ROOT / "datasets" / "data.street.yaml"
CLASS_NAMES = ["papel", "plastico", "vidro", "metal", "lixo_geral"]
SPLITS = ("train", "val", "test")


def is_street_sample_name(file_name: str) -> bool:
    return file_name.startswith("taco_")


def ensure_clean_target(target_root: Path = TARGET_ROOT) -> None:
    for kind in ("images", "labels"):
        for split in SPLITS:
            split_dir = target_root / kind / split
            split_dir.mkdir(parents=True, exist_ok=True)
            for file_path in split_dir.iterdir():
                if file_path.name == ".gitkeep":
                    continue
                if file_path.is_file():
                    file_path.unlink()


def copy_street_subset(source_root: Path = SOURCE_ROOT, target_root: Path = TARGET_ROOT) -> dict[str, int]:
    counts: dict[str, int] = {}
    for split in SPLITS:
        image_source_dir = source_root / "images" / split
        label_source_dir = source_root / "labels" / split
        image_target_dir = target_root / "images" / split
        label_target_dir = target_root / "labels" / split

        copied = 0
        for image_path in sorted(image_source_dir.iterdir()):
            if not image_path.is_file() or image_path.name == ".gitkeep":
                continue
            if not is_street_sample_name(image_path.name):
                continue
            label_path = label_source_dir / f"{image_path.stem}.txt"
            if not label_path.is_file():
                continue
            shutil.copy2(image_path, image_target_dir / image_path.name)
            shutil.copy2(label_path, label_target_dir / label_path.name)
            copied += 1

        counts[f"images_{split}"] = copied
        counts[f"labels_{split}"] = copied
    return counts


def write_yaml(target_yaml: Path = TARGET_YAML, target_root: Path = TARGET_ROOT) -> None:
    payload = "\n".join(
        [
            f"path: {target_root.relative_to(ROOT).as_posix()}",
            "train: images/train",
            "val: images/val",
            "test: images/test",
            "names:",
            *[f"- {name}" for name in CLASS_NAMES],
            f"nc: {len(CLASS_NAMES)}",
            "",
        ]
    )
    target_yaml.write_text(payload, encoding="utf-8")


def main() -> int:
    ensure_clean_target()
    counts = copy_street_subset()
    write_yaml()
    print("OK: dataset street fine-tune preparado.")
    print(f"- yaml: {TARGET_YAML.relative_to(ROOT)}")
    print(f"- counts: {counts}")
    return 0 if counts["images_train"] > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
