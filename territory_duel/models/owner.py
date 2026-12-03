from enum import IntEnum


class Owner(IntEnum):
    NEUTRAL = 0
    PLAYER_1 = 1
    PLAYER_2 = 2

    @property
    def is_player(self) -> bool:
        return self is not Owner.NEUTRAL

    @property
    def opponent(self) -> "Owner":
        if self is Owner.PLAYER_1:
            return Owner.PLAYER_2
        if self is Owner.PLAYER_2:
            return Owner.PLAYER_1
        raise ValueError("Neutral owner has no opponent")

    @property
    def label(self) -> str:
        return {
            Owner.NEUTRAL: "Neutral",
            Owner.PLAYER_1: "P1",
            Owner.PLAYER_2: "P2",
        }[self]


PLAYERS = (Owner.PLAYER_1, Owner.PLAYER_2)
