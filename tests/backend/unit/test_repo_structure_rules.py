from __future__ import annotations

import unittest

from scripts.validate_repo_structure import REQUIRED_DIRS, REQUIRED_FILES, validate_repo_structure


class RepoStructureRuleTests(unittest.TestCase):
    def test_required_dirs_cover_phase01_core_structure(self) -> None:
        self.assertIn("backend/app/core", REQUIRED_DIRS)
        self.assertIn("frontend/src/pages", REQUIRED_DIRS)
        self.assertIn("infra/compose", REQUIRED_DIRS)
        self.assertIn("storage/models", REQUIRED_DIRS)
        self.assertIn("tests/e2e", REQUIRED_DIRS)

    def test_required_files_cover_phase0_and_phase1_outputs(self) -> None:
        self.assertIn("backend/requirements.txt", REQUIRED_FILES)
        self.assertIn("docs/PHASE0_DECISIONS.md", REQUIRED_FILES)

    def test_repo_structure_validation_passes(self) -> None:
        self.assertEqual(validate_repo_structure(), [])


if __name__ == "__main__":
    unittest.main()
