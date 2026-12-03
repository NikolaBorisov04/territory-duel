"""Igrači i njihove vrste."""

from enum import Enum, IntEnum


class Owner(IntEnum):
    """Vlasnik polja. Vrednosti su iste kao u JSON formatu za čuvanje stanja."""

    NEUTRAL = 0
    PLAYER1 = 1
    PLAYER2 = 2

    @property
    def opponent(self) -> "Owner":
        if self is Owner.PLAYER1:
            return Owner.PLAYER2
        if self is Owner.PLAYER2:
            return Owner.PLAYER1
        raise ValueError("Neutralno polje nema protivnika.")

    @property
    def label(self) -> str:
        return {Owner.NEUTRAL: "neutralno", Owner.PLAYER1: "P1", Owner.PLAYER2: "P2"}[self]


class PlayerType(Enum):
    HUMAN = "čovek"
    COMPUTER = "računar"
