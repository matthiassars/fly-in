from sys import stderr
from re import sub
from textwrap import fill
import random
from pathlib import Path


import manim
from numpy import clip

from .map import Zone, Hub, Map
from .simulation import Moves

DRONE_R: float = 0.1


class Animation(manim.Scene):
    def __init__(self, map: Map, moves: Moves):
        super().__init__()
        self.map = map
        self.moves = moves

    def construct(self) -> None:
        def hub_size(hub: Hub) -> float:
            if hub == self.map.start_hub or hub == self.map.end_hub:
                return 1
            return 0.75 if hub.max_drones <= 1 else 0.85

        def wrap(text: str, width: int) -> str:
            breakable = (
                r"(?<=[a-zA-Z])(?=[0-9])|(?<=[0-9])(?=[a-zA-Z])|(?<=_)(?=.)"
            )
            return fill(sub(breakable, " ", text), width).replace(" ", "")

        def drone_pos(hub: Hub, drone_id: int):
            d = (hub_size(hub) * 0.5 - DRONE_R) * (1 - 1 / hub.max_drones)
            x = hub.x + random.uniform(-d, d)
            y = hub.y + random.uniform(-d, d)
            return manim.RIGHT * x + manim.UP * y

        def arc_angle(x1: float, y1: float, x2: float, y2: float) -> float:
            angle = clip((x1 - x2) * (y1 + y2), -1.0, 1.0)
            return angle

        self.camera.frame_center = (
            self.map.center_x * manim.RIGHT + self.map.center_y * manim.UP
        )
        # self.camera.shift(
        #     self.map.center_x * manim.RIGHT + self.map.center_y * manim.UP
        # )

        manim.Text.set_default(font_size=36, font="Monospace")

        conn_mobj: list[manim.Mobject] = []
        for c in self.map.connections:
            start = [c.hubs[0].x, c.hubs[0].y, 0]
            end = [c.hubs[1].x, c.hubs[1].y, 0]
            stroke_width = 2 if c.capacity <= 1 else 8
            angle = arc_angle(
                c.hubs[0].x, c.hubs[0].y, c.hubs[1].x, c.hubs[1].y
            )
            if abs(angle) < 1e-6:
                arc = manim.Line(
                    start=start, end=end, stroke_width=stroke_width
                )
            else:
                arc = manim.ArcBetweenPoints(
                    start=start,
                    end=end,
                    stroke_width=stroke_width,
                    angle=angle,
                )
            conn_mobj.append(arc)

        hub_mobj: list[manim.Mobject] = []
        for h in self.map.hubs:
            square_mobj = (
                manim.Square(side_length=hub_size(h), fill_opacity=1)
                .set_sheen_direction(manim.DOWN)
                .set_fill(h.color.hex)
                .set_stroke(
                    ["#ff0000", "#ff7f00"]
                    if h.zone == Zone.RESTRICTED
                    else h.color.hex
                )
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
            )
            label_mobj = (
                manim.Text(wrap(h.name, 12), weight=manim.BOLD)
                .scale(0.2)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
                .set_color("#ffffff" if h.color.is_dark else "#000000")
            )
            hub_mobj.append(manim.VGroup(square_mobj, label_mobj))

        drone_mobj: list[manim.Mobject] = []
        for drone_id in range(self.map.nb_drones):
            pos = drone_pos(self.map.start_hub, drone_id)
            circle_mobj = (
                manim.Circle(radius=DRONE_R, fill_opacity=1)
                .set_color("#7f7f7f")
                .shift(pos)
            )
            label_mobj = (
                manim.Text(f"{drone_id + 1}")
                .scale(0.35)
                .shift(pos)
                .set_color("#000000")
            )
            drone_mobj.append(manim.VGroup(circle_mobj, label_mobj))

        counter = (
            manim.Integer(0, mob_class=manim.Text)
            .scale(0.25)
            .set_color("#ffff7f")
            .shift(
                manim.RIGHT * (self.map.min_x - 0.4)
                + manim.UP * (self.map.max_y + 0.4)
            )
        )

        self.add(*conn_mobj)
        self.add(*hub_mobj)
        self.add(*drone_mobj)

        successions = []
        for drone_id in range(self.map.nb_drones):
            animations = []
            curr_pos = drone_pos(self.map.start_hub, drone_id)
            for tick in range(len(self.moves)):
                if drone_id in self.moves[tick]:
                    hub = self.moves[tick][drone_id]
                    if isinstance(hub, Hub):
                        pos = drone_pos(hub, drone_id)
                        angle = arc_angle(*curr_pos[:2], *pos[:2])
                        animations.append(
                            manim.ApplyMethod(
                                drone_mobj[drone_id].move_to,
                                pos,
                                run_time=(
                                    2 if hub.zone == Zone.RESTRICTED else 1
                                ),
                                path_arc=angle,
                                # rate_func=manim.linear,
                            )
                        )
                        curr_pos = pos
                else:
                    animations.append(manim.Wait(run_time=1))
            successions.append(manim.Succession(*animations))
        # for tick in range(len(self.moves)):
        #     animations = []
        #     for drone_id in self.moves[tick]:
        #         curr_pos = drone_mobj[drone_id].get_center()
        #         pos = drone_pos(self.moves[tick][drone_id], drone_id)
        #         animations.append(
        #             drone_mobj[drone_id]
        #             .animate(path_arc=arc_angle(*curr_pos[:2], *pos[:2]))
        #             .move_to(pos)
        #         )
        #     animations.append(counter.animate.set_value(tick + 1))
        #     if animations:
        #         self.play(*animations, run_time=1)
        self.play(*successions)
        self.wait()

    @classmethod
    def render_video(cls, map: Map, moves: Moves, map_path: str) -> None:
        from rich.console import Console
        from rich.logging import RichHandler

        pixel_width = 1280
        pixel_height = round(pixel_width * map.height / map.width / 2) * 2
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
                "frame_rate": 60,
                "media_dir": "./media",
                "video_dir": "./media",
                "output_file": output_filename,
                "custom_folders": True,
            }
        ):
            cls(map, moves).render()
            print(
                f"Video file ready at 'media/{output_filename}'.", file=stderr
            )
