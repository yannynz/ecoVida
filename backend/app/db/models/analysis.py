from __future__ import annotations

from dataclasses import dataclass

from ..contracts import TableDefinition


@dataclass(frozen=True, slots=True)
class AnalysisRecord:
    id: int | None
    user_id: int
    source_type: str
    source_image_path: str
    annotated_image_path: str | None
    counts_json: str
    detections_json: str
    model_version: str | None = None
    created_at: str | None = None


ANALYSIS_TABLE = TableDefinition(
    name="analyses",
    columns=(
        "id",
        "user_id",
        "source_type",
        "source_image_path",
        "annotated_image_path",
        "counts_json",
        "detections_json",
        "model_version",
        "created_at",
    ),
    foreign_keys=(("user_id", "users.id"),),
)
