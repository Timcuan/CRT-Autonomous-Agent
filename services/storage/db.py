import sqlite3
from pathlib import Path


def get_conn(path: str = "data/crt.db") -> sqlite3.Connection:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute("CREATE TABLE IF NOT EXISTS signals (event_id TEXT PRIMARY KEY, payload_json TEXT NOT NULL)")


def insert_signal(path: str, event_id: str, payload_json: str) -> bool:
    conn = get_conn(path)
    ensure_schema(conn)
    try:
        conn.execute("INSERT INTO signals (event_id, payload_json) VALUES (?, ?)", (event_id, payload_json))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()
