"""Local, project-scoped recall ledger. Run from the project directory."""
import argparse
import hashlib
import json
import sqlite3
import subprocess
import time
from pathlib import Path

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
    db.execute("""CREATE TABLE IF NOT EXISTS topics (
        topic TEXT PRIMARY KEY, evidence TEXT, result TEXT, streak INTEGER, due INTEGER)""")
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
    if action == "ask":
        if not ready:
            return {"ask": False}
        db.execute("UPDATE settings SET last_prompt=?", (now,))
        db.execute("""INSERT INTO topics VALUES (?, ?, 'pending', 0, ?)
            ON CONFLICT(topic) DO UPDATE SET evidence=excluded.evidence,
            result='pending', due=excluded.due""", (args.topic, args.evidence, now + DAY))
        return {"ask": True}
    if action == "grade":
        old = db.execute("SELECT streak FROM topics WHERE topic=?", (args.topic,)).fetchone()
        streak = (old[0] if old else 0) + 1 if args.result == "strong" else 0
        days = INTERVALS[min(streak, len(INTERVALS)) - 1] if streak else 1
        db.execute("""INSERT OR REPLACE INTO topics VALUES (?, ?, ?, ?, ?)""",
                   (args.topic, args.evidence, args.result, streak, now + days * DAY))
        return {"result": args.result, "review_days": days}
    query = "SELECT topic, evidence, result, date(due,'unixepoch') AS review_utc FROM topics"
    if action == "init":
        query += " WHERE due <= ? ORDER BY due LIMIT 1"
        rows = db.execute(query, (now,))
    else:
        rows = db.execute(query + " ORDER BY due")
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
