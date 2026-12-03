"""Pomoćne funkcije za boje, zajedničke za konzolni i grafički prikaz."""

RGB = tuple[int, int, int]

BLACK: RGB = (0, 0, 0)
WHITE: RGB = (255, 255, 255)


def hex_to_rgb(color: str) -> RGB:
    color = color.lstrip("#")
    return int(color[0:2], 16), int(color[2:4], 16), int(color[4:6], 16)


def rgb_to_hex(rgb: RGB) -> str:
    return "#{:02X}{:02X}{:02X}".format(*rgb)


def contrast_color(rgb: RGB) -> RGB:
    """Crna ili bela, zavisno od svetline pozadine - radi čitljivosti teksta."""
    r, g, b = rgb
    return BLACK if 0.299 * r + 0.587 * g + 0.114 * b > 150 else WHITE