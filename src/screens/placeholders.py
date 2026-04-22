from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.config import WINDOW_HEIGHT, WINDOW_WIDTH
from src.fonts import ui_font
from src.screens.base import Screen
from src.ui.button import Button

if TYPE_CHECKING:
    from src.main import Game


class EditorPlaceholder(Screen):
    """Temporary Level Editor entry from main menu."""

    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self._font_title = ui_font(36)
        self._font_sub = ui_font(20)
        self._font_btn = ui_font(22)
        bw, bh = 280, 48
        self._btn_back = Button(
            pygame.Rect(WINDOW_WIDTH // 2 - bw // 2, WINDOW_HEIGHT - 100, bw, bh),
            "Back to Main Menu",
            self._font_btn,
            lambda: self.game.goto_main_menu(),
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        self._btn_back.handle_event(event)

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill((36, 34, 40))
        t = self._font_title.render("Level Editor", True, (248, 240, 255))
        surface.blit(t, (WINDOW_WIDTH // 2 - t.get_width() // 2, 100))
        s = self._font_sub.render("Custom level only — full editor coming later.", True, (190, 185, 200))
        surface.blit(s, (WINDOW_WIDTH // 2 - s.get_width() // 2, 160))
        self._btn_back.draw(surface)
