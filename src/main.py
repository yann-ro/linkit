"""Single entry point, for the browser and the desktop."""

import flet as ft

from linkit.ui.app import main

if __name__ == "__main__":
    ft.run(main, assets_dir="assets")
