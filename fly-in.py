#!/usr/bin/env python3

import sys

import manim

from map import Zone, Hub, Map
from simulation import Simulation
import color_util
from animation import FlyInAnimation


def parse_metadata(s: str) -> dict[str, str]:
    if not s.startswith("[") or not s.endswith("]"):
        raise Exception(f"malformed metadata: {s}")
    s = s.strip("[]")
    return dict(pair.split("=", 1) for pair in s.split())


def parse_hub(s: str) -> Hub:
    parts = s.split(" ", 3)
    name = parts[0]
    x = int(parts[1])
    y = int(parts[2])
    metadata = parse_metadata(parts[3]) if len(parts) > 3 else {}
    zone = Zone(metadata.get("zone", "normal"))
    color = color_util.resolve_color(metadata.get("color", None))
    max_drones = int(metadata.get("max_drones", "1"))
    return Hub(name, x, y, zone, color, max_drones)


def parse_connection(s: str) -> tuple[str, str, int]:
    parts = s.split(" ", 1)
    conn = parts[0]
    metadata = parse_metadata(parts[1]) if len(parts) > 1 else {}
    hub_name1, hub_name2 = conn.split("-", 1)
    capacity = int(metadata.get("capacity", "1"))
    return hub_name1, hub_name2, capacity


def parse_input() -> tuple[Map, int]:
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <map_file>")
        sys.exit(1)

    my_map = Map()
    nb_drones = None

    with open(sys.argv[1], "r") as file:
        for lineno, line in enumerate(file, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                key, value = map(str.strip, line.split(":", 1))
                match key:
                    case "nb_drones":
                        nb_drones = int(value)
                    case "start_hub":
                        hub = parse_hub(value)
                        my_map.hubs.append(hub)
                        my_map.start_hub = hub
                    case "end_hub":
                        hub = parse_hub(value)
                        my_map.hubs.append(hub)
                        my_map.end_hub = hub
                    case "hub":
                        my_map.hubs.append(parse_hub(value))
                    case "connection":
                        my_map.add_connection(*parse_connection(value))
                    case _:
                        raise Exception(f"dunno {value}")
            except Exception as e:
                print(f"error parsing line {lineno}: {e}")

    if nb_drones is None:
        raise Exception("missing required field: nb_drones")
    for field in ["start_hub", "end_hub"]:
        if not hasattr(my_map, field):
            raise Exception(f"missing required field: {field}")

    return my_map, nb_drones


if __name__ == "__main__":
    try:
        sim = Simulation(*parse_input())

        min_x = min(h.x for h in sim.map.hubs)
        max_x = max(h.x for h in sim.map.hubs)
        min_y = min(h.y for h in sim.map.hubs)
        max_y = max(h.y for h in sim.map.hubs)

        frame_width = (max_x - min_x) + 1
        frame_height = (max_y - min_y) + 1

        pixel_width = round(200 * frame_width)
        pixel_height = round(200 * frame_height)

        with manim.tempconfig(
            {
                # "verbosity": "ERROR",
                # "progress_bar": "none",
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
            scene = FlyInAnimation(sim)
            scene.render()

    except Exception as e:
        print(e)
