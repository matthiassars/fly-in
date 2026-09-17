#!/usr/bin/env python3

import sys
import pathlib

import manim

from config import Config
from simulation import Simulation
from animation import Animation

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <map_file>")
        sys.exit(1)

    try:
        with open(sys.argv[1], "r") as file:
            config = Config(file)

        map = config.map
        sim = Simulation(map)

        with manim.tempconfig(
            {
                # "verbosity": "ERROR",
                # "progress_bar": "none",
                "frame_width": map.width,
                "frame_height": map.height,
                "pixel_width": 200 * map.width,
                "pixel_height": 200 * map.height,
                "media_dir": "./media",
                "video_dir": "./media",
                "output_file": pathlib.Path(sys.argv[1]).stem + ".mp4",
                "custom_folders": True,
            }
        ):
            scene = Animation(sim)
            scene.render()

        sim.print()

    except Exception as e:
        print(e)
