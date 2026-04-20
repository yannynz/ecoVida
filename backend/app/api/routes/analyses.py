from __future__ import annotations

try:
    from ...schemas.analysis import AnalysisDetails, AnalysisSummary, DetectionRecord
except ImportError:
    from schemas.analysis import AnalysisDetails, AnalysisSummary, DetectionRecord


def serialize_detection(detection: DetectionRecord) -> dict[str, object]:
    return {
        "label": detection.label,
        "conf": detection.conf,
        "bbox": list(detection.bbox),
    }


def serialize_analysis_summary(summary: AnalysisSummary) -> dict[str, object]:
    return {
        "id": summary.id,
        "user_id": summary.user_id,
        "source_type": summary.source_type,
        "counts": summary.counts,
        "annotated_image_path": summary.annotated_image_path,
        "annotated_image_base64": summary.annotated_image_base64,
        "model_version": summary.model_version,
        "created_at": summary.created_at,
    }


def serialize_analysis_detail(details: AnalysisDetails) -> dict[str, object]:
    return {
        "id": details.id,
        "user_id": details.user_id,
        "source_type": details.source_type,
        "source_image_path": details.source_image_path,
        "source_image_base64": details.source_image_base64,
        "annotated_image_path": details.annotated_image_path,
        "annotated_image_base64": details.annotated_image_base64,
        "counts": details.counts,
        "detections": [serialize_detection(item) for item in details.detections],
        "model_version": details.model_version,
        "created_at": details.created_at,
    }


def serialize_analysis_created(details: AnalysisDetails) -> dict[str, object]:
    return {
        "mensagem": "Analise criada com sucesso.",
        "analise": serialize_analysis_detail(details),
    }


def serialize_analysis_list(items: list[AnalysisSummary]) -> dict[str, object]:
    return {
        "analises": [serialize_analysis_summary(item) for item in items],
    }


def serialize_analysis_response(details: AnalysisDetails) -> dict[str, object]:
    return {
        "analise": serialize_analysis_detail(details),
    }
