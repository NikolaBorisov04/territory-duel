import random
from dataclasses import replace

from territory_duel import config
from territory_duel.models.cell import Cell
from territory_duel.models.game_settings import GameSettings, validate_board_parameters
from territory_duel.models.game_state import GameState, start_position
from territory_duel.models.owner import PLAYERS, Owner


def create_initial_state(
    board_size: int,
    color_count: int,
    first_player: Owner = Owner.PLAYER_1,
    rng: random.Random | None = None,
) -> GameState:
    validate_board_parameters(board_size, color_count)
    rng = rng or random.Random()

    rows = [
        [Cell(color=rng.randrange(color_count)) for _ in range(board_size)]
        for _ in range(board_size)
    ]
    for player in PLAYERS:
        row, col = start_position(board_size, player)
        rows[row][col] = replace(rows[row][col], owner=player)

    board = tuple(tuple(row) for row in rows)
    return GameState(
        board=board,
        palette=config.build_palette(color_count),
        current_player=first_player,
    )


def create_initial_state_from_settings(
    settings: GameSettings, rng: random.Random | None = None
) -> GameState:
    return create_initial_state(
        settings.board_size, settings.color_count, settings.first_player, rng
    )
