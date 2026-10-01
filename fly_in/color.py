import sys

from webcolors import hex_to_rgb, name_to_rgb, rgb_to_hex


class Color:
    """Class for a single color."""

    def __init__(self, name: str) -> None:
        self.rgb: tuple[int, int, int]
        try:
            if name.startswith("#"):
                self.rgb = hex_to_rgb(name)
            else:
                self.rgb = name_to_rgb(name)
        except Exception as e:
            print(f"{e}\nDefaulting to white", file=sys.stderr)
            self.rgb = (0xFF, 0xFF, 0xFF)

    @property
    def hex(self) -> str:
        """Return 3-value RGB hexadecimal color representation."""
        hex: str = rgb_to_hex(self.rgb)
        return hex

    @property
    def is_dark(self) -> bool:
        """Return True if the color is dark."""
        return sum(self.rgb) / 3 < 128

    def str(self, string: str) -> str:
        """Return a colored version of the string `string` using an ANSI
        command."""
        return "\x1b[38;2;{};{};{}m{}\x1b[0m".format(*self.rgb, string)


class Colors:
    """Class for a list of colors for gradients in Manim."""

    start_idx: int = 0

    def __init__(self, name: str) -> None:
        self.colors: list[Color]
        if name == "rainbow":
            self.colors = [
                Color("#ff0000"),
                Color("#ff7f00"),
                Color("#ffff00"),
                Color("#00df00"),
                Color("#0000ff"),
                Color("#7f00ff"),
            ]
        else:
            self.colors = [Color(name)]

    @property
    def hex(self) -> list[str]:
        """Return 3-value RGB hexadecimal color representations."""
        return [color.hex for color in self.colors]

    @property
    def is_dark(self) -> bool:
        """Return True iff all the colors are dark."""
        return all(color.is_dark for color in self.colors)

    def str(self, string: str) -> str:
        """Return a colored version of the string `string` using an ANSI
        command."""
        match len(self.colors):
            case 0:
                return string
            case 1:
                return self.colors[0].str(string)
            case _:
                colored_str = ""
                idx = self.start_idx
                for c in string:
                    idx %= len(self.colors)
                    colored_str += self.colors[idx].str(c)
                    idx += 1
                self.start_idx += 1
                return colored_str
