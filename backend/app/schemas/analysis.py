from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DetectionRecord:
    label: str
    conf: float
    bbox: tuple[int, int, int, int]


@dataclass(frozen=True, slots=True)
class AnalysisCreateInput:
    user_id: int
    source_type: str
    file_name: str
    content_type: str | None
    payload: bytes


@dataclass(frozen=True, slots=True)
class AnalysisSummary:
    id: int
    user_id: int
    source_type: str
    counts: dict[str, int]
    annotated_image_path: str | None
    annotated_image_base64: str | None
    model_version: str | None
    created_at: str


@dataclass(frozen=True, slots=True)
class AnalysisDetails:
    id: int
    user_id: int
    source_type: str
    source_image_path: str
    source_image_base64: str | None
    annotated_image_path: str | None
    annotated_image_base64: str | None
    counts: dict[str, int]
    detections: tuple[DetectionRecord, ...]
    model_version: str | None
    created_at: str
