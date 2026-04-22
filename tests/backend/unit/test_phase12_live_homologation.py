from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.run_phase12_live_homologation import (  # noqa: E402
    PNG_SIGNATURE,
    build_multipart_body,
    build_sample_png_bytes,
    build_unique_email,
)


class Phase12LiveHomologationUnitTests(unittest.TestCase):
    def test_build_unique_email_uses_expected_domain(self) -> None:
        value = build_unique_email()
        self.assertTrue(value.endswith("@eco.local"))
        self.assertIn("phase12-", value)

    def test_build_sample_png_bytes_returns_png_signature(self) -> None:
        payload = build_sample_png_bytes(width=8, height=8)
        self.assertTrue(payload.startswith(PNG_SIGNATURE))

    def test_build_multipart_body_contains_fields_and_filename(self) -> None:
        boundary, body = build_multipart_body(
            fields={"source_type": "upload"},
            file_field="file",
            file_name="sample.png",
            content_type="image/png",
            payload=b"abc123",
            boundary="test-boundary",
        )
        self.assertEqual(boundary, "test-boundary")
        text = body.decode("utf-8", errors="ignore")
        self.assertIn('name="source_type"', text)
        self.assertIn("upload", text)
        self.assertIn('name="file"; filename="sample.png"', text)


if __name__ == "__main__":
    unittest.main()
