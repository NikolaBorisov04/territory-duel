"""Konzolna verzija: faza I - postavka igre, prikaz stanja, unos i provera poteza."""

from territory_duel.display import print_state
from territory_duel.players import PlayerType
from territory_duel.rules import check_game_end
from territory_duel.state import create_initial_state
from territory_duel.ui import read_game_setup, read_move


def main() -> None:
    setup = read_game_setup()
    state = create_initial_state(setup.size, setup.num_colors, setup.first_player)

    print()
    print_state(state)
    print()

    result = check_game_end(state)
    if result.is_over:
        print(f"Kraj igre. Pobednik: {result.winner.label if result.winner else 'nerešeno'}")
        return

    if setup.player_types[state.current_player] is PlayerType.HUMAN:
        move = read_move(state)
        print(f"Potez prihvaćen: boja {move} (primena poteza se implementira u fazi II).")
    else:
        print("Računar je na potezu (Min-Max se implementira u fazi III).")


if __name__ == "__main__":
    main()