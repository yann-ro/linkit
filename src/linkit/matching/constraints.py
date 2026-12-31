"""Hard constraints: the cheapest test, so the first one to run."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from ..domain.models import Post, Side
from ..domain.places import distance_km

# Beyond these ratios, asking someone to relax a constraint is not realistic.
MAX_RADIUS_STRETCH = 3
MAX_BUDGET_STRETCH = 1.5


class Status(StrEnum):
    OK = "ok"
    PARTIAL = "partial"  # acceptable, but worth telling people about
    FAILED = "failed"


@dataclass(frozen=True)
class Check:
    status: Status
    detail: str
    # What each side could reasonably change to make a failed check pass.
    relax: dict[Side, str] | None = None


def check_constraints(search: Post, offer: Post) -> list[Check]:
    checks = [_check_place(search, offer), _check_dates(search, offer)]
    if search.category.has_price:
        checks.append(_check_price(search, offer))
    return checks


def _check_place(search: Post, offer: Post) -> Check:
    a, b = search.constraints, offer.constraints
    if a.place is None or b.place is None:
        return Check(Status.OK, "Location is flexible")
    if a.place == b.place:
        return Check(Status.OK, f"Both in {a.place}")
    if a.remote and b.remote:
        return Check(Status.OK, "Can be done remotely or shipped")

    distance = distance_km(a.place, b.place)
    # One person moving far enough is sufficient, whichever side it is.
    radius = max(a.radius_km, b.radius_km)
    if distance <= radius:
        return Check(Status.OK, f"{b.place} is {distance} km from {a.place}")
    advice = {side: f"Extend your radius to {distance} km" for side in Side}
    return Check(
        Status.FAILED,
        f"{b.place} is {distance} km from {a.place}, too far",
        advice if distance <= radius * MAX_RADIUS_STRETCH else None,
    )


def _check_dates(search: Post, offer: Post) -> Check:
    a, b = search.constraints, offer.constraints
    start = max(a.start or date.min, b.start or date.min)
    end = min(a.end or date.max, b.end or date.max)
    if start > end:
        return Check(
            Status.FAILED,
            f"Dates do not overlap ({_period(a.start, a.end)} / {_period(b.start, b.end)})",
            {
                Side.SEARCH: f"Open your dates to {_period(b.start, b.end)}",
                Side.OFFER: f"Open your dates to {_period(a.start, a.end)}",
            },
        )
    if a.start and a.end and (end - start).days < (a.end - a.start).days / 2:
        return Check(Status.PARTIAL, f"Dates overlap only partly ({_period(start, end)})")
    return Check(Status.OK, "Dates are compatible")


def _check_price(search: Post, offer: Post) -> Check:
    budget, price = search.constraints.price, offer.constraints.price
    if price is None:
        return Check(Status.PARTIAL, "No price given")
    if budget is None or price <= budget:
        within = "" if budget is None else f", within the €{budget} budget"
        return Check(Status.OK, ("Free" if price == 0 else f"€{price}") + within)
    advice = {
        Side.SEARCH: f"Raise your budget to €{price}",
        Side.OFFER: f"Lower your price to €{budget}",
    }
    return Check(
        Status.FAILED,
        f"€{price} is over the €{budget} budget",
        advice if price <= budget * MAX_BUDGET_STRETCH else None,
    )


def _period(start: date | None, end: date | None) -> str:
    if start is None and end is None:
        return "any time"
    if start is None:
        return f"until {end:%b %Y}"
    if end is None:
        return f"from {start:%b %Y}"
    if (start.year, start.month) == (end.year, end.month):
        return f"{start:%b %Y}"
    return f"{start:%b %Y} to {end:%b %Y}"
