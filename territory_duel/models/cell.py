from dataclasses import dataclass

from territory_duel.models.owner import Owner


@dataclass(frozen=True, slots=True)
class Cell:
    color: int
    owner: Owner = Owner.NEUTRAL
