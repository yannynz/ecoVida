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
from app.services.analysis_service import AnalysisNotFoundError, AnalysisService
from app.services.auth_service import AuthService
from app.services.file_storage_service import FileStorageService
from app.services.model_service import ModelInferenceResult


class FakeModelService:
    def analyze_image(self, image_bgr):
        return ModelInferenceResult(
            detections=(),
            counts={"metal": 1},
            annotated_image_bgr=image_bgr,
            model_version="best.pt",
        )


def build_image_bytes() -> bytes:
    image = Image.fromarray(np.zeros((24, 24, 3), dtype=np.uint8), mode="RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG")
    return buffer.getvalue()


def run_phase06_acceptance() -> list[str]:
    errors: list[str] = []

    with tempfile.TemporaryDirectory(prefix="ecovida-phase06-acceptance-") as temp_dir:
        temp_root = Path(temp_dir)
        database_url = f"sqlite:///{temp_root / 'phase06-acceptance.db'}"
        bootstrap_database(database_url)

        auth_service = AuthService(database_url=database_url)
        user_a = auth_service.register_user(
            RegisterInput(full_name="User A", email="usera@eco.local", password="123456")
        )
        user_b = auth_service.register_user(
            RegisterInput(full_name="User B", email="userb@eco.local", password="123456")
        )

        service = AnalysisService(
            database_url=database_url,
            model_service=FakeModelService(),
            file_storage_service=FileStorageService(
                storage_root=temp_root / "storage",
                project_root=temp_root,
            ),
        )

        analysis_a = service.create_analysis(
            AnalysisCreateInput(
                user_id=user_a.id,
                source_type="camera",
                file_name="capture.jpg",
                content_type="image/jpeg",
                payload=build_image_bytes(),
            )
        )
        analysis_b = service.create_analysis(
            AnalysisCreateInput(
                user_id=user_b.id,
                source_type="upload",
                file_name="upload.jpg",
                content_type="image/jpeg",
                payload=build_image_bytes(),
            )
        )

        if len(service.list_analyses(user_a.id)) != 1:
            errors.append("Usuario A deveria ver apenas sua propria analise.")
        if len(service.list_analyses(user_b.id)) != 1:
            errors.append("Usuario B deveria ver apenas sua propria analise.")
        if service.get_analysis(user_a.id, analysis_a.id).counts != {"metal": 1}:
            errors.append("Detalhe da analise do usuario A retornou payload incorreto.")

        try:
            service.get_analysis(user_a.id, analysis_b.id)
            errors.append("Usuario A nao deveria acessar a analise do usuario B.")
        except AnalysisNotFoundError:
            pass

    return errors


def main() -> int:
    errors = run_phase06_acceptance()
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print("OK: aceite da fase 06 validado com sucesso.")
    print("- criacao de analise autenticada confirmada")
    print("- segregacao por usuario confirmada")
    print("- detalhe da analise confirmado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
