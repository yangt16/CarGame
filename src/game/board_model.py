"""Player-placed roads on a fixed level layout (start/end/obstacles)."""

from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.levels.official import LevelDef


class RoadKind(str, Enum):
    STRAIGHT = "straight"
    CURVE = "curve"


class BoardModel:
    def __init__(self, level: LevelDef) -> None:
        self.level = level
        self._tiles: dict[tuple[int, int], tuple[RoadKind, int]] = {}
        self.delete_count = 0

    def is_blocked_cell(self, r: int, c: int) -> bool:
        if not (0 <= r < self.level.size and 0 <= c < self.level.size):
            return True
        if (r, c) == self.level.start or (r, c) == self.level.end:
            return True
        if (r, c) in self.level.obstacles:
            return True
        return False

    def is_empty_playable(self, r: int, c: int) -> bool:
        if self.is_blocked_cell(r, c):
            return False
        return (r, c) not in self._tiles

    def has_player_road(self, r: int, c: int) -> bool:
        return (r, c) in self._tiles

    def get_tile(self, r: int, c: int) -> tuple[RoadKind, int] | None:
        return self._tiles.get((r, c))

    def try_place(self, kind: RoadKind, r: int, c: int) -> bool:
        if not self.is_empty_playable(r, c):
            return False
        self._tiles[(r, c)] = (kind, 0)
        return True

    def remove(self, r: int, c: int) -> bool:
        if (r, c) not in self._tiles:
            return False
        del self._tiles[(r, c)]
        self.delete_count += 1
        return True

    def rotate_at(self, r: int, c: int) -> bool:
        t = self._tiles.get((r, c))
        if t is None:
            return False
        kind, rot = t
        self._tiles[(r, c)] = (kind, (rot + 1) % 4)
        return True

    def clear_player_tiles(self) -> None:
        self._tiles.clear()

    def reset_delete_counter(self) -> None:
        self.delete_count = 0

    def iter_tiles(self) -> list[tuple[int, int, RoadKind, int]]:
        out: list[tuple[int, int, RoadKind, int]] = []
        for (r, c), (k, rot) in sorted(self._tiles.items()):
            out.append((r, c, k, rot))
        return out
