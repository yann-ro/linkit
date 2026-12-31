from dataclasses import replace
from datetime import date

import pytest

from linkit.domain.models import Category, Constraints, Post, Side
from linkit.domain.periods import month_end, month_start
from linkit.matching.constraints import Status, check_constraints
from linkit.matching.engine import MatchingEngine, Stage

SEARCH = Post("s", "Ann", Side.SEARCH, Category.GEAR, "Kitesurf wing", "Looking for a kite wing")
OFFER = Post("o", "Bob", Side.OFFER, Category.GEAR, "Kite", "Kitesurf wing with its pump")


def limited(post: Post, **limits) -> Post:
    return replace(post, constraints=Constraints(**limits))


def failures(search: Post, offer: Post) -> list[str]:
    return [c.detail for c in check_constraints(search, offer) if c.status is Status.FAILED]


def stage(search: Post, offer: Post) -> Stage:
    [outcome] = MatchingEngine().run(search, [offer])
    return outcome.stage


@pytest.mark.parametrize(
    ("search", "offer", "accepted"),
    [
        ({}, {}, True),
        ({"price": 100}, {"price": 100}, True),
        ({"price": 100}, {"price": 101}, False),
        ({"place": "Paris"}, {"place": "Marseille"}, False),
        ({"place": "Paris", "radius_km": 800}, {"place": "Marseille"}, True),
        ({"place": "Paris"}, {"place": "Marseille", "radius_km": 800}, True),
        ({"place": "Paris", "remote": True}, {"place": "Marseille", "remote": True}, True),
        ({"place": "Paris", "remote": True}, {"place": "Marseille"}, False),
        ({"end": date(2030, 1, 31)}, {"start": date(2030, 2, 1)}, False),
        ({"end": date(2030, 2, 1)}, {"start": date(2030, 2, 1)}, True),
    ],
)
def test_hard_constraints(search, offer, accepted):
    assert (not failures(limited(SEARCH, **search), limited(OFFER, **offer))) is accepted


def test_same_result_from_both_sides():
    engine = MatchingEngine()
    [seen_by_search] = engine.run(SEARCH, [OFFER])
    [seen_by_offer] = engine.run(OFFER, [SEARCH])
    assert seen_by_search.matched and seen_by_offer.matched
    assert seen_by_search.review == seen_by_offer.review


def test_unrelated_text_stops_at_similarity():
    tent = replace(OFFER, title="Tent", text="Waterproof, two people")
    assert stage(SEARCH, tent) is Stage.SIMILARITY


def test_missing_wishes_are_reported_then_drop_the_match():
    [outcome] = MatchingEngine().run(replace(SEARCH, wishes=("pump", "harness")), [OFFER])
    assert outcome.matched
    assert any("harness" in line for line in outcome.review.gaps)
    assert any("pump" in line for line in outcome.review.fits)

    demanding = replace(SEARCH, wishes=("harness", "helmet", "wetsuit", "board", "leash"))
    assert stage(demanding, OFFER) is Stage.REVIEW


def test_only_the_opposite_side_of_the_same_category_is_compared():
    others = [
        replace(OFFER, id="1", side=Side.SEARCH),
        replace(OFFER, id="2", category=Category.JOB),
        replace(OFFER, id="3", author=SEARCH.author),
    ]
    assert MatchingEngine().run(SEARCH, others) == []


def test_periods_cross_the_year():
    today = date(2026, 12, 31)
    assert month_start(1, today) == date(2027, 1, 1)
    assert month_end(2, today) == date(2027, 2, 28)
