#!/usr/bin/env python3

from sys import stderr
from argparse import ArgumentParser
from pathlib import Path
from warnings import filterwarnings


from .config import Config
from .map import Map
from .simulation import Simulation, Moves


def render_video(map: Map, moves: Moves, map_path: str) -> None:

    import manim
    from rich.console import Console
    from rich.logging import RichHandler

    from .animation import Animation

    pixel_width: int = 1280
    pixel_height: int = round(pixel_width * map.height / map.width / 2) * 2
    output_filename = Path(map_path).stem + ".mp4"

    manim.logger.handlers.clear()
    manim.logger.addHandler(RichHandler(console=Console(stderr=True)))

    with manim.tempconfig(
        {
            "verbosity": "ERROR",
            "frame_width": map.width,
            "frame_height": map.height,
            "pixel_width": pixel_width,
            "pixel_height": pixel_height,
            "media_dir": "./media",
            "video_dir": "./media",
            "output_file": output_filename,
            "custom_folders": True,
        }
    ):
        scene = Animation(map, moves)
        scene.render()
        print(
            f"Video file ready at 'media/{output_filename}'.",
            file=stderr,
        )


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
            render_video(map, moves, map_path)

    except Exception as e:
        print(e)
