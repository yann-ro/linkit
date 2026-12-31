"""What people post, and what the engine creates between two posts."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum


class Side(StrEnum):
    SEARCH = "search"
    OFFER = "offer"

    @property
    def opposite(self) -> Side:
        return Side.OFFER if self is Side.SEARCH else Side.SEARCH


class Category(StrEnum):
    HOUSING = "Housing"
    GEAR = "Gear"
    CROSSING = "Boat crossing"
    TUTORING = "Tutoring"
    VOLUNTEERING = "Volunteering"
    JOB = "Small job"
    OTHER = "Other"  # not recognised: compared with everything

    def accepts(self, other: Category) -> bool:
        return self is other or Category.OTHER in (self, other)

    @property
    def has_price(self) -> bool:
        """The searcher pays in these categories, so a budget can be compared to a price."""
        return self not in (Category.VOLUNTEERING, Category.JOB)


class Decision(StrEnum):
    PENDING = "pending"
    SAVED = "saved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class Constraints:
    """Hard constraints. ``None`` always means "I don't mind"."""

    place: str | None = None
    radius_km: int = 20
    remote: bool = False  # shipping, video call, etc. is fine
    start: date | None = None
    end: date | None = None
    price: int | None = None  # budget of a search, price of an offer


@dataclass(frozen=True)
class Post:
    id: str
    author: str
    side: Side
    category: Category
    title: str
    text: str
    constraints: Constraints = field(default_factory=Constraints)
    wishes: tuple[str, ...] = ()  # nice to have: never excludes, only lowers the score
    photo: str | bytes | None = None  # of an offer: path of an asset, or content of a picked file


@dataclass(frozen=True)
class Review:
    """The reviewer's opinion on a pair of posts."""

    score: int  # 0 to 100
    summary: str
    fits: tuple[str, ...]
    gaps: tuple[str, ...]


@dataclass(frozen=True)
class Message:
    author: str
    text: str


@dataclass
class Match:
    """A search and an offer that fit, with what each side decided about it."""

    search: Post
    offer: Post
    review: Review
    decisions: dict[Side, Decision] = field(
        default_factory=lambda: {side: Decision.PENDING for side in Side}
    )
    messages: list[Message] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"{self.search.id}:{self.offer.id}"

    @property
    def rejected(self) -> bool:
        return Decision.REJECTED in self.decisions.values()

    @property
    def mutual(self) -> bool:
        return all(decision is Decision.SAVED for decision in self.decisions.values())

    @property
    def untouched(self) -> bool:
        return not self.messages and all(d is Decision.PENDING for d in self.decisions.values())

    def involves(self, post: Post) -> bool:
        return post.id in (self.search.id, self.offer.id)

    def post_on(self, side: Side) -> Post:
        return self.search if side is Side.SEARCH else self.offer
