#!/usr/bin/env python3

import argparse
import pathlib
from rich.console import Console
from rich.logging import RichHandler

import manim

from config import Config
from simulation import Simulation
from animation import Animation

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Do something with a file.")
    parser.add_argument("file", help="Path to the input file")
    parser.add_argument(
        "-v", "--video", action="store_true", help="Enable video output"
    )
    args = parser.parse_args()

    # try:
    with open(args.file, "r") as file:
        config = Config(file)

    map = config.map
    sim = Simulation(map)

    sim.moves.print_moves()

    if args.video:
        pixel_width: int = 1280
        pixel_height: int = round(pixel_width * map.height / map.width / 2) * 2

        manim.logger.handlers.clear()
        manim.logger.addHandler(RichHandler(console=Console(stderr=True)))

        with manim.tempconfig(
            {
                "frame_width": map.width,
                "frame_height": map.height,
                "pixel_width": pixel_width,
                "pixel_height": pixel_height,
                "samples": 16,
                "fullscreen": True,
                "media_dir": "./media",
                "video_dir": "./media",
                "output_file": pathlib.Path(args.file).stem + ".mp4",
                "custom_folders": True,
            }
        ):
            scene = Animation(map, sim.moves)
            scene.render()

    # except Exception as e:
    #     print(e)
