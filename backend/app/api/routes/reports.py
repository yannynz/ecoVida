from __future__ import annotations

try:
    from ...schemas.report import ReportDetails
except ImportError:
    from schemas.report import ReportDetails


def serialize_report_metadata(report: ReportDetails) -> dict[str, object]:
    return {
        "relatorio": {
            "id": report.id,
            "analysis_id": report.analysis_id,
            "report_path": report.report_path,
            "format": report.format,
            "file_name": report.file_name,
            "mime_type": report.mime_type,
            "created_at": report.created_at,
        }
    }

