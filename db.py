import os
import sqlite3
from contextlib import contextmanager

@contextmanager
def connection():
    conn = sqlite3.connect(os.getenv("DB_PATH", "incidencias.db"))
    conn.row_factory = sqlite3.Row
    try:
        with conn:  # commit si todo sale bien; rollback si falla
            yield conn
    finally:
        conn.close()

def migrate():
    with connection() as conn:
        conn.execute("BEGIN IMMEDIATE")  # esquema y versión en una transacción explícita
        conn.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY)")
        if not conn.execute("SELECT 1 FROM schema_version WHERE version=1").fetchone():
            conn.execute("""CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY, title TEXT NOT NULL CHECK(length(title) BETWEEN 3 AND 120),
                status TEXT NOT NULL DEFAULT 'open' CHECK(status IN ('open','closed'))
            )""")
            conn.execute("INSERT INTO schema_version VALUES (1)")
        if not conn.execute("SELECT 1 FROM schema_version WHERE version=2").fetchone():
            conn.execute("""ALTER TABLE tickets ADD COLUMN priority TEXT
                NOT NULL DEFAULT 'normal' CHECK(priority IN ('low','normal','high'))""")
            conn.execute("INSERT INTO schema_version VALUES (2)")
        if not conn.execute("SELECT 1 FROM schema_version WHERE version=3").fetchone():
            conn.execute("ALTER TABLE tickets ADD COLUMN resolution_note TEXT")
            conn.execute("ALTER TABLE tickets ADD COLUMN closed_at TEXT")
            conn.execute("INSERT INTO schema_version VALUES (3)")
