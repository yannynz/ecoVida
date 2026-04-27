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
        if not detections_raw:
            detections_raw = self._detect_dark_urban_pile_fallback(image_bgr)
        if not detections_raw:
            detections_raw = self._detect_low_conf_material_fallback(image_bgr)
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
        candidates: list[dict[str, object]] = []
        seed: dict[str, object] | None = None

        for item in fallback_raw:
            label = canonicalize_material_label(str(item.get("label", "unknown")))
            if label not in {"lixo_geral", "plastico"}:
                continue
            conf = float(item.get("conf", 0.0))
            if conf < self.no_detection_fallback_min_conf:
                continue
            bbox = tuple(int(value) for value in item.get("bbox", (0, 0, 0, 0)))
            x1, y1, x2, y2 = bbox
            area_ratio = max(float(x2 - x1), 0.0) * max(float(y2 - y1), 0.0) / image_area
            if area_ratio < self.no_detection_fallback_min_area_ratio:
                continue
            if area_ratio > 0.35:
                continue
            candidate = {"label": label, "conf": conf, "bbox": list(bbox)}
            candidates.append(candidate)
            if label == "lixo_geral" and (seed is None or conf > float(seed["conf"])):
                seed = candidate

        if seed is None:
            return []

        cluster = self._build_fallback_cluster(seed, candidates)
        bbox = self._bbox_union([tuple(item["bbox"]) for item in cluster])
        refined_bbox = self._refine_dark_object_bbox(image_bgr, bbox)
        confidence = max(float(item["conf"]) for item in cluster)
        return [
            {
                "label": "lixo_geral",
                "conf": confidence,
                "bbox": list(refined_bbox),
            }
        ]

    def _detect_low_conf_material_fallback(self, image_bgr: np.ndarray) -> list[dict[str, object]]:
        try:
            fallback_raw = self.detector.predict(image_bgr, conf=self.no_detection_fallback_conf)
        except TypeError:
            return []

        image_height, image_width = image_bgr.shape[:2]
        image_area = max(float(image_height * image_width), 1.0)
        material_labels = {"papel", "plastico", "vidro", "metal"}
        candidates: list[dict[str, object]] = []

        for item in fallback_raw:
            label = canonicalize_material_label(str(item.get("label", "unknown")))
            if label not in material_labels:
                continue
            conf = float(item.get("conf", 0.0))
            if conf < self.no_detection_fallback_min_conf:
                continue
            bbox = tuple(int(value) for value in item.get("bbox", (0, 0, 0, 0)))
            x1, y1, x2, y2 = bbox
            box_width = max(float(x2 - x1), 0.0)
            box_height = max(float(y2 - y1), 0.0)
            area_ratio = box_width * box_height / image_area
            if area_ratio < 0.006 or area_ratio > 0.18:
                continue
            if box_width <= 0 or box_height <= 0:
                continue
            aspect_ratio = box_width / box_height
            if aspect_ratio < 0.25 or aspect_ratio > 4.0:
                continue
            candidates.append({"label": label, "conf": conf, "bbox": list(bbox)})

        if not candidates:
            return []

        seed = max(candidates, key=lambda item: float(item["conf"]))
        cluster = self._build_fallback_cluster(seed, candidates)
        if len(cluster) < 2:
            return []

        label_scores: dict[str, float] = {}
        for item in cluster:
            label = str(item["label"])
            label_scores[label] = label_scores.get(label, 0.0) + float(item["conf"])

        if "metal" in label_scores and label_scores["metal"] >= self.no_detection_fallback_min_conf * 1.4:
            label = "metal"
        else:
            label = max(label_scores.items(), key=lambda item: item[1])[0]

        selected_label_boxes = [tuple(item["bbox"]) for item in cluster if item["label"] == label]
        if not selected_label_boxes:
            selected_label_boxes = [tuple(item["bbox"]) for item in cluster]
        bbox = self._bbox_union(selected_label_boxes)
        return [
            {
                "label": label,
                "conf": max(float(item["conf"]) for item in cluster),
                "bbox": list(bbox),
            }
        ]

    def _detect_dark_urban_pile_fallback(self, image_bgr: np.ndarray) -> list[dict[str, object]]:
        try:
            import cv2
        except (ImportError, ModuleNotFoundError):
            return []

        image_height, image_width = image_bgr.shape[:2]
        image_area = max(float(image_height * image_width), 1.0)
        gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
        mask = (gray < 90).astype("uint8")
        _, _, stats, _ = cv2.connectedComponentsWithStats(mask, 8)

        components: list[tuple[int, int, int, int, int]] = []
        for row in stats[1:]:
            x, y, width, height, area = (int(value) for value in row)
            area_ratio = float(area) / image_area
            extent = float(area) / max(float(width * height), 1.0)
            center_y_ratio = float(y + height / 2.0) / max(float(image_height), 1.0)

            if area_ratio < 0.002 or area_ratio > 0.15:
                continue
            if extent < 0.18:
                continue
            if y + height < image_height * 0.34 or center_y_ratio < 0.32:
                continue
            if x <= 2 or x + width >= image_width - 2:
                continue

            components.append((x, y, x + width, y + height, area))

        if not components:
            return []

        seed = max(components, key=lambda item: item[4] * (1.0 + item[3] / max(float(image_height), 1.0)))
        seed_width = max(seed[2] - seed[0], 1)
        seed_height = max(seed[3] - seed[1], 1)
        seed_area_ratio = float(seed[4]) / image_area
        if seed_area_ratio < 0.01:
            return []

        cluster = [seed]
        for component in components:
            if component == seed:
                continue
            center_x = (component[0] + component[2]) / 2.0
            center_y = (component[1] + component[3]) / 2.0
            inside_horizontal_band = seed[0] - seed_width * 0.35 <= center_x <= seed[2] + seed_width * 0.15
            inside_vertical_band = seed[1] - seed_height * 0.85 <= center_y <= seed[3] + seed_height * 0.45
            if inside_horizontal_band and inside_vertical_band:
                cluster.append(component)

        if len(cluster) < 3:
            return []

        bbox = self._bbox_union([(item[0], item[1], item[2], item[3]) for item in cluster])
        x1, y1, x2, y2 = bbox
        bbox_area_ratio = float((x2 - x1) * (y2 - y1)) / image_area
        if bbox_area_ratio < 0.05 or bbox_area_ratio > 0.35:
            return []

        roi = image_bgr[y1:y2, x1:x2]
        if roi.size == 0:
            return []

        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        roi_area = max(float(roi.shape[0] * roi.shape[1]), 1.0)
        dark_ratio = float((roi_gray < 90).sum()) / roi_area
        color_ratio = float(((hsv[:, :, 1] > 55) & (hsv[:, :, 2] > 80)).sum()) / roi_area
        white_ratio = float(((hsv[:, :, 1] < 45) & (hsv[:, :, 2] > 145)).sum()) / roi_area
        edges = cv2.Canny(roi_gray, 60, 160)
        edge_ratio = float((edges > 0).sum()) / roi_area

        if dark_ratio < 0.22 or dark_ratio > 0.75:
            return []
        if edge_ratio < 0.12:
            return []
        if color_ratio + white_ratio < 0.08:
            return []

        refined_bbox = (
            max(x1 - 4, 0),
            max(y1 - 4, 0),
            min(x2 + 4, image_width),
            min(y2 + 4, image_height),
        )
        return [
            {
                "label": "lixo_geral",
                "conf": 0.011,
                "bbox": list(refined_bbox),
            }
        ]

    def _build_fallback_cluster(
        self,
        seed: dict[str, object],
        candidates: list[dict[str, object]],
    ) -> list[dict[str, object]]:
        cluster = [seed]
        cluster_bbox = tuple(seed["bbox"])
        changed = True

        while changed:
            changed = False
            for candidate in candidates:
                if candidate in cluster:
                    continue
                candidate_bbox = tuple(candidate["bbox"])
                if self._intersection_over_min_area(cluster_bbox, candidate_bbox) < 0.03:
                    continue
                cluster.append(candidate)
                cluster_bbox = self._bbox_union([cluster_bbox, candidate_bbox])
                changed = True

        return cluster

    def _bbox_union(self, boxes: list[tuple[int, int, int, int]]) -> tuple[int, int, int, int]:
        return (
            min(box[0] for box in boxes),
            min(box[1] for box in boxes),
            max(box[2] for box in boxes),
            max(box[3] for box in boxes),
        )

    def _intersection_over_min_area(
        self,
        left: tuple[int, int, int, int],
        right: tuple[int, int, int, int],
    ) -> float:
        x1 = max(left[0], right[0])
        y1 = max(left[1], right[1])
        x2 = min(left[2], right[2])
        y2 = min(left[3], right[3])
        intersection = max(x2 - x1, 0) * max(y2 - y1, 0)
        if intersection <= 0:
            return 0.0

        left_area = max(left[2] - left[0], 0) * max(left[3] - left[1], 0)
        right_area = max(right[2] - right[0], 0) * max(right[3] - right[1], 0)
        return float(intersection) / max(float(min(left_area, right_area)), 1.0)

    def _refine_dark_object_bbox(
        self,
        image_bgr: np.ndarray,
        bbox: tuple[int, int, int, int],
    ) -> tuple[int, int, int, int]:
        height, width = image_bgr.shape[:2]
        x1, y1, x2, y2 = bbox
        x1 = max(min(x1, width - 1), 0)
        y1 = max(min(y1, height - 1), 0)
        x2 = max(min(x2, width), x1 + 1)
        y2 = max(min(y2, height), y1 + 1)

        roi = image_bgr[y1:y2, x1:x2]
        if roi.size == 0:
            return bbox

        dark_mask = np.max(roi, axis=2) < 115
        min_dark_pixels = max(int(roi.shape[0] * roi.shape[1] * 0.01), 12)
        if int(dark_mask.sum()) < min_dark_pixels:
            return (x1, y1, x2, y2)

        row_counts = dark_mask.sum(axis=1)
        col_counts = dark_mask.sum(axis=0)
        valid_rows = np.where(row_counts >= max(int(roi.shape[1] * 0.04), 4))[0]
        strong_rows = np.where(row_counts >= max(int(roi.shape[1] * 0.08), 8))[0]
        valid_cols = np.where(col_counts >= max(int(roi.shape[0] * 0.04), 4))[0]
        if len(valid_rows) == 0 or len(valid_cols) == 0:
            ys, xs = np.where(dark_mask)
        else:
            ys = valid_rows
            xs = valid_cols

        padding = 4
        if len(strong_rows) > 0:
            strong_height = max(int(strong_rows.max() - strong_rows.min()), 1)
            refined_y1 = y1 + int(strong_rows.min()) - max(int(strong_height * 0.35), padding)
        else:
            refined_y1 = y1 + int(ys.min()) - padding

        refined = (
            max(x1 + int(xs.min()) - padding, 0),
            max(refined_y1, 0),
            min(x1 + int(xs.max()) + padding, width),
            min(y1 + int(ys.max()) + padding, height),
        )
        refined_area = max(refined[2] - refined[0], 0) * max(refined[3] - refined[1], 0)
        original_area = max(x2 - x1, 0) * max(y2 - y1, 0)
        if refined_area < original_area * 0.2:
            return (x1, y1, x2, y2)
        return refined

    def _draw_annotated_image(self, image_bgr: np.ndarray, draw_payload: list[dict[str, object]]) -> np.ndarray:
        try:
            from ..utils import draw_boxes
        except (ImportError, ModuleNotFoundError):
            try:
                from utils import draw_boxes
            except (ImportError, ModuleNotFoundError):
                return image_bgr.copy()

        return draw_boxes(image_bgr, draw_payload, self.detector.names)
