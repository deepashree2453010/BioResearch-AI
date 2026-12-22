from database.db import get_history, delete_history

def list_history(session_id: str, limit: int = 30):
    return get_history(session_id, limit)

def clear_history(session_id: str):
    delete_history(session_id)
