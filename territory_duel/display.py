"""Prikaz stanja igre u terminalu (ANSI true-color)."""

from __future__ import annotations

from .players import Owner
from .rules import get_allowed_moves
from .state import GameState, start_position

_RESET = "\033[0m"
_BLACK = (0, 0, 0)
_WHITE = (255, 255, 255)
_CELL_WIDTH = 3


def _hex_to_rgb(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def _contrast_color(rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    r, g, b = rgb
    return _BLACK if 0.299 * r + 0.587 * g + 0.114 * b > 150 else _WHITE


def _paint(text: str, background: tuple[int, int, int], foreground: tuple[int, int, int]) -> str:
    br, bg, bb = background
    fr, fg, fb = foreground
    return f"\033[1m\033[48;2;{br};{bg};{bb}m\033[38;2;{fr};{fg};{fb}m{text}{_RESET}"


def _cell_text(state: GameState, row: int, col: int) -> tuple[str, tuple[int, int, int]]:
    """Tekst polja i boja teksta: oznaka P1/P2 na startu, tačkica za region, indeks boje inače."""
    cell = state.board[row][col]
    if cell.owner == Owner.NEUTRAL:
        text = str(cell.color)
        foreground = _contrast_color(_hex_to_rgb(state.palette[cell.color]))
    else:
        is_start = (row, col) == start_position(cell.owner, state.size)
        text = cell.owner.label if is_start else "●"
        foreground = _BLACK if cell.owner is Owner.PLAYER1 else _WHITE
    return text.center(_CELL_WIDTH), foreground


def render_board(state: GameState) -> str:
    lines = []
    for row in range(state.size):
        cells = []
        for col in range(state.size):
            text, foreground = _cell_text(state, row, col)
            background = _hex_to_rgb(state.palette[state.board[row][col].color])
            cells.append(_paint(text, background, foreground))
        lines.append(" ".join(cells))
    return "\n".join(lines)


def render_palette(state: GameState) -> str:
    """Paleta sa indeksima boja; nedostupne boje (za igrača na potezu) su označene sa ✗."""
    allowed = set(get_allowed_moves(state))
    items = []
    for index, color in enumerate(state.palette):
        rgb = _hex_to_rgb(color)
        text = str(index) if index in allowed else f"{index}✗"
        items.append(_paint(text.center(5), rgb, _contrast_color(rgb)))
    return " ".join(items)


def render_state(state: GameState) -> str:
    header = (
        f"Na potezu: {state.current_player.label} | "
        f"Region P1 (crne tačkice): {state.region_size(Owner.PLAYER1)} | "
        f"Region P2 (bele tačkice): {state.region_size(Owner.PLAYER2)}"
    )
    return f"{header}\n\n{render_board(state)}\n\nBoje (✗ = nedostupna):\n{render_palette(state)}"


def print_state(state: GameState) -> None:
    print(render_state(state))
