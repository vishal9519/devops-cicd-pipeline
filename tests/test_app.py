"""Unit tests for the demo service payloads."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import app  # noqa: E402


class TestPayloads(unittest.TestCase):
    def test_health_payload_reports_healthy(self):
        payload = app.health_payload()
        self.assertEqual(payload["status"], "healthy")
        self.assertEqual(payload["service"], "devops-cicd-pipeline")
        self.assertIn("version", payload)

    def test_root_payload_lists_endpoints(self):
        payload = app.root_payload()
        self.assertEqual(payload["service"], "devops-cicd-pipeline")
        self.assertIn("/health", payload["endpoints"])


if __name__ == "__main__":
    unittest.main()
