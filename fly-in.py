#!/usr/bin/env python3

import sys

from map import Zone, Hub, Connection, Map

from manim import tempconfig

import color_util
from animation import FlyInAnimation


def parse_metadata(s: str) -> dict[str, str]:
    if not s.startswith("[") or not s.endswith("]"):
        raise Exception(f"malformed metadata: {s}")
    s = s.strip("[]")
    return dict(pair.split("=", 1) for pair in s.split())


def parse_hub(s: str) -> tuple[str, Hub]:
    parts = s.split(" ", 3)
    name = parts[0]
    x = int(parts[1])
    y = int(parts[2])
    metadata = parse_metadata(parts[3]) if len(parts) > 3 else {}
    zone = Zone(metadata.get("zone", "normal"))
    color = color_util.resolve_color(metadata.get("color", None))
    max_drones = int(metadata.get("max_drones", "1"))
    return name, Hub(x, y, zone, color, max_drones)


def parse_connection(s: str) -> Connection:
    parts = s.split(" ", 1)
    conn = parts[0]
    metadata = parse_metadata(parts[1]) if len(parts) > 1 else {}
    hubs = tuple(conn.split("-", 1))
    capacity = int(metadata.get("capacity", "1"))
    return Connection(hubs, capacity)


def parse_input() -> Map:
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <map_file>")
        sys.exit(1)

    my_map = Map()

    with open(sys.argv[1], "r") as file:
        for lineno, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                key, value = map(str.strip, line.split(":", 1))
                match key:
                    case "nb_drones":
                        my_map.nb_drones = int(value)
                    case "start_hub":
                        name, hub = parse_hub(value)
                        my_map.start_hub = name
                        my_map.hubs[name] = hub
                    case "end_hub":
                        name, hub = parse_hub(value)
                        my_map.end_hub = name
                        my_map.hubs[name] = hub
                    case "hub":
                        name, hub = parse_hub(value)
                        my_map.hubs[name] = hub
                    case "connection":
                        my_map.connections.add(parse_connection(value))
                    case _:
                        raise Exception(f"dunno {value}")
            except Exception as e:
                print(f"error parsing line {lineno}: {e}")

    return my_map


if __name__ == "__main__":
    try:
        my_map = parse_input()

        min_x = min(h.x for h in my_map.hubs.values())
        max_x = max(h.x for h in my_map.hubs.values())
        min_y = min(h.y for h in my_map.hubs.values())
        max_y = max(h.y for h in my_map.hubs.values())

        frame_width = (max_x - min_x) + 1
        frame_height = (max_y - min_y) + 1

        pixel_width = round(200 * frame_width)
        pixel_height = round(200 * frame_height)

        with tempconfig(
            {
                "frame_width": frame_width,
                "frame_height": frame_height,
                "pixel_width": pixel_width,
                "pixel_height": pixel_height,
                "media_dir": "./media",
                "video_dir": "./media",
                "output_file": "fly-in",
                "custom_folders": True,
            }
        ):
            scene = FlyInAnimation(my_map)
            scene.render()

    except Exception as e:
        print(e)
