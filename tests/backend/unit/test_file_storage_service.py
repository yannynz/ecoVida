from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.services.file_storage_service import FileStorageService


class FileStorageServiceTests(unittest.TestCase):
    def test_save_source_and_encode_base64(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ecovida-storage-") as temp_dir:
            service = FileStorageService(
                storage_root=Path(temp_dir) / "storage",
                project_root=Path(temp_dir),
            )
            relative_path = service.save_source_bytes(
                user_id=1,
                source_type="upload",
                payload=b"fake-image",
                file_name="sample.png",
                content_type="image/png",
            )

            self.assertTrue(relative_path.endswith(".png"))
            self.assertIsNotNone(service.encode_file_to_base64(relative_path))

    def test_save_annotated_image_writes_jpeg(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ecovida-annotated-") as temp_dir:
            service = FileStorageService(
                storage_root=Path(temp_dir) / "storage",
                project_root=Path(temp_dir),
            )
            image = np.zeros((12, 12, 3), dtype=np.uint8)
            relative_path = service.save_annotated_image(
                user_id=7,
                source_type="camera",
                image_bgr=image,
            )

            self.assertTrue(relative_path.endswith(".jpg"))
            self.assertIsNotNone(service.encode_file_to_base64(relative_path))


if __name__ == "__main__":
    unittest.main()
