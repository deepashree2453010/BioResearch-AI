import hashlib
import secrets

def new_session_id() -> str:
    """Opaque per-browser-session identifier; not an authentication system."""
    return secrets.token_urlsafe(24)

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
