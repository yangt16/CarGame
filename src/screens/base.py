from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from src.main import Game


class Screen(ABC):
    """One full-screen UI state (main menu, level select, etc.)."""

    def __init__(self, game: Game) -> None:
        self.game = game

    def on_enter(self) -> None:
        """Called when this screen becomes active."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        pass
