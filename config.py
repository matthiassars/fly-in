from map import Zone, Hub, Map
from io import TextIOWrapper

from color_util import resolve_color


class Config:
    def __init__(self, file_path: str) -> None:
        self.map = Map()

        with open(file_path, "r") as file:
            self.parse_file(file)

        if self.map.nb_drones is None:
            raise Exception("missing required field: nb_drones")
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
        color = resolve_color(metadata.get("color", None))
        max_drones = int(metadata.get("max_drones", "1"))
        return Hub(name, x, y, zone, color, max_drones)

    @staticmethod
    def parse_connection(s: str) -> tuple[str, str, int]:
        parts = s.split(" ", 1)
        conn = parts[0]
        metadata = Config.parse_metadata(parts[1]) if len(parts) > 1 else {}
        hub_name1, hub_name2 = conn.split("-", 1)
        capacity = int(metadata.get("capacity", "1"))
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
                self.map.hubs.append(hub)
                self.map.start_hub = hub
            case "end_hub":
                hub = Config.parse_hub(value)
                self.map.hubs.append(hub)
                self.map.end_hub = hub
            case "hub":
                self.map.hubs.append(Config.parse_hub(value))
            case "connection":
                self.map.add_connection(*Config.parse_connection(value))
            case _:
                raise Exception(f"dunno {value}")
