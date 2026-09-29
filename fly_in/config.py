from io import TextIOWrapper

from .map import Zone, Hub, Map
from .color import Colors


class Config:
    def __init__(self, file: TextIOWrapper) -> None:
        self.map = Map()

        self.parse_file(file)

        if self.map.nb_drones is None:
            raise Exception("missing required field: nb_drones")
        elif self.map.nb_drones < 0:
            raise Exception(
                "nb_drones must be a positive integer,",
                f"got '{self.map.nb_drones}'",
            )
        for field in ["start_hub", "end_hub"]:
            if not hasattr(self.map, field):
                raise Exception(f"missing required field: {field}")

    @staticmethod
    def parse_metadata(s: str) -> dict[str, str]:
        if not s.startswith("[") or not s.endswith("]"):
            raise Exception(f"malformed metadata: {s}")
        s = s.strip("[]")
        return dict(pair.split("=", 1) for pair in s.split())

    @staticmethod
    def parse_hub(s: str) -> Hub:
        parts = s.split(" ", 3)
        name = parts[0]
        x = int(parts[1])
        y = int(parts[2])
        metadata = Config.parse_metadata(parts[3]) if len(parts) > 3 else {}
        zone = Zone(metadata.get("zone", "normal"))
        color = Colors(metadata.get("color", "#ffffff"))
        max_drones = int(metadata.get("max_drones", "1"))
        return Hub(name, x, y, zone, color, max_drones)

    @staticmethod
    def parse_connection(s: str) -> tuple[str, str, int]:
        parts = s.split(" ", 1)
        conn = parts[0]
        metadata = Config.parse_metadata(parts[1]) if len(parts) > 1 else {}
        hub_name1, hub_name2 = conn.split("-", 1)
        capacity = int(metadata.get("max_link_capacity", "1"))
        return hub_name1, hub_name2, capacity

    def parse_file(self, file: TextIOWrapper) -> None:
        for lineno, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                self.parse_line(line)
            except Exception as e:
                print(f"error parsing line {lineno}: {e}")

    def parse_line(self, line: str) -> None:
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
                self.map.hubs.append(Config.parse_hub(value))
            case "connection":
                self.map.add_connection(*Config.parse_connection(value))
            case _:
                raise Exception(f"invalid syntax: {value}")
