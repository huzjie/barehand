import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.core.text import estimate_tokens, truncate_middle, word_count
from barehand.core.hashx import roll01, digest_hex, mix, fnv1a
from barehand.core.paths import is_within
from barehand.core.ids import short_hash, base36


class TestText(unittest.TestCase):
    def test_tokens_scale_with_length(self):
        self.assertGreater(estimate_tokens("a " * 200), estimate_tokens("a " * 20))

    def test_cjk_costs_more_than_latin(self):
        self.assertGreater(estimate_tokens("\u4e2d\u6587" * 50), estimate_tokens("ab " * 50))

    def test_truncate_keeps_head_and_tail(self):
        body = "A" * 100 + "MIDDLE" + "B" * 100
        out = truncate_middle(body, 80)
        self.assertLess(len(out), len(body))
        self.assertIn("dropped", out)

    def test_short_text_untouched(self):
        self.assertEqual(truncate_middle("hello", 80), "hello")

    def test_word_count(self):
        self.assertEqual(word_count("one two three"), 3)


class TestHashing(unittest.TestCase):
    def test_roll_is_deterministic(self):
        self.assertEqual(roll01(1, "a", 2), roll01(1, "a", 2))

    def test_adjacent_keys_are_decorrelated(self):
        values = [roll01("k", i) for i in range(8)]
        self.assertGreater(max(values) - min(values), 0.1)

    def test_mix_changes_value(self):
        self.assertNotEqual(mix(fnv1a("x")), fnv1a("x"))

    def test_digest_hex_length(self):
        self.assertEqual(len(digest_hex({"a": 1})), 16)

    def test_short_hash(self):
        self.assertEqual(len(short_hash("abc", 6)), 6)

    def test_base36(self):
        self.assertEqual(base36(35), "000z")


class TestPaths(unittest.TestCase):
    def test_within(self):
        self.assertTrue(is_within("/tmp/a/b", "/tmp/a"))
        self.assertFalse(is_within("/tmp/ab", "/tmp/a"))


if __name__ == "__main__":
    unittest.main()
