"""Which calls spend the 20 free API calls.

Status polls, login, and the motor check are recorded for the admin
tables, but they do not spend the free allowance.
"""

from .database import db
from .models import ApiUsage

FREE_LIMIT = 20


def is_counted(path):
    if not path.startswith("/api/v1/"):
        return False
    skipped = (
        "/auth/register",
        "/auth/login",
        "/auth/logout",
        "/games/current",
        "/users/me",
        "/auth/me",
        "/health",
        "/model",
        "/docs",
    )
    if any(path.endswith(piece) for piece in skipped):
        return False
    if "/hardware/" in path:
        return False
    return True


def counted_calls(user_id):
    rows = (
        db.session.query(ApiUsage.endpoint)
        .filter(ApiUsage.user_id == user_id)
        .all()
    )
    return sum(1 for (endpoint,) in rows if is_counted(endpoint))


def allowance_payload(user_id):
    used = counted_calls(user_id)
    return {
        "usage_count": used,
        "free_limit": FREE_LIMIT,
        "free_allowance_exceeded": used > FREE_LIMIT,
    }
