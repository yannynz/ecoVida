#!/usr/bin/env python3
from __future__ import annotations

from collections import Counter, defaultdict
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
HOWA_MAPPING_PATH = ROOT / "datasets" / "mappings" / "howa_to_ecovida_material_v1.json"
CLASS_TO_INDEX = {"papel": 0, "plastico": 1, "vidro": 2, "metal": 3, "lixo_geral": 4}
SPLITS = ("train", "val", "test")
TACO_CONTEXT_BOOSTS = {
    "Garbage bag": 16,
    "Unlabeled litter": 3,
    "Food waste": 2,
    "Single-use carrier bag": 4,
    "Other plastic wrapper": 2,
    "Plastic Film": 2,
}
HOWA_SPLIT_ALIASES = {
    "train": "train",
    "training": "train",
    "val": "val",
    "valid": "val",
    "validation": "val",
    "test": "test",
}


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


def normalize_split_name(value: str) -> str:
    normalized = value.strip().lower()
    if normalized not in HOWA_SPLIT_ALIASES:
        raise ValueError(f"Split HOWA invalido: {value}")
    return HOWA_SPLIT_ALIASES[normalized]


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


def polygon_points_to_bbox(points: list[list[float]]) -> tuple[float, float, float, float]:
    xs = [float(point[0]) for point in points]
    ys = [float(point[1]) for point in points]
    x_min = min(xs)
    y_min = min(ys)
    x_max = max(xs)
    y_max = max(ys)
    return (x_min, y_min, x_max - x_min, y_max - y_min)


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


def ensure_howa_extracted() -> Path | None:
    archive_path = RAW_DIR / "HOWA.zip"
    if not archive_path.is_file():
        return None
    extracted_root = EXTRACTED_DIR / "howa"
    marker = extracted_root / "dataset" / "labels.txt"
    if marker.exists():
        return extracted_root / "dataset"
    extract_archive(archive_path, extracted_root)
    if not marker.exists():
        raise RuntimeError("Extracao do HOWA nao produziu dataset/labels.txt.")
    return extracted_root / "dataset"


def copy_dataset_entry(
    *,
    source_image: Path,
    split: str,
    target_stem: str,
    yolo_lines: list[str],
) -> None:
    target_image = PROCESSED_DIR / "images" / split / f"{target_stem}{source_image.suffix.lower()}"
    target_label = PROCESSED_DIR / "labels" / split / f"{target_stem}.txt"
    shutil.copy2(source_image, target_image)
    target_label.write_text("\n".join(yolo_lines) + "\n", encoding="utf-8")


def collect_taco_material_annotations(
    *,
    annotations: dict[str, object],
    mapping: dict[str, str],
) -> tuple[dict[int, list[str]], dict[int, set[str]], Counter[str]]:
    categories = {entry["id"]: entry["name"] for entry in annotations["categories"]}  # type: ignore[index]
    images = {entry["id"]: entry for entry in annotations["images"]}  # type: ignore[index]
    grouped_annotations: dict[int, list[str]] = defaultdict(list)
    grouped_category_names: dict[int, set[str]] = defaultdict(set)
    counts: Counter[str] = Counter()

    for annotation in annotations["annotations"]:  # type: ignore[index]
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
        grouped_category_names[annotation["image_id"]].add(category_name)
        counts[target_label] += 1

    return grouped_annotations, grouped_category_names, counts


def prepare_taco_material_dataset() -> dict[str, int]:
    taco_root = ensure_taco_extracted()
    mapping = load_json(TACO_MAPPING_PATH)
    if not isinstance(mapping, dict):
        raise RuntimeError("Mapeamento TACO invalido.")

    annotations = load_json(taco_root / "data" / "annotations.json")
    if not isinstance(annotations, dict):
        raise RuntimeError("annotations.json do TACO invalido.")

    images = {entry["id"]: entry for entry in annotations["images"]}  # type: ignore[index]
    grouped_annotations, grouped_category_names, counts = collect_taco_material_annotations(
        annotations=annotations,
        mapping=mapping,
    )

    copied_images: set[int] = set()
    boosted_copies = 0
    boosted_images = 0

    for image_id, yolo_lines in grouped_annotations.items():
        image_info = images[image_id]
        source_image = taco_root / "data" / image_info["file_name"]
        if not source_image.is_file():
            continue
        split = resolve_split(str(image_info["file_name"]))
        base_stem = f"taco_{image_id:06d}"
        copy_dataset_entry(
            source_image=source_image,
            split=split,
            target_stem=base_stem,
            yolo_lines=yolo_lines,
        )
        copied_images.add(image_id)

        boost_multiplier = max(
            (TACO_CONTEXT_BOOSTS.get(name, 1) for name in grouped_category_names.get(image_id, set())),
            default=1,
        )
        if boost_multiplier > 1:
            boosted_images += 1
            for duplicate_index in range(1, boost_multiplier):
                boosted_copies += 1
                copy_dataset_entry(
                    source_image=source_image,
                    split=split,
                    target_stem=f"{base_stem}_ctx{duplicate_index}",
                    yolo_lines=yolo_lines,
                )

    stats = {key: counts.get(key, 0) for key in (*CLASS_TO_INDEX.keys(),)}
    stats["images_total"] = len(copied_images)
    stats["boosted_images"] = boosted_images
    stats["boosted_copies"] = boosted_copies
    return stats


