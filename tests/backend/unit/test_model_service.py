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

    def predict(self, image_bgr, *, conf=None):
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

    def test_analyze_image_supports_empty_detection_payload(self) -> None:
        class EmptyDetector:
            names = {0: "plastic"}

            def predict(self, image_bgr, *, conf=None):
                return []

        service = ModelService(detector=EmptyDetector(), model_path="/tmp/best.pt")
        image = np.zeros((16, 16, 3), dtype=np.uint8)

        result = service.analyze_image(image)

        self.assertEqual(result.counts, {})
        self.assertEqual(result.detections, ())

    def test_analyze_image_uses_lixo_geral_fallback_when_primary_pass_is_empty(self) -> None:
        class FallbackDetector:
            names = {0: "lixo_geral", 1: "plastico"}

            def predict(self, image_bgr, *, conf=None):
                if conf is None:
                    return []
                return [
                    {"label": "plastico", "conf": 0.031, "bbox": [34, 48, 88, 94]},
                    {"label": "lixo_geral", "conf": 0.017, "bbox": [30, 18, 72, 56]},
                ]

        service = ModelService(detector=FallbackDetector(), model_path="/tmp/best.pt")
        image = np.zeros((96, 96, 3), dtype=np.uint8)
        image[:40, :] = 255

        result = service.analyze_image(image)

        self.assertEqual(result.counts, {"lixo_geral": 1})
        self.assertEqual(len(result.detections), 1)
        self.assertEqual(result.detections[0].label, "lixo_geral")
        self.assertGreaterEqual(result.detections[0].bbox[1], 18)
        self.assertLessEqual(result.detections[0].bbox[1], 40)

    def test_analyze_image_uses_dark_urban_pile_fallback_when_model_is_silent(self) -> None:
        try:
            import cv2  # noqa: F401
        except (ImportError, ModuleNotFoundError):
            self.skipTest("OpenCV indisponivel no ambiente local.")

        class EmptyDetector:
            names = {0: "lixo_geral"}

            def predict(self, image_bgr, *, conf=None):
                return []

        service = ModelService(detector=EmptyDetector(), model_path="/tmp/best.pt")
        image = np.full((220, 300, 3), 210, dtype=np.uint8)
        image[110:145, 70:115] = (28, 28, 28)
        image[112:146, 125:170] = (18, 18, 18)
        image[155:195, 75:180] = (35, 35, 35)
        image[118:132, 88:108] = (230, 230, 230)
        image[162:176, 150:174] = (20, 90, 190)
        for y in range(160, 192, 8):
            image[y : y + 2, 80:176] = (150, 150, 150)
        for x in range(85, 176, 14):
            image[158:194, x : x + 2] = (160, 160, 160)

        result = service.analyze_image(image)

        self.assertEqual(result.counts, {"lixo_geral": 1})
        self.assertEqual(result.detections[0].label, "lixo_geral")
        self.assertGreaterEqual(result.detections[0].bbox[0], 66)
        self.assertLessEqual(result.detections[0].bbox[2], 184)

    def test_analyze_image_uses_low_conf_material_fallback_for_compact_recyclable(self) -> None:
        class LowConfMaterialDetector:
            names = {0: "plastico", 1: "metal"}

            def predict(self, image_bgr, *, conf=None):
                if conf is None:
                    return []
                return [
                    {"label": "plastico", "conf": 0.0428, "bbox": [226, 191, 296, 268]},
                    {"label": "metal", "conf": 0.0251, "bbox": [227, 161, 296, 233]},
                    {"label": "metal", "conf": 0.0147, "bbox": [227, 173, 295, 257]},
                ]

        service = ModelService(detector=LowConfMaterialDetector(), model_path="/tmp/best.pt")
        image = np.zeros((480, 640, 3), dtype=np.uint8)

        result = service.analyze_image(image)

        self.assertEqual(result.counts, {"metal": 1})
        self.assertEqual(result.detections[0].label, "metal")
        self.assertEqual(result.detections[0].bbox, (227, 161, 296, 257))


if __name__ == "__main__":
    unittest.main()
