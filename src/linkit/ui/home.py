"""First level of the phone: my searches, my offers, my profile."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..domain.models import Decision, Post, Side
from . import theme
from .widgets import (
    clipped,
    constraints_line,
    counter,
    empty,
    photo,
    primary_button,
    side_label,
    tab_bar,
    text,
)

if TYPE_CHECKING:
    from .app import App

TITLES = {Side.SEARCH: "Your searches", Side.OFFER: "Your offers"}
TABS = [Side.SEARCH, Side.OFFER, None]  # None is the profile


def home_screen(app: App) -> ft.Control:
    side = app.state.side
    return ft.Column(
        [
            _header(app, TITLES[side] if side else "Profile"),
            _posts(app, side) if side else _profile(app),
            tab_bar(
                [
                    ("Search", ft.Icons.SEARCH, _to_review(app, Side.SEARCH)),
                    ("Propose", ft.Icons.CAMPAIGN_OUTLINED, _to_review(app, Side.OFFER)),
                    ("Profile", ft.Icons.PERSON_OUTLINE, 0),
                ],
                TABS.index(side),
                lambda index: app.show_home(TABS[index]),
            ),
        ],
        spacing=0,
        expand=True,
    )


def _to_review(app: App, side: Side) -> int:
    return sum(
        len(app.market.matches(post, Decision.PENDING))
        for post in app.market.posts_of(app.state.user)
        if post.side is side
    )


def _header(app: App, title: str) -> ft.Control:
    help_button = ft.IconButton(
        ft.Icons.HELP_OUTLINE,
        tooltip="How it works",
        on_click=app.toggle_guide,
        visible=not app.wide,
    )
    return ft.Container(
        ft.Row(
            [
                ft.Column(
                    [text("linkit", 13, theme.WARNING, bold=True), text(title, 22, bold=True)],
                    spacing=0,
                    expand=True,
                ),
                help_button,
            ]
        ),
        padding=ft.Padding.only(left=16, right=8, top=16, bottom=8),
    )


def _posts(app: App, side: Side) -> ft.Control:
    posts = [post for post in app.market.posts_of(app.state.user) if post.side is side]
    verb = "search" if side is Side.SEARCH else "offer"
    cards = [_post_card(app, post) for post in posts] or [
        empty(ft.Icons.INBOX_OUTLINED, f"No {verb} yet", "Post one and matching starts by itself.")
    ]
    return ft.Column(
        [
            *cards,
            ft.Row(
                [primary_button(f"New {verb}", lambda: app.open_form(side), ft.Icons.ADD)],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=12,
        expand=True,
        margin=ft.Margin.symmetric(horizontal=16),
    )


def _post_card(app: App, post: Post) -> ft.Control:
    color = theme.CATEGORY_COLOR[post.category]
    to_review = len(app.market.matches(post, Decision.PENDING))
    others = len(app.market.matches(post, Decision.SAVED))
    if to_review:
        status = f"{to_review} to review"
    elif others:
        status = f"{others} saved"
    else:
        status = "Waiting for a match"
    description = ft.Container(
        ft.Column(
            [
                ft.Row([side_label(post), counter(to_review)], ft.MainAxisAlignment.SPACE_BETWEEN),
                clipped(post.title, 1, size=16, bold=True),
                clipped(post.text, 2, size=13),
                text(constraints_line(post), 12, theme.MUTED),
                text(status, 12, color, bold=True),
            ],
            spacing=6,
        ),
        padding=12,
    )
    picture = [photo(post, height=150)] if post.side is Side.OFFER else []
    return ft.Container(
        ft.Column(
            [*picture, description],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        bgcolor=theme.SOFT,
        border=ft.Border.all(2, color),
        border_radius=16,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        on_click=lambda: app.open_post(post),
    )


def _profile(app: App) -> ft.Control:
    def user_row(user: str) -> ft.Control:
        posts = app.market.posts_of(user)
        active = user == app.state.user
        return ft.Container(
            ft.Row(
                [
                    ft.CircleAvatar(
                        content=text(user[0], 14, bold=True), bgcolor=theme.LINE, radius=18
                    ),
                    ft.Column(
                        [
                            text(user, 14, bold=True),
                            clipped(
                                ", ".join(post.title for post in posts),
                                1,
                                size=12,
                                color=theme.MUTED,
                            ),
                        ],
                        spacing=0,
                        expand=True,
                    ),
                    ft.Icon(ft.Icons.CHECK, color=theme.ACCEPT, visible=active),
                ]
            ),
            bgcolor=theme.SOFT if active else None,
            border_radius=12,
            padding=8,
            on_click=lambda: app.switch_user(user),
        )

    return ft.Column(
        [
            text(
                f"You are {app.state.user}. In this demonstrator you can become anyone, "
                "to see the other side of a match.",
                13,
                theme.MUTED,
            ),
            *(user_row(user) for user in app.market.users),
        ],
        scroll=ft.ScrollMode.AUTO,
        spacing=4,
        expand=True,
        margin=ft.Margin.symmetric(horizontal=16),
    )
