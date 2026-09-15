#!/usr/bin/env python3

import sys

import manim

from config import Config
from planner import Planner
from simulation import Simulation
from animation import FlyInAnimation


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <map_file>")
        sys.exit(1)

    try:
        config = Config(sys.argv[1])
        planner = Planner(config.map)
        sim = Simulation(planner)

        min_x = min(h.x for h in config.map.hubs)
        max_x = max(h.x for h in config.map.hubs)
        min_y = min(h.y for h in config.map.hubs)
        max_y = max(h.y for h in config.map.hubs)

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
