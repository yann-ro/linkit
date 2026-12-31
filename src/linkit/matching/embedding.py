"""Turn a post into a vector, so that comparing two texts costs almost nothing.

``KeywordEmbedder`` is a dependency-free stand-in that runs in the browser. A sentence
embedding model can replace it: anything that follows the ``Embedder`` protocol works.
"""

from __future__ import annotations

import re
from collections import Counter
from math import sqrt
from typing import Protocol

from ..domain.models import Post

Vector = dict[str, float]


class Embedder(Protocol):
    def embed(self, post: Post) -> Vector: ...


# Words that mean the same thing for a match. A real model learns this by itself.
CONCEPTS = {
    "home": "apartment flat studio room sublet lodging housing house accommodation",
    "kite": "kite kites kitesurf kitesurfing kiteboard",
    "sailing": "boat sail sailing sailboat transatlantic crossing crew skipper yacht",
    "maths": "math maths mathematics algebra calculus",
    "bike": "bike bicycle cycling",
    "helping": "volunteer volunteering help helping hand",
}
_CONCEPT_OF = {word: concept for concept, words in CONCEPTS.items() for word in words.split()}

_STOPWORDS = frozenset(
    """
    about after all also am an and any are around as at available be been but by can could do for
    from get give good great have if in into is it its just like long looking me month months more
    my need new nice not of offer offering on one or our out search searching so some someone than
    that the their them then there they this time to two up use used very want was we week weeks
    well will with would you your
    """.split()  # noqa: SIM905
)


def tokens(text: str) -> list[str]:
    """Meaningful words, reduced to a concept or a rough stem."""
    words = re.findall(r"[^\W\d_]{2,}", text.lower())
    return [_CONCEPT_OF.get(word, word[:5]) for word in words if word not in _STOPWORDS]


class KeywordEmbedder:
    TITLE_WEIGHT = 2

    def embed(self, post: Post) -> Vector:
        counts = Counter(tokens(post.text))
        for token in tokens(post.title):
            counts[token] += self.TITLE_WEIGHT
        norm = sqrt(sum(n * n for n in counts.values())) or 1.0
        return {token: n / norm for token, n in counts.items()}


def similarity(a: Vector, b: Vector) -> float:
    """Cosine similarity of two normalised vectors."""
    return sum(weight * b.get(token, 0.0) for token, weight in a.items())
