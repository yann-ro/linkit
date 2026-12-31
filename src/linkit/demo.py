"""Fictional people and posts used by the demonstrator.

The posts are only texts: they go through the same interpreter as those of the visitors.
"""

from __future__ import annotations

from .domain.models import Decision, Post, Side
from .domain.periods import month_start
from .language.interpreter import Interpreter, RuleInterpreter, write_post
from .language.words import plain
from .marketplace import Marketplace

ALEX = "Alex"
NINA = "Nina"
SUBLET_SEARCH = "alex-sublet"
KITE_SEARCH = "alex-kite"
KITE_OFFER = "leo-wing"
CROSSING_SEARCH = "alex-crossing"


def avatar(user: str) -> str:
    """Path of the portrait of a fictional person."""
    return f"avatars/{plain(user)}.svg"


def _month(offset: int) -> str:
    """Name of a coming month, so that the texts never look outdated."""
    return f"{month_start(offset):%B}"


def _searches() -> list[tuple[str, str, str]]:
    """Id, author and text."""
    return [
        # The three searches of the original mock-ups
        (SUBLET_SEARCH, ALEX,
         f"Looking for a sublet in Paris from {_month(1)} to {_month(2)}, around €500 a month, "
         "within 10 km of the centre. Furnished and quiet if possible."),
        (KITE_SEARCH, ALEX,
         "Looking for a kitesurf wing in good condition, recent, with its pump. I can pick it up "
         "within 80 km of Nantes, shipping is fine too. Budget 700 €."),
        (CROSSING_SEARCH, ALEX,
         "I am looking for a transatlantic crossing, in any direction. I am a beginner, I travel "
         "slowly and I can pay up to €600 for the food."),
        ("lou-bike", "Lou",
         "Searching for a city bike with lights to ride to work, around Montreuil, 150 € max."),
        ("sofia-maths", "Sofia",
         "I need maths lessons for my son, who is in middle school in Versailles. Someone patient. "
         "Video call is fine. Up to €30 an hour."),
        ("karim-maths", "Karim",
         "Je cherche des cours de maths et physique pour préparer le bac, à Paris, le week-end. "
         "28 € de l'heure maximum."),
        ("jade-piano", "Jade",
         "Looking for a piano teacher in Paris. I am an adult beginner. Budget 35 €."),
        ("ana-farm", "Ana",
         f"I want to volunteer on a farm in {_month(3)}, anywhere. I am motivated, I like "
         "gardening, and I need my meals."),
        ("noe-job", "Noé",
         "Looking for a weekend job as a waiter in Lyon. I have experience."),
    ]  # fmt: skip


def _offers() -> list[tuple[str, str, str, str]]:
    """Id, author, picture and text."""
    return [
        ("alex-maths", ALEX, "maths",
         "I offer maths and physics lessons, middle school to high school. Patient engineer, in "
         "Paris or by video call. €25 an hour."),
        ("alex-bike", ALEX, "bike",
         "I sell my city bike with lights and lock, serviced this year. Paris, €120."),
        # Housing
        ("lea-room", "Léa", "room-bastille",
         f"I rent out a quiet furnished room near Bastille while I am abroad, from {_month(1)} to "
         f"{_month(2)}. €520 a month."),
        ("tom-studio", "Tom", "studio-montreuil",
         f"Je propose un studio meublé à Montreuil, à 5 minutes du métro, de {_month(0)} à "
         f"{_month(3)}. 490 € par mois."),
        ("ines-flat", "Inès", "flat-share",
         f"Offering a furnished room in a lively flat share, Paris, from {_month(2)} to "
         f"{_month(6)}. €450."),
        ("hugo-loft", "Hugo", "loft",
         f"I rent out my loft in the Marais, furnished and quiet, from {_month(0)} to "
         f"{_month(4)}. €1400 a month."),
        ("maya-room", "Maya", "room-garden",
         f"I offer a quiet furnished room with a garden in Versailles, from {_month(1)} to "
         f"{_month(3)}. €480."),
        ("paul-studio", "Paul", "studio-summer",
         f"Offering a furnished studio in Paris, quiet street, from {_month(7)} to {_month(8)}. "
         "€530 a month."),
        # Gear
        (KITE_OFFER, "Léo", "kite-7",
         "I sell a kitesurf wing 7 m², recent, used twice, with its pump. I am in Marseille and I "
         "can ship it. €650."),
        ("sam-kite", "Sam", "kite-9",
         "Je vends une aile de kitesurf 9 m², avec sa pompe et une petite réparation. La Rochelle, "
         "je peux me déplacer dans un rayon de 150 km. 480 €."),
        ("zoe-kite", "Zoé", "kite-set",
         "I sell a complete kitesurf set: wing, bar and board. Montpellier, shipping is possible. "
         "€700."),
        ("max-kite", "Max", "kite-new",
         "I sell a new kitesurf wing with pump, never opened. Nantes, €900."),
        ("eva-kite", "Eva", "kite-12",
         "I sell a kitesurf wing 12 m² for light wind. Lisbon, pick-up only. €400."),
        ("ben-tent", "Ben", "tent",
         "I sell a two-person hiking tent, waterproof. Nantes, €90."),
        # Volunteering and small jobs
        ("farm", "Marc", "farm",
         f"I offer a bed and meals on my farm near Bordeaux, for a few hours of gardening a day, "
         f"from {_month(2)} to {_month(7)}."),
        ("cafe", "Rosa", "cafe",
         "I offer a weekend job as a waiter in my café in Lyon, on Saturdays and Sundays."),
    ]  # fmt: skip


def _offer(interpreter: Interpreter, id: str, author: str, picture: str, text: str) -> Post:
    return write_post(interpreter, id, author, text, Side.OFFER, f"offers/{picture}.svg")


def build_marketplace(interpreter: Interpreter | None = None) -> Marketplace:
    """A marketplace where life has already started: Léo has written to Alex."""
    interpreter = interpreter or RuleInterpreter()
    searches = [write_post(interpreter, *search, Side.SEARCH) for search in _searches()]
    offers = [_offer(interpreter, *offer) for offer in _offers()]
    market = Marketplace(posts=[*searches, *offers])

    leo, kite = market.get(KITE_OFFER), market.get(KITE_SEARCH)
    match = next(m for m in market.matches(kite, Decision.PENDING) if m.offer is leo)
    market.send(match, leo, "Hi! My wing seems to be what you are looking for.")
    return market


def nina_crossing() -> Post:
    """The post that wakes up Alex's waiting search."""
    return _offer(
        RuleInterpreter(),
        "nina-crossing",
        NINA,
        "sailboat",
        "I offer a transatlantic crossing, as crew on my 12 m sailboat, from the Canary "
        f"Islands to Martinique, from {_month(1)} to {_month(2)}. Beginner welcome, €400 for "
        "the food.",
    )
