from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ReportDetails:
    id: int
    analysis_id: int
    report_path: str
    format: str
    file_name: str
    mime_type: str
    created_at: str | None = None

