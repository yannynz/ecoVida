#!/usr/bin/env python3
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import shutil
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "datasets" / "raw"
EXTRACTED_DIR = ROOT / "datasets" / "extracted"
PROCESSED_DIR = ROOT / "datasets" / "processed" / "ecovida-material-v1"
ACTIVE_DATASET = ROOT / "datasets" / "active_dataset.json"
TACO_MAPPING_PATH = ROOT / "datasets" / "mappings" / "taco_to_ecovida_material_v1.json"
CLASS_TO_INDEX = {"papel": 0, "plastico": 1, "vidro": 2, "metal": 3}
SPLITS = ("train", "val", "test")


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")


def ensure_clean_processed_dataset(processed_dir: Path = PROCESSED_DIR) -> None:
    for kind in ("images", "labels"):
        for split in SPLITS:
            split_dir = processed_dir / kind / split
            split_dir.mkdir(parents=True, exist_ok=True)
            for file_path in split_dir.iterdir():
                if file_path.name == ".gitkeep":
                    continue
                if file_path.is_file():
                    file_path.unlink()


def resolve_split(image_key: str) -> str:
    digest = hashlib.sha256(image_key.encode("utf-8")).hexdigest()
    value = int(digest[:8], 16) % 100
    if value < 80:
        return "train"
    if value < 90:
        return "val"
    return "test"


def coco_bbox_to_yolo(
    bbox: list[float],
    *,
    image_width: float,
    image_height: float,
) -> tuple[float, float, float, float]:
    x, y, width, height = bbox
    x_center = (x + width / 2.0) / image_width
    y_center = (y + height / 2.0) / image_height
    return (
        x_center,
        y_center,
        width / image_width,
        height / image_height,
    )


def format_yolo_line(class_index: int, bbox: tuple[float, float, float, float]) -> str:
    return f"{class_index} " + " ".join(f"{value:.6f}" for value in bbox)


def extract_archive(archive_path: Path, destination: Path, *, password: str | None = None) -> None:
    import subprocess

    destination.mkdir(parents=True, exist_ok=True)
    command = ["7z", "x", "-y", str(archive_path), f"-o{destination}"]
    if password:
        command.append(f"-p{password}")
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stdout + result.stderr)


def ensure_taco_extracted() -> Path:
    archive_path = RAW_DIR / "TACO.zip"
    extracted_root = EXTRACTED_DIR / "taco"
    marker = extracted_root / "TACO" / "data" / "annotations.json"
    if marker.exists():
        return extracted_root / "TACO"
    if not archive_path.is_file():
        raise FileNotFoundError(f"Arquivo ausente: {archive_path}")
    extract_archive(archive_path, extracted_root)
    if not marker.exists():
        raise RuntimeError("Extracao do TACO nao produziu data/annotations.json.")
    return extracted_root / "TACO"


def prepare_taco_material_dataset() -> dict[str, int]:
    taco_root = ensure_taco_extracted()
    mapping = load_json(TACO_MAPPING_PATH)
    if not isinstance(mapping, dict):
        raise RuntimeError("Mapeamento TACO invalido.")

    annotations = load_json(taco_root / "data" / "annotations.json")
    if not isinstance(annotations, dict):
        raise RuntimeError("annotations.json do TACO invalido.")

    categories = {entry["id"]: entry["name"] for entry in annotations["categories"]}
    images = {entry["id"]: entry for entry in annotations["images"]}
    grouped_annotations: dict[int, list[str]] = defaultdict(list)
    counts = {key: 0 for key in (*CLASS_TO_INDEX.keys(), "images_total")}

    for annotation in annotations["annotations"]:
        category_name = categories[annotation["category_id"]]
        target_label = mapping.get(category_name)
        if target_label is None:
            continue
        image_info = images[annotation["image_id"]]
        yolo_bbox = coco_bbox_to_yolo(
            annotation["bbox"],
            image_width=float(image_info["width"]),
            image_height=float(image_info["height"]),
        )
        grouped_annotations[annotation["image_id"]].append(
            format_yolo_line(CLASS_TO_INDEX[target_label], yolo_bbox)
        )
        counts[target_label] += 1

    copied_images: set[int] = set()
    for image_id, yolo_lines in grouped_annotations.items():
        image_info = images[image_id]
        source_image = taco_root / "data" / image_info["file_name"]
        if not source_image.is_file():
            continue
        split = resolve_split(str(image_info["file_name"]))
        image_name = f"taco_{image_id:06d}{source_image.suffix.lower()}"
        label_name = f"taco_{image_id:06d}.txt"
        target_image = PROCESSED_DIR / "images" / split / image_name
        target_label = PROCESSED_DIR / "labels" / split / label_name
        shutil.copy2(source_image, target_image)
        target_label.write_text("\n".join(yolo_lines) + "\n", encoding="utf-8")
        copied_images.add(image_id)

    counts["images_total"] = len(copied_images)
    return counts


def update_active_dataset_metadata(*, prepared: bool, taco_stats: dict[str, int]) -> None:
    metadata = load_json(ACTIVE_DATASET)
    if not isinstance(metadata, dict):
        raise RuntimeError("datasets/active_dataset.json invalido.")
    metadata["prepared"] = prepared
    metadata["status"] = "prepared" if prepared else "configured"
    metadata["materialized_sources"] = [
        {
            "name": "TACO v0.2",
            "status": "ready",
            "stats": taco_stats,
        }
    ]
    save_json(ACTIVE_DATASET, metadata)


def main() -> int:
    ensure_clean_processed_dataset()
    taco_stats = prepare_taco_material_dataset()
    prepared = taco_stats["images_total"] > 0
    update_active_dataset_metadata(prepared=prepared, taco_stats=taco_stats)
    print("OK: dataset material preparado.")
    print(f"- images_total: {taco_stats['images_total']}")
    print(f"- counts: {taco_stats}")
    return 0 if prepared else 1


if __name__ == "__main__":
    raise SystemExit(main())
