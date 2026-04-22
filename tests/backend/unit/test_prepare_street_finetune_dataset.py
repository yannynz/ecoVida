from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.prepare_street_finetune_dataset import is_street_sample_name


class PrepareStreetFinetuneDatasetTests(unittest.TestCase):
    def test_is_street_sample_name_only_accepts_taco_entries(self) -> None:
        self.assertTrue(is_street_sample_name("taco_000123_ctx2.jpg"))
        self.assertFalse(is_street_sample_name("howa_train_image_rgb_10019.png"))


if __name__ == "__main__":
    unittest.main()
