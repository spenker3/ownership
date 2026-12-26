import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from ownership.scripts.recall import DAY, run

SCRIPT = Path(__file__).resolve().parents[1] / "ownership/scripts/recall.py"


class Recall(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.root = self.home / "project"
        self.root.mkdir()

    def cli(self, *args, cwd=None, role="main"):
        output = subprocess.check_output(
            [sys.executable, SCRIPT, "--role", role, *args],
            env=dict(os.environ, HOME=str(self.home)), cwd=cwd or self.root,
        )
        return json.loads(output) if output else None

    def test_worker_does_nothing(self):
        self.assertIsNone(self.cli("init", role="worker"))
        self.assertFalse((self.home / ".local").exists())

    def test_pause_and_focus(self):
        self.cli("init", "--focus", "research")
        self.cli("pause")
        self.assertTrue(self.cli("init")["paused"])
        self.assertFalse(self.cli("init", cwd=self.home)["paused"])
        self.assertTrue(self.cli("ask", "risk", "test")["paused"])
        self.assertEqual(self.cli("resume")["focus"], "research")
        self.assertEqual(self.cli("status")["topics"], [])
        self.assertFalse(list(self.root.iterdir()))

    def test_linked_worktree(self):
        def git(*args):
            subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True,
                           env=dict(os.environ, HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1"))
        self.cli("pause")
        git("init")
        git("-c", "user.name=Example", "-c", "user.email=test@example.invalid",
            "commit", "--allow-empty", "-m", "test")
        linked = self.home / "linked"
        git("worktree", "add", "--detach", str(linked))
        self.assertTrue(self.cli("init", cwd=linked)["paused"])

    def test_prompt_and_feedback(self):
        self.assertTrue(self.cli("ask", "risk", "fixture")["ask"])
        self.assertFalse(self.cli("ask", "other", "fixture")["ask"])
        self.assertEqual(self.cli("status")["topics"][0]["result"], "pending")
        self.cli("grade", "risk", "partial", "fixture")
        self.assertEqual(self.cli("status")["topics"][0]["result"], "partial")

    def test_schedule(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        now = 100 * DAY
        def call(action, result=None):
            args = argparse.Namespace(action=action, focus=None, topic="risk",
                                      evidence="fixture", result=result)
            with db:
                return run(db, args, now)
        for days in [1, 3, 7, 21, 21]:
            self.assertTrue(call("ask")["ask"])
            self.assertEqual(call("grade", "strong")["review_days"], days)
            now += days * DAY - 1
            self.assertFalse(call("init")["topics"])
            now += 1
            self.assertTrue(call("init")["topics"])
        call("grade", "weak")
        self.assertEqual(call("grade", "strong")["review_days"], 1)

    def test_independent_abilities(self):
        self.cli("grade", "queue", "strong", "invariant", "--ability", "explain")
        self.cli("grade", "queue", "partial", "missed reset", "--ability", "implement")
        self.cli("ask", "queue", "new example", "--ability", "explain")
        rows = {r["ability"]: r for r in self.cli("status")["topics"]}
        self.assertEqual(rows["explain"]["level"], "independent")
        self.assertEqual(rows["explain"]["pending"], 1)
        self.assertEqual(rows["explain"]["evidence"], "invariant")
        self.assertEqual(rows["implement"]["level"], "assisted")
        self.assertEqual(rows["implement"]["pending"], 0)
        self.cli("grade", "queue", "skipped", "pass", "--ability", "explain")
        row = next(r for r in self.cli("status")["topics"] if r["ability"] == "explain")
        self.assertEqual((row["level"], row["pending"]), ("independent", 0))

    def test_delayed_recall_and_repair(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        def grade(at, result):
            with db:
                run(db, argparse.Namespace(action="grade", topic="design", ability="derive",
                                           evidence="fixture", result=result), at)
            with db:
                return run(db, argparse.Namespace(action="status"), at)["topics"][0]["level"]
        self.assertEqual(grade(0, "strong"), "independent")
        self.assertEqual(grade(DAY - 1, "strong"), "independent")
        self.assertEqual(grade(DAY, "strong"), "retained")
        self.assertEqual(grade(2 * DAY, "weak"), "revisit")
        self.assertEqual(grade(3 * DAY, "strong"), "independent")

    def test_legacy_upgrade_preserves_pause_and_schedule(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE settings(id INTEGER PRIMARY KEY, paused INTEGER, focus TEXT, last_prompt INTEGER);
            INSERT INTO settings VALUES (1, 1, 'systems', 990);
            CREATE TABLE topics(topic TEXT PRIMARY KEY, evidence TEXT, result TEXT, streak INTEGER, due INTEGER);
            INSERT INTO topics VALUES ('queue', 'fifo', 'strong', 3, 1000);
        """)
        def call(action, now):
            with db:
                return run(db, argparse.Namespace(action=action, focus=None), now)
        self.assertTrue(call("init", 999)["paused"])
        self.assertEqual(call("resume", 999)["focus"], "systems")
        self.assertEqual(call("init", 999)["topics"], [])
        state = call("init", 1000)
        self.assertFalse(state["ready"])
        row, = state["topics"]
        self.assertEqual((row["ability"], row["level"], row["evidence"]),
                         ("general", "independent", "fifo"))

    def test_cooldown_shared_but_schedules_separate(self):
        self.assertTrue(self.cli("ask", "retry", "cause", "--ability", "explain")["ask"])
        self.assertFalse(self.cli("ask", "retry", "code", "--ability", "implement")["ask"])
        self.cli("grade", "retry", "strong", "cause", "--ability", "explain")
        self.cli("grade", "retry", "weak", "miss", "--ability", "transfer")
        self.cli("pause")
        self.assertTrue(self.cli("grade", "retry", "strong", "test", "--ability", "transfer")["paused"])
        rows = self.cli("resume")["topics"]
        self.assertEqual({r["ability"]: r["level"] for r in rows},
                         {"explain": "independent", "transfer": "revisit"})
