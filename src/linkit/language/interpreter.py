"""Turn the words of a person into a post that the engine can match.

``RuleInterpreter`` looks for known words and patterns, in English and in French. It runs in the
browser without any key. A language model can replace it through the ``Interpreter`` protocol.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date
from typing import Protocol

from ..domain.models import Category, Constraints, Post, Side
from ..domain.places import ALIASES, PLACES
from .dates import find_period
from .words import index, plain, qualities, split


@dataclass(frozen=True)
class Reading:
    """What was understood from a text."""

    title: str
    category: Category
    constraints: Constraints
    side: Side | None = None  # None when the text does not say
    wishes: tuple[str, ...] = ()


class Interpreter(Protocol):
    def read(self, text: str, default_side: Side) -> Reading: ...


def write_post(
    interpreter: Interpreter,
    id: str,
    author: str,
    text: str,
    default_side: Side,
    photo: str | bytes | None = None,
) -> Post:
    reading = interpreter.read(text, default_side)
    side = reading.side or default_side
    return Post(
        id=id,
        author=author,
        side=side,
        category=reading.category,
        title=reading.title,
        text=text,
        constraints=reading.constraints,
        wishes=reading.wishes,
        photo=photo if side is Side.OFFER else None,
    )


# In order of priority when a text fits several categories equally well.
_CATEGORY_WORDS = index(
    {
        Category.TUTORING: "lesson tutor tutoring teacher cours prof professeur soutien",
        Category.CROSSING: "transatlantic crossing crew sailboat transat transatlantique traversee "
        "voilier equipier equipage bateau-stop atlantic atlantique ocean",
        Category.VOLUNTEERING: "volunteer volunteering workaway woofing wwoofing farm benevole "
        "benevolat volontaire volontariat ferme",
        Category.JOB: "job waiter waitress babysitter babysitting cashier emploi serveur serveuse "
        "boulot baby-sitter baby-sitting extra move demenager demenagement",
        Category.HOUSING: "apartment flat studio room sublet loft flatshare accommodation house "
        "appartement appart chambre logement maison colocation coloc sous-location sous-loc "
        "hebergement live vivre dormir",
        Category.GEAR: "kite kitesurf wing bike bicycle tent surfboard ski guitar camera phone "
        "laptop computer sofa table chair car pump helmet aile velo tente planche guitare appareil "
        "telephone ordinateur canape chaise voiture casque materiel",
    }
)

_OFFERING = re.compile(
    r"\b(?:(?:want|like|need|looking|veux|voudrais|aimerais|cherche|souhaite)\s+(?:to|a)?\s*)?"
    r"(?:sell|selling|for sale|to rent out|rent out|renting out|lend|offer|offering|giving|"
    r"i give|vends|vendre|a vendre|je loue|louer (?:mon|ma|mes)|propose|proposer|je donne|donner|"
    r"je prete|preter)\b"
)
_SEARCHING = re.compile(
    r"\b(?:looking for|look for|search(?:ing)?(?: for)?|seeking|need|want|would like|"
    r"cherche|recherche|besoin|voudrais|aimerais|veux|souhaite)\b"
)

_NUMBER = r"(\d{1,3}(?:[ .,]\d{3})+(?!\d)|\d+)(?:[.,]\d{1,2})?"
_PRICES = [
    re.compile(rf"{_NUMBER}\s*(?:€|euros?\b|eur\b)"),
    re.compile(rf"€\s*{_NUMBER}"),
    re.compile(rf"\b(?:budget|prix|price)\b[^\d.;\n]{{0,20}}{_NUMBER}"),
]
_ABOUT = re.compile(r"(?:about|around|roughly|environ|autour de|a peu pres|vers|~)\s*€?\s*$")
_FREE = re.compile(r"\b(?:for free|free of charge|gratuit|gratuite|gratuitement)\b")
_TOLERANCE = 1.1  # "around 500" accepts a little more

_RADIUS = re.compile(
    r"\b(?:within|radius of|up to|rayon de|a moins de|jusqu'a|maximum|max)\s*(\d+)\s*km"
    r"|(\d+)\s*km\s*(?:around|away|radius|max|autour|de rayon|aux alentours|a la ronde)"
)
_REMOTE = re.compile(
    r"\b(?:ship|shipped|shipping|by post|remote|remotely|online|video call|livraison|livrer|"
    r"envoi|envoyer|envoie|expedier|par la poste|a distance|en ligne|visio)\b"
)
_NOT_REMOTE = re.compile(
    r"\b(?:no|without|not|pas de|pas d'|sans)\s*"
    r"(?:ship|shipping|remote|online|livraison|envoi|visio)|pick-?up only"
)

_GREETING = re.compile(
    r"^\W*(?:(?:hi|hello|hey|bonjour|salut|bonsoir|coucou)\b[\w ]{0,12}[!,.]\s*)"
)
_OPENING = re.compile(
    r"^\W*(?:(?:i|i'm|im|i am|we|we are|je|j'ai|nous|on|suis|a la|am|are|would|like|want|need|"
    r"looking for|looking|searching for|seeking|to|sell|selling|offer|offering|rent out|rent|lend|"
    r"give|giving|have|cherche|cherchons|recherche|recherchons|vends|vendre|veux|voudrais|"
    r"aimerais|souhaite|faire|do|propose|proposer|loue|louer|donne|prete|besoin|de|d'|trouver|find|"
    r"an?|the|some|any|my|our|une?|des|du|la|le|les|l'|mon|ma|mes|quelqu'un pour)(?:\s+|(?<=')))+"
)
_TITLE_END = re.compile(
    r"[.,;:!?\n(]|\s(?:for|with|which|that|who|from|near|close|around|within|between|under|until|"
    r"available|pour|avec|qui|que|pres|proche|autour|entre|jusqu|disponible|pendant|during|"
    r"budget|in|en|sur|\d+\s*(?:€|euros?)|€)(?=\W|\d|$)"
)
_TITLE_LENGTH = 42


class RuleInterpreter:
    SEARCH_RADIUS = 20  # km accepted around a place when nothing is said

    def __init__(self, today: date | None = None) -> None:
        self.today = today

    def read(self, text: str, default_side: Side) -> Reading:
        words = plain(text)
        side, verb_end = _find_verb(words)
        searching = (side or default_side) is Side.SEARCH
        category = _find_category(text)
        start, end = find_period(words, text, self.today)
        radius = _find_radius(words)
        if radius is None:
            radius = self.SEARCH_RADIUS if searching else 0
        return Reading(
            title=_make_title(text, verb_end) or category.value,
            category=category,
            side=side,
            constraints=Constraints(
                place=_find_place(words, text),
                radius_km=radius,
                remote=bool(_REMOTE.search(words)) and not _NOT_REMOTE.search(words),
                start=start,
                end=end,
                price=_find_price(words, searching),
            ),
            wishes=qualities(text) if searching else (),
        )


def _find_verb(words: str) -> tuple[Side | None, int]:
    """What the person says first, and where it ends: "I sell my bike, I need space" is an offer."""
    offering, searching = _OFFERING.search(words), _SEARCHING.search(words)
    if offering and (not searching or offering.start() <= searching.start()):
        return Side.OFFER, offering.end()
    return (Side.SEARCH, searching.end()) if searching else (None, 0)


def _find_category(text: str) -> Category:
    found = {_CATEGORY_WORDS[word]: 0 for word in split(text) if word in _CATEGORY_WORDS}
    for word in set(split(text)):
        if word in _CATEGORY_WORDS:
            found[_CATEGORY_WORDS[word]] += 1
    priority = list(dict.fromkeys(_CATEGORY_WORDS.values()))
    return max(found, key=lambda c: (found[c], -priority.index(c)), default=Category.OTHER)


def _find_place(words: str, original: str) -> str | None:
    names = {plain(name): name for name in PLACES} | ALIASES
    pattern = "|".join(re.escape(name) for name in sorted(names, key=len, reverse=True))
    for match in re.finditer(rf"\b(?:{pattern})\b", words):
        # "a nice bike" is not in Nice, nor "deux tours" in Tours.
        if match[0] not in ("nice", "tours", "angers") or original[match.start()].isupper():
            return names[match[0]]
    return None


def _find_radius(words: str) -> int | None:
    match = _RADIUS.search(words)
    return int(match[1] or match[2]) if match else None


def _find_price(words: str, searching: bool) -> int | None:
    """The highest amount a searcher accepts, or the lowest one an offer asks for."""
    prices = []
    for match in (match for pattern in _PRICES for match in pattern.finditer(words)):
        amount = int(re.sub(r"\D", "", match[1]))
        about = _ABOUT.search(words[: match.start(1)])
        prices.append(round(amount * _TOLERANCE) if searching and about else amount)
    if prices:
        return max(prices) if searching else min(prices)
    return 0 if _FREE.search(words) else None


def _make_title(text: str, verb_end: int) -> str:
    """What comes after "I am looking for a", else the first thing named in the text."""
    after_verb = _first_words(text[verb_end:])
    if after_verb and not re.match(r"(?:it|them)\b", plain(after_verb)):
        return after_verb
    return _first_words(text)


def _first_words(text: str) -> str:
    words = plain(text)
    start = 0
    for pattern in (_GREETING, _OPENING):
        if match := pattern.match(words[start:]):
            start += match.end()
    end = _TITLE_END.search(words, start + 1)
    title = text[start : end.start() if end else None]
    # "à", or "a Paris" typed without accent, ends a title. The English "a" does not.
    title = re.split(r"\s(?:à\s|a\s(?=[A-Z]))", title)[0].strip()
    if not split(title):
        return ""
    if len(title) > _TITLE_LENGTH:
        title = title[:_TITLE_LENGTH].rsplit(" ", 1)[0] + "…"
    return title[:1].upper() + title[1:]
