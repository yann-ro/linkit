"""Month-based periods, counted from today so that the demonstrator never looks outdated."""

from __future__ import annotations

from calendar import monthrange
from datetime import date


def month_start(offset: int, today: date | None = None) -> date:
    """First day of the month ``offset`` months from now."""
    today = today or date.today()
    years, month = divmod(today.month - 1 + offset, 12)
    return date(today.year + years, month + 1, 1)


def month_end(offset: int, today: date | None = None) -> date:
    first = month_start(offset, today)
    return first.replace(day=monthrange(first.year, first.month)[1])


def period(first: int, last: int) -> dict[str, date]:
    """``start`` and ``end`` constraints covering whole months."""
    return {"start": month_start(first), "end": month_end(last)}
