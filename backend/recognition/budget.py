"""Local aggregate accounting. Initialization is explicit, never automatic."""
import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

CENTS = 2
LIMIT = 800


def ledger():
    return Path(os.environ.get("QLESS_LEDGER", ".work/recognition.sqlite3")).resolve()


def initialize(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    # Never reset an existing counter, even if its contents are damaged.
    path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE budget (
            month TEXT PRIMARY KEY,
            cents INTEGER NOT NULL CHECK(cents BETWEEN 0 AND 800)
        ) STRICT""")


def reserve(path, now=None):
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0.25)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        month = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).strftime("%Y-%m")
        db.execute("INSERT OR IGNORE INTO budget VALUES (?, 0)", (month,))
        changed = db.execute("""UPDATE budget SET cents = cents + ?
            WHERE month = ? AND cents <= ?""", (CENTS, month, LIMIT - CENTS))
        return changed.rowcount == 1


if __name__ == "__main__":
    if sys.argv[1:] != ["init"]:
        sys.exit("Usage: python -m backend.recognition.budget init")
    try:
        initialize(ledger())
    except FileExistsError:
        sys.exit("Ledger already exists. No changes made.")
    print("Recognition ledger initialized.")
