"""Početna podešavanja partije, zajednička za konzolni i grafički interfejs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from territory_duel.players import Owner, PlayerType
from territory_duel.state import validate_parameters


@dataclass(frozen=True)
class GameSetup:
    size: int
    num_colors: int
    first_player: Owner
    player_types: Mapping[Owner, PlayerType]


def make_setup(
    size: int,
    num_colors: int,
    versus_computer: bool,
    first_type: PlayerType,
    first_player: Owner,
) -> GameSetup:
    """Gradi podešavanja partije.

    first_type je vrsta igrača koji igra prvi, a first_player da li je to P1 ili P2.
    U modu čovek vs čovek oba igrača su ljudi.
    """
    validate_parameters(size, num_colors)
    if versus_computer:
        second_type = PlayerType.COMPUTER if first_type is PlayerType.HUMAN else PlayerType.HUMAN
    else:
        first_type = second_type = PlayerType.HUMAN
    player_types = {first_player: first_type, first_player.opponent: second_type}
    return GameSetup(size, num_colors, first_player, player_types)