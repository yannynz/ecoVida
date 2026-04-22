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
    def __init__(
        self,
        *,
        detector: Any,
        model_path: str,
        no_detection_fallback_conf: float = 0.01,
        no_detection_fallback_min_conf: float = 0.01,
        no_detection_fallback_min_area_ratio: float = 0.03,
    ) -> None:
        self.detector = detector
        self.model_path = model_path
        self.no_detection_fallback_conf = no_detection_fallback_conf
        self.no_detection_fallback_min_conf = no_detection_fallback_min_conf
        self.no_detection_fallback_min_area_ratio = no_detection_fallback_min_area_ratio

    def analyze_image(self, image_bgr: np.ndarray) -> ModelInferenceResult:
        detections_raw = self.detector.predict(image_bgr)
        if not detections_raw:
            detections_raw = self._detect_no_detection_fallback(image_bgr)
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

    def _detect_no_detection_fallback(self, image_bgr: np.ndarray) -> list[dict[str, object]]:
        try:
            fallback_raw = self.detector.predict(image_bgr, conf=self.no_detection_fallback_conf)
        except TypeError:
            return []

        image_height, image_width = image_bgr.shape[:2]
        image_area = max(float(image_height * image_width), 1.0)
        selected: list[dict[str, object]] = []

        for item in fallback_raw:
            label = canonicalize_material_label(str(item.get("label", "unknown")))
            if label != "lixo_geral":
                continue
            conf = float(item.get("conf", 0.0))
            if conf < self.no_detection_fallback_min_conf:
                continue
            bbox = tuple(int(value) for value in item.get("bbox", (0, 0, 0, 0)))
            x1, y1, x2, y2 = bbox
            area_ratio = max(float(x2 - x1), 0.0) * max(float(y2 - y1), 0.0) / image_area
            if area_ratio < self.no_detection_fallback_min_area_ratio:
                continue
            selected.append(
                {
                    "label": label,
                    "conf": conf,
                    "bbox": list(bbox),
                }
            )

        if not selected:
            return []

        selected.sort(key=lambda item: float(item["conf"]), reverse=True)
        return [selected[0]]

    def _draw_annotated_image(self, image_bgr: np.ndarray, draw_payload: list[dict[str, object]]) -> np.ndarray:
        try:
            from ..utils import draw_boxes
        except (ImportError, ModuleNotFoundError):
            try:
                from utils import draw_boxes
            except (ImportError, ModuleNotFoundError):
                return image_bgr.copy()

        return draw_boxes(image_bgr, draw_payload, self.detector.names)
