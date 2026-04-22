"""Data and rules for the level-complete (settlement) screen.

Star rules match `项目需求文档` §3.4. Threshold values are placeholders until
appendix 11.4 is filled; official levels can later override per `LevelDef`.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StarThresholds:
    """2★ / 3★ limits: time (seconds), resets, deletes."""

    t2: float
    t3: float
    r2: int
    r3: int
    d2: int
    d3: int


@dataclass(frozen=True)
class SettlementSummary:
    """Everything the Level Complete UI needs (English copy only)."""

    level_heading: str
    is_official: bool
    play_level_id: int
    stars: int
    path_cells: int
    bfs_shortest_cells: int
    is_shortest_path: bool
    time_seconds: float
    reset_count: int
    delete_count: int
    thresholds: StarThresholds
    unmet_messages: list[str]
    next_level_enabled: bool


def default_thresholds_official(_level_id: int) -> StarThresholds:
    """Placeholder limits for all official levels until appendix 11.4 is set."""
    return StarThresholds(t2=180.0, t3=90.0, r2=10, r3=3, d2=30, d3=12)


def compute_star_rating(
    path_cells: int,
    bfs_shortest: int,
    time_s: float,
    resets: int,
    deletes: int,
    th: StarThresholds,
) -> tuple[int, bool]:
    """Return (stars 1..3, is_shortest_path)."""
    # Successful clear implies a positive-length path; BFS shortest must match for "shortest".
    is_shortest = bfs_shortest > 0 and path_cells == bfs_shortest
    if not is_shortest:
        return 1, False
    if time_s <= th.t3 and resets <= th.r3 and deletes <= th.d3:
        return 3, True
    if time_s <= th.t2 and resets <= th.r2 and deletes <= th.d2:
        return 2, True
    return 1, True


def unmet_higher_tier_messages(
    stars: int,
    is_shortest: bool,
    path_cells: int,
    bfs_shortest: int,
    time_s: float,
    resets: int,
    deletes: int,
    th: StarThresholds,
) -> list[str]:
    """Why the player did not reach the next star tier (itemized, English)."""
    out: list[str] = []
    if stars >= 3:
        return out
    if stars == 2:
        if time_s > th.t3:
            out.append(f"Time {time_s:.1f}s exceeds 3★ limit ({th.t3:g}s).")
        if resets > th.r3:
            out.append(f"Resets {resets} exceed 3★ limit ({th.r3}).")
        if deletes > th.d3:
            out.append(f"Deletes {deletes} exceed 3★ limit ({th.d3}).")
        return out
    # stars == 1
    if not is_shortest:
        out.append(
            f"Path uses {path_cells} cells; BFS shortest is {bfs_shortest} cells "
            "(2★/3★ require a shortest path)."
        )
        return out
    if time_s > th.t2:
        out.append(f"Time {time_s:.1f}s exceeds 2★ limit ({th.t2:g}s).")
    if resets > th.r2:
        out.append(f"Resets {resets} exceed 2★ limit ({th.r2}).")
    if deletes > th.d2:
        out.append(f"Deletes {deletes} exceed 2★ limit ({th.d2}).")
    return out


def build_settlement_summary(
    *,
    is_official: bool,
    play_level_id: int,
    level_heading: str,
    path_cells: int,
    bfs_shortest_cells: int,
    time_seconds: float,
    reset_count: int,
    delete_count: int,
    thresholds: StarThresholds,
    official_max_unlocked: int,
) -> SettlementSummary:
    stars, is_shortest = compute_star_rating(
        path_cells,
        bfs_shortest_cells,
        time_seconds,
        reset_count,
        delete_count,
        thresholds,
    )
    unmet = unmet_higher_tier_messages(
        stars,
        is_shortest,
        path_cells,
        bfs_shortest_cells,
        time_seconds,
        reset_count,
        delete_count,
        thresholds,
    )
    next_ok = (
        is_official
        and 1 <= play_level_id < 6
        and (play_level_id + 1) <= official_max_unlocked
    )
    return SettlementSummary(
        level_heading=level_heading,
        is_official=is_official,
        play_level_id=max(1, min(6, play_level_id)) if is_official else play_level_id,
        stars=stars,
        path_cells=path_cells,
        bfs_shortest_cells=bfs_shortest_cells,
        is_shortest_path=is_shortest,
        time_seconds=time_seconds,
        reset_count=reset_count,
        delete_count=delete_count,
        thresholds=thresholds,
        unmet_messages=unmet,
        next_level_enabled=next_ok,
    )
