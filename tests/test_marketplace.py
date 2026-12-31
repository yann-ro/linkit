from dataclasses import replace
from pathlib import Path

import pytest

from linkit import demo
from linkit.domain.models import Category, Constraints, Decision, Post, Side
from linkit.marketplace import Marketplace

SEARCH = Post(
    "s",
    "Ann",
    Side.SEARCH,
    Category.GEAR,
    "Kitesurf wing",
    "Looking for a kite wing",
    Constraints(price=100),
)


def offer(number: int, price: int = 90) -> Post:
    return Post(
        f"o{number}",
        f"Bob{number}",
        Side.OFFER,
        Category.GEAR,
        "Kite",
        "Kitesurf wing",
        Constraints(price=price),
    )


@pytest.fixture
def market() -> Marketplace:
    return Marketplace(posts=[SEARCH, offer(1)])


def test_a_match_reaches_both_stacks_and_can_be_accepted(market):
    [match] = market.matches(SEARCH, Decision.PENDING)
    assert market.matches(offer(1), Decision.PENDING) == [match]

    market.decide(match, SEARCH, Decision.SAVED)
    assert not match.mutual
    market.decide(match, offer(1), Decision.SAVED)
    assert match.mutual


@pytest.mark.parametrize("refusing", [SEARCH, offer(1)])
def test_one_refusal_hides_the_match_from_everyone(market, refusing):
    [match] = market.matches(SEARCH, Decision.PENDING)
    market.send(match, SEARCH, "Hello")
    market.decide(match, refusing, Decision.REJECTED)
    for post in (SEARCH, offer(1)):
        assert not any(market.matches(post, decision) for decision in Decision)
        assert market.conversations(post) == []


def test_writing_saves_the_match(market):
    [match] = market.matches(SEARCH, Decision.PENDING)
    market.send(match, SEARCH, "Hello")
    assert market.matches(SEARCH, Decision.SAVED) == [match]
    assert market.conversations(offer(1)) == [match]


def test_editing_removes_untouched_matches_but_keeps_conversations(market):
    market.publish(offer(2))
    talking, untouched = market.matches(SEARCH, Decision.PENDING)
    market.send(talking, SEARCH, "Hello")
    market.publish(replace(SEARCH, constraints=Constraints(price=10)))
    assert market.conversations(SEARCH) == [talking]
    assert market.matches(SEARCH, Decision.PENDING) == []
    assert market.publish(SEARCH) == [untouched]


def test_a_search_rewritten_as_an_offer_starts_again(market):
    [match] = market.matches(SEARCH, Decision.PENDING)
    market.send(match, SEARCH, "Hello")
    rewritten = replace(SEARCH, side=Side.OFFER)
    assert market.publish(rewritten) == []
    assert market.conversations(rewritten) == []
    assert market.conversations(offer(1)) == []


def test_a_refused_match_does_not_come_back(market):
    [match] = market.matches(SEARCH, Decision.PENDING)
    market.decide(match, SEARCH, Decision.REJECTED)
    assert market.publish(SEARCH) == []
    assert market.matches(SEARCH, Decision.PENDING) == []


def test_warning_after_several_refusals(market):
    market.publish(offer(2))
    market.publish(offer(3))
    for number, match in enumerate(market.matches(SEARCH, Decision.PENDING), 1):
        assert market.rejection_warning(SEARCH) is None
        market.decide(match, offer(number), Decision.REJECTED)
    assert "3 people" in market.rejection_warning(SEARCH)


def test_suggestions_are_realistic(market):
    market.publish(offer(2, price=120))
    market.publish(offer(3, price=5000))
    assert market.suggestions(SEARCH) == ["Raise your budget to €120 to reach “Kite”"]
    assert market.suggestions(offer(2, price=120)) == [
        "Lower your price to €100 to reach “Kitesurf wing”"
    ]


def test_demo_story():
    market = demo.build_marketplace()

    def waiting(post_id: str) -> int:
        return len(market.matches(market.get(post_id), Decision.PENDING))

    assert waiting(demo.SUBLET_SEARCH) == 3
    assert waiting(demo.KITE_SEARCH) == 3
    assert waiting(demo.CROSSING_SEARCH) == 0
    market.publish(demo.nina_crossing())
    assert waiting(demo.CROSSING_SEARCH) == 1


def test_demo_offers_have_a_picture_and_searches_do_not():
    market = demo.build_marketplace()
    assets = Path(__file__).parent.parent / "src" / "assets"
    posts = [post for user in market.users for post in market.posts_of(user)]
    for post in [*posts, demo.nina_crossing()]:
        if post.side is Side.OFFER:
            assert (assets / post.photo).is_file(), post.id
        else:
            assert post.photo is None, post.id


def test_every_fictional_person_has_an_avatar():
    assets = Path(__file__).parent.parent / "src" / "assets"
    for user in [*demo.build_marketplace().users, demo.NINA]:
        assert (assets / demo.avatar(user)).is_file(), user
