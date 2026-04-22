"""Official level 1–6 selection: zigzag polyline, stars, unlock state (session + optional save read)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

import pygame

from src.fonts import ui_font
from src.screens.base import Screen
from src.ui.button import Button

if TYPE_CHECKING:
    from src.main import Game

# Polyline order 1→2→3→4→5→6 (snake on 3×2 grid: top row L→R, bottom row R→L)
_LEVEL_GRID: tuple[tuple[float, float], ...] = (
    (0.0, 0.0),
    (0.5, 0.0),
    (1.0, 0.0),
    (1.0, 1.0),
    (0.5, 1.0),
    (0.0, 1.0),
)


@dataclass(frozen=True)
class _NodeLayout:
    cx: int
    cy: int
    radius: int
    level: int
    unlocked: bool


class LevelSelectScreen(Screen):
    def __init__(self, game: Game) -> None:
        super().__init__(game)
        self._font_title = ui_font(40)
        self._font_level = ui_font(26)
        self._font_stars = ui_font(18)
        self._font_btn = ui_font(22)
        self._btn_back = Button(
            pygame.Rect(0, 0, 280, 48),
            "Back to Main Menu",
            self._font_btn,
            lambda: self.game.goto_main_menu(),
        )
        self._layout_cache: tuple[int, int] | None = None
        self._nodes: list[_NodeLayout] = []
        self._line_points: list[tuple[int, int]] = []
        self._content_rect = pygame.Rect(0, 0, 0, 0)

    def _rebuild_layout(self, w: int, h: int) -> None:
        margin_x = max(20, w // 48)
        margin_top = 56
        margin_bottom = 100
        title_h = 44
        self._content_rect = pygame.Rect(
            margin_x,
            margin_top + title_h,
            w - 2 * margin_x,
            h - margin_top - margin_bottom - title_h,
        )

        cw = max(1, self._content_rect.w)
        ch = max(1, self._content_rect.h)

        # Reserve vertical space for star row under the bottom line of nodes
        star_h = max(22, int(self._font_stars.get_height() * 1.2))
        pad = 8

        # Grid spans 1.0 × 1.0 in normalized coords; centers at corners of that box
        usable_h = ch - star_h - 2 * pad
        usable_w = cw - 2 * pad
        if usable_h < 40 or usable_w < 40:
            usable_h = max(40, usable_h)
            usable_w = max(40, usable_w)

        scale = min(usable_w, usable_h)
        ox = self._content_rect.x + pad + (cw - 2 * pad - scale) // 2
        oy = self._content_rect.y + pad + (usable_h - scale) // 2

        radius = max(14, min(28, int(scale * 0.14)))

        points: list[tuple[int, int]] = []
        nodes: list[_NodeLayout] = []
        max_unlocked = self.game.official_max_unlocked
        for i, (nx, ny) in enumerate(_LEVEL_GRID, start=1):
            cx = int(ox + nx * scale)
            cy = int(oy + ny * scale)
            points.append((cx, cy))
            nodes.append(
                _NodeLayout(
                    cx=cx,
                    cy=cy,
                    radius=radius,
                    level=i,
                    unlocked=i <= max_unlocked,
                )
            )

        self._line_points = points
        self._nodes = nodes

        bw, bh = 280, 48
        self._btn_back.rect = pygame.Rect(w // 2 - bw // 2, h - margin_bottom + 8, bw, bh)

    def _ensure_layout(self, w: int, h: int) -> None:
        key = (w, h)
        if self._layout_cache != key:
            self._rebuild_layout(w, h)
            self._layout_cache = key

    @staticmethod
    def _star_line(best: int) -> str:
        best = max(0, min(3, best))
        return "★" * best + "☆" * (3 - best)

    def handle_event(self, event: pygame.event.Event) -> None:
        w, h = self.game.screen.get_size()
        self._ensure_layout(w, h)
        if self._btn_back.handle_event(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for node in self._nodes:
                if not node.unlocked:
                    continue
                dx, dy = mx - node.cx, my - node.cy
                if dx * dx + dy * dy <= node.radius * node.radius:
                    self.game.goto_level_play(node.level)
                    return

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()
        self._ensure_layout(w, h)

        surface.fill((28, 32, 42))

        title = self._font_title.render("Select Level", True, (235, 238, 250))
        surface.blit(title, (w // 2 - title.get_width() // 2, 48))

        line_color = (90, 98, 120)
        if len(self._line_points) >= 2:
            pygame.draw.lines(surface, line_color, False, self._line_points, width=3)

        for node in self._nodes:
            self._draw_node(surface, node)

        self._btn_back.draw(surface)

    def _draw_node(self, surface: pygame.Surface, node: _NodeLayout) -> None:
        r = node.radius

        if node.unlocked:
            border = (200, 210, 230)
            fill = (55, 95, 155)
            num_color = (250, 250, 250)
        else:
            border = (70, 74, 88)
            fill = (48, 52, 64)
            num_color = (120, 124, 138)

        pygame.draw.circle(surface, fill, (node.cx, node.cy), r)
        pygame.draw.circle(surface, border, (node.cx, node.cy), r, width=2)

        label = str(node.level)
        text = self._font_level.render(label, True, num_color)
        surface.blit(
            text,
            (node.cx - text.get_width() // 2, node.cy - text.get_height() // 2),
        )

        best = self.game.official_best_stars.get(node.level, 0)
        star_color = (220, 200, 120) if node.unlocked else (85, 82, 72)
        star_surf = self._font_stars.render(self._star_line(best), True, star_color)
        sx = node.cx - star_surf.get_width() // 2
        sy = node.cy + r + 4
        surface.blit(star_surf, (sx, sy))
