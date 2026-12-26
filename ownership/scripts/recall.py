"""Local, project- or subject-scoped recall ledger. Only project mode uses the working directory."""
import argparse
import hashlib
import json
import sqlite3
import subprocess
import time
import unicodedata
from pathlib import Path

ABILITIES = ("general", "explain", "derive", "implement", "apply", "transfer", "defend")
DAY = 86400
INTERVALS = (1, 3, 7, 21)


def schedule(value):
    if value == "off":
        return []
    if value == "on":
        return list(INTERVALS)
    try:
        days = [int(part) for part in value.split(",")]
    except ValueError:
        days = []
    if not days or min(days) < 1 or max(days) > 36500:
        raise argparse.ArgumentTypeError("Use on, off or comma-separated days (1 to 36500)")
    return days


def subject_key(value):
    name = " ".join(unicodedata.normalize("NFC", value).casefold().split())
    if not name:
        raise argparse.ArgumentTypeError("Provide a subject name")
    return "subject-" + hashlib.sha256(name.encode()).hexdigest()


def project_key():
    result = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True,
    )
    root = Path.cwd()
    if result.returncode == 0:
        common = Path(result.stdout.strip()).resolve()
        root = common.parent if common.name == ".git" else common
    return hashlib.sha256(bytes(root)).hexdigest()


