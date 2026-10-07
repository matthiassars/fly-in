import sys
from typing import List

from manim import ManimColor
from manim.utils.color import SVGNAMES, XKCD


class Color(List[ManimColor]):
    """Class for (potentially multiple) colors"""

    _start_idx: int = -1

    def __init__(self, name: str):
        colors: list[ManimColor] = []
        try:
            if name == "rainbow":
                colors = [
                    ManimColor("#ff0000"),
                    ManimColor("#ff7f00"),
                    ManimColor("#ffff00"),
                    ManimColor("#00df00"),
                    ManimColor("#0000ff"),
                    ManimColor("#7f00ff"),
                ]
            elif name.startswith("#"):
                colors = [ManimColor(name)]
            else:
                name_clean = name.upper().replace("_", "").replace(" ", "")
                for module in (SVGNAMES, XKCD):
                    if hasattr(module, name_clean):
                        colors = [ManimColor(getattr(module, name_clean))]
                        break
                else:
                    raise ValueError
        except Exception:
            print(
                f"Invalid color {name!r}. Defaulting to white.",
                file=sys.stderr,
            )
            colors = [ManimColor("#ffffff")]
        super().__init__(colors)

    def contrasting(self, light: ManimColor, dark: ManimColor) -> ManimColor:
        contr = [color.contrasting(light=light, dark=dark) for color in self]
        return dark if contr.count(dark) >= contr.count(light) else light

    def str(self, string: str) -> str:
        """Return a colored version of the string `string` using an ANSI
        command."""

        def color_str(string: str, color: ManimColor) -> str:
            return "\x1b[38;2;{};{};{}m{}\x1b[0m".format(
                *color.to_int_rgb(), string
            )

        match len(self):
            case 0:
                return string
            case 1:
                return color_str(string, self[0])
            case _:
                self._start_idx += 1
                return "".join(
                    color_str(c, self[(self._start_idx + i) % len(self)])
                    for i, c in enumerate(string)
                )
