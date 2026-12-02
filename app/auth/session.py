from datetime import datetime, timedelta, timezone
import secrets
import hmac


def generate_session_id():
    """Generate a secure random ID for identifying a user's session."""
    return secrets.token_urlsafe(32)


def generate_csrf_token():
    """Generate a random token to protect forms against CSRF attacks."""
    return secrets.token_urlsafe(32)


def get_session_expiry():
    """Calculate the expiry time of a session (30 minutes from creation)."""
    return datetime.now(timezone.utc) + timedelta(minutes=30)

def validate_csrf_token(session_token: str, form_token: str):
    """Check whether the submitted CSRF token matches the session token securely."""
    return hmac.compare_digest(session_token, form_token)