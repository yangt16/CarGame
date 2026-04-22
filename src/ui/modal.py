from __future__ import annotations

from collections.abc import Callable

import pygame

from src.ui.button import Button


class ConfirmModal:
    """Dim overlay with message and Cancel / Confirm actions."""

    def __init__(
        self,
        message: str,
        font_message: pygame.font.Font,
        font_button: pygame.font.Font,
        screen_size: tuple[int, int],
        on_cancel: Callable[[], None],
        on_confirm: Callable[[], None],
    ) -> None:
        self.screen_w, self.screen_h = screen_size
        self.font_message = font_message
        self._lines = self._wrap_message(message, self.screen_w - 120)
        self.on_cancel = on_cancel
        self.on_confirm = on_confirm
        bw, bh = 140, 48
        cx = self.screen_w // 2
        bottom = self.screen_h // 2 + 120
        self.btn_cancel = Button(
            pygame.Rect(cx - bw - 24, bottom, bw, bh),
            "Cancel",
            font_button,
            on_cancel,
        )
        self.btn_confirm = Button(
            pygame.Rect(cx + 24, bottom, bw, bh),
            "Confirm",
            font_button,
            on_confirm,
        )

    def _wrap_message(self, text: str, max_width: int) -> list[str]:
        words = text.split()
        if not words:
            return [""]
        lines: list[str] = []
        current = words[0]
        for w in words[1:]:
            test = f"{current} {w}"
            if self.font_message.size(test)[0] <= max_width:
                current = test
            else:
                lines.append(current)
                current = w
        lines.append(current)
        return lines

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.btn_cancel.handle_event(event):
            return True
        if self.btn_confirm.handle_event(event):
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return True
        return False

    def draw(self, surface: pygame.Surface) -> None:
        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        surface.blit(overlay, (0, 0))

        y0 = self.screen_h // 2 - 80
        for i, line in enumerate(self._lines):
            surf = self.font_message.render(line, True, (240, 240, 245))
            x = self.screen_w // 2 - surf.get_width() // 2
            surface.blit(surf, (x, y0 + i * (self.font_message.get_height() + 6)))

        self.btn_cancel.draw(surface)
        self.btn_confirm.draw(surface)
