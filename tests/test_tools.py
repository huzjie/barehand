import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import unittest

from barehand.tools.parser import parse_calls, extract_done
from barehand.tools.timeouts import resolve_timeout, mismatch_score
from barehand.tools.base import ToolContext
from barehand.tools.shell import ShellTool
from barehand.tools.menu import adapt
from barehand.core.types import ToolCall


def ctx(**kw):
    base = dict(workspace=".", default_timeout=5, max_timeout=60, env={}, max_output=2000)
    base.update(kw)
    return ToolContext(**base)


class TestParser(unittest.TestCase):
    def test_run_marker(self):
        calls = parse_calls("thinking\nRUN: ls -la [timeout=7]")
        self.assertEqual(calls[0].command, "ls -la")
        self.assertEqual(calls[0].timeout, 7)

    def test_json_line(self):
        calls = parse_calls('{"command": "ls", "timeout": 3}')
        self.assertEqual(calls[0].command, "ls")
        self.assertEqual(calls[0].timeout, 3)

    def test_fenced_block(self):
        calls = parse_calls("do this:\n```bash\necho hi\n```\n")
        self.assertEqual(calls[0].command, "echo hi")

    def test_prompt_line(self):
        calls = parse_calls("$ echo hello")
        self.assertEqual(calls[0].command, "echo hello")

    def test_narration_is_not_a_call(self):
        self.assertEqual(parse_calls("I will inspect the repository."), [])

    def test_done_marker(self):
        self.assertEqual(extract_done("x <<DONE>> proof here"), "proof here")
        self.assertIsNone(extract_done("not finished"))


class TestTimeouts(unittest.TestCase):
    def test_model_choice_honoured(self):
        value, chosen = resolve_timeout(ToolCall(command="ls", timeout=9), ctx())
        self.assertEqual((value, chosen), (9, True))

    def test_default_when_absent(self):
        value, chosen = resolve_timeout(ToolCall(command="ls"), ctx())
        self.assertEqual((value, chosen), (5, False))

    def test_clamped_to_max(self):
        value, _ = resolve_timeout(ToolCall(command="ls", timeout=9999), ctx())
        self.assertEqual(value, 60)

    def test_mismatch_flags_short_build(self):
        self.assertGreater(mismatch_score("npm build", 30, True), 0.5)
        self.assertEqual(mismatch_score("ls", 5, True), 0.0)


class TestShell(unittest.TestCase):
    def test_dry_run_does_not_execute(self):
        result = ShellTool().run(ToolCall(command="echo hi"), ctx(dry_run=True))
        self.assertTrue(result.ok)
        self.assertIn("[dry-run]", result.stdout)

    def test_empty_command_blocked(self):
        result = ShellTool().run(ToolCall(command="  "), ctx())
        self.assertFalse(result.ok)
        self.assertTrue(result.blocked)

    def test_output_truncated(self):
        result = ShellTool().run(ToolCall(command="python -c \"print('x'*20000)\"", timeout=20),
                                 ctx(max_output=500))
        self.assertLessEqual(len(result.stdout), 600)

    def test_menu_adapter_quotes(self):
        call = adapt("search_text", {"pattern": "a b", "path": "."})
        self.assertIn("'a b'", call.command)


if __name__ == "__main__":
    unittest.main()
