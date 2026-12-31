"""Create or edit a post: free text first, then the hard constraints."""

from __future__ import annotations

from typing import TYPE_CHECKING

import flet as ft

from ..domain.models import Category, Constraints, Post, Side
from ..domain.periods import month_end, month_start
from ..domain.places import PLACES
from . import theme
from .widgets import primary_button, text

if TYPE_CHECKING:
    from .app import App

ANY = "any"
MONTHS_AHEAD = 12


def form_screen(app: App, side: Side, post: Post | None) -> ft.Control:
    return _PostForm(app, side, post).build()


class _PostForm:
    def __init__(self, app: App, side: Side, post: Post | None) -> None:
        self.app, self.side, self.post = app, side, post
        searching = side is Side.SEARCH
        limits = post.constraints if post else Constraints()

        self.category = ft.Dropdown(
            label="Category",
            value=post.category if post else Category.HOUSING,
            options=[ft.DropdownOption(key=c, text=c) for c in Category],
            on_select=self._category_changed,
            disabled=post is not None,
            expand=True,
        )
        self.title = ft.TextField(label="Title", value=post.title if post else "")
        self.text = ft.TextField(
            label="Explain freely what you " + ("search" if searching else "offer"),
            value=post.text if post else "",
            multiline=True,
            min_lines=3,
            max_lines=6,
        )
        self.place = ft.Dropdown(
            label="Place",
            value=limits.place or ANY,
            expand=True,
            options=[
                ft.DropdownOption(key=ANY, text="Anywhere"),
                *(ft.DropdownOption(key=place, text=place) for place in PLACES),
            ],
        )
        self.radius = ft.TextField(
            label="Radius (km)",
            value=str(limits.radius_km),
            width=120,
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        self.remote = ft.Switch(label="Remote or shipping is fine", value=limits.remote)
        self.start = self._month_dropdown("From", limits.start and limits.start.strftime("%Y-%m"))
        self.end = self._month_dropdown("Until", limits.end and limits.end.strftime("%Y-%m"))
        self.price = ft.TextField(
            label="Maximum budget (€)" if searching else "Price (€)",
            value="" if limits.price is None else str(limits.price),
            keyboard_type=ft.KeyboardType.NUMBER,
            visible=Category(self.category.value).has_price,
        )
        self.wishes = ft.TextField(
            label="Nice to have, separated by commas",
            value=", ".join(post.wishes) if post else "",
        )

        self.photo = post.photo if post else None
        self.photo_area = ft.Column(visible=not searching, spacing=8)
        self._draw_photo()

    def build(self) -> ft.Control:
        noun = "search" if self.side is Side.SEARCH else "offer"
        heading = f"Edit your {noun}" if self.post else f"New {noun}"
        return ft.Column(
            [
                ft.Row(
                    [
                        ft.IconButton(
                            ft.Icons.CLOSE, tooltip="Cancel", on_click=self.app.close_form
                        ),
                        text(heading, 20, bold=True),
                    ]
                ),
                ft.Column(
                    [
                        # The margin leaves room for the floating label, cut by the scroll area.
                        ft.Row([self.category], margin=ft.Margin.only(top=8)),
                        self.title,
                        self.text,
                        self.photo_area,
                        text("Hard constraints", 15, bold=True),
                        text("A post that breaks one of these is never shown.", 12, theme.MUTED),
                        ft.Row([self.place, self.radius]),
                        self.remote,
                        ft.Row([self.start, self.end]),
                        self.price,
                        text("Wishes", 15, bold=True),
                        text("These only change the score.", 12, theme.MUTED),
                        self.wishes,
                        primary_button(
                            "Save and match" if self.post else "Post and match", self._submit
                        ),
                    ],
                    scroll=ft.ScrollMode.AUTO,
                    spacing=12,
                    expand=True,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            ],
            expand=True,
            margin=ft.Margin.all(12),
        )

    @staticmethod
    def _month_dropdown(label: str, selected: str | None) -> ft.Dropdown:
        months = {f"{month_start(i):%Y-%m}": f"{month_start(i):%b %Y}" for i in range(MONTHS_AHEAD)}
        return ft.Dropdown(
            label=label,
            value=selected if selected in months else ANY,
            expand=True,
            options=[
                ft.DropdownOption(key=ANY, text="Any time"),
                *(ft.DropdownOption(key=key, text=name) for key, name in months.items()),
            ],
        )

    def _draw_photo(self) -> None:
        """Preview of the picture, and the buttons to choose or remove it."""
        # The browser only opens its file dialog from an action declared on the button.
        self.app.photo_picker.on_result = self._photo_picked
        choose = ft.OutlinedButton(
            "Change the photo" if self.photo else "Add a photo",
            icon=ft.Icons.ADD_A_PHOTO_OUTLINED,
            action=ft.PickFiles(
                self.app.photo_picker, file_type=ft.FilePickerFileType.IMAGE, with_data=True
            ),
        )
        controls: list[ft.Control] = [ft.Row([choose])]
        if self.photo:
            preview = ft.Image(
                self.photo,
                height=150,
                fit=ft.BoxFit.COVER,
                border_radius=12,
                error_content=text("This file cannot be shown as a picture.", 13, theme.REJECT),
            )
            controls[0].controls.append(ft.TextButton("Remove", on_click=self._remove_photo))
            controls.insert(0, preview)
        self.photo_area.controls = controls
        self.photo_area.horizontal_alignment = ft.CrossAxisAlignment.STRETCH

    def _photo_picked(self, event: ft.FilePickerResultEvent) -> None:
        if event.files and event.files[0].bytes:
            self.photo = event.files[0].bytes
            self._draw_photo()
            self.photo_area.update()

    def _remove_photo(self) -> None:
        self.photo = None
        self._draw_photo()
        self.photo_area.update()

    def _category_changed(self) -> None:
        self.price.visible = Category(self.category.value).has_price
        self.price.update()

    def _submit(self) -> None:
        if not self._validate():
            return
        self.app.publish(
            Post(
                id=self.post.id if self.post else self.app.market.new_id(),
                author=self.app.state.user,
                side=self.side,
                category=Category(self.category.value),
                title=self.title.value.strip(),
                text=self.text.value.strip(),
                constraints=self._constraints(),
                wishes=tuple(w.strip() for w in self.wishes.value.split(",") if w.strip()),
                photo=self.photo,
            )
        )

    def _validate(self) -> bool:
        """Show an error on each wrong field."""
        for control in (self.title, self.text):
            control.error = None if control.value.strip() else "Required"
        self.radius.error = None if _is_number(self.radius.value) else "Number"
        price_ok = not self.price.value.strip() or _is_number(self.price.value)
        self.price.error = None if price_ok or not self.price.visible else "Whole number"
        both_dates = ANY not in (self.start.value, self.end.value)
        self.end.error_text = (
            "Before the start" if both_dates and self.end.value < self.start.value else None
        )
        self.app.page.update()
        fields = (self.title, self.text, self.radius, self.price)
        return not self.end.error_text and not any(control.error for control in fields)

    def _constraints(self) -> Constraints:
        offsets = {f"{month_start(i):%Y-%m}": i for i in range(MONTHS_AHEAD)}
        start, end = offsets.get(self.start.value), offsets.get(self.end.value)
        price = self.price.value.strip() if self.price.visible else ""
        return Constraints(
            place=None if self.place.value == ANY else self.place.value,
            radius_km=int(self.radius.value),
            remote=self.remote.value,
            start=None if start is None else month_start(start),
            end=None if end is None else month_end(end),
            price=int(price) if price else None,
        )


def _is_number(value: str) -> bool:
    return value.strip().isascii() and value.strip().isdigit()
