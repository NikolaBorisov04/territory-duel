"""Grafički interfejs (tkinter): podešavanje partije, tabla i paleta boja na klik."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from territory_duel.colors import BLACK, WHITE, contrast_color, hex_to_rgb, rgb_to_hex
from territory_duel.constants import MAX_BOARD_SIZE, MAX_COLORS, MIN_BOARD_SIZE, MIN_COLORS
from territory_duel.players import Owner, PlayerType
from territory_duel.rules import check_game_end, get_allowed_moves, is_valid_move
from territory_duel.setup import GameSetup, make_setup
from territory_duel.state import create_initial_state, start_position

APP_BG = "#EEF2F7"
OK_COLOR = "#2E7D32"
ERROR_COLOR = "#C62828"
TEXT_COLOR = "#1F3A5F"

BOARD_PIXELS = 600      # približna veličina table u pikselima
MAX_CELL_SIZE = 64
MIN_CELL_SIZE = 14
PALETTE_BOX = 44
PALETTE_GAP = 6
PALETTE_PER_ROW = 8


def _hex(color: tuple[int, int, int]) -> str:
    return rgb_to_hex(color)


class SetupFrame(ttk.Frame):
    """Ekran za unos N, K, moda igre i prvog igrača."""

    def __init__(self, master: tk.Misc, on_start: Callable[[GameSetup], None]) -> None:
        super().__init__(master, padding=24)
        self._on_start = on_start

        self.size_var = tk.IntVar(value=10)
        self.colors_var = tk.IntVar(value=8)
        self.mode_var = tk.StringVar(value="computer")
        self.first_type_var = tk.StringVar(value="human")
        self.first_player_var = tk.IntVar(value=1)

        ttk.Label(self, text="Borba za teritoriju", font=("Helvetica", 20, "bold")).grid(
            row=0, column=0, columnspan=2, pady=(0, 16)
        )
        self._add_spinbox(1, f"Dimenzija table N ({MIN_BOARD_SIZE}-{MAX_BOARD_SIZE}):",
                          self.size_var, MIN_BOARD_SIZE, MAX_BOARD_SIZE)
        self._add_spinbox(2, f"Broj boja K ({MIN_COLORS}-{MAX_COLORS}):",
                          self.colors_var, MIN_COLORS, MAX_COLORS)

        self._add_radios(3, "Mod igre:", self.mode_var,
                         [("Čovek vs računar", "computer"), ("Čovek vs čovek", "human")])
        self.first_type_radios = self._add_radios(
            4, "Ko igra prvi:", self.first_type_var, [("Čovek", "human"), ("Računar", "computer")]
        )
        self._add_radios(5, "Prvi je igrač:", self.first_player_var,
                         [("P1 (gore-levo)", 1), ("P2 (dole-desno)", 2)])

        self.error_label = ttk.Label(self, foreground=ERROR_COLOR)
        self.error_label.grid(row=6, column=0, columnspan=2, pady=(8, 0))
        ttk.Button(self, text="Započni igru", command=self._start).grid(
            row=7, column=0, columnspan=2, pady=(12, 0), ipadx=12, ipady=4
        )

        self.mode_var.trace_add("write", lambda *_: self._update_first_type_state())
        self._update_first_type_state()

    def _add_spinbox(self, row: int, text: str, var: tk.IntVar, low: int, high: int) -> None:
        ttk.Label(self, text=text).grid(row=row, column=0, sticky="w", pady=4, padx=(0, 12))
        ttk.Spinbox(self, from_=low, to=high, textvariable=var, width=6).grid(row=row, column=1, sticky="w")

    def _add_radios(self, row: int, text: str, var: tk.Variable, options: list[tuple[str, object]]):
        ttk.Label(self, text=text).grid(row=row, column=0, sticky="nw", pady=4, padx=(0, 12))
        box = ttk.Frame(self)
        box.grid(row=row, column=1, sticky="w")
        radios = [ttk.Radiobutton(box, text=label, value=value, variable=var) for label, value in options]
        for radio in radios:
            radio.pack(anchor="w")
        return radios

    def _update_first_type_state(self) -> None:
        state = "normal" if self.mode_var.get() == "computer" else "disabled"
        for radio in self.first_type_radios:
            radio.configure(state=state)

    def _start(self) -> None:
        try:
            setup = make_setup(
                size=self.size_var.get(),
                num_colors=self.colors_var.get(),
                versus_computer=self.mode_var.get() == "computer",
                first_type=PlayerType.HUMAN if self.first_type_var.get() == "human" else PlayerType.COMPUTER,
                first_player=Owner(self.first_player_var.get()),
            )
        except (ValueError, tk.TclError) as error:
            self.error_label.configure(text=str(error) if isinstance(error, ValueError) else "Unesite cele brojeve.")
            return
        self._on_start(setup)


class GameFrame(ttk.Frame):
    """Prikaz table, palete boja (klik = potez) i statusa partije."""

    def __init__(self, master: tk.Misc, setup: GameSetup, on_new_game: Callable[[], None]) -> None:
        super().__init__(master, padding=12)
        self.setup = setup
        self.state = create_initial_state(setup.size, setup.num_colors, setup.first_player)
        self.result = check_game_end(self.state)
        self.cell_size = max(MIN_CELL_SIZE, min(MAX_CELL_SIZE, BOARD_PIXELS // setup.size))

        self.turn_label = ttk.Label(self, font=("Helvetica", 15, "bold"), foreground=TEXT_COLOR)
        self.turn_label.pack()
        self.regions_label = ttk.Label(self, foreground=TEXT_COLOR)
        self.regions_label.pack(pady=(0, 8))

        board_px = setup.size * self.cell_size
        self.board_canvas = tk.Canvas(self, width=board_px, height=board_px,
                                      bg=APP_BG, highlightthickness=0)
        self.board_canvas.pack()

        rows = -(-setup.num_colors // PALETTE_PER_ROW)
        per_row = min(setup.num_colors, PALETTE_PER_ROW)
        self.palette_canvas = tk.Canvas(
            self,
            width=per_row * (PALETTE_BOX + PALETTE_GAP),
            height=rows * (PALETTE_BOX + PALETTE_GAP),
            bg=APP_BG, highlightthickness=0,
        )
        self.palette_canvas.pack(pady=(12, 4))

        self.message_label = ttk.Label(self, text="Kliknite na boju da odigrate potez.", wraplength=max(board_px, 360))
        self.message_label.pack(pady=(4, 8))
        ttk.Button(self, text="Nova igra", command=on_new_game).pack()

        self.refresh()

    # ---------- crtanje ----------

    def refresh(self) -> None:
        self._draw_board()
        self._draw_palette()
        self._update_labels()

    def _color_of(self, index: int) -> str:
        return self.state.palette[index]

    def _draw_board(self) -> None:
        canvas, size, cs = self.board_canvas, self.state.size, self.cell_size
        canvas.delete("all")
        for row in range(size):
            for col in range(size):
                cell = self.state.board[row][col]
                x0, y0 = col * cs, row * cs
                canvas.create_rectangle(x0 + 1, y0 + 1, x0 + cs - 1, y0 + cs - 1,
                                        fill=self._color_of(cell.color), outline="")
                if cell.owner != Owner.NEUTRAL:
                    self._draw_marker(x0, y0, cell.owner, (row, col) == start_position(cell.owner, size))

    def _draw_marker(self, x0: int, y0: int, owner: Owner, is_start: bool) -> None:
        """Crna (P1) ili bela (P2) tačkica; na startnom polju krug sa oznakom P1/P2."""
        cs = self.cell_size
        fill, outline, text_color = (
            (_hex(BLACK), _hex(WHITE), _hex(WHITE)) if owner is Owner.PLAYER1
            else (_hex(WHITE), _hex(BLACK), _hex(BLACK))
        )
        cx, cy = x0 + cs / 2, y0 + cs / 2
        if is_start and cs >= 24:
            r = cs * 0.34
            self.board_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill, outline=outline, width=2)
            self.board_canvas.create_text(cx, cy, text=owner.label, fill=text_color,
                                          font=("Helvetica", max(7, int(cs * 0.22)), "bold"))
        else:
            r = cs * 0.17
            self.board_canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=fill, outline=outline)

    def _draw_palette(self) -> None:
        canvas = self.palette_canvas
        canvas.delete("all")
        allowed = set() if self.result.is_over else set(get_allowed_moves(self.state))
        step = PALETTE_BOX + PALETTE_GAP
        for index, color in enumerate(self.state.palette):
            x0, y0 = (index % PALETTE_PER_ROW) * step, (index // PALETTE_PER_ROW) * step
            x1, y1 = x0 + PALETTE_BOX, y0 + PALETTE_BOX
            tag = f"color{index}"
            fg = _hex(contrast_color(hex_to_rgb(color)))
            canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=fg if index in allowed else "",
                                    width=2, tags=tag)
            canvas.create_text((x0 + x1) / 2, (y0 + y1) / 2, text=str(index), fill=fg,
                               font=("Helvetica", 12, "bold"), tags=tag)
            if index not in allowed:  # precrtano polje = boja nije dozvoljena
                canvas.create_line(x0 + 4, y0 + 4, x1 - 4, y1 - 4, fill=fg, width=2, tags=tag)
                canvas.create_line(x0 + 4, y1 - 4, x1 - 4, y0 + 4, fill=fg, width=2, tags=tag)
            canvas.tag_bind(tag, "<Button-1>", lambda _event, i=index: self.on_color_click(i))
            canvas.tag_bind(tag, "<Enter>", lambda _e: canvas.configure(cursor="hand2"))
            canvas.tag_bind(tag, "<Leave>", lambda _e: canvas.configure(cursor=""))

    def _update_labels(self) -> None:
        player = self.state.current_player
        kind = self.setup.player_types[player].value
        if self.result.is_over:
            winner = self.result.winner
            self.turn_label.configure(text="Kraj igre - " + (f"pobednik: {winner.label}" if winner else "nerešeno"))
        else:
            self.turn_label.configure(text=f"Na potezu: {player.label} ({kind})")
        self.regions_label.configure(
            text=f"Region P1 (crne tačkice): {self.state.region_size(Owner.PLAYER1)}   |   "
                 f"Region P2 (bele tačkice): {self.state.region_size(Owner.PLAYER2)}"
        )
        if not self.result.is_over and self.setup.player_types[player] is PlayerType.COMPUTER:
            self._set_message("Računar je na potezu (Min-Max se implementira u fazi III).", TEXT_COLOR)

    def _set_message(self, text: str, color: str) -> None:
        self.message_label.configure(text=text, foreground=color)

    # ---------- unos poteza ----------

    def on_color_click(self, color: int) -> None:
        if self.result.is_over:
            return
        player = self.state.current_player
        if self.setup.player_types[player] is PlayerType.COMPUTER:
            self._set_message("Sačekajte - na potezu je računar.", ERROR_COLOR)
            return
        if not is_valid_move(self.state, color):
            self._set_message(f"Boja {color} nije dozvoljena - ne povećava region niti preuzima protivnika.",
                              ERROR_COLOR)
            return
        self.handle_move(color)

    def handle_move(self, color: int) -> None:
        """Ovde se u fazi II poziva operator promene stanja:

            self.state = apply_move(self.state, color)
            self.result = check_game_end(self.state)
            self.refresh()

        U fazi I potez se samo proverava i prihvata.
        """
        self._set_message(
            f"{self.state.current_player.label} je izabrao boju {color}. Potez je ispravan "
            "(primena poteza se implementira u fazi II).",
            OK_COLOR,
        )


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Borba za teritoriju (Territory Duel)")
        self.configure(bg=APP_BG)
        self.resizable(False, False)
        style = ttk.Style(self)
        for widget in ("TFrame", "TLabel", "TRadiobutton"):
            style.configure(widget, background=APP_BG)
        self._frame: ttk.Frame | None = None
        self.show_setup()

    def _show(self, frame: ttk.Frame) -> None:
        if self._frame is not None:
            self._frame.destroy()
        self._frame = frame
        frame.pack()

    def show_setup(self) -> None:
        self._show(SetupFrame(self, on_start=self.start_game))

    def start_game(self, setup: GameSetup) -> None:
        self._show(GameFrame(self, setup, on_new_game=self.show_setup))


def run() -> None:
    App().mainloop()