import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "proctoring.db")

def get_connection():
    """Returns a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initializes database tables if they do not exist."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Candidates table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            candidate_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Exam sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exam_sessions (
            session_id TEXT PRIMARY KEY,
            candidate_id TEXT,
            start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            end_time TIMESTAMP,
            status TEXT,
            FOREIGN KEY (candidate_id) REFERENCES candidates (candidate_id)
        )
    """)
    
    # Events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            event TEXT NOT NULL,
            severity TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            FOREIGN KEY (session_id) REFERENCES exam_sessions (session_id)
        )
    """)
    
    conn.commit()
    conn.close()

# Initialize database on module load
init_db()

def register_candidate_db(candidate_id: str, name: str) -> bool:
    """Inserts or updates a candidate in the database."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO candidates (candidate_id, name, registered_at) VALUES (?, ?, ?)",
            (candidate_id, name, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error registering candidate in DB: {e}")
        return False

def get_candidate(candidate_id: str):
    """Retrieves a candidate by ID."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates WHERE candidate_id = ?", (candidate_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def get_all_candidates():
    """Retrieves all registered candidates."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM candidates ORDER BY name")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def start_exam_session(session_id: str, candidate_id: str) -> bool:
    """Starts a new proctoring exam session."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO exam_sessions (session_id, candidate_id, start_time, status) VALUES (?, ?, ?, ?)",
            (session_id, candidate_id, datetime.now().isoformat(), "ACTIVE")
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error starting exam session: {e}")
        return False

def end_exam_session(session_id: str) -> bool:
    """Ends an active exam session."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE exam_sessions SET end_time = ?, status = ? WHERE session_id = ?",
            (datetime.now().isoformat(), "COMPLETED", session_id)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error ending exam session: {e}")
        return False

def log_event_db(session_id: str, event: str, severity: str, risk_score: int) -> bool:
    """Logs a proctoring incident event."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO events (session_id, timestamp, event, severity, risk_score) VALUES (?, ?, ?, ?, ?)",
            (session_id, datetime.now().isoformat(), event, severity, risk_score)
        )
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error logging event to DB: {e}")
        return False

def get_session_events(session_id: str):
    """Retrieves all logged events for a given session."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT timestamp, event, severity, risk_score FROM events WHERE session_id = ? ORDER BY timestamp DESC",
        (session_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]
