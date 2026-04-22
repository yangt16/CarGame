"""Global window, timing, and path constants."""

from pathlib import Path

WINDOW_WIDTH = 960
WINDOW_HEIGHT = 540
FPS = 60

# When True, official levels 1–6 are all unlocked in level select (practice milestone).
PRACTICE_UNLOCK_ALL_OFFICIAL = True

# Repository root (parent of package `src`)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SAVE_DIR = PROJECT_ROOT / "save"
PROGRESS_FILENAME = "progress.json"
PROGRESS_PATH = SAVE_DIR / PROGRESS_FILENAME
