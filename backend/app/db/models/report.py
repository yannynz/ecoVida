from __future__ import annotations

from dataclasses import dataclass

from ..contracts import TableDefinition


@dataclass(frozen=True, slots=True)
class ReportRecord:
    id: int | None
    analysis_id: int
    report_path: str
    format: str
    created_at: str | None = None


REPORT_TABLE = TableDefinition(
    name="reports",
    columns=(
        "id",
        "analysis_id",
        "report_path",
        "format",
        "created_at",
    ),
    foreign_keys=(("analysis_id", "analyses.id"),),
)
