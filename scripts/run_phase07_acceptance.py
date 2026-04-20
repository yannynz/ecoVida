#!/usr/bin/env python3
from __future__ import annotations

import io
from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parent.parent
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
            detections=(),
            counts={"metal": 1},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


def build_image_bytes() -> bytes:
    image = Image.fromarray(np.zeros((28, 28, 3), dtype=np.uint8), mode="RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG")
    return buffer.getvalue()


def run_phase07_acceptance() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase07-acceptance-") as temp_dir:
        temp_root = Path(temp_dir)
        database_url = f"sqlite:///{temp_root / 'phase07-acceptance.db'}"
        bootstrap_database(database_url)

        auth_service = AuthService(database_url=database_url)
        user_a = auth_service.register_user(
            RegisterInput(full_name="User A", email="usera-phase07@eco.local", password="123456")
        )
        user_b = auth_service.register_user(
            RegisterInput(full_name="User B", email="userb-phase07@eco.local", password="123456")
        )

        file_storage_service = FileStorageService(
            storage_root=temp_root / "storage",
            project_root=temp_root,
        )
        analysis_service = AnalysisService(
            database_url=database_url,
            model_service=FakeModelService(),
            file_storage_service=file_storage_service,
        )
        report_service = ReportService(
            database_url=database_url,
            storage_root=temp_root / "storage",
            project_root=temp_root,
        )

        analysis_a = analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=user_a.id,
                source_type="camera",
                file_name="capture.jpg",
                content_type="image/jpeg",
                payload=build_image_bytes(),
            )
        )
        analysis_b = analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=user_b.id,
                source_type="upload",
                file_name="upload.jpg",
                content_type="image/jpeg",
                payload=build_image_bytes(),
            )
        )

        report_a_first = report_service.get_or_create_report(user_a.id, analysis_a.id)
        report_a_second = report_service.get_or_create_report(user_a.id, analysis_a.id)

        if report_a_first.id != report_a_second.id:
            errors.append("A mesma analise nao deveria gerar relatorios duplicados.")
        if not (temp_root / report_a_first.report_path).is_file():
            errors.append("O relatorio do usuario A nao foi persistido corretamente.")

        try:
            report_service.get_or_create_report(user_a.id, analysis_b.id)
            errors.append("Usuario A nao deveria baixar o relatorio da analise do usuario B.")
        except ReportNotFoundError:
            pass

    return errors


def main() -> int:
    errors = run_phase07_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 07 validado com sucesso.")
    print("- relatorio gerado por analise confirmado")
    print("- reutilizacao do relatorio persistido confirmada")
    print("- bloqueio entre usuarios confirmado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
