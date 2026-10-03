from sys import stderr
from re import sub
from textwrap import fill

import manim
from manim import ManimColor, Mobject
import numpy

from .map import Zone, Hub, Connection, Map
from .simulation import States

DRONE_R: float = 0.1
DARK_COLOR = ManimColor("#00002f")
LIGHT_COLOR = ManimColor("#ffffdf")
ZONE_STROKE: dict[Zone, list[ManimColor]] = {
    Zone.RESTRICTED: [
        ManimColor("#bf0000"),
        ManimColor("#ff7f00"),
    ],
    Zone.PRIORITY: [ManimColor("#0000bf"), ManimColor("#007fff")],
    Zone.BLOCKED: [ManimColor("#3f3f3f"), ManimColor("#dfdfdf")],
}


class Animation(manim.Scene):
    """Manim Scene class for the Fly-in animation."""

    def __init__(self, map: Map, states: States):
        super().__init__()
        self.map = map
        self.states = states

    def construct(self) -> None:
        def hub_size(hub: Hub) -> float:
            """Return the size of the square for a hub depending on the
            capacity."""
            if hub == self.map.start_hub or hub == self.map.end_hub:
                return 1
            return 0.75 if hub.max_drones <= 1 else 0.85

        def conn_width(conn: Connection) -> int:
            if conn.capacity < 1:
                return 0
            if conn.capacity == 1:
                return 2
            return 8

        def wrap(text: str, width: int) -> str:
            """Insert line breaks on appropriate places to keep the text block
            with within `width`."""
            breakable = (
                r"(?<=[a-zA-Z])(?=[0-9])|(?<=[0-9])(?=[a-zA-Z])|(?<=_)(?=.)"
            )
            return fill(sub(breakable, " ", text), width).replace(" ", "")

        def drone_pos(hub: Hub) -> manim.typing.Vector3D:
            """Return the position for a drone in a hub with some randomness,
            to avoid full overlapping of drones. The amount of randomness
            depends on the hub's capacity."""
            d = (hub_size(hub) * 0.5 - DRONE_R) * (1 - 1 / hub.max_drones)
            return hub.pos + numpy.append(numpy.random.uniform(-d, d, 2), 0.0)

        def arc_angle(
            p1: manim.typing.Vector3D, p2: manim.typing.Vector3D
        ) -> float:
            """Return an angle for an arc between two points. It depends on the
            distance in the x direction and the average y components."""
            angle: float = numpy.clip(
                (p1[0] - p2[0]) * (p1[1] + p2[1]), -1.0, 1.0
            )
            return angle

        self.camera.frame_center = self.map.center

        manim.Text.set_default(font_size=36, font="Monospace")

        conn_mobj: list[Mobject] = []
        for c in self.map.connections:
            start = c.hubs[0].pos
            end = c.hubs[1].pos
            stroke_width = conn_width(c)
            angle = arc_angle(c.hubs[0].pos, c.hubs[1].pos)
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
            arc.set_color(LIGHT_COLOR)
            conn_mobj.append(arc)

        hub_mobj: list[Mobject] = []
        for h in self.map.hubs:
            square_mobj = (
                manim.Square(side_length=hub_size(h), fill_opacity=1)
                .set_sheen_direction(manim.DOWN)
                .set_fill(h.color)
                .set_stroke(ZONE_STROKE.get(h.zone, h.color))
                .shift(h.pos)
            )
            label_mobj = (
                manim.Text(wrap(h.name, 12), weight=manim.BOLD)
                .scale(0.2)
                .shift(h.pos)
                .set_color(
                    h.color.contrasting(LIGHT_COLOR, DARK_COLOR)
                )  # if h.color.is_dark else "#00002f")
            )
            hub_mobj.append(manim.VGroup(square_mobj, label_mobj))

        drone_mobj: list[Mobject] = []
        for drone_id in range(self.map.nb_drones):
            pos = drone_pos(self.map.start_hub)
            circle_mobj = (
                manim.Circle(radius=DRONE_R, fill_opacity=1)
                .set_color(DARK_COLOR)
                .shift(pos)
            )
            label_mobj = (
                manim.Text(f"{drone_id + 1}")
                .scale(0.35)
                .set_color(LIGHT_COLOR)
                .shift(pos)
            )
            drone_mobj.append(manim.VGroup(circle_mobj, label_mobj))

        self.add(*conn_mobj)
        self.add(*hub_mobj)
        self.add(*drone_mobj)

        successions = []
        for drone_id in range(self.map.nb_drones):
            animations = []
            curr_pos = drone_pos(self.map.start_hub)
            for tick in range(1, len(self.states)):
                if (
                    self.states[tick][drone_id]
                    != self.states[tick - 1][drone_id]
                ):
                    hub = self.states[tick][drone_id]
                    if isinstance(hub, Hub):
                        pos = drone_pos(hub)
                        angle = arc_angle(curr_pos, pos)
                        animations.append(
                            manim.ApplyMethod(
                                drone_mobj[drone_id].move_to,
                                pos,
                                run_time=(
                                    2 if hub.zone == Zone.RESTRICTED else 1
                                ),
                                path_arc=angle,
                            )
                        )
                        curr_pos = pos
                else:
                    animations.append(manim.Wait(run_time=1))
            successions.append(manim.Succession(*animations))

        self.play(*successions)
        self.wait()

    @classmethod
    def render_video(
        cls, map: Map, states: States, output_filename: str
    ) -> None:
        from rich.console import Console
        from rich.logging import RichHandler

        pixel_width = 1280
        pixel_height = round(pixel_width * map.size[1] / map.size[0] / 2) * 2

        manim.logger.handlers.clear()
        manim.logger.addHandler(RichHandler(console=Console(stderr=True)))

        with manim.tempconfig(
            {
                "verbosity": "ERROR",
                "frame_width": map.size[0],
                "frame_height": map.size[1],
                "pixel_width": pixel_width,
                "pixel_height": pixel_height,
                "frame_rate": 60,
                "media_dir": "./video",
                "video_dir": "./video",
                "output_file": output_filename,
                "custom_folders": True,
            }
        ):
            cls(map, states).render()
            print(
                f"Video file ready at 'video/{output_filename}'.", file=stderr
            )
