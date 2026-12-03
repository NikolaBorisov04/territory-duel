"""Pravila igre: dozvoljeni potezi, provera poteza i kraj igre.

Primena poteza (operator promene stanja) dolazi u fazi II u poseban modul.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .players import Owner
from .state import GameState


def get_allowed_moves(state: GameState, player: Optional[Owner] = None) -> list[int]:
    """Vraća sortirane boje kojima igrač osvaja bar jedno polje ili preuzima protivnika.

    Boja je dozvoljena ako:
      * neko neutralno polje te boje graniči sa regionom igrača, ili
      * region igrača dodiruje protivnički region, a boja je trenutna boja protivnika.
    """
    player = state.current_player if player is None else player
    opponent = player.opponent

    colors: set[int] = set()
    touches_opponent = False
    for row, col in state.region_positions(player):
        for n_row, n_col in state.neighbors(row, col):
            neighbor = state.board[n_row][n_col]
            if neighbor.owner == Owner.NEUTRAL:
                colors.add(neighbor.color)
            elif neighbor.owner == opponent:
                touches_opponent = True

    if touches_opponent:
        opponent_color = state.region_color(opponent)
        if opponent_color is not None:
            colors.add(opponent_color)

    return sorted(colors)


def is_valid_move(state: GameState, color: int, player: Optional[Owner] = None) -> bool:
    return color in get_allowed_moves(state, player)


class EndReason(Enum):
    REGION_CAPTURED = "protivnički region je potpuno osvojen"
    NO_MOVES = "igrač na potezu nema dozvoljen potez"


@dataclass(frozen=True)
class GameResult:
    is_over: bool
    winner: Optional[Owner] = None  # None kada je igra gotova => nerešeno
    reason: Optional[EndReason] = None


def check_game_end(state: GameState) -> GameResult:
    """Proverava da li je igra gotova i ko je pobednik."""
    for player in (Owner.PLAYER1, Owner.PLAYER2):
        if state.region_size(player) == 0:
            return GameResult(True, player.opponent, EndReason.REGION_CAPTURED)

    if not get_allowed_moves(state):
        return GameResult(True, _winner_by_region_size(state), EndReason.NO_MOVES)

    return GameResult(False)


def is_game_over(state: GameState) -> bool:
    return check_game_end(state).is_over


def _winner_by_region_size(state: GameState) -> Optional[Owner]:
    size1 = state.region_size(Owner.PLAYER1)
    size2 = state.region_size(Owner.PLAYER2)
    if size1 == size2:
        return None
    return Owner.PLAYER1 if size1 > size2 else Owner.PLAYER2
