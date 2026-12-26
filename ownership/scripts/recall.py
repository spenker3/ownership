"""Local, project-scoped recall ledger. Run from the project directory."""
import argparse
import hashlib
import json
import sqlite3
import subprocess
import time
from pathlib import Path

ABILITIES = ("general", "explain", "derive", "implement", "transfer", "defend")
DAY = 86400
INTERVALS = (1, 3, 7, 21)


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
        # Old grades did not say what was tested. Preserve timing without claiming mastery.
        db.execute("""INSERT INTO topics(topic, ability, evidence, result, streak, due, pending)
            SELECT topic, 'general', evidence, result, streak, due, result='pending'
            FROM legacy_topics""")
        db.execute("DROP TABLE legacy_topics")
    action = args.action
    if action in ("pause", "resume"):
        db.execute("UPDATE settings SET paused=?", (action == "pause",))
    settings = dict(db.execute("SELECT * FROM settings").fetchone())
    if settings["paused"]:
        return {"paused": True}
    if action == "init" and args.focus:
        db.execute("UPDATE settings SET focus=?", (args.focus,))
        settings["focus"] = args.focus
    ready = now - settings["last_prompt"] >= 900
    if action in ("ask", "grade"):
        key = (args.topic, getattr(args, "ability", "general"))
        old = db.execute("SELECT * FROM topics WHERE topic=? AND ability=?", key).fetchone()
    if action == "ask":
        if not ready:
            return {"ask": False}
        db.execute("UPDATE settings SET last_prompt=?", (now,))
        db.execute("""INSERT INTO topics(topic, ability, evidence, result, streak, due, pending)
            VALUES (?, ?, ?, 'pending', 0, ?, 1)
            ON CONFLICT(topic, ability) DO UPDATE SET pending=1, due=excluded.due""",
                   (*key, args.evidence, now + DAY))
        return {"ask": True}
    if action == "grade":
        if args.result == "skipped" and old and old["result"] != "pending":
            db.execute("UPDATE topics SET pending=0, due=? WHERE topic=? AND ability=?",
                       (now + DAY, *key))
            return {"result": "skipped", "review_days": 1}
        streak, last = 0, None
        if args.result == "strong":
            last = old["last_strong"] if old else None
            streak = old["streak"] if old else 0
            if last is None or now - last >= DAY:
                streak += 1
                last = now
        days = INTERVALS[min(streak, len(INTERVALS)) - 1] if streak else 1
        due = last + days * DAY if streak else now + DAY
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
    return {"paused": False, "focus": settings["focus"], "ready": ready,
            "topics": [dict(row) for row in rows]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", required=True, choices=["main", "worker"])
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("init").add_argument("--focus")
    for action in ("pause", "resume", "status"):
        commands.add_parser(action)
    for action in ("ask", "grade"):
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
    with sqlite3.connect(directory / (project_key() + ".sqlite3")) as db:
        print(json.dumps(run(db, args, int(time.time()))))


if __name__ == "__main__":
    main()
