import re
import textwrap
import random

import manim

from map import Hub, Map
from simulation import Simulation
from color_util import is_dark

DRONE_R: float = 0.1


class Animation(manim.Scene):
    def __init__(self, sim: Simulation):
        super().__init__()
        self.sim: Simulation = sim
        self.map: Map = sim.map

    def construct(self) -> None:
        def hub_size(hub: Hub) -> float:
            if self.sim.map.start_hub == hub or self.sim.map.end_hub == hub:
                return 1
            return 0.75 if hub.max_drones <= 1 else 0.85

        def wrap(text: str, width: int) -> str:
            return textwrap.fill(
                re.sub(
                    r"(?<=[a-zA-Z])(?=[0-9])|(?<=[0-9])(?=[a-zA-Z])|(?<=_)(?=.)",
                    " ",
                    text,
                ),
                width,
            ).replace(" ", "")

        def drone_pos(hub: Hub):
            d = hub_size(hub) / 2 - DRONE_R
            x = hub.x + random.uniform(-d, d)
            y = hub.y + random.uniform(-d, d)
            return manim.RIGHT * x + manim.UP * y

        self.camera.frame_center = (
            self.map.center_x * manim.RIGHT + self.map.center_y * manim.UP
        )
        # self.camera.shift(
        #     self.map.center_x * manim.RIGHT + self.map.center_y * manim.UP
        # )

        manim.Text.set_default(font_size=36, font="Monospace")

        map_mobj: list[manim.Mobject] = []

        for h1 in self.sim.map.hubs:
            for c in h1.connections:
                h2 = c.hub
                if h1.id < h2.id:
                    start = [h1.x, h1.y, 0]
                    end = [h2.x, h2.y, 0]
                    stroke_width = 2 if c.capacity <= 1 else 4
                    angle = min(
                        max((h1.x - h2.x) * (h1.y + h2.y) * 2.0, -1.0), 1.0
                    )
                    if abs(angle) < 1e-3:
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
                    map_mobj.append(arc)

        for h in self.sim.map.hubs:
            map_mobj.append(
                manim.Square(side_length=hub_size(h), fill_opacity=1)
                # .set_sheen_direction(manim.DOWN)
                .set_color(h.color)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
            )
            map_mobj.append(
                manim.Text(wrap(h.name, 10), weight=manim.BOLD)
                .scale(0.25)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
                .set_color("#ffffff" if is_dark(h.color) else "#000000")
            )

        drone_mobj: list[manim.Mobject] = []
        for drone_id in reversed(range(self.map.nb_drones)):
            pos = drone_pos(self.sim.map.start_hub)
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
            drone_mobj.append(manim.VGroup([circle_mobj, label_mobj]))

        self.add(*map_mobj)
        self.add(*drone_mobj)

        for moves in self.sim.turns:
            animations = []
            for drone_id in moves:
                animations.append(
                    drone_mobj[drone_id]
                    .animate(path_arc=random.uniform(-1.0, 1.0))
                    .move_to(drone_pos(moves[drone_id]))
                )
            self.play(*animations, run_time=1)

        self.wait()
