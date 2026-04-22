"""English sans-serif fonts for UI."""

import pygame

# Python 3.13 + some pygame builds: SysFont triggers a TypeError inside
# initsysfonts_win32 (registry entries not always str). Fall back to default font.
def ui_font(size: int) -> pygame.font.Font:
    try:
        for name in ("segoe ui", "arial", "helvetica", "sans-serif"):
            font = pygame.font.SysFont(name, size)
            if font.get_height() > 0:
                return font
    except (TypeError, OSError, RuntimeError):
        pass
    return pygame.font.Font(None, size)
