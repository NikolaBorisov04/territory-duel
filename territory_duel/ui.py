"""Unos parametara igre i poteza (konzolni interfejs)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, TypeVar

from .constants import MAX_BOARD_SIZE, MAX_COLORS, MIN_BOARD_SIZE, MIN_COLORS
from .players import Owner, PlayerType
from .rules import get_allowed_moves
from .state import GameState

T = TypeVar("T")


@dataclass(frozen=True)
class GameSetup:
    size: int
    num_colors: int
    first_player: Owner
    player_types: Mapping[Owner, PlayerType]


def _read_int(prompt: str, low: int, high: int) -> int:
    while True:
        raw = input(prompt).strip()
        if raw.isdigit() and low <= int(raw) <= high:
            return int(raw)
        print(f"Unesite ceo broj između {low} i {high}.")


def _read_choice(prompt: str, options: Mapping[str, T]) -> T:
    while True:
        raw = input(prompt).strip().lower()
        if raw in options:
            return options[raw]
        print(f"Dozvoljeni unosi: {', '.join(options)}.")


def read_game_setup() -> GameSetup:
    size = _read_int(f"Dimenzija table N ({MIN_BOARD_SIZE}-{MAX_BOARD_SIZE}): ", MIN_BOARD_SIZE, MAX_BOARD_SIZE)
    num_colors = _read_int(f"Broj boja K ({MIN_COLORS}-{MAX_COLORS}): ", MIN_COLORS, MAX_COLORS)

    versus_computer = _read_choice(
        "Mod igre: [1] čovek vs računar, [2] čovek vs čovek: ", {"1": True, "2": False}
    )
    first_type = PlayerType.HUMAN
    if versus_computer:
        first_type = _read_choice(
            "Ko igra prvi? [1] čovek, [2] računar: ",
            {"1": PlayerType.HUMAN, "2": PlayerType.COMPUTER},
        )
    first_player = _read_choice(
        "Koji igrač igra prvi? [1] P1 (gore-levo), [2] P2 (dole-desno): ",
        {"1": Owner.PLAYER1, "2": Owner.PLAYER2},
    )

    if versus_computer:
        second_type = PlayerType.COMPUTER if first_type is PlayerType.HUMAN else PlayerType.HUMAN
    else:
        second_type = PlayerType.HUMAN
    player_types = {first_player: first_type, first_player.opponent: second_type}

    return GameSetup(size, num_colors, first_player, player_types)


def read_move(state: GameState) -> int:
    """Traži od igrača na potezu boju dok se ne unese dozvoljena."""
    allowed = get_allowed_moves(state)
    prompt = f"{state.current_player.label}, izaberite boju {allowed}: "
    while True:
        raw = input(prompt).strip()
        if not raw.isdigit() or int(raw) >= state.num_colors:
            print(f"Unesite indeks boje između 0 i {state.num_colors - 1}.")
        elif int(raw) not in allowed:
            print("Ta boja nije dozvoljena - ne povećava region niti preuzima protivnika.")
        else:
            return int(raw)
