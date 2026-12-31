"""Final opinion on a pair: is it a real fit, and what does or doesn't match?

The project plans an AI agent here. ``RuleReviewer`` is a stand-in that needs no API key
and gives the same kind of answer. Swap it through the ``Reviewer`` protocol.
"""

from __future__ import annotations

from typing import Protocol

from ..domain.models import Post, Review
from ..language.words import tokens
from .constraints import Check, Status


class Reviewer(Protocol):
    def review(
        self, search: Post, offer: Post, checks: list[Check], similarity: float
    ) -> Review: ...


class RuleReviewer:
    PARTIAL_PENALTY = 15
    WISH_PENALTY = 12
    WEAK_TEXT_PENALTY = 15
    STRONG_SIMILARITY = 0.3

    def review(self, search: Post, offer: Post, checks: list[Check], similarity: float) -> Review:
        fits = [check.detail for check in checks if check.status is Status.OK]
        gaps = [check.detail for check in checks if check.status is Status.PARTIAL]
        score = 100 - self.PARTIAL_PENALTY * len(gaps)

        for wanting, answering in ((search, offer), (offer, search)):
            for wish in wanting.wishes:
                if _mentions(answering, wish):
                    fits.append(f"{wanting.author}'s wish: {wish}")
                else:
                    gaps.append(f"{wanting.author} wants “{wish}”: not mentioned")
                    score -= self.WISH_PENALTY

        if similarity < self.STRONG_SIMILARITY:
            score -= self.WEAK_TEXT_PENALTY
            gaps.append("The two descriptions have little in common")

        score = max(score, 0)
        return Review(score, _summary(score, gaps), tuple(fits), tuple(gaps))


def _mentions(post: Post, wish: str) -> bool:
    said = set(tokens(f"{post.title} {post.text}"))
    return set(tokens(wish)) <= said


def _summary(score: int, gaps: list[str]) -> str:
    if not gaps:
        return "Everything asked for is there."
    points = "1 point" if len(gaps) == 1 else f"{len(gaps)} points"
    opinion = "Strong fit" if score >= 80 else "Good fit" if score >= 65 else "Possible fit"
    return f"{opinion}, {points} to check."
