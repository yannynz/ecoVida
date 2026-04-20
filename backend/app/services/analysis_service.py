from __future__ import annotations

import json

import numpy as np
from PIL import Image

try:
    from ..db.session import open_connection
    from ..schemas.analysis import AnalysisCreateInput, AnalysisDetails, AnalysisSummary, DetectionRecord
    from .file_storage_service import FileStorageService
    from .model_service import ModelService
except ImportError:
    from db.session import open_connection
    from schemas.analysis import AnalysisCreateInput, AnalysisDetails, AnalysisSummary, DetectionRecord
    from services.file_storage_service import FileStorageService
    from services.model_service import ModelService


class AnalysisServiceError(Exception):
    pass


class InvalidAnalysisInputError(AnalysisServiceError):
    pass


class AnalysisNotFoundError(AnalysisServiceError):
    pass


class AnalysisService:
    def __init__(
        self,
        *,
        database_url: str,
        model_service: ModelService,
        file_storage_service: FileStorageService,
    ) -> None:
        self.database_url = database_url
        self.model_service = model_service
        self.file_storage_service = file_storage_service

    def create_analysis(self, data: AnalysisCreateInput) -> AnalysisDetails:
        source_type = self._normalize_source_type(data.source_type)
        image_bgr = self._decode_image(data.payload)

        source_image_path = self.file_storage_service.save_source_bytes(
            user_id=data.user_id,
            source_type=source_type,
            payload=data.payload,
            file_name=data.file_name,
            content_type=data.content_type,
        )

        inference = self.model_service.analyze_image(image_bgr)
        annotated_image_path = self.file_storage_service.save_annotated_image(
            user_id=data.user_id,
            source_type=source_type,
            image_bgr=inference.annotated_image_bgr,
        )

        with open_connection(self.database_url) as connection:
            cursor = connection.execute(
                """
                INSERT INTO analyses (
                    user_id,
                    source_type,
                    source_image_path,
                    annotated_image_path,
                    counts_json,
                    detections_json,
                    model_version
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.user_id,
                    source_type,
                    source_image_path,
                    annotated_image_path,
                    json.dumps(inference.counts, ensure_ascii=True, sort_keys=True),
                    json.dumps(
                        [
                            {
                                "label": item.label,
                                "conf": item.conf,
                                "bbox": list(item.bbox),
                            }
                            for item in inference.detections
                        ],
                        ensure_ascii=True,
                    ),
                    inference.model_version,
                ),
            )
            analysis_id = int(cursor.lastrowid)
            connection.commit()

        return self.get_analysis(data.user_id, analysis_id)

    def list_analyses(self, user_id: int) -> list[AnalysisSummary]:
        with open_connection(self.database_url) as connection:
            rows = connection.execute(
                """
                SELECT
                    id,
                    user_id,
                    source_type,
                    counts_json,
                    annotated_image_path,
                    model_version,
                    created_at
                FROM analyses
                WHERE user_id = ?
                ORDER BY created_at DESC, id DESC
                """,
                (user_id,),
            ).fetchall()

        return [self._summary_from_row(row) for row in rows]

    def get_analysis(self, user_id: int, analysis_id: int) -> AnalysisDetails:
        with open_connection(self.database_url) as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    user_id,
                    source_type,
                    source_image_path,
                    annotated_image_path,
                    counts_json,
                    detections_json,
                    model_version,
                    created_at
                FROM analyses
                WHERE id = ? AND user_id = ?
                """,
                (analysis_id, user_id),
            ).fetchone()

        if not row:
            raise AnalysisNotFoundError("Analise nao encontrada.")

        counts = self._load_counts(row["counts_json"])
        detections = self._load_detections(row["detections_json"])

        return AnalysisDetails(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            source_type=row["source_type"],
            source_image_path=row["source_image_path"],
            source_image_base64=self.file_storage_service.encode_file_to_base64(row["source_image_path"]),
            annotated_image_path=row["annotated_image_path"],
            annotated_image_base64=self.file_storage_service.encode_file_to_base64(row["annotated_image_path"]),
            counts=counts,
            detections=detections,
            model_version=row["model_version"],
            created_at=row["created_at"],
        )

    def _summary_from_row(self, row) -> AnalysisSummary:
        return AnalysisSummary(
            id=int(row["id"]),
            user_id=int(row["user_id"]),
            source_type=row["source_type"],
            counts=self._load_counts(row["counts_json"]),
            annotated_image_path=row["annotated_image_path"],
            annotated_image_base64=self.file_storage_service.encode_file_to_base64(row["annotated_image_path"]),
            model_version=row["model_version"],
            created_at=row["created_at"],
        )

    def _decode_image(self, payload: bytes) -> np.ndarray:
        if not payload:
            raise InvalidAnalysisInputError("Nenhuma imagem foi enviada.")

        try:
            import cv2  # type: ignore

            np_arr = np.frombuffer(payload, np.uint8)
            image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if image_bgr is None:
                raise InvalidAnalysisInputError("Nao foi possivel ler a imagem enviada.")
            return image_bgr
        except ModuleNotFoundError:
            try:
                with Image.open(__import__("io").BytesIO(payload)) as image:
                    rgb = image.convert("RGB")
                    return np.array(rgb)[:, :, ::-1]
            except Exception as exc:  # pragma: no cover - defensive branch
                raise InvalidAnalysisInputError("Nao foi possivel ler a imagem enviada.") from exc

    def _normalize_source_type(self, source_type: str) -> str:
        normalized = source_type.strip().lower()
        if normalized not in {"upload", "camera"}:
            raise InvalidAnalysisInputError("source_type invalido. Use 'upload' ou 'camera'.")
        return normalized

    def _load_counts(self, value: str) -> dict[str, int]:
        raw = json.loads(value or "{}")
        return {str(key): int(raw[key]) for key in raw}

    def _load_detections(self, value: str) -> tuple[DetectionRecord, ...]:
        raw = json.loads(value or "[]")
        return tuple(
            DetectionRecord(
                label=str(item["label"]),
                conf=float(item["conf"]),
                bbox=tuple(int(part) for part in item["bbox"]),
            )
            for item in raw
        )
