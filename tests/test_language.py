from datetime import date

import pytest

from linkit import demo
from linkit.domain.models import Category, Decision, Side
from linkit.language.interpreter import RuleInterpreter, write_post
from linkit.language.words import plain, tokens

TODAY = date(2026, 12, 31)


def read(text: str, side: Side = Side.SEARCH):
    return RuleInterpreter(TODAY).read(text, side)


def months(text: str) -> tuple[str | None, str | None]:
    limits = read(text).constraints
    return tuple(day and f"{day:%Y-%m}" for day in (limits.start, limits.end))


def test_a_full_sentence_in_french():
    reading = read(
        "Bonjour, je cherche une chambre calme et meublée à Paris de janvier à mars pour 550€ max"
    )
    limits = reading.constraints
    assert reading.side is Side.SEARCH
    assert reading.category is Category.HOUSING
    assert reading.title == "Chambre calme et meublée"
    assert (limits.place, limits.price) == ("Paris", 550)
    assert (limits.start, limits.end) == (date(2027, 1, 1), date(2027, 3, 31))
    assert reading.wishes == ("quiet", "furnished")


@pytest.mark.parametrize(
    ("text", "side"),
    [
        ("Je vends mon vélo", Side.OFFER),
        ("Je veux vendre ma guitare", Side.OFFER),
        ("Je loue mon studio", Side.OFFER),
        ("I sell my bike, I need space", Side.OFFER),
        ("I need a bike, I have nothing to sell", Side.SEARCH),
        ("J'ai besoin d'un prof de maths", Side.SEARCH),
        ("Kite 9 m", None),
    ],
)
def test_side(text, side):
    assert read(text).side is side


@pytest.mark.parametrize(
    ("text", "category"),
    [
        ("je cherche une transat, je suis en volontariat", Category.CROSSING),
        ("un vélo pour aller au travail", Category.GEAR),
        ("cours de guitare", Category.TUTORING),
        ("petit boulot de serveur", Category.JOB),
        ("bénévolat dans une ferme", Category.VOLUNTEERING),
        ("somewhere to live", Category.HOUSING),
        ("quelqu'un pour garder mon chat", Category.OTHER),
    ],
)
def test_category(text, category):
    assert read(text).category is category


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("de novembre à février", ("2027-11", "2028-02")),
        ("in March", ("2027-03", "2027-03")),
        ("à partir de mars", ("2027-03", None)),
        ("until April", (None, "2027-04")),
        ("from February for 2 months", ("2027-02", "2027-03")),
        ("pour 1 à 2 mois à partir de février", ("2027-02", "2027-03")),
        ("dans 2 mois", ("2027-02", "2027-02")),
        ("le mois prochain", ("2027-01", "2027-01")),
        ("cet été", ("2027-06", "2027-08")),
        ("this winter", ("2026-12", "2027-02")),
        ("from May 2028 to June 2028", ("2028-05", "2028-06")),
        ("il a été utilisé un an, I may come", (None, None)),
    ],
)
def test_dates(text, expected):
    assert months(text) == expected


@pytest.mark.parametrize(
    ("text", "price"),
    [
        ("max 1 200 €", 1200),
        ("€500 a month", 500),
        ("budget de 300", 300),
        ("entre 400 et 500 euros", 500),
        ("around €500", 550),
        ("gratuit", 0),
        ("free on Saturdays, 3000 km", None),
    ],
)
def test_budget(text, price):
    assert read(text).constraints.price == price


def test_an_offer_keeps_its_exact_price():
    assert read("Je vends mon vélo environ 100 €").constraints.price == 100


@pytest.mark.parametrize(
    ("text", "place"),
    [
        ("près de Lisbonne", "Lisbon"),
        ("à la rochelle", "La Rochelle"),
        ("a nice bike", None),
        ("an apartment in Nice", "Nice"),
    ],
)
def test_place(text, place):
    assert read(text).constraints.place == place


def test_radius_and_shipping():
    limits = read("à moins de 30 km de Nantes, livraison possible").constraints
    assert (limits.radius_km, limits.remote) == (30, True)
    assert not read("Pick-up only, no shipping").constraints.remote


@pytest.mark.parametrize(
    ("text", "title"),
    [
        ("Je suis en vacances, je cherche une tente 2 places pour août", "Tente 2 places"),
        ("My bike is red, selling it for 80 euros", "Bike is red"),
        ("Searching for a city bike with lights", "City bike"),
        ("Je propose un studio à Paris", "Studio"),
        ("Je cherche un studio a Paris", "Studio"),
        ("I need a kite, then I sell my bike", "Kite"),
        ("vélo", "Vélo"),
        ("???", "Other"),
    ],
)
def test_title(text, title):
    assert read(text).title == title


def test_both_languages_share_their_meaning():
    assert set(tokens("Une chambre calme")) == set(tokens("A quiet room"))
    assert len(plain("Été à l’Œuvre")) == len("Été à l’Œuvre")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Je cherche une aile de kite avec sa pompe, 700€ max, livraison ok, Nantes", "leo-wing"),
        ("prof de maths à Versailles ou en visio", "alex-maths"),
        ("Je vends mon vélo de ville 100€ à Paris", "lou-bike"),
        ("Je propose des cours de piano à Paris, 30€/h", "jade-piano"),
        ("j'aimerais faire du bénévolat dans une ferme", "farm"),
    ],
)
def test_words_become_matches(text, expected):
    market = demo.build_marketplace()
    post = write_post(RuleInterpreter(), "visitor", "Visitor", text, Side.SEARCH)
    market.publish(post)
    matches = market.matches(post, Decision.PENDING)
    assert expected in [match.post_on(post.side.opposite).id for match in matches]
    assert "ben-tent" not in [match.offer.id for match in matches]
