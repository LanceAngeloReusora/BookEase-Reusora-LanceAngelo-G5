from django.utils.dateparse import parse_date

from .models import ActivityLog


def safe_parse_date(value):
    """Return a date, or None for empty or invalid text such as 2026-13-45 (never raises)."""
    try:
        return parse_date(value) if value else None
    except ValueError:
        return None


def log_activity(user, action, entity_name=None, entity_id=None, details=None):
    """Write one activity log entry (BR-22)."""
    if user is None or not getattr(user, "pk", None):
        return None
    return ActivityLog.objects.create(
        user=user,
        action=action,
        entity_name=entity_name,
        entity_id=entity_id,
        details=(details or "")[:255] or None,
    )
