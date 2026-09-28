#!/usr/bin/env python3

import sys
import argparse
import pathlib
from rich.console import Console
from rich.logging import RichHandler

import manim

from config import Config
from simulation import Simulation
from animation import Animation

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Find drone routes for the given map file. "
        "See README.md for more details."
    )
    parser.add_argument("file_path", help="path to the map file")
    parser.add_argument(
        "-v", "--video", action="store_true", help="enable MP4 video output"
    )
    args = parser.parse_args()

    try:
        with open(args.file_path, "r") as file:
            config = Config(file)

        map = config.map
        sim = Simulation(map)

        sim.moves.print_moves()

        if args.video:
            pixel_width: int = 1280
            pixel_height: int = (
                round(pixel_width * map.height / map.width / 2) * 2
            )
            output_filename = pathlib.Path(args.file_path).stem + ".mp4"

            manim.logger.handlers.clear()
            manim.logger.addHandler(RichHandler(console=Console(stderr=True)))

            with manim.tempconfig(
                {
                    "verbosity": "ERROR",
                    "frame_width": map.width,
                    "frame_height": map.height,
                    "pixel_width": pixel_width,
                    "pixel_height": pixel_height,
                    "samples": 16,
                    "media_dir": "./media",
                    "video_dir": "./media",
                    "output_file": output_filename,
                    "custom_folders": True,
                }
            ):
                scene = Animation(map, sim.moves)
                scene.render()
                print(
                    f"Video file ready at 'media/{output_filename}.",
                    file=sys.stderr,
                )

    except Exception as e:
        print(e)
