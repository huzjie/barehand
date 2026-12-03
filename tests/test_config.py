import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.config import yamlite
from barehand.config.loader import load_config, default_config
from barehand.config.schema import validate
from barehand.config.interpolate import expand
from barehand.core.errors import ConfigError, YamlError


class TestYamlite(unittest.TestCase):
    def test_nested_map(self):
        data = yamlite.parse("a:\n  b: 1\n  c: two\n")
        self.assertEqual(data, {"a": {"b": 1, "c": "two"}})

    def test_list_of_scalars(self):
        data = yamlite.parse("items:\n  - one\n  - 2\n  - true\n")
        self.assertEqual(data["items"], ["one", 2, True])

    def test_inline_list(self):
        self.assertEqual(yamlite.parse("x: [a, b, 3]\n")["x"], ["a", "b", 3])

    def test_comments_and_quotes(self):
        data = yamlite.parse("k: \"a # b\"  # trailing\n")
        self.assertEqual(data["k"], "a # b")

    def test_list_of_maps(self):
        data = yamlite.parse("rows:\n  - name: a\n    n: 1\n  - name: b\n    n: 2\n")
        self.assertEqual(len(data["rows"]), 2)
        self.assertEqual(data["rows"][1]["n"], 2)

    def test_bad_line_raises(self):
        with self.assertRaises(YamlError):
            yamlite.parse("a:\n  nonsense line\n")

    def test_roundtrip_dump(self):
        data = {"a": 1, "b": {"c": [1, 2]}}
        self.assertEqual(yamlite.parse(yamlite.dump(data)), data)


class TestLoader(unittest.TestCase):
    def test_defaults_present(self):
        config = load_config()
        self.assertEqual(config["tools"]["mode"], "single")
        self.assertTrue(config["history"]["editable"])

    def test_overrides_merge_deeply(self):
        config = load_config(None, overrides={"run": {"max_turns": 3}})
        self.assertEqual(config["run"]["max_turns"], 3)
        self.assertEqual(config["tools"]["mode"], "single")

    def test_type_validation(self):
        with self.assertRaises(ConfigError):
            validate({"run": {"max_turns": "many"}})

    def test_missing_file(self):
        with self.assertRaises(ConfigError):
            load_config("does/not/exist.yaml")

    def test_env_interpolation(self):
        out = expand({"a": "${FOO}", "b": "${BAR:-fallback}"}, env={"FOO": "x"})
        self.assertEqual(out, {"a": "x", "b": "fallback"})

    def test_default_is_copied(self):
        first = default_config()
        first["run"]["max_turns"] = 99
        self.assertNotEqual(default_config()["run"]["max_turns"], 99)


if __name__ == "__main__":
    unittest.main()
