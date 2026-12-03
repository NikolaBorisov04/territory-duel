import tkinter as tk
from tkinter import ttk
from typing import Callable

from territory_duel import config
from territory_duel.models.game_settings import ControllerType, GameMode, GameSettings
from territory_duel.models.owner import Owner
from territory_duel.ui import theme

SettingsHandler = Callable[[GameSettings], None]


class SetupScreen(ttk.Frame):
    def __init__(self, master: tk.Misc, on_start: SettingsHandler) -> None:
        super().__init__(master, padding=30)
        self._on_start = on_start

        self._size_var = tk.StringVar(value="10")
        self._colors_var = tk.StringVar(value="8")
        self._mode_var = tk.StringVar(value=GameMode.PLAYER_VS_COMPUTER.name)
        self._first_mover_var = tk.StringVar(value=ControllerType.HUMAN.name)
        self._first_player_var = tk.IntVar(value=int(Owner.PLAYER_1))
        self._error_var = tk.StringVar()

        self._build_layout()

    def _build_layout(self) -> None:
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="Territory Duel", font=theme.TITLE_FONT).grid(
            row=0, column=0, pady=(0, 20)
        )

        form = ttk.Frame(self)
        form.grid(row=1, column=0)
        self._add_spinbox(
            form, 0, f"Board size N ({config.MIN_BOARD_SIZE}-{config.MAX_BOARD_SIZE}):",
            self._size_var, config.MIN_BOARD_SIZE, config.MAX_BOARD_SIZE,
        )
        self._add_spinbox(
            form, 1, f"Number of colors K ({config.MIN_COLOR_COUNT}-{config.MAX_COLOR_COUNT}):",
            self._colors_var, config.MIN_COLOR_COUNT, config.MAX_COLOR_COUNT,
        )
        self._add_radio_group(
            form, 2, "Game mode:", self._mode_var,
            [(mode.value, mode.name) for mode in GameMode],
            command=self._update_first_mover_state,
        )
        self._first_mover_buttons = self._add_radio_group(
            form, 3, "Who moves first:", self._first_mover_var,
            [(ControllerType.HUMAN.label, ControllerType.HUMAN.name),
             (ControllerType.COMPUTER.label, ControllerType.COMPUTER.name)],
        )
        self._add_radio_group(
            form, 4, "First player:", self._first_player_var,
            [("P1 (black, top-left)", int(Owner.PLAYER_1)),
             ("P2 (white, bottom-right)", int(Owner.PLAYER_2))],
        )

        self._update_first_mover_state()
        ttk.Label(self, textvariable=self._error_var, foreground=theme.ERROR_COLOR).grid(
            row=2, column=0, pady=(15, 0)
        )
        ttk.Button(self, text="Start game", command=self._handle_start).grid(
            row=3, column=0, pady=15
        )

    @staticmethod
    def _add_spinbox(
        parent: ttk.Frame, row: int, text: str, variable: tk.StringVar, low: int, high: int
    ) -> None:
        ttk.Label(parent, text=text, font=theme.LABEL_FONT).grid(
            row=row, column=0, sticky="w", pady=8, padx=(0, 15)
        )
        ttk.Spinbox(parent, from_=low, to=high, textvariable=variable, width=6).grid(
            row=row, column=1, sticky="w"
        )

    @staticmethod
    def _add_radio_group(
        parent: ttk.Frame, row: int, text: str, variable: tk.Variable, options: list[tuple],
        command: Callable[[], None] | None = None,
    ) -> list[ttk.Radiobutton]:
        ttk.Label(parent, text=text, font=theme.LABEL_FONT).grid(
            row=row, column=0, sticky="nw", pady=8, padx=(0, 15)
        )
        group = ttk.Frame(parent)
        group.grid(row=row, column=1, sticky="w", pady=4)
        buttons = []
        for label, value in options:
            button = ttk.Radiobutton(
                group, text=label, value=value, variable=variable, command=command
            )
            button.pack(anchor="w")
            buttons.append(button)
        return buttons

    def _update_first_mover_state(self) -> None:
        is_vs_computer = self._mode_var.get() == GameMode.PLAYER_VS_COMPUTER.name
        state = "normal" if is_vs_computer else "disabled"
        for button in self._first_mover_buttons:
            button.configure(state=state)

    def _handle_start(self) -> None:
        try:
            settings = GameSettings(
                board_size=self._parse_int(self._size_var.get(), "Board size"),
                color_count=self._parse_int(self._colors_var.get(), "Number of colors"),
                first_player=Owner(self._first_player_var.get()),
                first_mover_type=ControllerType[self._first_mover_var.get()],
                mode=GameMode[self._mode_var.get()],
            )
        except ValueError as error:
            self._error_var.set(str(error))
            return
        self._error_var.set("")
        self._on_start(settings)

    @staticmethod
    def _parse_int(raw_value: str, field_name: str) -> int:
        try:
            return int(raw_value.strip())
        except ValueError:
            raise ValueError(f"{field_name} must be a whole number") from None
