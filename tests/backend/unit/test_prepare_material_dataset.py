from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.prepare_material_dataset import coco_bbox_to_yolo, format_yolo_line, resolve_split
from scripts.prepare_material_dataset import normalize_split_name, polygon_points_to_bbox


class PrepareMaterialDatasetTests(unittest.TestCase):
    def test_resolve_split_is_deterministic(self) -> None:
        self.assertEqual(resolve_split("batch_1/000001.jpg"), resolve_split("batch_1/000001.jpg"))

    def test_coco_bbox_to_yolo_normalizes_bbox(self) -> None:
        bbox = coco_bbox_to_yolo([10.0, 20.0, 30.0, 40.0], image_width=100.0, image_height=200.0)
        self.assertEqual(bbox, (0.25, 0.2, 0.3, 0.2))

    def test_format_yolo_line_serializes_expected_contract(self) -> None:
        line = format_yolo_line(2, (0.1, 0.2, 0.3, 0.4))
        self.assertEqual(line, "2 0.100000 0.200000 0.300000 0.400000")

    def test_polygon_points_to_bbox_builds_min_max_box(self) -> None:
        bbox = polygon_points_to_bbox([[10, 12], [30, 18], [24, 40]])
        self.assertEqual(bbox, (10.0, 12.0, 20.0, 28.0))

    def test_normalize_split_name_maps_howa_validation(self) -> None:
        self.assertEqual(normalize_split_name("validation"), "val")


if __name__ == "__main__":
    unittest.main()
