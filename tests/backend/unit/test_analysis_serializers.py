from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.api.routes.analyses import serialize_analysis_created, serialize_analysis_response
from app.schemas.analysis import AnalysisDetails


def make_analysis_details(*, counts: dict[str, int]) -> AnalysisDetails:
    return AnalysisDetails(
        id=7,
        user_id=3,
        source_type="upload",
        source_image_path="storage/uploads/test.jpg",
        source_image_base64=None,
        annotated_image_path="storage/annotated/test.jpg",
        annotated_image_base64=None,
        counts=counts,
        detections=(),
        model_version="best.pt",
        created_at="2026-04-22T00:00:00Z",
    )


class AnalysisSerializersTests(unittest.TestCase):
    def test_serialize_analysis_created_reports_no_detection_message(self) -> None:
        payload = serialize_analysis_created(make_analysis_details(counts={}))
        self.assertEqual(payload["mensagem"], "Nao foi detectado nenhum lixo nesta imagem.")

    def test_serialize_analysis_response_keeps_success_message_when_counts_exist(self) -> None:
        payload = serialize_analysis_response(make_analysis_details(counts={"lixo_geral": 1}))
        self.assertEqual(payload["mensagem"], "Analise criada com sucesso.")


if __name__ == "__main__":
    unittest.main()
