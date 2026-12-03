"""Struktura podataka za stanje igre i kreiranje početnog stanja."""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterator, NamedTuple, Optional, Sequence

from .constants import (
    DEFAULT_PALETTE,
    DIRECTIONS,
    MAX_BOARD_SIZE,
    MAX_COLORS,
    MIN_BOARD_SIZE,
    MIN_COLORS,
)
from .players import Owner

Position = tuple[int, int]


class Cell(NamedTuple):
    """Jedno polje table: indeks boje u paleti i vlasnik.

    Neizmenjiv je, pa se kopiranje table svodi na kopiranje listi redova.
    Redosled (boja, vlasnik) odgovara formatu [boja, igrač] u JSON-u (faza II).
    """

    color: int
    owner: Owner


@dataclass
class GameState:
    size: int
    palette: tuple[str, ...]
    board: list[list[Cell]]
    current_player: Owner

    @property
    def num_colors(self) -> int:
        return len(self.palette)

    def copy(self) -> "GameState":
        """Kopija stanja - potrebna za generisanje narednih stanja (faze II i III)."""
        return GameState(
            size=self.size,
            palette=self.palette,
            board=[row[:] for row in self.board],
            current_player=self.current_player,
        )

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.size and 0 <= col < self.size

    def neighbors(self, row: int, col: int) -> Iterator[Position]:
        for d_row, d_col in DIRECTIONS:
            n_row, n_col = row + d_row, col + d_col
            if self.in_bounds(n_row, n_col):
                yield n_row, n_col

    def region_positions(self, owner: Owner) -> list[Position]:
        return [
            (r, c)
            for r, row in enumerate(self.board)
            for c, cell in enumerate(row)
            if cell.owner == owner
        ]

    def region_size(self, owner: Owner) -> int:
        return sum(cell.owner == owner for row in self.board for cell in row)

    def region_color(self, owner: Owner) -> Optional[int]:
        """Boja regiona igrača (sva polja regiona imaju istu boju) ili None ako je prazan."""
        for row in self.board:
            for cell in row:
                if cell.owner == owner:
                    return cell.color
        return None


def start_position(owner: Owner, size: int) -> Position:
    """P1 počinje gore-levo, P2 dole-desno."""
    if owner is Owner.PLAYER1:
        return 0, 0
    if owner is Owner.PLAYER2:
        return size - 1, size - 1
    raise ValueError("Neutralno polje nema početnu poziciju.")


def validate_parameters(size: int, num_colors: int) -> None:
    if not MIN_BOARD_SIZE <= size <= MAX_BOARD_SIZE:
        raise ValueError(f"N mora biti između {MIN_BOARD_SIZE} i {MAX_BOARD_SIZE}.")
    if not MIN_COLORS <= num_colors <= MAX_COLORS:
        raise ValueError(f"K mora biti između {MIN_COLORS} i {MAX_COLORS}.")


def create_initial_state(
    size: int,
    num_colors: int,
    first_player: Owner = Owner.PLAYER1,
    palette: Optional[Sequence[str]] = None,
    rng: Optional[random.Random] = None,
) -> GameState:
    """Pravi tablu NxN sa nasumičnim bojama i postavlja početne regione igrača."""
    validate_parameters(size, num_colors)
    if first_player is Owner.NEUTRAL:
        raise ValueError("Prvi na potezu mora biti P1 ili P2.")

    palette = tuple(palette) if palette is not None else DEFAULT_PALETTE[:num_colors]
    if len(palette) != num_colors:
        raise ValueError("Veličina palete mora biti jednaka broju boja K.")

    rng = rng or random.Random()
    board = [
        [Cell(rng.randrange(num_colors), Owner.NEUTRAL) for _ in range(size)]
        for _ in range(size)
    ]
    for owner in (Owner.PLAYER1, Owner.PLAYER2):
        row, col = start_position(owner, size)
        board[row][col] = Cell(board[row][col].color, owner)

    return GameState(size=size, palette=palette, board=board, current_player=first_player)
