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


def is_dark(colors: list[str]) -> bool:
    def av(color: str) -> float:
        r, g, b = (int(color[i:i+2], 16) for i in (1, 3, 5))
        return (r + g + b) / 3

    return all(av(color) < 128 for color in colors)
