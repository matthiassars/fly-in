#!/usr/bin/env python3

from sys import stderr
from argparse import ArgumentParser
from pathlib import Path
from warnings import filterwarnings


from .config import Config
from .map import Map
from .simulation import Simulation, Moves


if __name__ == "__main__":
    arg_parser = ArgumentParser(
        prog=__package__,
        description="Find drone routes for the given map file. "
        "See README.md for more details.",
    )
    arg_parser.add_argument("map_path", help="path to the map file")
    arg_parser.add_argument(
        "-n",
        "--no-video",
        action="store_true",
        help="disable MP4 video output",
    )
    args = arg_parser.parse_args()
    map_path = args.map_path

    try:
        with open(map_path, "r") as file:
            config = Config(file)

        map = config.map
        moves = Simulation(map).moves

        moves.print_moves()

        if not args.no_video:
            filterwarnings("ignore", message="Couldn't find ffmpeg or avconv")
            from .animation import Animation
            Animation.render_video(map, moves, map_path)

    except Exception as e:
        print(e)
