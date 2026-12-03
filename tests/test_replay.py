import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import shutil
import tempfile
import unittest

from barehand.replay.recorder import Recorder
from barehand.replay.digest import of_commands, stable
from barehand.replay.diff import compare_runs, _first_divergence
from barehand.providers.scripted import ScriptedProvider
from barehand.agent.session import Session
from barehand.config.loader import load_config
from barehand.core.types import Completion, ToolCall


class TestRecorder(unittest.TestCase):
    def test_records_calls(self):
        recorder = Recorder()
        completion = Completion(text="x", tool_calls=[ToolCall(command="ls", timeout=3)])
        recorder._on_call(completion=completion, turn=1)
        self.assertEqual(recorder.as_plan()[0]["command"], "ls")

    def test_save_plan(self):
        root = tempfile.mkdtemp(prefix="barehand-tr-")
        try:
            recorder = Recorder(os.path.join(root, "plan.json"))
            recorder.add("ls", 5)
            path = recorder.save()
            self.assertTrue(os.path.exists(path))
        finally:
            shutil.rmtree(root, ignore_errors=True)


class TestDigest(unittest.TestCase):
    def test_stable_order(self):
        self.assertEqual(of_commands(["a", "b"]), of_commands(["a", "b"]))
        self.assertNotEqual(of_commands(["a", "b"]), of_commands(["b", "a"]))

    def test_stable_ignores_ts(self):
        self.assertEqual(stable({"a": 1, "ts": 1}), stable({"a": 1, "ts": 2}))


class TestDiff(unittest.TestCase):
    def test_first_divergence(self):
        self.assertEqual(_first_divergence(["a", "b"], ["a", "b"]), None)
        self.assertEqual(_first_divergence(["a", "b"], ["a", "c"])["turn"], 2)

    def test_replay_reproduces_digest(self):
        ws = tempfile.mkdtemp(prefix="barehand-tp-")
        try:
            config = load_config()
            config["meter"]["show"] = False
            plan = [{"command": "echo a", "timeout": 5}, {"command": "echo b", "timeout": 5}]
            first = Session(task="t", config=config, workspace=ws,
                            provider=ScriptedProvider(plan), show_meter=False,
                            run_dir=os.path.join(ws, ".r1")).run(
                task_spec={"goal": "t", "steps": [], "evidence": "x"})
            second = Session(task="t", config=config, workspace=ws,
                             provider=ScriptedProvider(plan), show_meter=False,
                             run_dir=os.path.join(ws, ".r2")).run(
                task_spec={"goal": "t", "steps": [], "evidence": "x"})
            diff = compare_runs(first, second)
            self.assertTrue(diff["same_digest"])
        finally:
            shutil.rmtree(ws, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
