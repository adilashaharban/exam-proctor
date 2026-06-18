import logging
from database.db import log_event_db, get_session_events

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("event_logger")

def log_proctoring_event(session_id: str, event_type: str, severity: str, risk_score: int) -> bool:
    """Logs a proctoring event to both Python console logging and the SQLite database."""
    logger.warning(f"[{severity}] Session: {session_id} | Event: {event_type} | Risk: {risk_score}")
    return log_event_db(session_id, event_type, severity, risk_score)

def fetch_events(session_id: str):
    """Fetches logged events for the current active exam session."""
    return get_session_events(session_id)
