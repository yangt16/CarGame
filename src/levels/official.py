"""Built-in official levels 1–6 (layout only; road logic comes later)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelDef:
    level_id: int
    size: int
    start: tuple[int, int]
    end: tuple[int, int]
    obstacles: frozenset[tuple[int, int]]


def _lvl(
    level_id: int,
    start: tuple[int, int],
    end: tuple[int, int],
    obstacles: set[tuple[int, int]],
    size: int = 4,
) -> LevelDef:
    obs = frozenset(obstacles - {start, end})
    return LevelDef(level_id=level_id, size=size, start=start, end=end, obstacles=obs)


# Six distinct placeholder layouts (tune difficulty later).
OFFICIAL_LEVELS: tuple[LevelDef, ...] = (
    _lvl(1, (0, 0), (3, 3), {(1, 1), (1, 2)}),
    _lvl(2, (0, 3), (3, 0), {(1, 1), (2, 2)}),
    _lvl(3, (3, 1), (0, 2), {(1, 0), (2, 3), (1, 3)}),
    _lvl(4, (1, 0), (2, 3), {(0, 2), (3, 2), (1, 2)}),
    _lvl(5, (0, 1), (3, 2), {(1, 1), (2, 1), (2, 0)}),
    _lvl(6, (2, 0), (1, 3), {(0, 1), (0, 3), (3, 1), (3, 3)}),
)


def get_level(level_id: int) -> LevelDef:
    lid = max(1, min(6, level_id))
    return OFFICIAL_LEVELS[lid - 1]
