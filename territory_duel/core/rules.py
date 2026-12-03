from territory_duel.core.board_geometry import neighbors
from territory_duel.models.game_state import GameState
from territory_duel.models.owner import PLAYERS, Owner


def get_legal_moves(state: GameState, player: Owner | None = None) -> list[int]:
    player = player or state.current_player
    opponent = player.opponent
    size = state.size

    legal_colors: set[int] = set()
    regions_touch = False
    for row, col in state.positions_of(player):
        for n_row, n_col in neighbors(size, row, col):
            neighbor = state.cell_at(n_row, n_col)
            if neighbor.owner is Owner.NEUTRAL:
                legal_colors.add(neighbor.color)
            elif neighbor.owner is opponent:
                regions_touch = True

    if regions_touch:
        legal_colors.add(state.region_color(opponent))
    return sorted(legal_colors)


def is_legal_move(state: GameState, color: int, player: Owner | None = None) -> bool:
    return color in get_legal_moves(state, player)


def is_game_over(state: GameState) -> bool:
    return get_winner(state) is not None


def get_winner(state: GameState) -> Owner | None:
    for player in PLAYERS:
        if not state.positions_of(player.opponent):
            return player
    return None
