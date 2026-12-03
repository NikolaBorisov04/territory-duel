from dataclasses import dataclass
from enum import Enum

from territory_duel import config
from territory_duel.models.owner import PLAYERS, Owner


class ControllerType(Enum):
    HUMAN = "Human"
    COMPUTER = "Computer"

    @property
    def label(self) -> str:
        return self.value

    @property
    def opposite(self) -> "ControllerType":
        if self is ControllerType.HUMAN:
            return ControllerType.COMPUTER
        return ControllerType.HUMAN


class GameMode(Enum):
    PLAYER_VS_PLAYER = "Player vs Player"
    PLAYER_VS_COMPUTER = "Player vs Computer"


def validate_board_parameters(board_size: int, color_count: int) -> None:
    if not config.MIN_BOARD_SIZE <= board_size <= config.MAX_BOARD_SIZE:
        raise ValueError(
            f"Board size must be between {config.MIN_BOARD_SIZE} and {config.MAX_BOARD_SIZE}"
        )
    if not config.MIN_COLOR_COUNT <= color_count <= config.MAX_COLOR_COUNT:
        raise ValueError(
            f"Number of colors must be between {config.MIN_COLOR_COUNT} and {config.MAX_COLOR_COUNT}"
        )


@dataclass(frozen=True)
class GameSettings:
    board_size: int
    color_count: int
    first_player: Owner = Owner.PLAYER_1
    first_mover_type: ControllerType = ControllerType.HUMAN
    mode: GameMode = GameMode.PLAYER_VS_COMPUTER

    def __post_init__(self) -> None:
        validate_board_parameters(self.board_size, self.color_count)
        if self.first_player not in PLAYERS:
            raise ValueError("First player must be P1 or P2")

    def controller_for(self, player: Owner) -> ControllerType:
        if self.mode is GameMode.PLAYER_VS_PLAYER:
            return ControllerType.HUMAN
        if player is self.first_player:
            return self.first_mover_type
        return self.first_mover_type.opposite
