#!/usr/bin/env python3

import sys
from argparse import ArgumentParser
from warnings import filterwarnings
from pathlib import Path

from .config import Config
from .simulation import Simulation


def main() -> int:
    arg_parser = ArgumentParser(
        prog=__package__,
        description="Find drone routes for the given map file. "
        "See README.md for more details.",
    )
    arg_parser.add_argument("map_file_path", help="path to the map file")
    arg_parser.add_argument(
        "-n",
        "--no-video",
        action="store_true",
        help="disable MP4 video output",
    )
    args = arg_parser.parse_args()
    map_file_path = args.map_file_path

    try:
        with open(map_file_path, "r") as file:
            config = Config(file)

        map = config.map
        sim = Simulation(map)

        sim.states.print_moves()

        if not args.no_video:
            filterwarnings("ignore", message="Couldn't find ffmpeg or avconv")

            from .animation import Animation

            Animation.render_video(
                map, sim.states, Path(map_file_path).stem + ".mp4"
            )

    except Exception as e:
        print(e, file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
