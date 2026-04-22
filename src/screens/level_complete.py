"""Full-screen level complete (settlement) UI: stats, thresholds, stars, actions."""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.fonts import ui_font
from src.game.settlement_summary import SettlementSummary
from src.screens.base import Screen
from src.ui.button import Button

if TYPE_CHECKING:
    from src.main import Game


def _wrap_lines(font: pygame.font.Font, text: str, max_width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for w in words[1:]:
        trial = f"{current} {w}"
        if font.size(trial)[0] <= max_width:
            current = trial
        else:
            lines.append(current)
            current = w
    lines.append(current)
    return lines


class LevelCompleteScreen(Screen):
    def __init__(self, game: Game, summary: SettlementSummary) -> None:
        super().__init__(game)
        self._s = summary
        self._font_title = ui_font(34)
        self._font_stars = ui_font(40)
        self._font_section = ui_font(22)
        self._font_body = ui_font(19)
        self._font_small = ui_font(17)
        self._font_btn = ui_font(20)

        def retry() -> None:
            if self._s.is_official:
                self.game.goto_level_play(self._s.play_level_id)
            else:
                self.game.goto_level_select()

        def nxt() -> None:
            if self._s.is_official and self._s.next_level_enabled:
                self.game.goto_level_play(self._s.play_level_id + 1)

        def back() -> None:
            self.game.goto_level_select()

        bw, bh = 150, 44
        self._btn_retry = Button(pygame.Rect(0, 0, bw, bh), "Retry", self._font_btn, retry)
        self._btn_next = Button(pygame.Rect(0, 0, bw, bh), "Next", self._font_btn, nxt)
        self._btn_return = Button(pygame.Rect(0, 0, bw, bh), "Return", self._font_btn, back)

        self._layout_key: tuple[int, int] | None = None

    def _rebuild_layout(self, w: int, h: int) -> None:
        gap = 12
        total_w = self._btn_retry.rect.w + gap + self._btn_next.rect.w + gap + self._btn_return.rect.w
        x0 = w // 2 - total_w // 2
        yb = h - 56
        self._btn_retry.rect.topleft = (x0, yb)
        self._btn_next.rect.topleft = (x0 + self._btn_retry.rect.w + gap, yb)
        self._btn_return.rect.topleft = (x0 + self._btn_retry.rect.w + gap + self._btn_next.rect.w + gap, yb)

        show_next = self._s.is_official and self._s.play_level_id < 6
        self._btn_next.set_enabled(bool(show_next and self._s.next_level_enabled))

    def _ensure_layout(self, w: int, h: int) -> None:
        key = (w, h)
        if self._layout_key != key:
            self._rebuild_layout(w, h)
            self._layout_key = key

    def on_enter(self) -> None:
        self._layout_key = None

    def handle_event(self, event: pygame.event.Event) -> None:
        w, h = self.game.screen.get_size()
        self._ensure_layout(w, h)
        if self._btn_retry.handle_event(event):
            return
        if self._btn_next.handle_event(event):
            return
        if self._btn_return.handle_event(event):
            return

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()
        self._ensure_layout(w, h)

        surface.fill((22, 26, 34))

        margin_x = 36
        max_text_w = w - 2 * margin_x
        y = 28

        title = self._font_title.render("Level Complete", True, (238, 240, 252))
        surface.blit(title, (w // 2 - title.get_width() // 2, y))
        y += title.get_height() + 8

        sub = self._font_body.render(self._s.level_heading, True, (180, 186, 205))
        surface.blit(sub, (w // 2 - sub.get_width() // 2, y))
        y += sub.get_height() + 18

        st = max(0, min(3, self._s.stars))
        star_txt = "★" * st + "☆" * (3 - st)
        star_surf = self._font_stars.render(star_txt, True, (230, 200, 90))
        surface.blit(star_surf, (w // 2 - star_surf.get_width() // 2, y))
        y += star_surf.get_height() + 22

        def section(label: str) -> None:
            nonlocal y
            s = self._font_section.render(label, True, (210, 215, 235))
            surface.blit(s, (margin_x, y))
            y += s.get_height() + 8

        def line(txt: str, color: tuple[int, int, int] = (200, 206, 220)) -> None:
            nonlocal y
            for ln in _wrap_lines(self._font_body, txt, max_text_w):
                surf = self._font_body.render(ln, True, color)
                surface.blit(surf, (margin_x + 6, y))
                y += surf.get_height() + 2
            y += 6

        section("Results")
        line(f"Path length (this run): {self._s.path_cells} cells")
        line(f"BFS shortest path: {self._s.bfs_shortest_cells} cells")
        line(f"Shortest path used: {'Yes' if self._s.is_shortest_path else 'No'}")
        line(f"Time: {self._s.time_seconds:.1f}s")
        line(f"Resets: {self._s.reset_count}")
        line(f"Deletes: {self._s.delete_count}")

        th = self._s.thresholds
        section("Limits (this level)")
        line(
            f"2★ — Time ≤ {th.t2:g}s, Resets ≤ {th.r2}, Deletes ≤ {th.d2}",
        )
        line(
            f"3★ — Time ≤ {th.t3:g}s, Resets ≤ {th.r3}, Deletes ≤ {th.d3} (also needs shortest path)",
        )

        if self._s.stars < 3 and self._s.unmet_messages:
            tier = "★★★" if self._s.stars == 2 else "★★"
            section(f"Not met for {tier}")
            for msg in self._s.unmet_messages:
                for ln in _wrap_lines(self._font_small, f"• {msg}", max_text_w - 12):
                    surf = self._font_small.render(ln, True, (230, 160, 140))
                    surface.blit(surf, (margin_x + 6, y))
                    y += surf.get_height() + 2
                y += 4
        elif self._s.stars >= 3:
            section("Rating")
            line("3★ — all tier targets satisfied.", (160, 210, 170))

        self._btn_retry.draw(surface)
        self._btn_next.draw(surface)
        self._btn_return.draw(surface)
