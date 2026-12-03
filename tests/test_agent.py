import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import shutil
import tempfile
import unittest

from barehand.agent.session import Session
from barehand.config.loader import load_config
from barehand.eval import fixtures, tasks as task_mod
from barehand.harness.variants import build_policy
from barehand.providers.scripted import ScriptedProvider


def cfg(**over):
    config = load_config()
    config["meter"]["show"] = False
    for key, value in over.items():
        section, name = key.split("__")
        config[section][name] = value
    return config


class TestSession(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp(prefix="barehand-ta-")
        fixtures.create("patch", self.ws)

    def tearDown(self):
        shutil.rmtree(self.ws, ignore_errors=True)

    def _run(self, plan, **over):
        session = Session(task="patch", config=cfg(**over), workspace=self.ws,
                          provider=ScriptedProvider(plan), variant=build_policy("minimal"),
                          run_dir=os.path.join(self.ws, ".bh"), show_meter=False)
        return session, session.run(task_spec=task_mod.spec(task_mod.by_name("patch")))

    def test_two_turns_then_done(self):
        session, result = self._run([{"command": "ls"}, {"command": "echo done"}])
        self.assertGreaterEqual(len(result.turns), 2)
        self.assertIn(result.stop, ("done", "max_turns"))

    def test_history_written(self):
        session, _ = self._run([{"command": "ls"}])
        self.assertGreaterEqual(session.store.count(), 1)

    def test_audit_records_allow(self):
        session, _ = self._run([{"command": "ls"}])
        self.assertTrue(any(r["decision"] == "allow" for r in session.audit.rows))

    def test_blocked_command_stops(self):
        session, result = self._run([{"command": "rm -rf /"}])
        self.assertEqual(result.stop, "blocked")

    def test_turn_budget_stops(self):
        session, result = self._run([{"command": "echo a"}, {"command": "echo b"}],
                                    run__max_turns=1)
        self.assertEqual(result.stop, "max_turns")

    def test_stall_detection(self):
        session, result = self._run([{"command": "echo same"}] * 5)
        self.assertEqual(result.stop, "stalled")

    def test_transcript_written(self):
        session, _ = self._run([{"command": "ls"}])
        self.assertTrue(os.path.exists(os.path.join(session.out_dir, "transcript.md")))

    def test_done_marker_evaluated(self):
        session, result = self._run([{"command": "echo ok"}])
        self.assertIsNotNone(result.digest)


class TestStops(unittest.TestCase):
    def test_explain_covers_all(self):
        from barehand.agent.stop import explain
        from barehand.core.types import Stop
        for reason in (Stop.DONE, Stop.MAX_TURNS, Stop.STALLED, Stop.BLOCKED):
            self.assertTrue(explain(reason))


if __name__ == "__main__":
    unittest.main()
