MIN_BOARD_SIZE = 2
MAX_BOARD_SIZE = 30
MIN_COLOR_COUNT = 2
MAX_COLOR_COUNT = 15

DEFAULT_PALETTE = (
    "#E96F50",  # red
    "#F4CA58",  # yellow
    "#A7D36A",  # green
    "#9671C4",  # purple
    "#F59E4B",  # orange
    "#40B7C6",  # teal
    "#4F7AC7",  # blue
    "#D96BA5",  # pink
    "#6D4C41",  # brown
    "#B0BEC5",  # gray
    "#CDDC39",  # lime
    "#B71C1C",  # dark red
    "#1A237E",  # navy
    "#80CBC4",  # mint
    "#FF8A80",  # salmon
)

assert len(DEFAULT_PALETTE) >= MAX_COLOR_COUNT


def build_palette(color_count: int) -> tuple[str, ...]:
    return DEFAULT_PALETTE[:color_count]
