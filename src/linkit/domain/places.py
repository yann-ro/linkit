"""The places the demonstrator knows, and the distance between them."""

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
    "Toulouse": (43.605, 1.444),
    "Nice": (43.703, 7.266),
    "Strasbourg": (48.573, 7.752),
    "Rennes": (48.117, -1.678),
    "Grenoble": (45.188, 5.724),
    "Brest": (48.390, -4.486),
    "Biarritz": (43.483, -1.559),
    "Annecy": (45.899, 6.129),
    "Dijon": (47.322, 5.041),
    "Tours": (47.394, 0.685),
    "Angers": (47.478, -0.563),
    "Rouen": (49.443, 1.099),
    "Caen": (49.183, -0.371),
    "Le Havre": (49.494, 0.108),
    "Reims": (49.258, 4.032),
    "Saint-Malo": (48.649, -2.026),
    "Perpignan": (42.689, 2.895),
    "Avignon": (43.949, 4.806),
    "Toulon": (43.125, 5.931),
    "London": (51.507, -0.128),
    "Brussels": (50.850, 4.352),
    "Geneva": (46.204, 6.143),
    "Barcelona": (41.387, 2.169),
    "Madrid": (40.417, -3.704),
    "Porto": (41.158, -8.629),
    "Berlin": (52.520, 13.405),
    "Amsterdam": (52.368, 4.904),
    "Tarifa": (36.014, -5.604),
    "Fort-de-France": (14.616, -61.059),
}

# Other names, without accents.
ALIASES = {
    "canary islands": "Las Palmas",
    "canaries": "Las Palmas",
    "lisbonne": "Lisbon",
    "londres": "London",
    "bruxelles": "Brussels",
    "geneve": "Geneva",
    "barcelone": "Barcelona",
    "martinique": "Fort-de-France",
    "saint malo": "Saint-Malo",
    "bastille": "Paris",
    "marais": "Paris",
    "montmartre": "Paris",
}


def distance_km(a: str, b: str) -> int:
    """Great-circle distance between two known places."""
    (lat1, lon1), (lat2, lon2) = (map(radians, PLACES[p]) for p in (a, b))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return round(2 * 6371 * asin(sqrt(h)))
