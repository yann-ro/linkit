"""The few places the demonstrator knows, and the distance between them."""

from math import asin, cos, radians, sin, sqrt

PLACES: dict[str, tuple[float, float]] = {
    "Paris": (48.857, 2.352),
    "Montreuil": (48.864, 2.443),
    "Versailles": (48.801, 2.130),
    "Lille": (50.629, 3.057),
    "Nantes": (47.218, -1.554),
    "La Rochelle": (46.160, -1.151),
    "Bordeaux": (44.838, -0.579),
    "Lyon": (45.764, 4.836),
    "Marseille": (43.296, 5.370),
    "Montpellier": (43.611, 3.877),
    "Lisbon": (38.722, -9.139),
    "Las Palmas": (28.124, -15.436),
}


def distance_km(a: str, b: str) -> int:
    """Great-circle distance between two known places."""
    (lat1, lon1), (lat2, lon2) = (map(radians, PLACES[p]) for p in (a, b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return round(2 * 6371 * asin(sqrt(h)))
