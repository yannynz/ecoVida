from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
import uuid

import numpy as np
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_STORAGE_ROOT = ROOT / "storage"


class FileStorageServiceError(Exception):
    pass


class FileStorageService:
    def __init__(
        self,
        *,
        storage_root: Path | None = None,
        project_root: Path | None = None,
    ) -> None:
        self.storage_root = storage_root or DEFAULT_STORAGE_ROOT
        self.project_root = project_root or ROOT
        self.uploads_root = self.storage_root / "uploads"
        self.annotated_root = self.storage_root / "annotated"
        self.uploads_root.mkdir(parents=True, exist_ok=True)
        self.annotated_root.mkdir(parents=True, exist_ok=True)

    def save_source_bytes(
        self,
        *,
        user_id: int,
        source_type: str,
        payload: bytes,
        file_name: str,
        content_type: str | None,
    ) -> str:
        extension = self._resolve_source_extension(file_name=file_name, content_type=content_type)
        target_dir = self.uploads_root / f"user_{user_id:06d}" / source_type
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / f"{uuid.uuid4().hex}{extension}"
        target_path.write_bytes(payload)
        return self._to_relative_project_path(target_path)

    def save_annotated_image(
        self,
        *,
        user_id: int,
        source_type: str,
        image_bgr: np.ndarray,
    ) -> str:
        target_dir = self.annotated_root / f"user_{user_id:06d}" / source_type
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / f"{uuid.uuid4().hex}.jpg"
        self._write_jpeg(target_path=target_path, image_bgr=image_bgr)
        return self._to_relative_project_path(target_path)

    def encode_file_to_base64(self, relative_path: str | None) -> str | None:
        if not relative_path:
            return None

        path = Path(relative_path)
        absolute_path = path if path.is_absolute() else self.project_root / relative_path
        if not absolute_path.is_file():
            return None

        mime_type, _ = mimetypes.guess_type(str(absolute_path))
        mime = mime_type or "application/octet-stream"
        encoded = base64.b64encode(absolute_path.read_bytes()).decode("utf-8")
        return f"data:{mime};base64,{encoded}"

    def _resolve_source_extension(self, *, file_name: str, content_type: str | None) -> str:
        extension = Path(file_name).suffix.lower()
        if extension in {".jpg", ".jpeg", ".png", ".webp"}:
            return extension

        if content_type == "image/png":
            return ".png"
        if content_type == "image/webp":
            return ".webp"
        return ".jpg"

    def _to_relative_project_path(self, absolute_path: Path) -> str:
        try:
            return absolute_path.relative_to(self.project_root).as_posix()
        except ValueError:
            return str(absolute_path)

    def _write_jpeg(self, *, target_path: Path, image_bgr: np.ndarray) -> None:
        try:
            import cv2  # type: ignore

            ok, encoded = cv2.imencode(".jpg", image_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 90])
            if not ok:
                raise FileStorageServiceError("Falha ao codificar imagem anotada.")
            target_path.write_bytes(encoded.tobytes())
            return
        except ModuleNotFoundError:
            pass

        rgb_image = image_bgr[:, :, ::-1]
        Image.fromarray(rgb_image.astype("uint8"), mode="RGB").save(target_path, format="JPEG", quality=90)
