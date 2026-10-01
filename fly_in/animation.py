from sys import stderr
from re import sub
from textwrap import fill

import manim
import numpy

from .map import Zone, Hub, Connection, Map
from .simulation import Moves

DRONE_R: float = 0.1


class Animation(manim.Scene):
    """Manim Scene class for the Fly-in animation."""

    def __init__(self, map: Map, moves: Moves):
        super().__init__()
        self.map = map
        self.moves = moves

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

        def stroke_color(hub: Hub) -> list[str]:
            """Return colors for the edges of the squares of the hub to
            distinguish the different zone types."""
            match hub.zone:
                case Zone.NORMAL:
                    return hub.color.hex
                case Zone.RESTRICTED:
                    return ["#bf0000", "#ff7f00"]
                case Zone.PRIORITY:
                    return ["#0000bf", "#007fff"]
                case Zone.BLOCKED:
                    return ["#3f3f3f", "#dfdfdf"]

        self.camera.frame_center = self.map.center

        manim.Text.set_default(font_size=36, font="Monospace")

        conn_mobj: list[manim.Mobject] = []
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
            arc.set_color("#ffffdf")
            conn_mobj.append(arc)

        hub_mobj: list[manim.Mobject] = []
        for h in self.map.hubs:
            square_mobj = (
                manim.Square(side_length=hub_size(h), fill_opacity=1)
                .set_sheen_direction(manim.DOWN)
                .set_fill(h.color.hex)
                .set_stroke(stroke_color(h))
                .shift(h.pos)
            )
            label_mobj = (
                manim.Text(wrap(h.name, 12), weight=manim.BOLD)
                .scale(0.2)
                .shift(h.pos)
                .set_color("#ffffdf" if h.color.is_dark else "#00002f")
            )
            hub_mobj.append(manim.VGroup(square_mobj, label_mobj))

        drone_mobj: list[manim.Mobject] = []
        for drone_id in range(self.map.nb_drones):
            pos = drone_pos(self.map.start_hub)
            circle_mobj = (
                manim.Circle(radius=DRONE_R, fill_opacity=1)
                .set_color("#9f9f6f")
                .shift(pos)
            )
            label_mobj = (
                manim.Text(f"{drone_id + 1}")
                .scale(0.35)
                .shift(pos)
                .set_color("#00002f")
            )
            drone_mobj.append(manim.VGroup(circle_mobj, label_mobj))

        self.add(*conn_mobj)
        self.add(*hub_mobj)
        self.add(*drone_mobj)

        successions = []
        for drone_id in range(self.map.nb_drones):
            animations = []
            curr_pos = drone_pos(self.map.start_hub)
            for tick in range(len(self.moves)):
                if drone_id in self.moves[tick]:
                    hub = self.moves[tick][drone_id]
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
        cls, map: Map, moves: Moves, output_filename: str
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
            cls(map, moves).render()
            print(
                f"Video file ready at 'video/{output_filename}'.", file=stderr
            )
