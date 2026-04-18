from __future__ import annotations

import unittest

from scripts.validate_dataset_contract import parse_dataset_yaml, validate_dataset_contract, DATASET_FILE


class DatasetContractTests(unittest.TestCase):
    def test_names_count_matches_nc(self) -> None:
        data = parse_dataset_yaml(DATASET_FILE)
        self.assertEqual(data["nc"], len(data["names"]))

    def test_dataset_uses_repo_local_path(self) -> None:
        data = parse_dataset_yaml(DATASET_FILE)
        self.assertEqual(data["path"], ".")

    def test_dataset_contract_validation_passes(self) -> None:
        self.assertEqual(validate_dataset_contract(), [])


if __name__ == "__main__":
    unittest.main()
