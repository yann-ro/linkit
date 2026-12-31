"""Holds what is on screen, and redraws it after each action."""

from __future__ import annotations

from dataclasses import dataclass, replace

import flet as ft

from .. import demo
from ..domain.models import Decision, Match, Post, Side
from ..language.interpreter import Interpreter, RuleInterpreter
from . import theme
from .composer import composer_screen
from .guide import guide_panel
from .home import home_screen
from .post_space import Section, post_screen


@dataclass(frozen=True)
class State:
    """Where the person is. Changing it is the only way to navigate."""

    user: str = demo.ALEX
    side: Side | None = Side.SEARCH  # None shows the profile
    post_id: str | None = None
    section: Section = Section.DISCOVER
    details: bool = False
    chat: Match | None = None
    composer: tuple[Side, Post | None] | None = None
    guide: bool = False  # only used when the guide does not fit next to the phone


class App:
    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.market = demo.build_marketplace()
        self.state = State()
        self.wide = True
        self.photo_picker = ft.FilePicker()
        self.interpreter: Interpreter = RuleInterpreter()

    def start(self) -> None:
        page = self.page
        page.title = "linkit"
        page.theme_mode = ft.ThemeMode.LIGHT
        page.theme = ft.Theme(color_scheme_seed=theme.BRAND)
        page.bgcolor = theme.BACKDROP
        page.padding = 0
        page.on_resize = self._resized
        page.services.append(self.photo_picker)
        self.wide = self._is_wide()
        self.render()

    @property
    def current_post(self) -> Post | None:
        return self.market.get(self.state.post_id) if self.state.post_id else None

    # Drawing

    def _is_wide(self) -> bool:
        return (self.page.width or theme.WIDE_LAYOUT) >= theme.WIDE_LAYOUT

    def _resized(self) -> None:
        # Redrawing would erase what is being typed, so only do it when the layout changes.
        if self.wide != self._is_wide():
            self.wide = not self.wide
            self.render()

    def render(self) -> None:
        self.page.controls = [ft.SafeArea(self._layout(), expand=True)]
        self.page.update()

    def _layout(self) -> ft.Control:
        if not self.wide:
            if self.state.guide:
                return ft.Container(guide_panel(self), padding=16, expand=True)
            return ft.Container(self._screen(), bgcolor=theme.SURFACE, expand=True)
        phone = ft.Container(
            self._screen(),
            width=theme.PHONE_WIDTH,
            bgcolor=theme.SURFACE,
            border=ft.Border.all(8, theme.INK),
            border_radius=36,
            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
        )
        return ft.Container(
            ft.Row(
                [phone, ft.Container(guide_panel(self), width=620, expand_loose=True, expand=True)],
                spacing=40,
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                expand=True,
            ),
            padding=24,
            expand=True,
        )

    def _screen(self) -> ft.Control:
        if self.state.composer:
            return composer_screen(self, *self.state.composer)
        if post := self.current_post:
            return post_screen(self, post)
        return home_screen(self)

    def _go(self, **changes) -> None:
        self.state = replace(self.state, **changes)
        self.render()

    def _notify(self, message: str) -> None:
        self.page.show_dialog(ft.SnackBar(ft.Text(message), duration=3000))

    # Navigation

    def show_home(self, side: Side | None) -> None:
        self._go(side=side, post_id=None, chat=None)

    def open_post(self, post: Post, section: Section = Section.DISCOVER) -> None:
        self._go(
            side=post.side,
            post_id=post.id,
            section=section,
            details=False,
            chat=None,
            composer=None,
            guide=False,
        )

    def close_post(self) -> None:
        self._go(post_id=None, chat=None)

    def show_section(self, section: Section) -> None:
        self._go(section=section, chat=None, details=False)

    def toggle_details(self) -> None:
        self._go(details=not self.state.details)

    def toggle_guide(self) -> None:
        self._go(guide=not self.state.guide)

    def switch_user(self, user: str) -> None:
        self._go(
            user=user,
            side=self.market.posts_of(user)[0].side,
            post_id=None,
            chat=None,
            composer=None,
        )

    def open_composer(self, side: Side, post: Post | None = None) -> None:
        self._go(composer=(side, post))

    def close_composer(self) -> None:
        self._go(composer=None)

    # Actions on posts and matches

    def publish(self, post: Post) -> None:
        new = self.market.publish(post)
        self.open_post(post)
        self._notify(
            f"{len(new)} new match{'' if len(new) == 1 else 'es'}"
            if new
            else "Posted. You will see matches here as soon as there are some."
        )

    def decide(self, match: Match, decision: Decision) -> None:
        self.market.decide(match, self.current_post, decision)
        self._go(details=False)
        if match.mutual:
            self._notify("You both said yes. Time to talk!")

    def open_chat(self, match: Match) -> None:
        self._go(section=Section.MESSAGES, chat=match)

    def send(self, match: Match, content: str) -> None:
        if content.strip():
            self.market.send(match, self.current_post, content.strip())
            self.render()

    def answer_as_other(self, match: Match) -> None:
        other = match.post_on(self.current_post.side.opposite)
        self._go(user=other.author, side=other.side, post_id=other.id)

    # Guided tour

    def _open_as(self, post_id: str, section: Section = Section.DISCOVER) -> None:
        post = self.market.get(post_id)
        self.state = replace(self.state, user=post.author)
        self.open_post(post, section)

    def tour_review(self) -> None:
        self._open_as(demo.KITE_SEARCH)

    def tour_other_side(self) -> None:
        self._open_as(demo.KITE_OFFER, Section.SAVED)

    def tour_wake_up(self) -> None:
        self.market.publish(demo.nina_crossing())
        self._open_as(demo.CROSSING_SEARCH)
        self._notify("Nina just posted a crossing: Alex's search woke up.")

    def restart(self) -> None:
        self.market = demo.build_marketplace()
        self.state = State()
        self.render()


def main(page: ft.Page) -> None:
    App(page).start()
