import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import shutil
import os
import tempfile
import unittest

from barehand.history.store import HistoryStore
from barehand.history.editable import HistoryEditor
from barehand.history.view import ContextView
from barehand.history.compaction import compact
from barehand.history.search import turns_matching
from barehand.history.turns import turn_tokens
from barehand.core.types import Turn, ToolResult


def make_turn(i, text="step", out="ok"):
    turn = Turn(index=i, text=text)
    turn.results = [ToolResult(stdout=out)]
    return turn


class TestStore(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="barehand-th-")
        self.store = HistoryStore(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_append_and_count(self):
        self.store.append(make_turn(1))
        self.assertEqual(self.store.count(), 1)

    def test_results_persisted_after_replace(self):
        self.store.append(make_turn(1))
        self.store.replace_last(self.store.turns()[-1])
        self.assertEqual(self.store.turns()[0].results[0].stdout, "ok")

    def test_memory_roundtrip(self):
        self.store.write_memory("hello")
        self.assertEqual(self.store.read_memory(), "hello")

    def test_note_creates_file(self):
        self.store.note("plan", "do it")
        self.assertIn("plan.md", self.store.notes())

    def test_readonly_store_refuses_write(self):
        store = HistoryStore(tempfile.mkdtemp(prefix="barehand-ro-"), editable=False)
        from barehand.core.errors import HistoryError
        with self.assertRaises(HistoryError):
            store.write_memory("x")


class TestEditor(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="barehand-te-")
        self.store = HistoryStore(self.root)
        for i in range(1, 6):
            self.store.append(make_turn(i, out="ERROR billing %d" % i))
            self.store.replace_last(self.store.turns()[-1])
        self.editor = HistoryEditor(self.store)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_grep_finds_turn(self):
        hits = self.editor.grep("ERROR")
        self.assertEqual(len(hits), 5)

    def test_drop_removes(self):
        self.assertEqual(self.editor.drop([1, 2]), 2)
        self.assertEqual(self.store.count(), 3)

    def test_forget_by_pattern(self):
        self.assertGreaterEqual(self.editor.forget("billing"), 1)

    def test_note_appends_memory(self):
        self.editor.note("- decision: billing")
        self.assertIn("billing", self.store.read_memory())


class TestView(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="barehand-tv-")
        self.store = HistoryStore(self.root)
        for i in range(1, 13):
            self.store.append(make_turn(i))
            self.store.replace_last(self.store.turns()[-1])

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_old_turns_are_clipped_not_dropped(self):
        view = ContextView(self.store, view_turns=3, observation_limit=1200)
        text, tokens = view.build("system")
        self.assertIn("### turn 12", text)
        self.assertIn("### turn 1", text)  # nothing is deleted: it is clipped
        self.assertGreater(tokens, 0)

    def test_memory_injected(self):
        self.store.write_memory("- keep this")
        text, _ = ContextView(self.store).build("system")
        self.assertIn("keep this", text)


class TestCompaction(unittest.TestCase):
    def test_loss_is_measured(self):
        turns = [make_turn(i, out="line of error text " * 40) for i in range(1, 11)]
        _, stats = compact(turns, keep_last=2)
        self.assertLess(stats["retained"], 1.0)
        self.assertGreater(stats["summarised"], 0)

    def test_short_history_untouched(self):
        turns = [make_turn(1), make_turn(2)]
        out, stats = compact(turns, keep_last=3)
        self.assertEqual(len(out), 2)
        self.assertEqual(stats["retained"], 1.0)


class TestSearch(unittest.TestCase):
    def test_turns_matching(self):
        root = tempfile.mkdtemp(prefix="barehand-ts-")
        try:
            store = HistoryStore(root)
            for i in range(1, 4):
                store.append(make_turn(i, out="alpha" if i == 2 else "beta"))
                store.replace_last(store.turns()[-1])
            self.assertEqual(turns_matching(store, "alpha"), [2])
        finally:
            shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
