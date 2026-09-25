import webcolors


def resolve_color(name: str) -> list[str]:
    if not name:
        return ["#ffffff"]
    if name == "rainbow":
        return [
            "#ff0000",
            "#ff7f00",
            "#ffff00",
            "#00df00",
            "#0000ff",
            "#7f00ff",
        ]
    try:
        if name.startswith("#"):
            return [webcolors.normalize_hex(name)]
        return [webcolors.name_to_hex(name)]
    except ValueError:
        return ["#ffffff"]


def hex_to_rgb(color: str) -> tuple[int, int, int]:
    if color[0] != "#":
        raise ValueError
    try:
        return (int(color[i : i + 2], 16) for i in (1, 3, 5))
    except Exception:
        raise Exception


def is_dark(colors: list[str]) -> bool:
    def av(color: str) -> float:
        r, g, b = hex_to_rgb(color)
        return (r + g + b) / 3

    return all(av(color) < 128 for color in colors)


def colors_str(s: str, colors: list[str]) -> str:
    if len(colors) == 0:
        return s
    if len(colors) == 1:
        r, g, b = hex_to_rgb(colors[0])
        return f"\x1b[38;2;{r};{g};{b}m{s}\x1b[0m"
    colored_str: s = ""
    i: int = 0
    for c in s:
        r, g, b = hex_to_rgb(colors[i])
        colored_str += f"\x1b[38;2;{r};{g};{b}m{c}\x1b[0m"
        i += 1
        i %= len(colors)
    return colored_str
