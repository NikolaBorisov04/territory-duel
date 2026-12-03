from typing import Iterator

from territory_duel.models.game_state import Position

_DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def neighbors(board_size: int, row: int, col: int) -> Iterator[Position]:
    for d_row, d_col in _DIRECTIONS:
        n_row, n_col = row + d_row, col + d_col
        if 0 <= n_row < board_size and 0 <= n_col < board_size:
            yield n_row, n_col
