"""Tests for the Basalt affinity extension (no live server needed)."""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from basalt_affinity import BasaltAffinityExtension  # noqa: E402
from hindsight_api.extensions.llm_request import LLMRequestTarget  # noqa: E402


def target(operation):
    return LLMRequestTarget(
        schema="public",
        bank_id="hermes",
        operation=operation,
        provider="openai",
        model="muse-glimmer-1.5",
    )


class BasaltAffinityTests(unittest.TestCase):
    def run_ext(self, ext, operation):
        return asyncio.run(ext.resolve(target(operation)))

    def test_pins_each_known_operation(self):
        ext = BasaltAffinityExtension({})
        for op in ("retain", "reflect", "consolidation", "mental_model_delta_ops"):
            with self.subTest(op=op):
                out = self.run_ext(ext, op)
                self.assertIsNotNone(out)
                self.assertEqual(out.headers["x-session-id"], f"hindsight-{op}")
                self.assertIsNone(out.llm)
                self.assertIsNone(out.api_key)

    def test_unknown_and_missing_operations_get_no_header(self):
        ext = BasaltAffinityExtension({})
        self.assertIsNone(self.run_ext(ext, "startup_probe"))
        self.assertIsNone(self.run_ext(ext, None))
        self.assertIsNone(self.run_ext(ext, ""))

    def test_operations_allowlist(self):
        ext = BasaltAffinityExtension({"operations": "retain, reflect"})
        self.assertIsNotNone(self.run_ext(ext, "retain"))
        self.assertIsNone(self.run_ext(ext, "consolidation"))

    def test_custom_prefix(self):
        ext = BasaltAffinityExtension({"prefix": "hs"})
        self.assertEqual(
            self.run_ext(ext, "retain").headers["x-session-id"], "hs-retain"
        )


if __name__ == "__main__":
    unittest.main()
