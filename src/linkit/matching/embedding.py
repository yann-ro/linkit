"""Turn a post into a vector, so that comparing two texts costs almost nothing.

``KeywordEmbedder`` is a dependency-free stand-in that runs in the browser. A sentence
embedding model can replace it: anything that follows the ``Embedder`` protocol works.
"""

from __future__ import annotations

from collections import Counter
from math import sqrt
from typing import Protocol

from ..domain.models import Post
from ..language.words import QUALITIES, tokens

Vector = dict[str, float]


class Embedder(Protocol):
    def embed(self, post: Post) -> Vector: ...


# "Piano lesson" and "maths lesson" only share the word that matters least. Qualities such as
# "quiet" are judged by the reviewer.
GENERIC = {"lesson", "job", *QUALITIES}


class KeywordEmbedder:
    TITLE_WEIGHT = 2
    GENERIC_WEIGHT = 0.2

    def embed(self, post: Post) -> Vector:
        counts: dict[str, float] = Counter(tokens(post.text))
        for token in tokens(post.title):
            counts[token] += self.TITLE_WEIGHT
        for token in tokens(post.constraints.place or ""):
            counts.pop(token, None)  # already checked as a hard constraint
        for token in GENERIC & counts.keys():
            counts[token] *= self.GENERIC_WEIGHT
        norm = sqrt(sum(n * n for n in counts.values())) or 1.0
        return {token: n / norm for token, n in counts.items()}


def similarity(a: Vector, b: Vector) -> float:
    """Cosine similarity of two normalised vectors."""
    return sum(weight * b.get(token, 0.0) for token, weight in a.items())
