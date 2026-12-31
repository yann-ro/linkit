"""Vocabulary in English and French, so that both languages can match each other."""

from __future__ import annotations

import re
from unicodedata import normalize

# Words that mean the same thing for a match. A real language model learns this by itself.
_CONCEPTS = {
    "home": "apartment flat studio room sublet lodging housing house accommodation flatshare loft "
    "appartement appart chambre logement maison sous-location sous-loc colocation coloc "
    "hebergement live vivre dormir",
    "kite": "kite kitesurf kitesurfing kiteboard wing aile voile",
    "sailing": "boat sail sailing sailboat transatlantic crossing crew skipper yacht "
    "bateau voilier transat transatlantique traversee equipier equipage atlantic atlantique",
    "maths": "math mathematics algebra calculus mathematique",
    "physics": "physics physique",
    "piano": "piano",
    "guitar": "guitar guitare",
    "english": "english anglais",
    "french": "french francais",
    "lesson": "lesson tutor tutoring teacher class cours prof professeur soutien",
    "bike": "bike bicycle cycling velo bicyclette",
    "tent": "tent tente",
    "surfboard": "surfboard surf planche",
    "helping": "volunteer volunteering help helping benevole benevolat volontaire volontariat "
    "aider",
    "farm": "farm farming ferme",
    "gardening": "garden gardening jardin jardinage",
    "waiter": "waiter waitress serve serveur serveuse service",
    "job": "job work emploi travail boulot",
    "childcare": "babysitter babysitting baby-sitter baby-sitting nounou",
}
# Qualities people ask for. In a search, each one is also kept as a wish.
QUALITIES = {
    "furnished": "furnished meuble meublee",
    "quiet": "quiet calme tranquille silencieux silencieuse",
    "balcony": "balcony balcon terrace terrasse",
    "parking": "parking garage",
    "wifi": "wifi wi-fi internet",
    "pets": "pet cat dog animal animaux chat chien",
    "pump": "pump pompe",
    "recent": "recent recente",
    "lights": "light eclairage lumiere",
    "lock": "lock antivol",
    "patient": "patient patiente",
    "beginner": "beginner debutant debutante",
    "motivated": "motivated motive motivee",
    "meals": "meal repas",
    "weekend": "weekend week-end saturday sunday samedi dimanche",
    "smoker": "smoker fumeur fumeuse",
}

_STOPWORDS = frozenset(
    """
    about after all also am an and any are around as at available be been but by can could do for
    from get give good great have if in into is it its just like long look looking me month months
    more my need new nice not of offer offering on one or our out per search searching sell selling
    so some someone than that the their them then there they this time to two up use used very want
    was we week weeks well will with would you your euro euros max budget
    ai as au aux avec bon bonne ce cet cette ceux cherche chercher comme dans de des disponible
    donne du elle en entre environ est et etre euh fait il je jour jours la le les leur loue ma mais
    me mes moi mois mon ne nous on ou par pas plus pour prix propose qu que quelque quelques qui
    recherche sa sans se ses si son sont sur ta te tout tous toute tres tu un une vend vends vers
    veux voudrais vous besoin autour pres semaine semaines
    """.split()  # noqa: SIM905
)


def plain(text: str) -> str:
    """Lower case without accents. Keeps the length, so positions stay valid in the original."""
    letters = (normalize("NFD", letter)[0].lower()[:1] for letter in text)
    return "".join(letters).replace("’", "'")


def split(text: str) -> list[str]:
    """Words without accents nor plural. Compound words such as "sous-location" stay whole."""
    return [_singular(word) for word in re.findall(r"[a-z]{2,}(?:-[a-z]+)*", plain(text))]


def _singular(word: str) -> str:
    return word[:-1] if len(word) > 3 and word[-1] in "sx" else word


def index(groups: dict[str, str]) -> dict[str, str]:
    """From {name: "word word"} to {word: name}."""
    return {word: name for name, words in groups.items() for word in split(words)}


_MEANING = index(_CONCEPTS) | index(QUALITIES)


def tokens(text: str) -> list[str]:
    """Meaningful words, reduced to a concept or a rough stem."""
    ignored = {_singular(word) for word in _STOPWORDS} | _STOPWORDS
    return [_MEANING.get(word, word[:5]) for word in split(text) if word not in ignored]


def qualities(text: str) -> tuple[str, ...]:
    """The known qualities mentioned in a text, in order and without repetition."""
    found = (_MEANING.get(word) for word in split(text))
    return tuple(dict.fromkeys(name for name in found if name in QUALITIES))
