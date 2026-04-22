"""In-level screen: 4×4 board, palette drag-drop, road actions modal, stopwatch."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.fonts import ui_font
from src.game.board_model import BoardModel, RoadKind
from src.levels.official import LevelDef, get_level
from src.screens.base import Screen
from src.ui.button import Button
from src.ui.road_action_modal import RoadActionModal
from src.ui.toast import Toast

if TYPE_CHECKING:
    from src.main import Game


class LevelPlayScreen(Screen):
    def __init__(self, game: Game, level: int) -> None:
        super().__init__(game)
        self._level_id = max(1, min(6, level))
        self._level_def: LevelDef = get_level(self._level_id)
        self._model = BoardModel(self._level_def)

        self._font_title = ui_font(32)
        self._font_hud = ui_font(22)
        self._font_small = ui_font(18)
        self._font_btn = ui_font(20)

        self._btn_restart = Button(
            pygame.Rect(0, 0, 140, 44),
            "Restart",
            self._font_btn,
            self._on_restart,
        )
        self._btn_exit = Button(
            pygame.Rect(0, 0, 140, 44),
            "Exit",
            self._font_btn,
            lambda: self.game.goto_level_select(),
        )

        self._layout_key: tuple[int, int] | None = None
        self._board_rect = pygame.Rect(0, 0, 0, 0)
        self._cell: int = 1
        self._palette_straight = pygame.Rect(0, 0, 0, 0)
        self._palette_curve = pygame.Rect(0, 0, 0, 0)

        self._time0_ms = pygame.time.get_ticks()
        self._palette_drag: RoadKind | None = None
        self._drag_mouse: tuple[int, int] = (0, 0)
        self._road_modal: RoadActionModal | None = None
        self._toast: Toast | None = None

    def on_enter(self) -> None:
        self._model = BoardModel(self._level_def)
        self._time0_ms = pygame.time.get_ticks()
        self._palette_drag = None
        self._road_modal = None
        self._toast = None

    def _on_restart(self) -> None:
        self._model.clear_player_tiles()
        self._model.reset_delete_counter()
        self._time0_ms = pygame.time.get_ticks()
        self._road_modal = None
        self._palette_drag = None
        self._toast = None

    def _rebuild_layout(self, w: int, h: int) -> None:
        margin = 16
        top_h = 52
        bottom_h = 56
        side_w = 168

        inner_h = h - top_h - bottom_h - margin
        inner_w = w - margin * 2 - side_w - 12
        board_side = max(120, min(inner_w, inner_h))
        self._board_rect = pygame.Rect(margin, top_h + (inner_h - board_side) // 2, board_side, board_side)
        self._cell = max(1, self._board_rect.w // self._level_def.size)

        px = self._board_rect.right + 20
        py = self._board_rect.top + 8
        pw, ph = side_w - 24, 100
        self._palette_straight = pygame.Rect(px, py, pw, ph)
        self._palette_curve = pygame.Rect(px, py + ph + 16, pw, ph)

        bx = w // 2 - 140 - 10
        by = h - bottom_h + 4
        self._btn_restart.rect = pygame.Rect(bx, by, 140, 44)
        self._btn_exit.rect = pygame.Rect(bx + 140 + 20, by, 140, 44)

    def _ensure_layout(self, w: int, h: int) -> None:
        key = (w, h)
        if self._layout_key != key:
            self._rebuild_layout(w, h)
            self._layout_key = key

    def _cell_at_pixel(self, mx: int, my: int) -> tuple[int, int] | None:
        if not self._board_rect.collidepoint(mx, my):
            return None
        c = (mx - self._board_rect.x) // self._cell
        r = (my - self._board_rect.y) // self._cell
        if 0 <= r < self._level_def.size and 0 <= c < self._level_def.size:
            return (r, c)
        return None

    def _cell_rect(self, r: int, c: int) -> pygame.Rect:
        x = self._board_rect.x + c * self._cell
        y = self._board_rect.y + r * self._cell
        return pygame.Rect(x, y, self._cell, self._cell)

    def _open_road_modal(self, r: int, c: int) -> None:
        w, h = self.game.screen.get_size()

        def do_rotate() -> None:
            self._model.rotate_at(r, c)
            self._road_modal = None

        def do_delete() -> None:
            self._model.remove(r, c)
            self._road_modal = None

        def do_cancel() -> None:
            self._road_modal = None

        self._road_modal = RoadActionModal(
            (w, h),
            self._font_btn,
            do_rotate,
            do_delete,
            do_cancel,
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        w, h = self.game.screen.get_size()
        self._ensure_layout(w, h)

        if self._road_modal is not None:
            self._road_modal.handle_event(event)
            return

        if self._btn_restart.handle_event(event):
            return
        if self._btn_exit.handle_event(event):
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self._palette_straight.collidepoint(mx, my):
                self._palette_drag = RoadKind.STRAIGHT
                self._drag_mouse = (mx, my)
                return
            if self._palette_curve.collidepoint(mx, my):
                self._palette_drag = RoadKind.CURVE
                self._drag_mouse = (mx, my)
                return
            cell = self._cell_at_pixel(mx, my)
            if cell is not None and self._model.has_player_road(cell[0], cell[1]):
                self._open_road_modal(cell[0], cell[1])
                return

        if event.type == pygame.MOUSEMOTION and self._palette_drag is not None:
            self._drag_mouse = event.pos

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._palette_drag is not None:
                kind = self._palette_drag
                self._palette_drag = None
                mx, my = event.pos
                cell = self._cell_at_pixel(mx, my)
                if cell is None:
                    return
                r, c = cell
                if self._model.try_place(kind, r, c):
                    return
                self._toast = Toast("Cannot place here", self._font_small, duration=1.8)

    def update(self, dt: float) -> None:
        if self._toast is not None:
            self._toast.update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()
        self._ensure_layout(w, h)

        surface.fill((26, 30, 40))

        title = self._font_title.render(f"Level {self._level_id}", True, (240, 242, 255))
        surface.blit(title, (margin := 16, 12))

        elapsed_s = (pygame.time.get_ticks() - self._time0_ms) / 1000.0
        watch = self._font_hud.render(f"Time: {elapsed_s:.1f}s", True, (200, 210, 230))
        surface.blit(watch, (margin + title.get_width() + 28, 18))

        del_txt = self._font_hud.render(f"Deletes: {self._model.delete_count}", True, (200, 210, 230))
        surface.blit(del_txt, (w - del_txt.get_width() - margin, 18))

        pygame.draw.rect(surface, (18, 20, 28), self._board_rect, border_radius=8)
        pygame.draw.rect(surface, (90, 98, 120), self._board_rect, width=2, border_radius=8)

        for r in range(self._level_def.size):
            for c in range(self._level_def.size):
                rect = self._cell_rect(r, c)
                self._draw_base_cell(surface, rect, r, c)

        for r, c, kind, rot in self._model.iter_tiles():
            rect = self._cell_rect(r, c)
            if kind == RoadKind.STRAIGHT:
                self._draw_straight(surface, rect, rot, (230, 220, 90))
            else:
                self._draw_curve(surface, rect, rot, (230, 180, 90))

        self._draw_palette(surface)
        if self._palette_drag is not None:
            self._draw_drag_ghost(surface, self._palette_drag, self._drag_mouse)

        self._btn_restart.draw(surface)
        self._btn_exit.draw(surface)

        if self._toast is not None:
            self._toast.draw(surface)
        if self._road_modal is not None:
            self._road_modal.draw(surface)

    def _draw_base_cell(self, surface: pygame.Surface, rect: pygame.Rect, r: int, c: int) -> None:
        inset = 1
        inner = rect.inflate(-inset * 2, -inset * 2)
        if (r, c) == self._level_def.start:
            fill = (40, 120, 70)
        elif (r, c) == self._level_def.end:
            fill = (130, 55, 55)
        elif (r, c) in self._level_def.obstacles:
            fill = (55, 55, 62)
        else:
            fill = (38, 42, 54)
        pygame.draw.rect(surface, fill, inner, border_radius=4)
        pygame.draw.rect(surface, (70, 76, 92), inner, width=1, border_radius=4)

    def _draw_straight(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        rot: int,
        color: tuple[int, int, int],
    ) -> None:
        cx, cy = rect.center
        m = max(6, rect.w // 6)
        if rot % 2 == 0:
            pygame.draw.line(surface, color, (rect.left + m, cy), (rect.right - m, cy), width=5)
        else:
            pygame.draw.line(surface, color, (cx, rect.top + m), (cx, rect.bottom - m), width=5)

    def _draw_curve(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        rot: int,
        color: tuple[int, int, int],
    ) -> None:
        cx, cy = rect.center
        m = max(8, rect.w // 5)
        reach = min(rect.w, rect.h) // 2 - m // 3
        dirs: list[tuple[tuple[int, int], tuple[int, int]]] = [
            ((0, -1), (1, 0)),
            ((1, 0), (0, 1)),
            ((0, 1), (-1, 0)),
            ((-1, 0), (0, -1)),
        ]
        da, db = dirs[rot % 4]

        def end_pt(d: tuple[int, int]) -> tuple[int, int]:
            dx, dy = d
            return int(cx + dx * reach), int(cy + dy * reach)

        p1 = end_pt(da)
        p2 = end_pt(db)
        pygame.draw.line(surface, color, (cx, cy), p1, width=5)
        pygame.draw.line(surface, color, (cx, cy), p2, width=5)

    def _draw_palette(self, surface: pygame.Surface) -> None:
        lab = self._font_small.render("Straight", True, (220, 224, 235))
        surface.blit(lab, (self._palette_straight.x, self._palette_straight.y - 22))
        pygame.draw.rect(surface, (44, 50, 64), self._palette_straight, border_radius=8)
        pygame.draw.rect(surface, (110, 118, 140), self._palette_straight, width=2, border_radius=8)
        sr = self._palette_straight.inflate(-24, -24)
        self._draw_straight(surface, sr, 0, (230, 220, 90))

        lab2 = self._font_small.render("Curve", True, (220, 224, 235))
        surface.blit(lab2, (self._palette_curve.x, self._palette_curve.y - 22))
        pygame.draw.rect(surface, (44, 50, 64), self._palette_curve, border_radius=8)
        pygame.draw.rect(surface, (110, 118, 140), self._palette_curve, width=2, border_radius=8)
        cr = self._palette_curve.inflate(-24, -24)
        self._draw_curve(surface, cr, 0, (230, 180, 90))

    def _draw_drag_ghost(self, surface: pygame.Surface, kind: RoadKind, pos: tuple[int, int]) -> None:
        mx, my = pos
        s = max(36, self._cell // 2)
        g = pygame.Surface((s, s), pygame.SRCALPHA)
        g.fill((0, 0, 0, 0))
        inner = pygame.Rect(0, 0, s, s)
        if kind == RoadKind.STRAIGHT:
            self._draw_straight(g, inner, 0, (230, 220, 90))
        else:
            self._draw_curve(g, inner, 0, (230, 180, 90))
        g.set_alpha(160)
        r = g.get_rect(center=(mx, my))
        surface.blit(g, r.topleft)
