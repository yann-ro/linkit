"""The application itself, without any interface: posts, matches, decisions and chats."""

from __future__ import annotations

from collections.abc import Iterable
from itertools import count

from .domain.models import Decision, Match, Message, Post
from .matching.engine import MatchingEngine, Outcome


class Marketplace:
    REJECTION_WARNING = 3

    def __init__(self, engine: MatchingEngine | None = None, posts: Iterable[Post] = ()) -> None:
        self.engine = engine or MatchingEngine()
        self._posts: dict[str, Post] = {}
        self._matches: dict[str, Match] = {}
        self._ids = count(1)
        for post in posts:
            self.publish(post)

    # Posts

    @property
    def users(self) -> list[str]:
        return sorted({post.author for post in self._posts.values()})

    def new_id(self) -> str:
        return f"new-{next(self._ids)}"

    def get(self, post_id: str) -> Post:
        return self._posts[post_id]

    def posts_of(self, author: str) -> list[Post]:
        return [post for post in self._posts.values() if post.author == author]

    def publish(self, post: Post) -> list[Match]:
        """Add or update a post, and put each new match in the stack of both sides."""
        previous = self._posts.get(post.id)
        if previous and previous.side is not post.side:  # a search rewritten as an offer
            self._matches = {id: m for id, m in self._matches.items() if not m.involves(post)}
        self._posts[post.id] = post
        pairs = [self._pair(post, outcome) for outcome in self.explain(post) if outcome.matched]
        found = {match.id: match for match in pairs}

        new = [match for match_id, match in found.items() if match_id not in self._matches]
        for match in [m for m in self._matches.values() if m.involves(post)]:
            if match.id in found:
                fresh = found[match.id]
                match.search, match.offer, match.review = fresh.search, fresh.offer, fresh.review
            elif match.untouched:
                del self._matches[match.id]  # an edit made it irrelevant before anyone reacted
        for match in new:
            self._matches[match.id] = match
        return new

    @staticmethod
    def _pair(post: Post, outcome: Outcome) -> Match:
        pair = {post.side: post, outcome.candidate.side: outcome.candidate}
        return Match(**{side.value: p for side, p in pair.items()}, review=outcome.review)

    def explain(self, post: Post) -> list[Outcome]:
        """What the engine did with every candidate for this post."""
        return self.engine.run(post, self._posts.values())

    # Matches, seen from one post

    def matches(self, post: Post, decision: Decision) -> list[Match]:
        """Live matches on which this side took the given decision, best first."""
        found = [
            match
            for match in self._matches.values()
            if match.involves(post)
            and not match.rejected
            and match.decisions[post.side] is decision
        ]
        return sorted(found, key=lambda match: -match.review.score)

    def conversations(self, post: Post) -> list[Match]:
        return [
            match
            for match in self._matches.values()
            if match.involves(post) and match.messages and not match.rejected
        ]

    def decide(self, match: Match, post: Post, decision: Decision) -> None:
        match.decisions[post.side] = decision

    def send(self, match: Match, post: Post, text: str) -> None:
        """Writing to someone also keeps the match."""
        match.messages.append(Message(post.author, text))
        match.decisions[post.side] = Decision.SAVED

    # Advice

    def rejections(self, post: Post) -> int:
        """How many times the other side said no to this post."""
        return sum(
            match.involves(post) and match.decisions[post.side.opposite] is Decision.REJECTED
            for match in self._matches.values()
        )

    def rejection_warning(self, post: Post) -> str | None:
        total = self.rejections(post)
        if total < self.REJECTION_WARNING:
            return None
        gaps = [
            gap
            for match in self._matches.values()
            if match.involves(post) and match.decisions[post.side.opposite] is Decision.REJECTED
            for gap in match.review.gaps
        ]
        reason = f" Most frequent gap: {max(gaps, key=gaps.count)}." if gaps else ""
        return f"{total} people declined this post.{reason}"

    def suggestions(self, post: Post) -> list[str]:
        """Changes that would each unlock a post failing on a single constraint."""
        near_misses = [
            (outcome.failed_checks[0], outcome.candidate)
            for outcome in self.explain(post)
            if len(outcome.failed_checks) == 1 and outcome.similarity >= self.engine.min_similarity
        ]
        return [
            f"{check.relax[post.side]} to reach “{candidate.title}”"
            for check, candidate in near_misses
            if check.relax
        ]
