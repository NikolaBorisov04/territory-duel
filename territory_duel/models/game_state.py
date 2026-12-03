from dataclasses import dataclass, replace
from typing import Iterator

from territory_duel.models.cell import Cell
from territory_duel.models.owner import Owner

Position = tuple[int, int]
Board = tuple[tuple[Cell, ...], ...]


def start_position(board_size: int, owner: Owner) -> Position:
    if owner is Owner.PLAYER_1:
        return 0, 0
    if owner is Owner.PLAYER_2:
        return board_size - 1, board_size - 1
    raise ValueError("Only players have a start position")


@dataclass(frozen=True)
class GameState:
    board: Board
    palette: tuple[str, ...]
    current_player: Owner

    @property
    def size(self) -> int:
        return len(self.board)

    @property
    def color_count(self) -> int:
        return len(self.palette)

    def cell_at(self, row: int, col: int) -> Cell:
        return self.board[row][col]

    def positions(self) -> Iterator[Position]:
        for row in range(self.size):
            for col in range(self.size):
                yield row, col

    def positions_of(self, owner: Owner) -> list[Position]:
        return [(r, c) for r, c in self.positions() if self.board[r][c].owner is owner]

    def region_color(self, owner: Owner) -> int:
        row, col = start_position(self.size, owner)
        return self.board[row][col].color

    def with_board(self, board: Board) -> "GameState":
        return replace(self, board=board)

    def with_current_player(self, player: Owner) -> "GameState":
        return replace(self, current_player=player)
