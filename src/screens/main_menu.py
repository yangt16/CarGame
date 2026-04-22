from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.config import WINDOW_HEIGHT, WINDOW_WIDTH
from src.fonts import ui_font
from src.save_game import clear_save, has_valid_save
from src.screens.base import Screen
from src.ui.button import Button
from src.ui.modal import ConfirmModal

if TYPE_CHECKING:
    from src.main import Game


class MainMenu(Screen):
    TITLE = "Logical Road Builder"

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self._font_title = ui_font(46)
        self._font_btn = ui_font(24)
        self._font_modal_msg = ui_font(22)
        self._font_modal_btn = ui_font(20)
        self._new_game_modal: ConfirmModal | None = None

        bw, bh = 300, 50
        cx = WINDOW_WIDTH // 2 - bw // 2
        y = 228
        gap = 18

        self._btn_continue = Button(
            pygame.Rect(cx, y, bw, bh),
            "Continue",
            self._font_btn,
            self._on_continue,
            enabled=False,
        )
        y += bh + gap
        self._btn_new = Button(
            pygame.Rect(cx, y, bw, bh),
            "New Game",
            self._font_btn,
            self._on_new_game,
        )
        y += bh + gap
        self._btn_editor = Button(
            pygame.Rect(cx, y, bw, bh),
            "Level Editor",
            self._font_btn,
            self._on_level_editor,
        )
        y += bh + gap
        self._btn_quit = Button(
            pygame.Rect(cx, y, bw, bh),
            "Quit",
            self._font_btn,
            self._on_quit,
        )
        self._buttons = (
            self._btn_continue,
            self._btn_new,
            self._btn_editor,
            self._btn_quit,
        )

    def on_enter(self) -> None:
        self._btn_continue.set_enabled(has_valid_save())

    def _close_modal_only(self) -> None:
        self._new_game_modal = None

    def _open_new_game_confirm(self) -> None:
        def on_cancel() -> None:
            self._close_modal_only()

        def on_confirm() -> None:
            clear_save()
            self.game.reset_official_progress()
            self._close_modal_only()
            self._btn_continue.set_enabled(False)
            self.game.goto_level_select()

        self._new_game_modal = ConfirmModal(
            "Start a new game? Unsaved progress may be lost.",
            self._font_modal_msg,
            self._font_modal_btn,
            (WINDOW_WIDTH, WINDOW_HEIGHT),
            on_cancel,
            on_confirm,
        )

    def _on_continue(self) -> None:
        if has_valid_save():
            self.game.apply_official_from_save_file()
            self.game.goto_level_select()

    def _on_new_game(self) -> None:
        if has_valid_save():
            self._open_new_game_confirm()
        else:
            self.game.reset_official_progress()
            self.game.goto_level_select()

    def _on_level_editor(self) -> None:
        self.game.goto_editor_placeholder()

    def _on_quit(self) -> None:
        self.game.quit_app()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._new_game_modal is not None:
            self._new_game_modal.handle_event(event)
            return
        for btn in self._buttons:
            if btn.handle_event(event):
                break

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((28, 32, 42))
        title = self._font_title.render(self.TITLE, True, (235, 238, 250))
        surface.blit(title, (WINDOW_WIDTH // 2 - title.get_width() // 2, 72))
        for btn in self._buttons:
            btn.draw(surface)
        if self._new_game_modal is not None:
            self._new_game_modal.draw(surface)
