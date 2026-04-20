from __future__ import annotations

import unittest

from scripts.validate_dataset_contract import (
    DATASET_FILE,
    DATASET_METADATA_FILE,
    EXPECTED_NAMES,
    parse_dataset_yaml,
    parse_json,
    validate_dataset_contract,
)


class DatasetContractTests(unittest.TestCase):
    def test_names_count_matches_nc(self) -> None:
        data = parse_dataset_yaml(DATASET_FILE)
        self.assertEqual(data["nc"], len(data["names"]))

    def test_dataset_uses_processed_dataset_path(self) -> None:
        data = parse_dataset_yaml(DATASET_FILE)
        self.assertEqual(data["path"], "datasets/processed/ecovida-material-v1")

    def test_dataset_uses_canonical_material_taxonomy(self) -> None:
        data = parse_dataset_yaml(DATASET_FILE)
        self.assertEqual(data["names"], EXPECTED_NAMES)

    def test_dataset_metadata_matches_expected_taxonomy(self) -> None:
        metadata = parse_json(DATASET_METADATA_FILE)
        self.assertEqual(metadata["product_taxonomy"], EXPECTED_NAMES)

    def test_dataset_contract_validation_passes(self) -> None:
        self.assertEqual(validate_dataset_contract(), [])


if __name__ == "__main__":
    unittest.main()
