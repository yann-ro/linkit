"""The matching funnel: each step is more expensive and sees fewer posts than the last."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from enum import IntEnum

from ..domain.models import Post, Review, Side
from .constraints import Check, Status, check_constraints
from .embedding import Embedder, KeywordEmbedder, similarity
from .reviewer import Reviewer, RuleReviewer


class Stage(IntEnum):
    """How far a candidate went before being dropped."""

    CONSTRAINTS = 1
    SIMILARITY = 2
    REVIEW = 3
    MATCHED = 4


@dataclass(frozen=True)
class Outcome:
    candidate: Post
    stage: Stage
    reason: str
    checks: list[Check]
    similarity: float
    review: Review | None = None

    @property
    def matched(self) -> bool:
        return self.stage is Stage.MATCHED

    @property
    def failed_checks(self) -> list[Check]:
        return [check for check in self.checks if check.status is Status.FAILED]


class MatchingEngine:
    def __init__(
        self,
        embedder: Embedder | None = None,
        reviewer: Reviewer | None = None,
        min_similarity: float = 0.12,
        min_score: int = 50,
    ) -> None:
        self.embedder = embedder or KeywordEmbedder()
        self.reviewer = reviewer or RuleReviewer()
        self.min_similarity = min_similarity
        self.min_score = min_score

    def run(self, post: Post, others: Iterable[Post]) -> list[Outcome]:
        """Compare a post with everything on the other side of the same category."""
        return [
            self._evaluate(post, other)
            for other in others
            if other.category.accepts(post.category)
            and other.side is post.side.opposite
            and other.author != post.author
        ]

    def _evaluate(self, post: Post, other: Post) -> Outcome:
        search, offer = (post, other) if post.side is Side.SEARCH else (other, post)
        checks = check_constraints(search, offer)
        likeness = similarity(self.embedder.embed(search), self.embedder.embed(offer))

        def outcome(stage: Stage, reason: str, review: Review | None = None) -> Outcome:
            return Outcome(other, stage, reason, checks, likeness, review)

        failed = [check.detail for check in checks if check.status is Status.FAILED]
        if failed:
            return outcome(Stage.CONSTRAINTS, "; ".join(failed))
        if likeness < self.min_similarity:
            return outcome(Stage.SIMILARITY, f"The texts are about something else ({likeness:.0%})")
        review = self.reviewer.review(search, offer, checks, likeness)
        if review.score < self.min_score:
            return outcome(Stage.REVIEW, f"Too many gaps ({review.score}/100)", review)
        return outcome(Stage.MATCHED, review.summary, review)
