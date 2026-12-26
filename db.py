"""Small helpers around SQLite."""
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).with_name("schema.sql")


def query(path, sql, args=()):
    """Run one statement, commit it and return any rows."""
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    try:
        with con:
            return con.execute(sql, args).fetchall()
    finally:
        con.close()


def init_db(path):
    con = sqlite3.connect(path)
    try:
        con.executescript(SCHEMA.read_text())
    finally:
        con.close()
