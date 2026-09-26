from webcolors import hex_to_rgb, name_to_rgb, rgb_to_hex


class Color:
    def __init__(self, name: str) -> None:
        self.rgb: tuple[int, int, int]
        if name.startswith("#"):
            self.rgb = hex_to_rgb(name)
        elif not name:
            self.__init__("#ffffff")
        else:
            try:
                self.rgb = name_to_rgb(name)
            except ValueError:
                self.__init__("#ffffff")

    @property
    def hex(self) -> str:
        return rgb_to_hex(self.rgb)

    @property
    def is_dark(self) -> bool:
        return sum(self.rgb) / 3 < 128

    def str(self, string: str) -> str:
        return "\x1b[38;2;{};{};{}m{}\x1b[0m".format(*self.rgb, string)


class Colors:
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
        return [color.hex for color in self.colors]

    @property
    def is_dark(self) -> bool:
        return all(color.is_dark for color in self.colors)

    def str(self, string: str) -> str:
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
