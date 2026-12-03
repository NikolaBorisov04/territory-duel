import tkinter as tk
from tkinter import ttk

from territory_duel.core.move_validation import validate_move
from territory_duel.core.state_factory import create_initial_state_from_settings
from territory_duel.models.game_settings import ControllerType, GameSettings
from territory_duel.models.game_state import GameState
from territory_duel.ui import theme
from territory_duel.ui.game_screen import GameScreen
from territory_duel.ui.setup_screen import SetupScreen


class TerritoryDuelApp:
    def __init__(self, root: tk.Tk) -> None:
        self._root = root
        self._root.title("Territory Duel")
        self._root.geometry("720x820")
        self._root.minsize(480, 560)
        self._root.configure(bg=theme.WINDOW_BACKGROUND)

        self._current_screen: ttk.Frame | None = None
        self._settings: GameSettings | None = None
        self._state: GameState | None = None
        self._game_screen: GameScreen | None = None

        self._show_setup_screen()

    def _switch_screen(self, screen: ttk.Frame) -> None:
        if self._current_screen is not None:
            self._current_screen.destroy()
        self._current_screen = screen
        screen.pack(fill="both", expand=True)

    def _show_setup_screen(self) -> None:
        self._game_screen = None
        self._switch_screen(SetupScreen(self._root, on_start=self._start_game))

    def _start_game(self, settings: GameSettings) -> None:
        self._settings = settings
        self._state = create_initial_state_from_settings(settings)
        screen = GameScreen(
            self._root,
            settings,
            on_color_selected=self._handle_color_selected,
            on_new_game=self._show_setup_screen,
        )
        self._game_screen = screen
        self._switch_screen(screen)
        screen.show_state(self._state)

    def _handle_color_selected(self, color_id: int) -> None:
        if self._state is None or self._settings is None or self._game_screen is None:
            return

        controller = self._settings.controller_for(self._state.current_player)
        if controller is not ControllerType.HUMAN:
            self._game_screen.show_message("It is the computer's turn", is_error=True)
            return

        result = validate_move(self._state, color_id)
        self._game_screen.show_message(result.message, is_error=not result.is_valid)

    def run(self) -> None:
        self._root.mainloop()


def run() -> None:
    TerritoryDuelApp(tk.Tk()).run()
