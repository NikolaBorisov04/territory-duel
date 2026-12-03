import tkinter as tk
from tkinter import ttk
from typing import Callable

from territory_duel.core.rules import get_winner
from territory_duel.models.game_settings import GameSettings
from territory_duel.models.game_state import GameState
from territory_duel.ui import theme
from territory_duel.ui.board_view import BoardView
from territory_duel.ui.palette_view import PaletteView


class GameScreen(ttk.Frame):
    def __init__(
        self,
        master: tk.Misc,
        settings: GameSettings,
        on_color_selected: Callable[[int], None],
        on_new_game: Callable[[], None],
    ) -> None:
        super().__init__(master, padding=10)
        self._settings = settings

        self._turn_var = tk.StringVar()
        self._message_var = tk.StringVar()

        ttk.Label(self, textvariable=self._turn_var, font=theme.LABEL_FONT).pack(pady=(0, 6))
        self._board_view = BoardView(self, width=560, height=560)
        self._board_view.pack(fill="both", expand=True)
        self._palette_view = PaletteView(self, on_color_clicked=on_color_selected)
        self._palette_view.pack(fill="x")
        self._message_label = ttk.Label(self, textvariable=self._message_var, font=theme.STATUS_FONT)
        self._message_label.pack(pady=4)
        ttk.Button(self, text="New game", command=on_new_game).pack(pady=(4, 0))

    def show_state(self, state: GameState) -> None:
        self._board_view.render(state)
        self._palette_view.render(state)
        self._turn_var.set(self._describe_turn(state))

    def show_message(self, text: str, is_error: bool = False) -> None:
        color = theme.ERROR_COLOR if is_error else theme.SUCCESS_COLOR
        self._message_label.configure(foreground=color)
        self._message_var.set(text)

    def _describe_turn(self, state: GameState) -> str:
        winner = get_winner(state)
        if winner is not None:
            return f"Game over - winner: {winner.label}"
        player = state.current_player
        controller = self._settings.controller_for(player)
        return f"On turn: {player.label} ({controller.label})"
