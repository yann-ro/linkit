"""Create or edit a post with free text only. The rest is understood from the words."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..domain.models import Post, Side
from ..language.interpreter import write_post
from ..language.words import split
from . import theme
from .widgets import primary_button, text, understood

if TYPE_CHECKING:
    from .app import App

QUESTION = {Side.SEARCH: "What are you looking for?", Side.OFFER: "What do you offer?"}
EXAMPLES = {
    Side.SEARCH: [
        "Je cherche une chambre calme et meublée à Paris en février, 550 € max",
        "I need a kite with its pump, around €600, shipping is fine",
        "Someone to teach me maths on weekends, in Paris or online",
    ],
    Side.OFFER: [
        "Je vends mon vélo de ville avec antivol, 90 € à Montreuil",
        "I rent out my quiet studio in Paris this summer, €500 a month",
        "Je donne des cours de piano à Paris, débutants bienvenus, 30 €",
    ],
}


def composer_screen(app: App, side: Side, post: Post | None) -> ft.Control:
    return _Composer(app, side, post).build()


class _Composer:
    def __init__(self, app: App, side: Side, post: Post | None) -> None:
        self.app, self.side, self.post = app, side, post
        self.id = post.id if post else app.market.new_id()
        self.photo = post.photo if post else None
        self.field = ft.TextField(
            value=post.text if post else "",
            hint_text="Say it in your own words, in English or in French.",
            multiline=True,
            min_lines=5,
            max_lines=9,
            border_radius=16,
            autofocus=True,
            on_change=self._refresh,
        )
        self.feedback = ft.Column(spacing=12)
        self.button = primary_button("Find my matches", self._submit, ft.Icons.AUTO_AWESOME)
        self._draw()

    def build(self) -> ft.Control:
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.IconButton(
                            ft.Icons.CLOSE, tooltip="Cancel", on_click=self.app.close_composer
                        ),
                        text(QUESTION[self.side], 20, bold=True),
                    ]
                ),
                ft.Column(
                    [self.field, self.feedback],
                    scroll=ft.ScrollMode.AUTO,
                    spacing=12,
                    expand=True,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
                ft.Row([self.button], alignment=ft.MainAxisAlignment.CENTER),
            ],
            expand=True,
            margin=ft.Margin.all(12),
        )

    # The post is written again at each key press, to show what is understood

    def _written(self) -> Post | None:
        content = self.field.value.strip()
        if not split(content):
            return None
        return write_post(
            self.app.interpreter,
            self.id,
            self.app.state.user,
            content,
            self.side,
            self.photo,
        )

    def _refresh(self) -> None:
        self._draw()
        self.feedback.update()
        self.button.update()

    def _draw(self) -> None:
        written = self._written()
        self.button.disabled = written is None
        if written is None:
            self.feedback.controls = self._examples()
            return
        controls = [
            ft.Container(
                ft.Column(
                    [text("What linkit understands", 14, bold=True), *understood(written)],
                    spacing=6,
                ),
                bgcolor=theme.SOFT,
                border_radius=16,
                padding=14,
            )
        ]
        if written.side is Side.OFFER:
            controls.append(self._photo_area())
        self.feedback.controls = controls

    def _examples(self) -> list[ft.Control]:
        def example(content: str) -> ft.Control:
            return ft.Container(
                text(f"“{content}”", 13),
                bgcolor=theme.SOFT,
                border_radius=14,
                padding=12,
                on_click=lambda: self._use(content),
            )

        return [
            text("For example", 13, theme.MUTED),
            *(example(content) for content in EXAMPLES[self.side]),
        ]

    def _use(self, content: str) -> None:
        self.field.value = content
        self.field.update()
        self._refresh()

    # Photo of an offer

    def _photo_area(self) -> ft.Control:
        # The browser only opens its file dialog from an action declared on the button.
        self.app.photo_picker.on_result = self._photo_picked
        choose = ft.OutlinedButton(
            "Change the photo" if self.photo else "Add a photo",
            icon=ft.Icons.ADD_A_PHOTO_OUTLINED,
            action=ft.PickFiles(
                self.app.photo_picker, file_type=ft.FilePickerFileType.IMAGE, with_data=True
            ),
        )
        if not self.photo:
            return ft.Row([choose])
        preview = ft.Image(
            self.photo,
            height=150,
            fit=ft.BoxFit.COVER,
            border_radius=12,
            error_content=text("This file cannot be shown as a picture.", 13, theme.REJECT),
        )
        return ft.Column(
            [preview, ft.Row([choose, ft.TextButton("Remove", on_click=self._remove_photo)])],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )

    def _photo_picked(self, event: ft.FilePickerResultEvent) -> None:
        if event.files and event.files[0].bytes:
            self.photo = event.files[0].bytes
            self._refresh()

    def _remove_photo(self) -> None:
        self.photo = None
        self._refresh()

    def _submit(self) -> None:
        if written := self._written():
            self.app.publish(written)
