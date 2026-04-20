from __future__ import annotations

import sys
import unittest
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.services.model_service import ModelService


class FakeDetector:
    names = {0: "plastic", 1: "carton", 2: "glass", 3: "metal"}

    def predict(self, image_bgr):
        return [
            {"label": "plastic", "conf": 0.91, "bbox": [1, 1, 8, 8]},
            {"label": "carton", "conf": 0.83, "bbox": [2, 2, 9, 9]},
        ]


class ModelServiceTests(unittest.TestCase):
    def test_analyze_image_canonicalizes_labels_and_counts(self) -> None:
        service = ModelService(detector=FakeDetector(), model_path="/tmp/best.pt")
        image = np.zeros((16, 16, 3), dtype=np.uint8)

        result = service.analyze_image(image)

        self.assertEqual(result.model_version, "best.pt")
        self.assertEqual(result.counts, {"plastico": 1, "papel": 1})
        self.assertEqual(result.detections[0].label, "plastico")
        self.assertEqual(result.detections[1].label, "papel")
        self.assertEqual(result.annotated_image_bgr.shape, image.shape)


if __name__ == "__main__":
    unittest.main()
