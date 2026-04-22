from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
BACKEND_SRC = ROOT / "backend"
if str(BACKEND_SRC) not in sys.path:
    sys.path.insert(0, str(BACKEND_SRC))

from app.core.taxonomy import (
    CANONICAL_MATERIAL_LABELS,
    canonicalize_material_label,
    get_material_display_label,
    normalize_label_key,
    resolve_material_color,
)


class TaxonomyTests(unittest.TestCase):
    def test_expected_canonical_material_labels(self) -> None:
        self.assertEqual(CANONICAL_MATERIAL_LABELS, ("papel", "plastico", "vidro", "metal", "lixo_geral"))

    def test_normalize_label_key_removes_accents(self) -> None:
        self.assertEqual(normalize_label_key("Plástico"), "plastico")

    def test_canonicalize_material_label_maps_dataset_aliases(self) -> None:
        self.assertEqual(canonicalize_material_label("plastic"), "plastico")
        self.assertEqual(canonicalize_material_label("carton"), "papel")
        self.assertEqual(canonicalize_material_label("glass"), "vidro")
        self.assertEqual(canonicalize_material_label("garbage bag"), "lixo_geral")

    def test_get_material_display_label_humanizes_unknown_label(self) -> None:
        self.assertEqual(get_material_display_label("plastic_bag"), "Plastic Bag")

    def test_resolve_material_color_uses_aliases(self) -> None:
        self.assertEqual(resolve_material_color("plastic"), (0, 69, 255))
        self.assertEqual(resolve_material_color("carton"), (255, 144, 30))
        self.assertEqual(resolve_material_color("garbage bag"), (72, 72, 72))


if __name__ == "__main__":
    unittest.main()
