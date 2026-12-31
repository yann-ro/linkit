"""The explanation next to the phone: a short tour, and what the engine really did."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..domain.models import Post, Side
from ..matching.engine import Outcome, Stage
from . import theme
from .widgets import counter, primary_button, text, understood

if TYPE_CHECKING:
    from .app import App

WRITING = ("Your words", "Free text is turned into criteria, in English or in French.")
STEPS = {
    Stage.CONSTRAINTS: ("Hard constraints", "Place, dates and price. Costs nothing to compute."),
    Stage.SIMILARITY: ("Text similarity", "Each text becomes a vector, close vectors are kept."),
    Stage.REVIEW: (
        "Review",
        "Lists what fits and what doesn't. An AI agent in the project, "
        "simple rules in this demonstrator.",
    ),
}


def guide_panel(app: App) -> ft.Control:
    post = app.current_post
    return ft.Column(
        [
            ft.Row(
                [
                    text(
                        "Stop reading listings. Post once, get matched.", 26, bold=True, expand=True
                    ),
                    ft.IconButton(
                        ft.Icons.CLOSE,
                        tooltip="Back to the app",
                        on_click=app.toggle_guide,
                        visible=not app.wide,
                    ),
                ],
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            text(
                "linkit replaces the search through Facebook groups and classified ads. Each side "
                "says what it searches or offers, matching is automatic, and both review it.",
                15,
            ),
            _tour(app),
            _funnel(app, post) if post else _funnel_hint(),
        ],
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


def _section(title: str, controls: list[ft.Control]) -> ft.Container:
    return ft.Container(
        ft.Column([text(title, 17, bold=True), *controls], spacing=12),
        bgcolor=theme.SURFACE,
        border_radius=20,
        padding=20,
    )


def _tour(app: App) -> ft.Control:
    def step(number: int, label: str, detail: str, button: str, action) -> ft.Control:
        return ft.Row(
            [
                counter(number, theme.INK),
                ft.Column(
                    [text(label, 14, bold=True), text(detail, 13, theme.MUTED)],
                    spacing=2,
                    expand=True,
                ),
                primary_button(button, action),
            ],
        )

    return _section(
        "Try it in three steps",
        [
            step(
                1,
                "Review matches",
                "Alex wants a kitesurf wing. Swipe, save or write.",
                "Open",
                app.tour_review,
            ),
            step(
                2,
                "See the other side",
                "Léo offers the wing and gets the same match.",
                "Switch",
                app.tour_other_side,
            ),
            step(
                3,
                "Wake up a search",
                "Alex's crossing has no match until Nina offers one.",
                "Post",
                app.tour_wake_up,
            ),
            ft.Row(
                [ft.TextButton("Restart the demo", icon=ft.Icons.REFRESH, on_click=app.restart)]
            ),
        ],
    )


def _funnel_hint() -> ft.Control:
    steps = [WRITING, *STEPS.values()]
    lines = [_stage_line(number, *step) for number, step in enumerate(steps, 1)]
    return _section(
        "How a match is found",
        [
            *lines,
            text("Open a post in the app to see this happen on real candidates.", 13, theme.MUTED),
        ],
    )


def _stage_line(number: int, title: str, detail: str) -> ft.Control:
    return ft.Row(
        [
            counter(number, theme.MUTED),
            ft.Column(
                [text(title, 14, bold=True), text(detail, 13, theme.MUTED)], spacing=2, expand=True
            ),
        ]
    )


def _funnel(app: App, post: Post) -> ft.Control:
    outcomes = app.market.explain(post)
    total = len(outcomes)
    singular, plural = ("offer", "offers") if post.side is Side.SEARCH else ("search", "searches")
    kinds = singular if total == 1 else plural
    controls: list[ft.Control] = [
        text(f"“{post.text}”", 13, italic=True),
        text("Understood from these words", 14, bold=True),
        ft.Row([ft.Container(line, width=270) for line in understood(post)], wrap=True, spacing=8),
        text(
            f"{total} “{post.category}” {kinds} compared with “{post.title}”.",
            13,
            theme.MUTED,
        ),
    ]
    for stage, (title, detail) in STEPS.items():
        controls.append(_stage_result(stage, title, detail, outcomes))
    matched = [outcome for outcome in outcomes if outcome.matched]
    controls.append(
        ft.Column(
            [
                text(f"{len(matched)} in the stack of both sides", 14, theme.ACCEPT, bold=True),
                *(_candidate(outcome, f"{outcome.review.score}/100") for outcome in matched),
            ],
            spacing=4,
        )
    )
    return _section("What the engine did", controls)


def _stage_result(stage: Stage, title: str, detail: str, outcomes: list[Outcome]) -> ft.Control:
    reached = [outcome for outcome in outcomes if outcome.stage >= stage]
    dropped = [outcome for outcome in reached if outcome.stage == stage]
    kept = len(reached) - len(dropped)
    return ft.Column(
        [
            ft.Row(
                [
                    text(title, 14, bold=True, expand=True),
                    text(f"{kept} of {len(reached)} kept", 13),
                ]
            ),
            ft.ProgressBar(
                value=kept / len(outcomes) if outcomes else 0,
                color=theme.BRAND,
                bgcolor=theme.LINE,
                bar_height=6,
                border_radius=3,
            ),
            text(detail, 13, theme.MUTED),
            *(_candidate(outcome, outcome.reason) for outcome in dropped),
        ],
        spacing=4,
    )


def _candidate(outcome: Outcome, comment: str) -> ft.Control:
    color = theme.ACCEPT if outcome.matched else theme.REJECT
    icon = ft.Icons.CHECK if outcome.matched else ft.Icons.CLOSE
    post = outcome.candidate
    return ft.Row(
        [
            ft.Icon(icon, color=color, size=16),
            text(f"{post.title} ({post.author}): {comment}", 13, expand=True),
        ],
        spacing=8,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )
