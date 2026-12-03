import tkinter as tk
from typing import Callable

from territory_duel.core.rules import get_legal_moves
from territory_duel.models.game_state import GameState
from territory_duel.ui import theme
from territory_duel.ui.drawing import draw_rounded_rect

ColorClickHandler = Callable[[int], None]
_Box = tuple[float, float, float, float]


class PaletteView(tk.Canvas):
    def __init__(self, master: tk.Misc, on_color_clicked: ColorClickHandler, **options) -> None:
        super().__init__(
            master,
            height=theme.PALETTE_HEIGHT,
            highlightthickness=0,
            bg=theme.WINDOW_BACKGROUND,
            **options,
        )
        self._on_color_clicked = on_color_clicked
        self._state: GameState | None = None
        self._swatch_boxes: list[_Box] = []
        self.bind("<Configure>", lambda _event: self._redraw())
        self.bind("<Button-1>", self._handle_click)

    def render(self, state: GameState) -> None:
        self._state = state
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        self._swatch_boxes = []
        state = self._state
        if state is None:
            return

        available = self.winfo_width() - 2 * theme.PALETTE_MARGIN
        count = state.color_count
        swatch_width = min(
            theme.PALETTE_MAX_SWATCH_WIDTH,
            (available - (count - 1) * theme.PALETTE_GAP) / count,
        )
        if swatch_width <= 0:
            return
        total_width = count * swatch_width + (count - 1) * theme.PALETTE_GAP
        x = (self.winfo_width() - total_width) / 2
        top, bottom = 15, theme.PALETTE_HEIGHT - 15
        legal = set(get_legal_moves(state))

        for color_id, color_hex in enumerate(state.palette):
            box = (x, top, x + swatch_width, bottom)
            self._swatch_boxes.append(box)
            draw_rounded_rect(self, *box, radius=8, fill=color_hex, outline="")
            if color_id not in legal:
                self._draw_blocked_mark(*box)
            x += swatch_width + theme.PALETTE_GAP

    def _draw_blocked_mark(self, x1: float, y1: float, x2: float, y2: float) -> None:
        center_x, center_y = (x1 + x2) / 2, (y1 + y2) / 2
        half = min(x2 - x1, y2 - y1) * 0.22
        for sign in (1, -1):
            self.create_line(
                center_x - half, center_y - sign * half,
                center_x + half, center_y + sign * half,
                fill=theme.BLOCKED_MARK_COLOR, width=2,
            )

    def _handle_click(self, event: tk.Event) -> None:
        for color_id, (x1, y1, x2, y2) in enumerate(self._swatch_boxes):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self._on_color_clicked(color_id)
                return
