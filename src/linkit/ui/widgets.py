"""Small building blocks shared by the screens. They know nothing about the application."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from .. import demo
from ..domain.models import Constraints, Post, Side
from . import theme


def text(
    value: str, size: int = 14, color: str = theme.INK, bold: bool = False, **props
) -> ft.Text:
    weight = ft.FontWeight.W_600 if bold else None
    return ft.Text(value, size=size, color=color, weight=weight, **props)


def clipped(value: str, lines: int, **props) -> ft.Text:
    return text(value, max_lines=lines, overflow=ft.TextOverflow.ELLIPSIS, **props)


def counter(value: int, color: str = theme.REJECT) -> ft.Container:
    return ft.Container(
        text(str(value), 12, theme.SURFACE, bold=True),
        bgcolor=color,
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=8, vertical=2),
        visible=value > 0,
    )


def point(icon: ft.IconData, color: str, value: str) -> ft.Row:
    """One line of a list, with an icon as bullet."""
    return ft.Row(
        [ft.Icon(icon, color=color, size=18), text(value, 13, expand=True)],
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )


def fit(value: str) -> ft.Row:
    return point(ft.Icons.CHECK, theme.ACCEPT, value)


def gap(value: str) -> ft.Row:
    return point(ft.Icons.HELP_OUTLINE, theme.WARNING, value)


def notice(
    title: str, lines: list[str], icon: ft.IconData = ft.Icons.LIGHTBULB_OUTLINE
) -> ft.Container:
    return ft.Container(
        ft.Row(
            [
                ft.Icon(icon, color=theme.WARNING, size=20),
                ft.Column(
                    [text(title, 13, bold=True), *(text(line, 13) for line in lines)],
                    spacing=4,
                    expand=True,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        bgcolor="#FFF4E0",
        border_radius=12,
        padding=12,
    )


def empty(icon: ft.IconData, title: str, detail: str) -> ft.Container:
    return ft.Container(
        ft.Column(
            [
                ft.Icon(icon, size=44, color=theme.MUTED),
                text(title, 16, bold=True, text_align=ft.TextAlign.CENTER),
                text(detail, 13, theme.MUTED, text_align=ft.TextAlign.CENTER),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        padding=ft.Padding.symmetric(horizontal=24, vertical=40),
        alignment=ft.Alignment.CENTER,
    )


def primary_button(label: str, on_click: Callable, icon: ft.IconData | None = None) -> ft.Button:
    return ft.Button(label, icon=icon, on_click=on_click, bgcolor=theme.BRAND, color=theme.INK)


def round_button(icon: ft.IconData, color: str, tooltip: str, on_click: Callable) -> ft.IconButton:
    return ft.IconButton(
        icon,
        icon_color=theme.SURFACE,
        bgcolor=color,
        icon_size=26,
        tooltip=tooltip,
        on_click=on_click,
    )


def photo(post: Post, **props) -> ft.Control:
    """The picture of an offer, or its category when the author gave none."""
    fallback = ft.Container(
        ft.Icon(theme.CATEGORY_ICON[post.category], color=theme.SURFACE, size=28),
        bgcolor=theme.CATEGORY_COLOR[post.category],
        alignment=ft.Alignment.CENTER,
        **props,
    )
    if post.photo is None:
        return fallback
    return ft.Image(
        post.photo,
        fit=ft.BoxFit.COVER,
        error_content=fallback,
        gapless_playback=True,
        semantics_label=post.title,
        **props,
    )


def thumbnail(post: Post, size: int) -> ft.Control:
    """Offers show their picture, searches a magnifying glass."""
    if post.side is Side.OFFER:
        content = photo(post, width=size, height=size)
    else:
        color = theme.CATEGORY_COLOR[post.category]
        content = ft.Container(
            ft.Icon(theme.SIDE_ICON[Side.SEARCH], color=color, size=size // 2),
            width=size,
            height=size,
            alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.with_opacity(0.12, color),
        )
    return ft.Container(content, border_radius=10, clip_behavior=ft.ClipBehavior.ANTI_ALIAS)


def own_label(post: Post) -> ft.Row:
    """Reminds the person that this post is their own, and of which kind."""
    color = theme.CATEGORY_COLOR[post.category]
    return ft.Row(
        [
            ft.Icon(theme.SIDE_ICON[post.side], color=color, size=14),
            text(theme.OWN_LABEL[post.side], 12, color, bold=True),
        ],
        spacing=4,
        tight=True,
    )


def avatar(user: str, size: int) -> ft.Container:
    return ft.Container(
        ft.Image(
            demo.avatar(user),
            width=size,
            height=size,
            fit=ft.BoxFit.COVER,
            error_content=text(user[0], size // 2, bold=True, text_align=ft.TextAlign.CENTER),
            semantics_label=user,
        ),
        width=size,
        height=size,
        border_radius=size / 2,
        bgcolor=theme.LINE,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
    )


def author_line(post: Post) -> ft.Row:
    """The face and name of somebody else, and what they want."""
    return ft.Row(
        [
            avatar(post.author, 44),
            text(f"{post.author} {theme.OTHER_LABEL[post.side]}", 15, bold=True, expand=True),
        ],
        spacing=10,
    )


def period(constraints: Constraints) -> str:
    start, end = constraints.start, constraints.end
    if start and end:
        same_month = (start.year, start.month) == (end.year, end.month)
        return f"{end:%b %Y}" if same_month else f"{start:%b} to {end:%b %Y}"
    if start:
        return f"from {start:%b %Y}"
    return f"until {end:%b %Y}" if end else ""


def constraints_line(post: Post) -> str:
    """The hard constraints in one short line."""
    c = post.constraints
    parts = [c.place or "Anywhere"]
    if c.remote:
        parts.append("remote or shipping OK")
    if c.price is not None:
        parts.append(f"€{c.price}")
    if when := period(c):
        parts.append(when)
    return " · ".join(parts)


def understood(post: Post) -> list[ft.Control]:
    """What the interpreter found in the words of the person."""
    limits = post.constraints
    place = limits.place or "Anywhere"
    if limits.place and limits.radius_km:
        place += f", within {limits.radius_km} km"
    if limits.remote:
        place += ", remote or shipping OK"
    money = None if limits.price is None else "Free" if limits.price == 0 else f"€{limits.price}"
    if money and limits.price and post.side is Side.SEARCH:
        money = f"up to {money}"
    lines = [
        (theme.SIDE_ICON[post.side], theme.OWN_LABEL[post.side]),
        (theme.CATEGORY_ICON[post.category], post.category.value),
        (ft.Icons.PLACE_OUTLINED, place),
        (ft.Icons.CALENDAR_MONTH, period(limits) or "Any time"),
        (ft.Icons.EURO, money or "No price given"),
        *((ft.Icons.FAVORITE_BORDER, f"Nice to have: {wish}") for wish in post.wishes),
    ]
    return [point(icon, theme.MUTED, line) for icon, line in lines]


def tab_bar(
    tabs: list[tuple[str, ft.IconData, int]], selected: int, on_select: Callable[[int], None]
) -> ft.Container:
    """Bottom navigation: a label, an icon and a counter for each tab."""

    def tab(index: int, label: str, icon: ft.IconData, count: int) -> ft.Container:
        active = index == selected
        return ft.Container(
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(icon, size=22, color=theme.INK if active else theme.MUTED),
                            counter(count),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=4,
                        height=24,
                    ),
                    text(label, 12, theme.INK if active else theme.MUTED, bold=active),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
                tight=True,
            ),
            bgcolor=theme.SOFT if active else None,
            border_radius=12,
            padding=8,
            expand=True,
            on_click=lambda: on_select(index),
        )

    return ft.Container(
        ft.Row([tab(i, *content) for i, content in enumerate(tabs)], spacing=4),
        padding=8,
        border=ft.Border.only(top=ft.BorderSide(1, theme.LINE)),
    )
