"""Second level of the phone: everything about one post. Discover, saved, messages."""

from __future__ import annotations

from enum import IntEnum
from typing import TYPE_CHECKING

import flet as ft

from ..domain.models import Decision, Match, Post, Side
from . import theme
from .widgets import (
    author_line,
    avatar,
    clipped,
    constraints_line,
    empty,
    fit,
    gap,
    notice,
    photo,
    round_button,
    tab_bar,
    text,
    thumbnail,
)

if TYPE_CHECKING:
    from .app import App


class Section(IntEnum):
    DISCOVER = 0
    SAVED = 1
    MESSAGES = 2


def post_screen(app: App, post: Post) -> ft.Control:
    market, state = app.market, app.state
    if state.section is Section.DISCOVER:
        body = _discover(app, post)
    elif state.section is Section.SAVED:
        body = _match_list(
            app,
            post,
            market.matches(post, Decision.SAVED),
            "Nothing saved",
            "Matches you accept are kept here.",
        )
    elif state.chat and not state.chat.rejected:
        body = _chat(app, post, state.chat)
    else:
        body = _match_list(
            app,
            post,
            market.conversations(post),
            "No message",
            "Write to someone from one of your matches.",
        )
    return ft.Column(
        [
            _post_header(app, post),
            body,
            tab_bar(
                [
                    (
                        "Discover",
                        ft.Icons.STYLE_OUTLINED,
                        len(market.matches(post, Decision.PENDING)),
                    ),
                    ("Saved", ft.Icons.BOOKMARK_OUTLINE, len(market.matches(post, Decision.SAVED))),
                    ("Messages", ft.Icons.CHAT_BUBBLE_OUTLINE, len(market.conversations(post))),
                ],
                state.section,
                lambda index: app.show_section(Section(index)),
            ),
        ],
        spacing=0,
        expand=True,
    )


def _post_header(app: App, post: Post) -> ft.Control:
    return ft.Container(
        ft.Row(
            [
                ft.IconButton(ft.Icons.ARROW_BACK, tooltip="Back", on_click=app.close_post),
                thumbnail(post, 40),
                ft.Column(
                    [
                        clipped(post.title, 1, size=16, bold=True),
                        clipped(constraints_line(post), 1, size=12, color=theme.MUTED),
                    ],
                    spacing=0,
                    expand=True,
                    margin=ft.Margin.only(left=10),
                ),
                ft.IconButton(
                    ft.Icons.EDIT_OUTLINED,
                    tooltip="Edit",
                    on_click=lambda: app.open_composer(post.side, post),
                ),
                ft.IconButton(
                    ft.Icons.HELP_OUTLINE,
                    tooltip="How it works",
                    on_click=app.toggle_guide,
                    visible=not app.wide,
                ),
            ],
            spacing=0,
        ),
        padding=ft.Padding.symmetric(horizontal=4, vertical=8),
        border=ft.Border.only(bottom=ft.BorderSide(2, theme.CATEGORY_COLOR[post.category])),
    )


# Discover: the stack of cards


