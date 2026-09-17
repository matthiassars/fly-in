import re
import textwrap

import manim

from map import Hub
from simulation import Simulation
from color_util import is_dark


class FlyInAnimation(manim.Scene):
    def __init__(self, sim: Simulation):
        super().__init__()
        self.sim: Simulation = sim

    def construct(self) -> None:
        def hub_size(hub: Hub) -> float:
            if self.sim.map.start_hub == hub or self.sim.map.end_hub == hub:
                return 1
            return 0.75 if hub.max_drones <= 1 else 0.85

        def wrap(str: str, width: int) -> str:
            return textwrap.fill(
                re.sub(r"(?<=[a-zA-Z])(?=[0-9])|(?<=_)(?=.)", " ", str), width
            ).replace(" ", "")

        map_obj: list[manim.Mobject] = []
        for h1 in self.sim.map.hubs:
            for c in h1.connections:
                h2 = c.hub
                if h1.id < h2.id:
                    map_obj += manim.Line(
                        start=[h1.x, h1.y, 0],
                        end=[h2.x, h2.y, 0],
                        stroke_width=(4 if c.capacity <= 1 else 8),
                    )
        for h in self.sim.map.hubs:
            map_obj += (
                manim.Square(side_length=hub_size(h), fill_opacity=1)
                .set_sheen_direction(manim.DOWN)
                .set_color(h.color)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
            )
            map_obj += (
                manim.Text(
                    wrap(h.name, 10),
                    font_size=36,
                    font="Monospace",
                    weight=manim.BOLD,
                )
                .scale(0.25)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
                .set_color("#ffffff" if is_dark(h.color) else "#000000")
            )

        # drone_obj = []
        # for d in self.sim.drones:
        #     drone_obj += (
        #         manim.Circle(radius=0.1, fill_opacity=1)
        #         .set_color("#777777")
        #         .shift(manim.RIGHT * d. + manim.UP * d.hub.y)
        #     )
        #     drone_obj += (
        #         manim.Text(str(d.id), font_size=36, font="Monospace")
        #         .scale(0.1)
        #         .shift(manim.RIGHT * d.hub.x + manim.UP * d.hub.y)
        #         .set_color("#000000")
        #     )

        group = manim.VGroup(
            *map_obj,
            # *drone_obj,
        )
        group.move_to(manim.ORIGIN)

        self.add(group)
        self.wait()
