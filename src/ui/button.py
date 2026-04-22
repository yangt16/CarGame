from __future__ import annotations

from collections.abc import Callable

import pygame


class Button:
    """Rectangular text button with optional disabled (greyed) state."""

    def __init__(
        self,
        rect: pygame.Rect | tuple[int, int, int, int],
        label: str,
        font: pygame.font.Font,
        on_click: Callable[[], None],
        *,
        enabled: bool = True,
    ) -> None:
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.on_click = on_click
        self.enabled = enabled
        self._hover = False

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled

    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.on_click()
                return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        if self.enabled:
            self._hover = self.rect.collidepoint(pygame.mouse.get_pos())
            bg = (70, 130, 200) if self._hover else (45, 90, 150)
            border = (200, 210, 230)
            text_color = (250, 250, 250)
        else:
            bg = (55, 55, 62)
            border = (90, 90, 100)
            text_color = (130, 130, 140)

        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, width=2, border_radius=8)
        text_surf = self.font.render(self.label, True, text_color)
        tx = self.rect.centerx - text_surf.get_width() // 2
        ty = self.rect.centery - text_surf.get_height() // 2
        surface.blit(text_surf, (tx, ty))
