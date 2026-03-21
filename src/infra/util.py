from datetime import datetime


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None
