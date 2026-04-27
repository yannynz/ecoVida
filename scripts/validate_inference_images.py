#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2


ROOT = Path(__file__).resolve().parent.parent
BACKEND_APP = ROOT / "backend" / "app"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Valida inferencia real do ECO Vida sobre uma pasta de imagens.")
    parser.add_argument(
        "--images-dir",
        type=Path,
        default=ROOT / "datasets" / "processed" / "ecovida-material-v1" / "images" / "test",
    )
    parser.add_argument("--limit", type=int, default=0, help="Limita a quantidade de imagens. 0 executa todas.")
    parser.add_argument("--must-detect", action="append", default=[], help="Nome de arquivo que deve ter deteccao.")
    parser.add_argument("--out", type=Path, default=ROOT / "storage" / "manual-probes" / "inference-validation.json")
    return parser.parse_args()


def load_model_service():
    sys.path.insert(0, str(BACKEND_APP))
    from main import model_service

    return model_service


def iter_images(images_dir: Path, limit: int, must_detect: set[str]) -> list[Path]:
    files = [path for path in sorted(images_dir.iterdir()) if path.suffix.lower() in IMAGE_SUFFIXES]
    selected = files[:limit] if limit > 0 else files
    selected_names = {path.name for path in selected}
    for file_name in sorted(must_detect):
        forced_path = images_dir / file_name
        if forced_path.is_file() and forced_path.name not in selected_names:
            selected.append(forced_path)
            selected_names.add(forced_path.name)
    return selected


def main() -> int:
    args = parse_args()
    if not args.images_dir.is_dir():
        print(f"ERRO: pasta de imagens ausente: {args.images_dir}", file=sys.stderr)
        return 2

    model_service = load_model_service()
    must_detect = set(args.must_detect)
    files = iter_images(args.images_dir, args.limit, must_detect)
    summary: dict[str, object] = {
        "images_dir": str(args.images_dir),
        "total": len(files),
        "detected": 0,
        "empty": 0,
        "unreadable": [],
        "by_class": {},
        "must_detect_failures": [],
        "samples": [],
    }
    by_class: dict[str, int] = {}
    samples: list[dict[str, object]] = []
    must_detect_failures: list[str] = []
    unreadable: list[str] = []

    for image_path in files:
        image = cv2.imread(str(image_path))
        if image is None:
            unreadable.append(image_path.name)
            continue

        result = model_service.analyze_image(image)
        if result.counts:
            summary["detected"] = int(summary["detected"]) + 1
        else:
            summary["empty"] = int(summary["empty"]) + 1
            if image_path.name in must_detect:
                must_detect_failures.append(image_path.name)

        for label, count in result.counts.items():
            by_class[label] = by_class.get(label, 0) + int(count)

        if len(samples) < 80 or image_path.name in must_detect:
            samples.append(
                {
                    "file": image_path.name,
                    "counts": result.counts,
                    "detections": [
                        {"label": item.label, "conf": item.conf, "bbox": list(item.bbox)}
                        for item in result.detections[:5]
                    ],
                }
            )

    summary["by_class"] = by_class
    summary["samples"] = samples
    summary["unreadable"] = unreadable
    summary["must_detect_failures"] = must_detect_failures

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(summary, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if must_detect_failures or unreadable else 0


if __name__ == "__main__":
    raise SystemExit(main())