def run(db, args, now):
    db.row_factory = sqlite3.Row
    db.execute("BEGIN IMMEDIATE")
    db.execute("""CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY, paused INTEGER DEFAULT 0, focus TEXT DEFAULT 'auto',
        last_prompt INTEGER DEFAULT 0)""")
    db.execute("INSERT OR IGNORE INTO settings(id) VALUES (1)")
    columns = {row["name"] for row in db.execute("PRAGMA table_info(topics)")}
    legacy = columns and "ability" not in columns
    if legacy:
        db.execute("ALTER TABLE topics RENAME TO legacy_topics")
    db.execute("""CREATE TABLE IF NOT EXISTS topics (
        topic TEXT, ability TEXT, evidence TEXT, result TEXT, streak INTEGER,
        due INTEGER, last_strong INTEGER, pending INTEGER DEFAULT 0,
        PRIMARY KEY (topic, ability))""")
    if legacy:
        # Old grades did not say what was tested. Keep the evidence separate from named abilities.
        db.execute("""INSERT INTO topics(topic, ability, evidence, result, streak, due, pending)
            SELECT topic, 'general', evidence, result, streak, due, result='pending'
            FROM legacy_topics""")
        db.execute("DROP TABLE legacy_topics")
    if "intervals" not in {r["name"] for r in db.execute("PRAGMA table_info(settings)")}:
        db.execute("ALTER TABLE settings ADD COLUMN intervals TEXT DEFAULT '[]'")
        # Existing projects also start with scheduling off.
        db.execute("UPDATE topics SET due=NULL, streak=0, last_strong=NULL")
    action = args.action
    if action in ("pause", "resume"):
        db.execute("UPDATE settings SET paused=?", (action == "pause",))
    settings = dict(db.execute("SELECT * FROM settings").fetchone())
    if settings["paused"]:
        return {"paused": True}
    if action == "init" and args.focus:
        db.execute("UPDATE settings SET focus=?", (args.focus,))
        settings["focus"] = args.focus
    intervals = json.loads(settings["intervals"])
    changed = action == "schedule" and intervals != args.intervals
    if changed:
        intervals = args.intervals
    first = now + intervals[0] * DAY if intervals else None
    if changed:
        db.execute("UPDATE settings SET intervals=?", (json.dumps(intervals),))
        db.execute("""UPDATE topics SET streak=0, last_strong=NULL,
                      due=CASE WHEN result NOT IN ('skipped', 'queued') THEN ? END""", (first,))
    ready = now - settings["last_prompt"] >= 900
    if action in ("ask", "queue", "grade"):
        key = (args.topic, getattr(args, "ability", "general"))
        old = db.execute("SELECT * FROM topics WHERE topic=? AND ability=?", key).fetchone()
    if action == "queue" or action == "ask" and not ready:
        # Keep the concept for later. An existing result already keeps it visible.
        db.execute("""INSERT OR IGNORE INTO topics(topic, ability, evidence, result, streak)
            VALUES (?, ?, ?, 'queued', 0)""", (*key, args.evidence))
        return {"ask": False} if action == "ask" else {"queued": True}
    if action == "ask":
        db.execute("UPDATE settings SET last_prompt=?", (now,))
        db.execute("""INSERT INTO topics(topic, ability, evidence, result, streak, due, pending)
            VALUES (?, ?, ?, 'pending', 0, ?, 1)
            ON CONFLICT(topic, ability) DO UPDATE SET pending=1, due=excluded.due,
            evidence=CASE WHEN result='queued' THEN excluded.evidence ELSE evidence END,
            result=CASE WHEN result='queued' THEN 'pending' ELSE result END""",
                   (*key, args.evidence, first))
        return {"ask": True}
    if action == "grade":
        if args.result == "skipped" and old and old["result"] not in ("pending", "queued"):
            db.execute("UPDATE topics SET pending=0, due=? WHERE topic=? AND ability=?",
                       (first, *key))
            return {"result": "skipped", "review_days": intervals[0] if intervals else None}
        streak, last = 0, None
        if intervals and args.result == "strong":
            last = old["last_strong"] if old else None
            streak = old["streak"] if old else 0
            if last is None or now - last >= intervals[min(streak, len(intervals)) - 1] * DAY:
                streak += 1
                last = now
        days = intervals[min(max(streak, 1), len(intervals)) - 1] if intervals else None
        due = last + days * DAY if streak else first
        db.execute("""INSERT OR REPLACE INTO topics
            (topic, ability, evidence, result, streak, due, last_strong)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
                   (*key, args.evidence, args.result, streak, due, last))
        return {"result": args.result, "review_days": days}
    query = """SELECT topic, ability, evidence, result, pending,
        CASE WHEN result='strong' AND streak>=2 AND ability!='general' THEN 'retained'
             WHEN result='strong' THEN 'independent'
             WHEN result='partial' THEN 'assisted'
             WHEN result='weak' THEN 'revisit' ELSE 'unknown' END AS level,
        date(due,'unixepoch') AS review_utc FROM topics"""
    if action == "init":
        rows = db.execute(query + " WHERE due <= ? ORDER BY due, topic, ability LIMIT 1", (now,))
    else:
        rows = db.execute(query + " ORDER BY due, topic, ability")
    state = {"paused": False, "focus": settings["focus"], "ready": ready,
             "intervals": intervals, "topics": [dict(row) for row in rows]}
    if action == "init":
        # Gaps first, then unanswered or queued topics, then assisted work. Newest first.
        state["open"] = [dict(row) for row in db.execute(query + """
            WHERE pending=1 OR result IN ('weak', 'pending', 'queued', 'partial')
            ORDER BY CASE WHEN result='weak' THEN 0 WHEN result='partial' AND pending=0 THEN 2
            ELSE 1 END, rowid DESC LIMIT 3""")]
    return state


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", required=True, choices=["main", "worker"])
    parser.add_argument("--subject", type=subject_key, help="Keep progress independent of the project")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("schedule").add_argument("intervals", type=schedule)
    commands.add_parser("init").add_argument("--focus")
    for action in ("pause", "resume", "status"):
        commands.add_parser(action)
    for action in ("ask", "queue", "grade"):
        command = commands.add_parser(action)
        command.add_argument("topic")
        command.add_argument("--ability", choices=ABILITIES, default="general")
        if action == "grade":
            command.add_argument("result", choices=["strong", "partial", "weak", "skipped"])
        command.add_argument("evidence")
    args = parser.parse_args()
    if args.role != "main":
        return
    directory = Path.home() / ".local" / "state" / "ownership"
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    key = args.subject or project_key()
    with sqlite3.connect(directory / (key + ".sqlite3")) as db:
        print(json.dumps(run(db, args, int(time.time()))))


if __name__ == "__main__":
    main()
