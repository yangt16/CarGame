"""Overlay for Rotate / Delete / Cancel on a placed road cell."""

from __future__ import annotations

from collections.abc import Callable

import pygame

from src.ui.button import Button


class RoadActionModal:
    def __init__(
        self,
        screen_size: tuple[int, int],
        font_button: pygame.font.Font,
        on_rotate: Callable[[], None],
        on_delete: Callable[[], None],
        on_cancel: Callable[[], None],
    ) -> None:
        self.screen_w, self.screen_h = screen_size
        self.on_rotate = on_rotate
        self.on_delete = on_delete
        self.on_cancel = on_cancel

        bw, bh = 160, 44
        gap = 12
        cx = self.screen_w // 2
        cy = self.screen_h // 2
        panel_w = bw + 48
        panel_h = gap * 4 + bh * 3
        self._panel = pygame.Rect(0, 0, panel_w, panel_h)
        self._panel.center = (cx, cy)

        y0 = self._panel.y + gap
        self.btn_rotate = Button(
            pygame.Rect(cx - bw // 2, y0, bw, bh),
            "Rotate",
            font_button,
            on_rotate,
        )
        self.btn_delete = Button(
            pygame.Rect(cx - bw // 2, y0 + bh + gap, bw, bh),
            "Delete",
            font_button,
            on_delete,
        )
        self.btn_cancel = Button(
            pygame.Rect(cx - bw // 2, y0 + 2 * (bh + gap), bw, bh),
            "Cancel",
            font_button,
            on_cancel,
        )

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.btn_rotate.handle_event(event):
            return True
        if self.btn_delete.handle_event(event):
            return True
        if self.btn_cancel.handle_event(event):
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if not self._panel.collidepoint(mx, my):
                self.on_cancel()
            return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, (42, 46, 58), self._panel, border_radius=10)
        pygame.draw.rect(surface, (120, 128, 150), self._panel, width=2, border_radius=10)

        self.btn_rotate.draw(surface)
        self.btn_delete.draw(surface)
        self.btn_cancel.draw(surface)
