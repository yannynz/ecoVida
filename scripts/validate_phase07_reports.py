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
from app.services.report_service import ReportService


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(),
            counts={"papel": 1, "vidro": 2},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


def build_image_bytes() -> bytes:
    image = Image.fromarray(np.zeros((32, 32, 3), dtype=np.uint8), mode="RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def validate_phase07_reports() -> list[str]:
    errors: list[str] = []
    main_source = (ROOT / "backend" / "app" / "main.py").read_text(encoding="utf-8")
    if "/analyses/{analysis_id}/report" not in main_source:
        errors.append("Rota de relatorio ausente em backend/app/main.py.")

    with tempfile.TemporaryDirectory(prefix="ecovida-phase07-") as temp_dir:
        temp_root = Path(temp_dir)
        database_url = f"sqlite:///{temp_root / 'phase07.db'}"
        bootstrap_database(database_url)

        auth_service = AuthService(database_url=database_url)
        user = auth_service.register_user(
            RegisterInput(
                full_name="Phase 07 Validator",
                email="validator.phase07@ecovida.local",
                password="123456",
            )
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

        analysis = analysis_service.create_analysis(
            AnalysisCreateInput(
                user_id=user.id,
                source_type="upload",
                file_name="validator.png",
                content_type="image/png",
                payload=build_image_bytes(),
            )
        )
        report, report_bytes = report_service.get_report_file_bytes(user.id, analysis.id)

        if not report.report_path.endswith(".pdf"):
            errors.append("O relatorio persistido nao terminou com extensao .pdf.")
        if not report_bytes.startswith(b"%PDF"):
            errors.append("O arquivo gerado nao possui cabecalho PDF valido.")
        if not (temp_root / report.report_path).is_file():
            errors.append("O arquivo PDF nao foi persistido no storage temporario.")

    return errors


def main() -> int:
    errors = validate_phase07_reports()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 07 validada com sucesso.")
    print("- rota autenticada de relatorio presente")
    print("- PDF persistido por analise confirmado")
    print("- cabecalho PDF valido confirmado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
