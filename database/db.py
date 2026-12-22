import sqlite3
from pathlib import Path
from config.settings import DB_PATH

def get_connection():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
            question TEXT NOT NULL, answer TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT NOT NULL,
            question TEXT NOT NULL, rating TEXT NOT NULL, comment TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")

def save_history(session_id: str, question: str, answer: str):
    with get_connection() as conn:
        conn.execute("INSERT INTO history(session_id, question, answer) VALUES (?, ?, ?)",
                     (session_id, question, answer))

def get_history(session_id: str, limit: int = 30):
    with get_connection() as conn:
        return conn.execute("SELECT question, answer, created_at FROM history WHERE session_id=? ORDER BY id DESC LIMIT ?",
                            (session_id, limit)).fetchall()

def delete_history(session_id: str):
    with get_connection() as conn:
        conn.execute("DELETE FROM history WHERE session_id=?", (session_id,))

def save_feedback(session_id: str, question: str, rating: str, comment: str = ""):
    with get_connection() as conn:
        conn.execute("INSERT INTO feedback(session_id, question, rating, comment) VALUES (?, ?, ?, ?)",
                     (session_id, question, rating, comment[:1000]))
