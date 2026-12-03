import tkinter as tk

from territory_duel.models.game_state import GameState, start_position
from territory_duel.models.owner import Owner
from territory_duel.ui import theme
from territory_duel.ui.drawing import draw_rounded_rect

_MIN_LABEL_FONT_SIZE = 7


class BoardView(tk.Canvas):
    def __init__(self, master: tk.Misc, **options) -> None:
        super().__init__(
            master, highlightthickness=0, bg=theme.WINDOW_BACKGROUND, **options
        )
        self._state: GameState | None = None
        self.bind("<Configure>", lambda _event: self._redraw())

    def render(self, state: GameState) -> None:
        self._state = state
        self._redraw()

    def _redraw(self) -> None:
        self.delete("all")
        state = self._state
        if state is None:
            return

        side = min(self.winfo_width(), self.winfo_height()) - 2 * theme.BOARD_MARGIN
        if side <= 0:
            return
        cell_size = side / state.size
        origin_x = (self.winfo_width() - side) / 2
        origin_y = (self.winfo_height() - side) / 2

        draw_rounded_rect(
            self,
            origin_x - 6, origin_y - 6, origin_x + side + 6, origin_y + side + 6,
            radius=10, fill=theme.BOARD_BACKGROUND, outline="",
        )
        for row, col in state.positions():
            self._draw_cell(state, row, col, origin_x, origin_y, cell_size)

    def _draw_cell(
        self,
        state: GameState,
        row: int,
        col: int,
        origin_x: float,
        origin_y: float,
        cell_size: float,
    ) -> None:
        gap = cell_size * theme.CELL_GAP_RATIO
        x1 = origin_x + col * cell_size + gap / 2
        y1 = origin_y + row * cell_size + gap / 2
        x2 = x1 + cell_size - gap
        y2 = y1 + cell_size - gap

        cell = state.cell_at(row, col)
        draw_rounded_rect(
            self, x1, y1, x2, y2,
            radius=cell_size * theme.CELL_RADIUS_RATIO,
            fill=state.palette[cell.color], outline="",
        )
        if cell.owner.is_player:
            is_start = (row, col) == start_position(state.size, cell.owner)
            self._draw_owner_marker((x1 + x2) / 2, (y1 + y2) / 2, cell_size, cell.owner, is_start)

    def _draw_owner_marker(
        self, center_x: float, center_y: float, cell_size: float, owner: Owner, is_start: bool
    ) -> None:
        fill = theme.PLAYER_1_MARKER if owner is Owner.PLAYER_1 else theme.PLAYER_2_MARKER
        text_color = theme.PLAYER_2_MARKER if owner is Owner.PLAYER_1 else theme.PLAYER_1_MARKER
        radius = cell_size * (0.30 if is_start else 0.12)
        self.create_oval(
            center_x - radius, center_y - radius, center_x + radius, center_y + radius,
            fill=fill, outline=theme.MARKER_OUTLINE, width=2 if is_start else 1,
        )
        font_size = int(cell_size * 0.22)
        if is_start and font_size >= _MIN_LABEL_FONT_SIZE:
            self.create_text(
                center_x, center_y, text=owner.label, fill=text_color,
                font=(theme.FONT_FAMILY, font_size, "bold"),
            )
