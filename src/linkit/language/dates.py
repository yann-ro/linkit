"""Find a period in a sentence: "from January to March", "cet été", "dans 2 mois"."""

from __future__ import annotations

import re
from datetime import date

from ..domain.periods import month_end, month_start

_MONTHS = [
    "january|janvier|jan",
    "february|fevrier|feb|fev",
    "march|mars",
    "april|avril|apr",
    "may|mai",
    "june|juin|jun",
    "july|juillet|jul",
    "august|aout|aug",
    "september|septembre",
    "october|octobre|oct",
    "november|novembre|nov",
    "december|decembre|dec",
]
_MONTH = re.compile(
    r"\b(?:" + "|".join(f"(?P<m{i}>{names})" for i, names in enumerate(_MONTHS, 1)) + r")\b\.?"
    r"(?:\s+(?P<year>20\d\d))?"
)
_SEASONS = {"summer|ete": 6, "autumn|automne": 9, "winter|hiver": 12, "spring|printemps": 3}
_BEFORE_SEASON = r"\b(?:this|the|for|next|in|during|cet|cette|en|pour|au|l'|d')\s?"
_FROM = re.compile(r"(?:from|starting(?: in)?|after|since|a partir (?:de|du|d')|des|apres)\s*$")
_UNTIL = re.compile(r"(?:until|till|up to|jusqu'(?:a|en|au|a fin|a la fin de))\s*$")
_IN_N_MONTHS = re.compile(r"\b(?:in|dans) (\d+) (?:months?|mois)\b")
_NEXT_MONTH = re.compile(r"\bnext month\b|\bmois prochain\b")
_DURATION = re.compile(
    r"\b(?:for|pendant|pour|durant|duree de|d')\s*"
    r"(?:\d+ ?(?:to|a|-|or|ou) ?)?(\d+) (?:months?|mois)\b"
)

Period = tuple[date | None, date | None]


def find_period(text: str, original: str, today: date | None = None) -> Period:
    """``text`` is the plain version of ``original``. ``None`` means no limit."""
    today = today or date.today()
    first, last = _find_offsets(text, original, today)
    return (
        None if first is None else month_start(first, today),
        None if last is None else month_end(last, today),
    )


def _find_offsets(text: str, original: str, today: date) -> tuple[int | None, int | None]:
    """First and last month, counted from the current one."""
    if season := _find_season(text, today):
        return season

    months = [m for m in _MONTH.finditer(text) if not _is_verb_may(m, text, original)]
    if months:
        first, last = _offset(months[0], today), _offset(months[-1], today)
        if len(months) > 1:
            return first, last if last >= first else last + 12
        before = text[: months[0].start()]
        if _UNTIL.search(before):
            return None, last
        if not _FROM.search(before) or _DURATION.search(text):
            return first, first + _duration(text) - 1
        return first, None

    if match := _IN_N_MONTHS.search(text):
        first = int(match[1])
    elif _NEXT_MONTH.search(text):
        first = 1
    else:
        return None, None
    return first, first + _duration(text) - 1


def _find_season(text: str, today: date) -> tuple[int, int] | None:
    for names, month in _SEASONS.items():
        if re.search(rf"{_BEFORE_SEASON}(?:{names})\b", text):
            first = (month - today.month) % 12
            # When the season has already started, it runs from now.
            return (0, first - 10) if first >= 10 else (first, first + 2)
    return None


def _offset(match: re.Match, today: date) -> int:
    month = next(i for i in range(1, 13) if match[f"m{i}"])
    if match["year"]:
        return (int(match["year"]) - today.year) * 12 + month - today.month
    return (month - today.month) % 12


def _duration(text: str) -> int:
    match = _DURATION.search(text)
    return max(int(match[1]), 1) if match else 1


def _is_verb_may(match: re.Match, text: str, original: str) -> bool:
    """ "I may come" is not a date."""
    if match["m5"] != "may" or original[match.start()] == "M":
        return False
    return not re.search(r"\b(?:in|from|to|until|and|of|for)\s+$", text[: match.start()])
