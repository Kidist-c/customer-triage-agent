import os
import sqlite3
from contextlib import contextmanager

DB_PATH = os.environ.get("TRIAGE_DB", "data/ops.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers(id TEXT PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS payments(
    id INTEGER PRIMARY KEY, customer_id TEXT, month TEXT, amount_cents INTEGER);
CREATE TABLE IF NOT EXISTS tickets(
    id INTEGER PRIMARY KEY, inquiry_id TEXT, reason TEXT, priority TEXT,
    UNIQUE(inquiry_id, reason));          -- replaying a node cannot duplicate
"""


@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH)
    try:
        with conn:                        # commits, or rolls back on error
            yield conn
    finally:
        conn.close()


def init_db():
    with connect() as c:
        c.executescript(SCHEMA)
        c.execute("INSERT OR IGNORE INTO customers VALUES('C001','Abeba'),('C002','Dawit')")
        c.executemany("INSERT OR IGNORE INTO payments VALUES(?,?,?,?)",
                      [(1, "C001", "2026-12", 2500), (2, "C001", "2026-12", 2500),
                       (3, "C002", "2026-12", 2500)])


def payments(customer_id: str) -> list[tuple]:
    with connect() as c:
        return c.execute("SELECT month, amount_cents FROM payments WHERE customer_id=?",
                         (customer_id,)).fetchall()


def open_ticket(inquiry_id: str, reason: str, priority: str) -> None:
    with connect() as c:
        c.execute("INSERT OR IGNORE INTO tickets(inquiry_id, reason, priority) VALUES(?,?,?)",
                  (inquiry_id, reason, priority))