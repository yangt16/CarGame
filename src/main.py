"""Entry point: pygame window and screen stack."""

from __future__ import annotations

import sys
from pathlib import Path

# Support `python src/main.py` from repo root
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import pygame

from src.config import FPS, PRACTICE_UNLOCK_ALL_OFFICIAL, WINDOW_HEIGHT, WINDOW_WIDTH
from src.save_game import load_save
from src.screens.base import Screen
from src.game.settlement_summary import SettlementSummary
from src.screens.level_complete import LevelCompleteScreen
from src.screens.level_select import LevelSelectScreen
from src.screens.main_menu import MainMenu
from src.screens.level_play import LevelPlayScreen
from src.screens.placeholders import EditorPlaceholder


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Logical Road Builder")
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        # Official 1–6: session progress (persisted later via save_game)
        self.official_max_unlocked: int = 6 if PRACTICE_UNLOCK_ALL_OFFICIAL else 1
        self.official_best_stars: dict[int, int] = {}
        self.current: Screen = MainMenu(self)
        self.current.on_enter()

    def reset_official_progress(self) -> None:
        self.official_max_unlocked = 6 if PRACTICE_UNLOCK_ALL_OFFICIAL else 1
        self.official_best_stars.clear()

    def apply_official_from_save_file(self) -> None:
        data = load_save()
        if not data:
            return
        off = data.get("official")
        if not isinstance(off, dict):
            return
        try:
            m = int(off.get("max_unlocked_level", 1))
        except (TypeError, ValueError):
            m = 1
        self.official_max_unlocked = max(1, min(6, m))
        if PRACTICE_UNLOCK_ALL_OFFICIAL:
            self.official_max_unlocked = 6
        raw = off.get("best_stars")
        stars: dict[int, int] = {}
        if isinstance(raw, dict):
            for k, v in raw.items():
                try:
                    li = int(k)
                    si = int(v)
                except (TypeError, ValueError):
                    continue
                if 1 <= li <= 6 and 0 <= si <= 3:
                    stars[li] = si
        self.official_best_stars = stars

    def set_screen(self, new_screen: Screen) -> None:
        self.current = new_screen
        new_screen.on_enter()

    def goto_main_menu(self) -> None:
        self.set_screen(MainMenu(self))

    def goto_level_select(self) -> None:
        self.set_screen(LevelSelectScreen(self))

    def goto_level_play(self, level: int) -> None:
        self.set_screen(LevelPlayScreen(self, level))

    def goto_level_complete(self, summary: SettlementSummary) -> None:
        self.set_screen(LevelCompleteScreen(self, summary))

    def goto_editor_placeholder(self) -> None:
        self.set_screen(EditorPlaceholder(self))

    def quit_app(self) -> None:
        self.running = False

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.quit_app()
                    break
                self.current.handle_event(event)
            self.current.update(dt)
            self.current.draw(self.screen)
            pygame.display.flip()
        pygame.quit()


def main() -> None:
    Game().run()


if __name__ == "__main__":
    main()
