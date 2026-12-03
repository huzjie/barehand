import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.prompt.runtime_prompt import build_runtime_prompt, prompt_stats
from barehand.prompt.presets import build_verbose_prompt, build_prompt_for
from barehand.prompt.evaluator import audit_prompt
from barehand.prompt.fragments import all_fragments
from barehand.prompt.scoring import freedom_index


class TestRuntimePrompt(unittest.TestCase):
    def test_within_budget(self):
        stats = prompt_stats(build_runtime_prompt())
        self.assertTrue(stats["within_budget"])
        self.assertGreater(stats["words"], 120)

    def test_states_all_contracts(self):
        audit = audit_prompt(build_runtime_prompt())
        self.assertEqual(audit["missing"], [])
        self.assertEqual(audit["verdict"], "runtime")

    def test_no_workflow_recipes(self):
        audit = audit_prompt(build_runtime_prompt())
        self.assertEqual(audit["recipes"], [])

    def test_meter_can_be_omitted(self):
        without = build_runtime_prompt(include_meter=False)
        self.assertNotIn("meter", without.lower())

    def test_verbose_is_prescriptive(self):
        audit = audit_prompt(build_verbose_prompt())
        self.assertNotEqual(audit["verdict"], "runtime")
        self.assertGreater(audit["words"], 250)

    def test_preset_dispatch(self):
        self.assertIn("one tool", build_prompt_for("minimal").lower())
        self.assertIn("# workflow", build_prompt_for("verbose").lower())

    def test_fragments_count(self):
        self.assertEqual(len(all_fragments()), 6)

    def test_freedom_index_monotone(self):
        bare = freedom_index(200, 1, False, False)
        heavy = freedom_index(4000, 10, True, True)
        self.assertGreater(bare, heavy)
        self.assertGreaterEqual(bare, 0.5)


if __name__ == "__main__":
    unittest.main()
