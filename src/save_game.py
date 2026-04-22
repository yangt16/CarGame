"""Player progress file (written from Level Select Save in a later milestone)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import PROGRESS_PATH, SAVE_DIR

EXPECTED_VERSION = 1


def _ensure_save_dir() -> None:
    SAVE_DIR.mkdir(parents=True, exist_ok=True)


def has_valid_save(path: Path | None = None) -> bool:
    p = path or PROGRESS_PATH
    if not p.is_file():
        return False
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(data, dict):
        return False
    if data.get("version") != EXPECTED_VERSION:
        return False
    official = data.get("official")
    if not isinstance(official, dict):
        return False
    return True


def load_save(path: Path | None = None) -> dict[str, Any] | None:
    p = path or PROGRESS_PATH
    if not has_valid_save(p):
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def clear_save(path: Path | None = None) -> None:
    p = path or PROGRESS_PATH
    try:
        p.unlink()
    except OSError:
        pass


def write_placeholder_save(path: Path | None = None) -> None:
    """For manual testing: a minimal valid save file."""
    _ensure_save_dir()
    p = path or PROGRESS_PATH
    payload = {
        "version": EXPECTED_VERSION,
        "official": {
            "max_unlocked_level": 1,
            "best_stars": {},
        },
    }
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")
