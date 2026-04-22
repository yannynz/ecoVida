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
from app.schemas.analysis import AnalysisCreateInput, DetectionRecord
from app.schemas.auth import LoginInput, RegisterInput
from app.schemas.onboarding import CompleteOnboardingInput
from app.services.analysis_service import AnalysisService
from app.services.auth_service import AuthService
from app.services.file_storage_service import FileStorageService
from app.services.model_service import ModelInferenceResult
from app.services.onboarding_service import OnboardingService
from app.services.report_service import ReportService


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(
                DetectionRecord(label="plastico", conf=0.93, bbox=(1, 1, 10, 10)),
                DetectionRecord(label="metal", conf=0.88, bbox=(5, 5, 14, 14)),
            ),
            counts={"plastico": 1, "metal": 1},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


class AuthenticatedMainFlowIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory(prefix="ecovida-authenticated-flow-")
        self.temp_root = Path(self._temp_dir.name)
        self.database_url = f"sqlite:///{self.temp_root / 'phase10.db'}"
        bootstrap_database(self.database_url)

        self.auth_service = AuthService(database_url=self.database_url)
        self.onboarding_service = OnboardingService(database_url=self.database_url)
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

    def test_authenticated_main_flow_registers_logs_in_onboards_analyzes_and_reports(self) -> None:
        user = self.auth_service.register_user(
            RegisterInput(full_name="Flow User", email="flow@eco.local", password="123456")
        )
        self.assertEqual(user.email, "flow@eco.local")

        session = self.auth_service.login_user(
            LoginInput(email="flow@eco.local", password="123456")
        )
        self.assertEqual(session.user.id, user.id)
        self.assertEqual(session.token_type, "bearer")

        current_user = self.auth_service.get_current_user(session.access_token)
        self.assertEqual(current_user.id, user.id)

        onboarding_before = self.onboarding_service.get_onboarding_state(user.id)
        self.assertTrue(onboarding_before.should_show)

        onboarding_after = self.onboarding_service.complete_onboarding(
            user.id,
            CompleteOnboardingInput(version="v1"),
        )
        self.assertFalse(onboarding_after.should_show)

        analysis = self.analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=user.id,
                source_type="upload",
                file_name="sample.png",
                content_type="image/png",
                payload=self._build_image_bytes(),
            )
        )
        self.assertEqual(analysis.counts, {"plastico": 1, "metal": 1})

        analyses = self.analysis_service.list_analyses(user.id)
        self.assertEqual(len(analyses), 1)
        self.assertEqual(analyses[0].id, analysis.id)

        details = self.analysis_service.get_analysis(user.id, analysis.id)
        self.assertEqual(len(details.detections), 2)
        self.assertIsNotNone(details.annotated_image_base64)

        report = self.report_service.get_or_create_report(user.id, analysis.id)
        report_bytes = (self.temp_root / report.report_path).read_bytes()
        self.assertTrue(report_bytes.startswith(b"%PDF"))

    def _build_image_bytes(self) -> bytes:
        image = Image.fromarray(np.zeros((32, 32, 3), dtype=np.uint8), mode="RGB")
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()


if __name__ == "__main__":
    unittest.main()