def build_howa_yolo_lines(
    *,
    annotation_path: Path,
    mapping: dict[str, str],
) -> tuple[list[str], Counter[str]]:
    payload = load_json(annotation_path)
    if not isinstance(payload, dict):
        raise RuntimeError(f"Anotacao HOWA invalida: {annotation_path}")

    image_width = float(payload["imageWidth"])
    image_height = float(payload["imageHeight"])
    lines: list[str] = []
    counts: Counter[str] = Counter()

    for shape in payload.get("shapes", []):
        label = str(shape.get("label", "")).strip()
        target_label = mapping.get(label)
        if target_label is None:
            continue
        points = shape.get("points")
        if not isinstance(points, list) or len(points) < 2:
            continue
        bbox = polygon_points_to_bbox(points)
        yolo_bbox = coco_bbox_to_yolo(
            list(bbox),
            image_width=image_width,
            image_height=image_height,
        )
        lines.append(format_yolo_line(CLASS_TO_INDEX[target_label], yolo_bbox))
        counts[target_label] += 1

    return lines, counts


def prepare_howa_material_dataset() -> dict[str, int]:
    howa_root = ensure_howa_extracted()
    stats = {key: 0 for key in (*CLASS_TO_INDEX.keys(), "images_total")}
    if howa_root is None:
        return stats

    mapping = load_json(HOWA_MAPPING_PATH)
    if not isinstance(mapping, dict):
        raise RuntimeError("Mapeamento HOWA invalido.")

    for split_dir in howa_root.iterdir():
        if not split_dir.is_dir():
            continue
        split = normalize_split_name(split_dir.name)
        for annotation_path in sorted(split_dir.glob("*.json")):
            source_image = annotation_path.with_suffix(".png")
            if not source_image.is_file():
                continue
            yolo_lines, counts = build_howa_yolo_lines(
                annotation_path=annotation_path,
                mapping=mapping,
            )
            if not yolo_lines:
                continue
            target_stem = f"howa_{split}_{annotation_path.stem}"
            copy_dataset_entry(
                source_image=source_image,
                split=split,
                target_stem=target_stem,
                yolo_lines=yolo_lines,
            )
            stats["images_total"] += 1
            for key, value in counts.items():
                stats[key] += value

    return stats


def count_processed_dataset_files(processed_dir: Path = PROCESSED_DIR) -> dict[str, int]:
    counts: dict[str, int] = {}
    for kind in ("images", "labels"):
        for split in SPLITS:
            split_dir = processed_dir / kind / split
            counts[f"{kind}_{split}"] = sum(
                1
                for file_path in split_dir.iterdir()
                if file_path.is_file() and file_path.name != ".gitkeep"
            ) if split_dir.exists() else 0
    return counts


def update_active_dataset_metadata(
    *,
    prepared: bool,
    taco_stats: dict[str, int],
    howa_stats: dict[str, int],
    processed_counts: dict[str, int],
) -> None:
    metadata = load_json(ACTIVE_DATASET)
    if not isinstance(metadata, dict):
        raise RuntimeError("datasets/active_dataset.json invalido.")
    metadata["prepared"] = prepared
    metadata["status"] = "prepared" if prepared else "configured"
    metadata["product_taxonomy"] = list(CLASS_TO_INDEX.keys())
    metadata["training_strategy"] = {
        "sources": ["TACO v0.2", "HOWA v1"] if howa_stats["images_total"] > 0 else ["TACO v0.2"],
        "context_boosts": TACO_CONTEXT_BOOSTS,
        "fallback_class": "lixo_geral",
    }
    sources = metadata.get("sources")
    if isinstance(sources, list):
        for source in sources:
            if not isinstance(source, dict):
                continue
            if source.get("name") == "HOWA v1":
                source["status"] = "materialized" if howa_stats["images_total"] > 0 else "downloaded_not_materialized"
            elif source.get("name") == "TACO v0.2":
                source["status"] = "materialized"
    metadata["materialized_sources"] = [
        {
            "name": "TACO v0.2",
            "status": "ready",
            "stats": taco_stats,
        },
        {
            "name": "HOWA v1",
            "status": "ready" if howa_stats["images_total"] > 0 else "downloaded_not_materialized",
            "stats": howa_stats if howa_stats["images_total"] > 0 else {
                "archive_md5": "b6614b20b9e36003fdca6291934ff130",
                "images_total": 0,
            },
        },
    ]
    metadata["processed_counts"] = processed_counts
    save_json(ACTIVE_DATASET, metadata)


def main() -> int:
    ensure_clean_processed_dataset()
    taco_stats = prepare_taco_material_dataset()
    howa_stats = prepare_howa_material_dataset()
    processed_counts = count_processed_dataset_files()
    prepared = processed_counts["images_train"] > 0 and processed_counts["labels_train"] > 0
    update_active_dataset_metadata(
        prepared=prepared,
        taco_stats=taco_stats,
        howa_stats=howa_stats,
        processed_counts=processed_counts,
    )
    print("OK: dataset material preparado.")
    print(f"- taco_stats: {taco_stats}")
    print(f"- howa_stats: {howa_stats}")
    print(f"- processed_counts: {processed_counts}")
    return 0 if prepared else 1


if __name__ == "__main__":
    raise SystemExit(main())
