from dataclasses import dataclass

from territory_duel.core.rules import get_legal_moves, is_game_over
from territory_duel.models.game_state import GameState


@dataclass(frozen=True)
class MoveValidation:
    is_valid: bool
    message: str


def validate_move(state: GameState, color: int) -> MoveValidation:
    if is_game_over(state):
        return MoveValidation(False, "The game is over")
    if not isinstance(color, int) or not 0 <= color < state.color_count:
        return MoveValidation(False, "Unknown color")
    if color not in get_legal_moves(state):
        return MoveValidation(
            False, f"Color {color + 1} does not conquer any new cell"
        )
    return MoveValidation(True, f"Color {color + 1} is a valid move")
