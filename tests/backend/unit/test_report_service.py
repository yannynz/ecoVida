from __future__ import annotations

import io
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.session import bootstrap_database
from app.schemas.analysis import AnalysisCreateInput
from app.schemas.auth import RegisterInput
from app.services.analysis_service import AnalysisService
from app.services.auth_service import AuthService
from app.services.file_storage_service import FileStorageService
from app.services.model_service import ModelInferenceResult
from app.services.report_service import ReportNotFoundError, ReportService


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(
                type("Detection", (), {"label": "plastic", "conf": 0.91, "bbox": (1, 2, 3, 4)})(),
            ),
            counts={"plastico": 1, "metal": 1},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


class ReportServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory(prefix="ecovida-report-unit-")
        self.temp_root = Path(self._temp_dir.name)
        self.database_url = f"sqlite:///{self.temp_root / 'phase07.db'}"
        bootstrap_database(self.database_url)

        auth_service = AuthService(database_url=self.database_url)
        self.user = auth_service.register_user(
            RegisterInput(full_name="Report User", email="report@eco.local", password="123456")
        )
        self.other_user = auth_service.register_user(
            RegisterInput(full_name="Other User", email="other-report@eco.local", password="123456")
        )

        self.file_storage = FileStorageService(
            storage_root=self.temp_root / "storage",
            project_root=self.temp_root,
        )
        self.analysis_service = AnalysisService(
            database_url=self.database_url,
            model_service=FakeModelService(),
            file_storage_service=self.file_storage,
        )
        self.report_service = ReportService(
            database_url=self.database_url,
            storage_root=self.temp_root / "storage",
            project_root=self.temp_root,
        )

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def test_get_or_create_report_generates_single_persisted_pdf(self) -> None:
        analysis = self.analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=self.user.id,
                source_type="upload",
                file_name="sample.png",
                content_type="image/png",
                payload=self._build_image_bytes(),
            )
        )

        first = self.report_service.get_or_create_report(self.user.id, analysis.id)
        second = self.report_service.get_or_create_report(self.user.id, analysis.id)

        self.assertEqual(first.id, second.id)
        self.assertEqual(first.report_path, second.report_path)

        report_bytes = (self.temp_root / first.report_path).read_bytes()
        self.assertTrue(report_bytes.startswith(b"%PDF"))

    def test_report_download_respects_user_ownership(self) -> None:
        analysis = self.analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=self.user.id,
                source_type="camera",
                file_name="capture.jpg",
                content_type="image/jpeg",
                payload=self._build_image_bytes(format_name="JPEG"),
            )
        )

        with self.assertRaises(ReportNotFoundError):
            self.report_service.get_or_create_report(self.other_user.id, analysis.id)

    def _build_image_bytes(self, format_name: str = "PNG") -> bytes:
        image = Image.fromarray(np.zeros((30, 30, 3), dtype=np.uint8), mode="RGB")
        buffer = io.BytesIO()
        image.save(buffer, format=format_name)
        return buffer.getvalue()


if __name__ == "__main__":
    unittest.main()
