#!/usr/bin/env python3

import sys
import pathlib
import logging


import manim
from rich.console import Console
from rich.logging import RichHandler

from config import Config
from simulation import Simulation
from animation import Animation

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"usage: python3 {sys.argv[0]} <map_file>")
        sys.exit(1)

    # try:
    with open(sys.argv[1], "r") as file:
        config = Config(file)

    map = config.map
    sim = Simulation(map)

    sim.moves.print_moves()

    pixel_width: int = 1280
    pixel_height: int = round(pixel_width * map.height / map.width / 2) * 2

    manim.logger.handlers.clear()
    manim.logger.addHandler(RichHandler(console=Console(stderr=True)))

    with manim.tempconfig(
        {
            # "renderer": "opengl",
            # "preview": True,
            # "write_to_movie": False,
            # "verbosity": "ERROR",
            # "progress_bar": "none",
            "frame_width": map.width,
            "frame_height": map.height,
            "pixel_width": pixel_width,
            "pixel_height": pixel_height,
            "samples": 16,
            "fullscreen": True,
            "media_dir": "./media",
            "video_dir": "./media",
            "output_file": pathlib.Path(sys.argv[1]).stem + ".mp4",
            "custom_folders": True,
        }
    ):
        scene = Animation(map, sim.moves)
        scene.render()

    # except Exception as e:
    #     print(e)
