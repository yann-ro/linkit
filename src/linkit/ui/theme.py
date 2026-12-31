"""Colours and shapes, taken from the original mock-ups."""

import flet as ft

from ..domain.models import Category, Side

BRAND = "#FF9900"
INK = "#1F2933"
MUTED = "#5F6C7B"
LINE = "#DDE2E8"
SURFACE = "#FFFFFF"
SOFT = "#F3F4F6"
BACKDROP = "#E9ECF1"

ACCEPT = "#4B8B33"
REJECT = "#CC0000"
CHAT = "#3C78D8"
WARNING = "#9A5B00"

PHONE_WIDTH = 400
WIDE_LAYOUT = 860  # from this width, the guide fits next to the phone

CATEGORY_COLOR = {
    Category.HOUSING: "#3C78D8",
    Category.GEAR: "#A64D79",
    Category.CROSSING: "#3E7F2A",
    Category.TUTORING: "#B45F06",
    Category.VOLUNTEERING: "#45818E",
    Category.JOB: "#674EA7",
    Category.OTHER: "#4A5A6A",
}
CATEGORY_ICON = {
    Category.HOUSING: ft.Icons.HOME,
    Category.GEAR: ft.Icons.BACKPACK,
    Category.CROSSING: ft.Icons.SAILING,
    Category.TUTORING: ft.Icons.SCHOOL,
    Category.VOLUNTEERING: ft.Icons.AGRICULTURE,
    Category.JOB: ft.Icons.WORK,
    Category.OTHER: ft.Icons.CATEGORY,
}
OWN_LABEL = {Side.SEARCH: "Your search", Side.OFFER: "Your offer"}
OTHER_LABEL = {Side.SEARCH: "is looking for", Side.OFFER: "offers"}
SIDE_ICON = {Side.SEARCH: ft.Icons.SEARCH, Side.OFFER: ft.Icons.SELL_OUTLINED}