def _discover(app: App, post: Post) -> ft.Control:
    stack = app.market.matches(post, Decision.PENDING)
    warning = app.market.rejection_warning(post)
    notices = [notice("Often declined", [warning], ft.Icons.WARNING_AMBER)] if warning else []
    if not stack:
        return _nothing_to_review(app, post, notices)

    match = stack[0]
    actions = ft.Row(
        [
            round_button(
                ft.Icons.CLOSE,
                theme.REJECT,
                "Decline",
                lambda: app.decide(match, Decision.REJECTED),
            ),
            round_button(ft.Icons.MAIL_OUTLINE, theme.CHAT, "Write", lambda: app.open_chat(match)),
            round_button(
                ft.Icons.CHECK, theme.ACCEPT, "Save", lambda: app.decide(match, Decision.SAVED)
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_AROUND,
    )
    card = ft.Dismissible(
        content=_match_card(app, post, match),
        key=f"{match.id}-{app.state.user}",
        background=_swipe_hint(theme.ACCEPT, ft.Icons.CHECK, ft.Alignment.CENTER_LEFT),
        secondary_background=_swipe_hint(theme.REJECT, ft.Icons.CLOSE, ft.Alignment.CENTER_RIGHT),
        dismiss_direction=ft.DismissDirection.HORIZONTAL,
        on_dismiss=lambda event: app.decide(
            match,
            Decision.SAVED
            if event.direction is ft.DismissDirection.START_TO_END
            else Decision.REJECTED,
        ),
        expand=True,
    )
    return ft.Column(
        [*notices, ft.Column([card], expand=True), actions],
        spacing=12,
        expand=True,
        margin=ft.Margin.all(12),
    )


def _nothing_to_review(app: App, post: Post, notices: list[ft.Control]) -> ft.Control:
    suggestions = app.market.suggestions(post)
    if suggestions:
        notices.append(notice("You could find more", suggestions))
    seen = app.market.matches(post, Decision.SAVED)
    title = "All reviewed" if seen else "Waiting for a match"
    detail = "This post stays active. A new match will appear here as soon as someone posts it."
    return ft.Column(
        [empty(ft.Icons.HOURGLASS_EMPTY, title, detail), *notices],
        scroll=ft.ScrollMode.AUTO,
        expand=True,
        margin=ft.Margin.all(12),
    )


def _swipe_hint(color: str, icon: ft.IconData, alignment: ft.Alignment) -> ft.Container:
    return ft.Container(
        ft.Icon(icon, color=theme.SURFACE, size=40),
        bgcolor=color,
        alignment=alignment,
        border_radius=20,
        padding=24,
    )


def _match_card(app: App, post: Post, match: Match) -> ft.Control:
    other = match.post_on(post.side.opposite)
    interested = match.decisions[other.side] is Decision.SAVED
    details = app.state.details

    top = ft.Container(
        ft.Stack(
            [
                _hero(other),
                ft.Row(
                    [
                        _tag(f"{match.review.score}% match"),
                        ft.Container(_tag(f"{other.author} is interested"), visible=interested),
                    ],
                    spacing=8,
                    left=12,
                    top=12,
                ),
            ],
            fit=ft.StackFit.EXPAND,
            expand=True,
        ),
        height=130 if details else None,
        expand=not details,
    )
    summary = [
        author_line(other),
        text(other.title, 18, bold=True),
        text(constraints_line(other), 12, theme.MUTED),
        text(match.review.summary, 14, bold=True),
    ]
    if details:
        summary += [
            text(other.text, 14),
            *(fit(line) for line in match.review.fits),
            *(gap(line) for line in match.review.gaps),
        ]
    else:
        if other.side is Side.OFFER:  # the words of a search are already in large above
            summary.append(clipped(other.text, 2, size=14))
        summary.append(text("Tap for details", 12, theme.CHAT))
    return ft.Container(
        ft.Column(
            [
                top,
                ft.Container(
                    ft.Column(summary, spacing=6, scroll=ft.ScrollMode.AUTO if details else None),
                    padding=16,
                    expand=details,
                ),
            ],
            spacing=0,
            expand=True,
        ),
        bgcolor=theme.SURFACE,
        border=ft.Border.all(1, theme.LINE),
        border_radius=20,
        clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        expand=True,
        on_click=app.toggle_details,
    )


def _hero(post: Post) -> ft.Control:
    """An offer is shown by its picture, a search by the words of the person."""
    if post.side is Side.OFFER:
        return photo(post)
    color = theme.CATEGORY_COLOR[post.category]
    return ft.Container(
        ft.Column(
            [
                ft.Icon(theme.SIDE_ICON[Side.SEARCH], size=36, color=color),
                clipped(f"“{post.text}”", 7, size=20, color=color, bold=True),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=12,
            scroll=ft.ScrollMode.HIDDEN,
        ),
        bgcolor=ft.Colors.with_opacity(0.12, color),
        padding=ft.Padding.only(left=20, right=20, top=48, bottom=12),
    )


def _tag(value: str) -> ft.Container:
    return ft.Container(
        text(value, 12, bold=True),
        bgcolor=theme.SURFACE,
        border_radius=12,
        padding=ft.Padding.symmetric(horizontal=10, vertical=4),
    )


# Saved and messages


def _match_list(app: App, post: Post, matches: list[Match], title: str, detail: str) -> ft.Control:
    if not matches:
        return ft.Column([empty(ft.Icons.INBOX_OUTLINED, title, detail)], expand=True)

    def row(match: Match) -> ft.Control:
        other = match.post_on(post.side.opposite)
        last = match.messages[-1] if match.messages else None
        if last:
            status = f"{last.author}: {last.text}"
        elif match.mutual:
            status = "You both said yes"
        else:
            status = f"Waiting for {other.author}'s answer"
        return ft.Container(
            ft.Row(
                [
                    ft.Stack(
                        [
                            thumbnail(other, 56),
                            ft.Container(avatar(other.author, 28), right=0, bottom=0),
                        ],
                        width=64,
                        height=62,
                    ),
                    ft.Column(
                        [
                            clipped(other.title, 1, size=14, bold=True),
                            clipped(
                                f"{other.author} · {match.review.score}% match",
                                1,
                                size=12,
                                color=theme.MUTED,
                            ),
                            clipped(status, 1, size=13),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    ft.IconButton(
                        ft.Icons.CLOSE,
                        tooltip="Decline",
                        icon_color=theme.MUTED,
                        on_click=lambda: app.decide(match, Decision.REJECTED),
                    ),
                ]
            ),
            bgcolor=theme.SOFT,
            border_radius=14,
            padding=12,
            on_click=lambda: app.open_chat(match),
        )

    return ft.Column(
        [row(match) for match in matches],
        scroll=ft.ScrollMode.AUTO,
        spacing=8,
        expand=True,
        margin=ft.Margin.all(12),
    )


def _chat(app: App, post: Post, match: Match) -> ft.Control:
    other = match.post_on(post.side.opposite)
    field = ft.TextField(
        hint_text=f"Write to {other.author}",
        expand=True,
        dense=True,
        border_radius=20,
        on_submit=lambda event: app.send(match, event.control.value),
    )

    def bubble(author: str, content: str) -> ft.Control:
        mine = author == app.state.user
        return ft.Row(
            [
                *([] if mine else [avatar(author, 28)]),
                ft.Container(
                    text(content, 14, theme.SURFACE if mine else theme.INK),
                    bgcolor=theme.CHAT if mine else theme.SOFT,
                    border_radius=16,
                    padding=12,
                    width=min(270, 40 + 8 * len(content)),
                ),
            ],
            alignment=ft.MainAxisAlignment.END if mine else ft.MainAxisAlignment.START,
        )

    return ft.Column(
        [
            ft.Row(
                [
                    avatar(other.author, 36),
                    clipped(f"{other.author} · {other.title}", 1, size=14, bold=True, expand=True),
                    ft.TextButton(
                        f"Answer as {other.author}", on_click=lambda: app.answer_as_other(match)
                    ),
                ]
            ),
            ft.Column(
                [bubble(message.author, message.text) for message in match.messages],
                scroll=ft.ScrollMode.AUTO,
                auto_scroll=True,
                expand=True,
            ),
            ft.Row(
                [
                    field,
                    ft.IconButton(
                        ft.Icons.SEND,
                        icon_color=theme.CHAT,
                        tooltip="Send",
                        on_click=lambda: app.send(match, field.value),
                    ),
                ]
            ),
        ],
        expand=True,
        margin=ft.Margin.all(12),
    )
