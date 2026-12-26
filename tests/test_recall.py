import argparse
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from ownership.scripts.recall import DAY, run, schedule, subject_key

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
        def results():
            return {r["topic"]: r["result"] for r in self.cli("status")["topics"]}
        self.assertEqual(results(), {"risk": "pending", "other": "queued"})
        self.cli("grade", "risk", "partial", "fixture")
        self.assertEqual(results(), {"risk": "partial", "other": "queued"})

    def test_schedule(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        with db:
            run(db, argparse.Namespace(action="schedule", intervals=schedule("on")), 0)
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
        with db:
            run(db, argparse.Namespace(action="schedule", intervals=schedule("on")), 0)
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

    def test_legacy_upgrade_keeps_pause_and_evidence_without_scheduling(self):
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
        self.assertFalse(state["topics"])
        row, = call("status", 1000)["topics"]
        self.assertIsNone(row["review_utc"])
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
                         {"explain": "independent", "implement": "unknown", "transfer": "revisit"})

    def test_default_has_no_time_based_review(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        def call(action, at):
            with db:
                return run(db, argparse.Namespace(action=action, focus=None, topic="retry",
                           ability="explain", result="strong", evidence="fixture"), at)
        call("ask", DAY)
        self.assertIsNone(call("status", DAY)["topics"][0]["review_utc"])
        for at in (DAY, 10 * DAY):
            self.assertIsNone(call("grade", at)["review_days"])
        self.assertEqual(call("init", 500 * DAY)["topics"], [])
        row, = call("status", 500 * DAY)["topics"]
        self.assertEqual(row["level"], "independent")
        self.assertIsNone(row["review_utc"])

    def test_opt_in_custom_and_disable(self):
        self.cli("grade", "queue", "strong", "fifo", "--ability", "explain")
        self.assertEqual(self.cli("schedule", "2,6")["intervals"], [2, 6])
        self.assertEqual(self.cli("init")["intervals"], [2, 6])
        self.assertEqual(self.cli("init", cwd=self.home)["intervals"], [])
        self.assertEqual(self.cli("grade", "queue", "strong", "fifo",
                                  "--ability", "explain")["review_days"], 2)
        self.assertEqual(self.cli("schedule", "off")["intervals"], [])
        row, = self.cli("status")["topics"]
        self.assertIsNone(row["review_utc"])
        self.assertEqual(row["evidence"], "fifo")
        self.assertEqual(row["level"], "independent")

    def test_bad_intervals(self):
        for value in ("", "0", "1,-2", "off,2", "1.5"):
            with self.assertRaises(argparse.ArgumentTypeError):
                schedule(value)

    def test_early_practice_does_not_advance_custom_schedule(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        with db:
            run(db, argparse.Namespace(action="schedule", intervals=[2, 5, 9]), 0)
        for day, expected in [(0, 2), (1, 2), (2, 5), (5, 5), (7, 9)]:
            with db:
                result = run(db, argparse.Namespace(action="grade", topic="retry",
                             ability="derive", result="strong", evidence="fixture"), day * DAY)
            self.assertEqual(result["review_days"], expected)

    def test_subject_follows_learner_without_git(self):
        env = dict(os.environ, HOME=str(self.home), PATH="")
        def lesson(cwd, name, *args):
            return json.loads(subprocess.check_output(
                [sys.executable, SCRIPT, "--role", "main", "--subject", name, *args],
                cwd=cwd, env=env))
        lesson(self.root, "  Théorie   musicale ", "grade", "rythme", "strong",
               "example", "--ability", "apply")
        state = lesson(self.home, "THE\u0301ORIE MUSICALE", "status")
        row, = state["topics"]
        self.assertEqual((row["topic"], row["ability"]), ("rythme", "apply"))
        self.assertFalse(state["intervals"])
        self.assertEqual(lesson(self.root, "statistics", "status")["topics"], [])
        self.assertEqual(self.cli("status")["topics"], [])
        self.assertFalse(list(self.root.iterdir()))

    def test_subject_settings_do_not_leak(self):
        subject = ("--subject", "数学")
        self.cli(*subject, "schedule", "2,5")
        self.cli(*subject, "pause")
        self.assertTrue(self.cli(*subject, "init", cwd=self.home)["paused"])
        for other in [(), ("--subject", "history")]:
            state = self.cli(*other, "init")
            self.assertFalse(state["paused"])
            self.assertFalse(state["intervals"])
        self.assertEqual(self.cli(*subject, "resume")["intervals"], [2, 5])

    def test_denied_question_is_queued_then_asked(self):
        self.cli("ask", "risk", "fixture", "--ability", "explain")
        self.assertFalse(self.cli("ask", "retry", "old", "--ability", "derive")["ask"])
        first, second = self.cli("init")["open"]
        self.assertEqual((first["topic"], first["result"], first["pending"]), ("retry", "queued", 0))
        self.assertEqual(second["result"], "pending")
        database, = (self.home / ".local/state/ownership").iterdir()
        with sqlite3.connect(database) as db:
            db.execute("UPDATE settings SET last_prompt=0")
        db.close()
        self.assertTrue(self.cli("ask", "retry", "new", "--ability", "derive")["ask"])
        row = self.cli("init")["open"][0]
        self.assertEqual((row["result"], row["pending"], row["evidence"]), ("pending", 1, "new"))

    def test_queue_keeps_grades_and_cooldown(self):
        self.cli("grade", "retry", "strong", "solved", "--ability", "derive")
        self.assertTrue(self.cli("queue", "retry", "new", "--ability", "derive")["queued"])
        self.cli("queue", "lock", "race", "--ability", "explain")
        rows = {r["topic"]: r for r in self.cli("status")["topics"]}
        self.assertEqual((rows["retry"]["result"], rows["retry"]["evidence"]), ("strong", "solved"))
        self.assertTrue(self.cli("init")["ready"])
        self.cli("schedule", "on")
        rows = {r["topic"]: r for r in self.cli("status")["topics"]}
        self.assertIsNone(rows["lock"]["review_utc"])
        self.cli("grade", "lock", "skipped", "pass", "--ability", "explain")
        self.assertEqual(self.cli("init")["open"], [])
        self.cli("pause")
        self.assertEqual(self.cli("queue", "other", "x"), {"paused": True})

    def test_init_orders_and_limits_open_topics(self):
        self.cli("grade", "done", "strong", "x", "--ability", "explain")
        self.cli("grade", "gap", "weak", "x", "--ability", "explain")
        self.cli("queue", "one", "x", "--ability", "explain")
        self.cli("queue", "two", "x", "--ability", "explain")
        self.cli("grade", "helped", "partial", "x", "--ability", "explain")
        self.assertEqual([r["topic"] for r in self.cli("init")["open"]], ["gap", "two", "one"])
        self.cli("grade", "gap", "strong", "fresh case after miss", "--ability", "explain")
        self.assertEqual([r["topic"] for r in self.cli("init")["open"]], ["two", "one", "helped"])

    def test_subject_key_and_worker(self):
        with self.assertRaises(argparse.ArgumentTypeError):
            subject_key("  ")
        self.assertRegex(subject_key("../history"), r"^subject-[a-f0-9]{64}$")
        self.assertIsNone(self.cli("--subject", "history", "init", role="worker"))
        self.assertFalse((self.home / ".local").exists())
