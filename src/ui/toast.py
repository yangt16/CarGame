"""Short on-screen message (optional; e.g. future Continue click fallback)."""

from __future__ import annotations

import pygame


class Toast:
    def __init__(self, text: str, font: pygame.font.Font, duration: float = 2.0) -> None:
        self.text = text
        self.font = font
        self.remaining = duration

    def active(self) -> bool:
        return self.remaining > 0

    def update(self, dt: float) -> None:
        if self.remaining > 0:
            self.remaining -= dt

    def draw(self, surface: pygame.Surface) -> None:
        if self.remaining <= 0:
            return
        surf = self.font.render(self.text, True, (30, 30, 35))
        pad = 12
        w, h = surf.get_size()
        box = pygame.Rect(0, 0, w + pad * 2, h + pad * 2)
        box.centerx = surface.get_width() // 2
        box.bottom = surface.get_height() - 32
        pygame.draw.rect(surface, (240, 240, 245), box, border_radius=6)
        pygame.draw.rect(surface, (80, 80, 90), box, width=2, border_radius=6)
        surface.blit(surf, (box.x + pad, box.y + pad))
