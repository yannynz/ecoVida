#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
import sys
import tempfile

import numpy as np
from PIL import Image
import io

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


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(),
            counts={"plastico": 1, "papel": 1},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


def build_image_bytes() -> bytes:
    image = Image.fromarray(np.zeros((24, 24, 3), dtype=np.uint8), mode="RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def validate_phase06_analysis() -> list[str]:
    errors: list[str] = []
    main_source = (ROOT / "backend" / "app" / "main.py").read_text(encoding="utf-8")

    for route_path in ("/analyses", "/analyses/{analysis_id}"):
        if route_path not in main_source:
            errors.append(f"Rota ausente em backend/app/main.py: {route_path}")

    with tempfile.TemporaryDirectory(prefix="ecovida-phase06-") as temp_dir:
        temp_root = Path(temp_dir)
        database_url = f"sqlite:///{temp_root / 'phase06.db'}"
        bootstrap_database(database_url)

        auth_service = AuthService(database_url=database_url)
        user = auth_service.register_user(
            RegisterInput(
                full_name="Phase 06 Validator",
                email="validator.phase06@ecovida.local",
                password="123456",
            )
        )
        service = AnalysisService(
            database_url=database_url,
            model_service=FakeModelService(),
            file_storage_service=FileStorageService(
                storage_root=temp_root / "storage",
                project_root=temp_root,
            ),
        )

        analysis = service.create_analysis(
            AnalysisCreateInput(
                user_id=user.id,
                source_type="upload",
                file_name="validator.png",
                content_type="image/png",
                payload=build_image_bytes(),
            )
        )

        if analysis.counts != {"plastico": 1, "papel": 1}:
            errors.append("Contagens persistidas nao correspondem ao resultado da inferencia.")
        if not analysis.source_image_path or not analysis.annotated_image_path:
            errors.append("Caminhos de storage da analise nao foram persistidos.")
        if len(service.list_analyses(user.id)) != 1:
            errors.append("Historico de analises nao retornou o item criado.")

    return errors


def main() -> int:
    errors = validate_phase06_analysis()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: fase 06 validada com sucesso.")
    print("- rotas de analise presentes no backend")
    print("- analise autenticada persistida")
    print("- historico autenticado disponivel")
    return 0


if __name__ == "__main__":
    sys.exit(main())
