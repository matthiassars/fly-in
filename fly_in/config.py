from io import TextIOWrapper

from .map import Zone, Hub, Map
from .color import Colors


class Config:
    def __init__(self, file: TextIOWrapper) -> None:
        self.map = Map()

        self.parse_file(file)

        for field in ["nb_drones", "start_hub", "end_hub"]:
            if not hasattr(self.map, field):
                raise ValueError(f"missing required field {field}")
        if self.map.nb_drones < 0:
            raise ValueError(
                "nb_drones must be a positive integer, "
                f"got '{self.map.nb_drones}'"
            )

    @staticmethod
    def parse_metadata(
        parts: list[str], idx: int, keys: list[str]
    ) -> dict[str, str]:
        if len(parts) <= idx:
            return {}
        s = parts[idx]
        if not s.startswith("[") or not s.endswith("]"):
            raise ValueError(f"malformed metadata: {s!r}")
        pairs = s[1:-1].split()
        metadata: dict[str, str] = {}
        for pair in pairs:
            if "=" not in pair:
                raise Exception(f'invalid syntax: {pair!r}, missing "="')
            key, value = pair.split("=")
            metadata[key] = value
        for key in metadata.keys():
            if key not in keys:
                raise ValueError(f"invalid key: {key!r}")
        return metadata

    @staticmethod
    def parse_hub(s: str) -> Hub:
        parts = s.split(" ", 3)
        if len(parts) < 3:
            raise ValueError(f"invalid syntax: {s!r}")
        name = parts[0]
        if "-" in name:
            raise ValueError(f"invalid character '-' in hub name: {name!r}")
        x = int(parts[1])
        y = int(parts[2])
        metadata = Config.parse_metadata(
            parts, 3, ["zone", "color", "max_drones"]
        )
        zone = Zone(metadata.get("zone", "normal"))
        color = Colors(metadata.get("color", "#ffffff"))
        max_drones = int(metadata.get("max_drones", "1"))
        return Hub(name, x, y, zone, color, max_drones)

    @staticmethod
    def parse_connection(s: str) -> tuple[str, str, int]:
        parts = s.split(" ", 1)
        conn = parts[0]
        metadata = Config.parse_metadata(parts, 1, ["max_link_capacity"])
        if "-" not in conn:
            raise ValueError(f"invalid syntax for connection: {conn!r}")
        hub_name1, hub_name2 = conn.split("-", 1)
        capacity = int(metadata.get("max_link_capacity", "1"))
        return hub_name1, hub_name2, capacity

    def parse_line(self, line: str) -> None:
        if ":" not in line:
            raise ValueError(f"invalid syntax, missing value {line!r}")
        key, value = map(str.strip, line.split(":", 1))
        match key:
            case "nb_drones":
                self.map.nb_drones = int(value)
            case "start_hub":
                hub = Config.parse_hub(value)
                self.map.add_start_hub(hub)
            case "end_hub":
                hub = Config.parse_hub(value)
                self.map.add_end_hub(hub)
            case "hub":
                self.map.add_hub(Config.parse_hub(value))
            case "connection":
                self.map.add_connection(*Config.parse_connection(value))
            case _:
                raise ValueError(f"invalid syntax: {key!r}")

    def parse_file(self, file: TextIOWrapper) -> None:
        for lineno, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                self.parse_line(line)
            except Exception as e:
                raise ValueError(f"error parsing line {lineno}: {e}")
