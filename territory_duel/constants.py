"""Konstante igre: ograničenja parametara i podrazumevana paleta boja."""

MIN_BOARD_SIZE = 2
MAX_BOARD_SIZE = 30

MIN_COLORS = 2
MAX_COLORS = 15

# Prvih 8 boja odgovara bojama sa slajdova, ostale služe za K do 15.
DEFAULT_PALETTE = (
    "#E96F50",  # 0  crvena
    "#F4CA58",  # 1  žuta
    "#A7D36A",  # 2  zelena
    "#9671C4",  # 3  ljubičasta
    "#F59E4C",  # 4  narandžasta
    "#40B7C6",  # 5  tirkizna
    "#4F7AC7",  # 6  plava
    "#D96CA5",  # 7  roze
    "#8D6E63",  # 8  braon
    "#90A4AE",  # 9  siva
    "#B71C1C",  # 10 tamnocrvena
    "#1B5E20",  # 11 tamnozelena
    "#00695C",  # 12 tamna tirkizna
    "#283593",  # 13 tamnoplava
    "#6A1B9A",  # 14 tamnoljubičasta
)

# Susedna polja su samo horizontalna i vertikalna (ne i dijagonalna).
DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))
