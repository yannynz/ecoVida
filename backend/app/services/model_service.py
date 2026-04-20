from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

try:
    from ..core.taxonomy import canonicalize_material_label
    from ..schemas.analysis import DetectionRecord
except ImportError:
    from core.taxonomy import canonicalize_material_label
    from schemas.analysis import DetectionRecord


@dataclass(frozen=True, slots=True)
class ModelInferenceResult:
    detections: tuple[DetectionRecord, ...]
    counts: dict[str, int]
    annotated_image_bgr: np.ndarray
    model_version: str


class ModelService:
    def __init__(self, *, detector: Any, model_path: str) -> None:
        self.detector = detector
        self.model_path = model_path

    def analyze_image(self, image_bgr: np.ndarray) -> ModelInferenceResult:
        detections_raw = self.detector.predict(image_bgr)
        detections: list[DetectionRecord] = []
        counts: dict[str, int] = {}

        for item in detections_raw:
            label = canonicalize_material_label(str(item.get("label", "unknown")))
            bbox = tuple(int(value) for value in item.get("bbox", (0, 0, 0, 0)))
            conf = float(item.get("conf", 0.0))
            detection = DetectionRecord(label=label, conf=round(conf, 4), bbox=bbox)
            detections.append(detection)
            counts[label] = counts.get(label, 0) + 1

        draw_payload = [
            {"label": item.label, "conf": item.conf, "bbox": list(item.bbox)}
            for item in detections
        ]
        annotated = self._draw_annotated_image(image_bgr, draw_payload)

        return ModelInferenceResult(
            detections=tuple(detections),
            counts=counts,
            annotated_image_bgr=annotated,
            model_version=Path(self.model_path).name,
        )

    def _draw_annotated_image(self, image_bgr: np.ndarray, draw_payload: list[dict[str, object]]) -> np.ndarray:
        try:
            from ..utils import draw_boxes
        except (ImportError, ModuleNotFoundError):
            try:
                from utils import draw_boxes
            except (ImportError, ModuleNotFoundError):
                return image_bgr.copy()

        return draw_boxes(image_bgr, draw_payload, self.detector.names)
