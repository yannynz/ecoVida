from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
import io


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.db.session import bootstrap_database
from app.schemas.analysis import AnalysisCreateInput
from app.schemas.auth import RegisterInput
from app.services.analysis_service import AnalysisNotFoundError, AnalysisService
from app.services.auth_service import AuthService
from app.services.file_storage_service import FileStorageService
from app.services.model_service import ModelInferenceResult


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(),
            counts={"plastico": 2},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


class AnalysisServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory(prefix="ecovida-analysis-unit-")
        temp_root = Path(self._temp_dir.name)
        self.database_url = f"sqlite:///{temp_root / 'phase06.db'}"
        bootstrap_database(self.database_url)

        auth_service = AuthService(database_url=self.database_url)
        self.user = auth_service.register_user(
            RegisterInput(full_name="Analysis User", email="analysis@eco.local", password="123456")
        )
        self.other_user = auth_service.register_user(
            RegisterInput(full_name="Other User", email="other@eco.local", password="123456")
        )
        storage_service = FileStorageService(
            storage_root=temp_root / "storage",
            project_root=temp_root,
        )
        self.service = AnalysisService(
            database_url=self.database_url,
            model_service=FakeModelService(),
            file_storage_service=storage_service,
        )

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def test_create_list_and_get_analysis(self) -> None:
        analysis = self.service.create_analysis(
            AnalysisCreateInput(
                user_id=self.user.id,
                source_type="upload",
                file_name="sample.png",
                content_type="image/png",
                payload=self._build_image_bytes(),
            )
        )

        self.assertEqual(analysis.counts, {"plastico": 2})
        self.assertTrue(analysis.source_image_path.endswith(".png"))
        self.assertTrue(analysis.annotated_image_path.endswith(".jpg"))

        items = self.service.list_analyses(self.user.id)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].id, analysis.id)

        details = self.service.get_analysis(self.user.id, analysis.id)
        self.assertEqual(details.id, analysis.id)
        self.assertIsNotNone(details.annotated_image_base64)

    def test_get_analysis_respects_user_ownership(self) -> None:
        analysis = self.service.create_analysis(
            AnalysisCreateInput(
                user_id=self.user.id,
                source_type="camera",
                file_name="sample.jpg",
                content_type="image/jpeg",
                payload=self._build_image_bytes(),
            )
        )

        with self.assertRaises(AnalysisNotFoundError):
            self.service.get_analysis(self.other_user.id, analysis.id)

    def _build_image_bytes(self) -> bytes:
        image = Image.fromarray(np.zeros((20, 20, 3), dtype=np.uint8), mode="RGB")
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()


if __name__ == "__main__":
    unittest.main()
