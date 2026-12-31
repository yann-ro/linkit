"""Fictional people and posts used by the demonstrator."""

from __future__ import annotations

from unicodedata import normalize

from .domain.models import Category, Constraints, Decision, Post, Side
from .domain.periods import period
from .marketplace import Marketplace

ALEX = "Alex"
NINA = "Nina"
SUBLET_SEARCH = "alex-sublet"
KITE_SEARCH = "alex-kite"
KITE_OFFER = "leo-wing"
CROSSING_SEARCH = "alex-crossing"


def avatar(user: str) -> str:
    """Path of the portrait of a fictional person, whose name may have accents."""
    ascii_name = normalize("NFD", user.lower()).encode("ascii", "ignore").decode()
    return f"avatars/{ascii_name}.svg"


def _search(
    id: str, author: str, category: Category, title: str, text: str, *wishes: str, **c
) -> Post:
    return Post(id, author, Side.SEARCH, category, title, text, Constraints(**c), wishes)


def _offer(
    id: str, author: str, category: Category, title: str, text: str, *wishes: str, photo: str, **c
) -> Post:
    photo = f"offers/{photo}.svg"
    return Post(id, author, Side.OFFER, category, title, text, Constraints(**c), wishes, photo)


def _posts() -> list[Post]:
    housing, gear, tutoring = Category.HOUSING, Category.GEAR, Category.TUTORING
    volunteering, job = Category.VOLUNTEERING, Category.JOB
    return [
        # Alex, the default user: the three searches of the original mock-ups, and two offers.
        _search(
            SUBLET_SEARCH,
            ALEX,
            housing,
            "Sublet in Paris",
            "Looking for a sublet for 1 to 2 months, around €500 a month, close to central Paris.",
            "furnished",
            "quiet",
            place="Paris",
            radius_km=10,
            price=550,
            **period(1, 2),
        ),
        _search(
            KITE_SEARCH,
            ALEX,
            gear,
            "Kitesurf wing",
            "Looking for a kitesurf wing in good condition, not too old. Pick-up or shipping.",
            "pump",
            "recent",
            place="Nantes",
            radius_km=80,
            remote=True,
            price=700,
        ),
        _search(
            CROSSING_SEARCH,
            ALEX,
            Category.CROSSING,
            "Transatlantic crossing",
            "I am volunteering for a while and want to travel slowly. Any transatlantic crossing, "
            "in any direction, would interest me a lot!",
            "beginner",
            radius_km=50,
            price=600,
            **period(0, 5),
        ),
        _offer(
            "alex-maths",
            ALEX,
            tutoring,
            "Maths tutor",
            "Engineer giving maths and physics lessons, middle school to high school. Patient, "
            "at home or by video call.",
            photo="maths",
            place="Paris",
            radius_km=15,
            remote=True,
            price=25,
        ),
        _offer(
            "alex-bike",
            ALEX,
            gear,
            "City bike",
            "Solid city bike with lights and lock, serviced this year.",
            photo="bike",
            place="Paris",
            radius_km=10,
            price=120,
        ),
        # Housing
        _offer(
            "lea-room",
            "Léa",
            housing,
            "Furnished room near Bastille",
            "Quiet furnished room in a shared flat, sublet while I am abroad.",
            photo="room-bastille",
            place="Paris",
            price=520,
            **period(1, 2),
        ),
        _offer(
            "tom-studio",
            "Tom",
            housing,
            "Studio in Montreuil",
            "Small furnished studio, 5 minutes from metro line 9.",
            "non smoker",
            photo="studio-montreuil",
            place="Montreuil",
            price=490,
            **period(0, 3),
        ),
        _offer(
            "ines-flat",
            "Inès",
            housing,
            "Flat share, Paris 11",
            "Room in a lively flat share, furnished, two flatmates.",
            photo="flat-share",
            place="Paris",
            price=450,
            **period(2, 6),
        ),
        _offer(
            "hugo-loft",
            "Hugo",
            housing,
            "Loft in the Marais",
            "Furnished and quiet apartment, sublet by the month.",
            photo="loft",
            place="Paris",
            price=1400,
            **period(0, 4),
        ),
        _offer(
            "maya-room",
            "Maya",
            housing,
            "Room in Versailles",
            "Quiet furnished room with a garden, near the train to Paris.",
            photo="room-garden",
            place="Versailles",
            radius_km=0,
            price=480,
            **period(1, 3),
        ),
        _offer(
            "paul-studio",
            "Paul",
            housing,
            "Summer studio",
            "Furnished studio, quiet street, available for the season only.",
            photo="studio-summer",
            place="Paris",
            price=530,
            **period(7, 8),
        ),
        # Gear
        _offer(
            KITE_OFFER,
            "Léo",
            gear,
            "Kitesurf wing 7 m²",
            "Recent kitesurf wing, used twice. Comes with its pump. Can be shipped.",
            photo="kite-7",
            place="Marseille",
            remote=True,
            price=650,
        ),
        _offer(
            "sam-kite",
            "Sam",
            gear,
            "Kite 9 m², last season",
            "Kite wing with one small repair, bag and pump included.",
            photo="kite-9",
            place="La Rochelle",
            radius_km=150,
            price=480,
        ),
        _offer(
            "zoe-kite",
            "Zoé",
            gear,
            "Complete kitesurf set",
            "Kitesurf wing, bar and board. I would rather sell everything together.",
            photo="kite-set",
            place="Montpellier",
            remote=True,
            price=700,
        ),
        _offer(
            "max-kite",
            "Max",
            gear,
            "New kitesurf wing",
            "Brand new kitesurf wing with pump, never opened.",
            photo="kite-new",
            place="Nantes",
            price=900,
        ),
        _offer(
            "eva-kite",
            "Eva",
            gear,
            "Kitesurf wing 12 m²",
            "Light wind kitesurf wing. Pick-up only.",
            photo="kite-12",
            place="Lisbon",
            price=400,
        ),
        _offer(
            "ben-tent",
            "Ben",
            gear,
            "Two-person tent",
            "Hiking tent, waterproof, used for one summer.",
            photo="tent",
            place="Nantes",
            price=90,
        ),
        _search(
            "lou-bike",
            "Lou",
            gear,
            "City bike for commuting",
            "Searching for a simple city bike to ride to work.",
            "lights",
            place="Montreuil",
            radius_km=10,
            price=150,
        ),
        # Tutoring
        _search(
            "sofia-maths",
            "Sofia",
            tutoring,
            "Maths lessons for my son",
            "My son is in middle school and struggles with maths. One lesson a week.",
            "patient",
            place="Versailles",
            radius_km=5,
            remote=True,
            price=30,
        ),
        _search(
            "karim-maths",
            "Karim",
            tutoring,
            "Help with maths and physics",
            "Preparing my high school exam, I need maths and physics lessons.",
            "weekend",
            place="Paris",
            price=28,
        ),
        _search(
            "jade-piano",
            "Jade",
            tutoring,
            "Piano teacher",
            "Beginner adult looking for piano lessons.",
            place="Paris",
            price=35,
        ),
        # Volunteering and small jobs, to explore with other people
        _offer(
            "farm",
            "Marc",
            volunteering,
            "Help on an organic farm",
            "Bed and meals in exchange for a few hours of gardening a day.",
            "motivated",
            photo="farm",
            place="Bordeaux",
            **period(2, 7),
        ),
        _search(
            "ana-farm",
            "Ana",
            volunteering,
            "Volunteering in the countryside",
            "Motivated traveller, happy to help on a farm or with gardening.",
            "meals",
            radius_km=50,
            **period(3, 4),
        ),
        _offer(
            "cafe",
            "Rosa",
            job,
            "Weekend waiter",
            "Café looking for someone to serve on Saturdays and Sundays.",
            photo="cafe",
            place="Lyon",
            **period(0, 6),
        ),
        _search(
            "noe-job",
            "Noé",
            job,
            "Weekend job",
            "Student with experience as a waiter, free on Saturdays and Sundays.",
            place="Lyon",
            radius_km=10,
            **period(0, 5),
        ),
    ]


def build_marketplace() -> Marketplace:
    """A marketplace where life has already started: one match is saved and discussed."""
    market = Marketplace(posts=_posts())
    leo, kite = market.get(KITE_OFFER), market.get(KITE_SEARCH)
    match = next(m for m in market.matches(kite, Decision.PENDING) if m.offer is leo)
    market.send(match, leo, "Hi! My wing seems to be what you are looking for.")
    return market


def nina_crossing() -> Post:
    """The post that wakes up Alex's waiting search."""
    return _offer(
        "nina-crossing",
        NINA,
        Category.CROSSING,
        "Crew for a transatlantic crossing",
        "Sailing from the Canary Islands to Martinique on a 12 m sailboat. Beginner welcome, "
        "we share the food costs.",
        "motivated",
        photo="sailboat",
        place="Las Palmas",
        radius_km=0,
        price=400,
        **period(1, 2),
    )
