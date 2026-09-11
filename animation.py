import manim

from map import Map
import color_util


class FlyInAnimation(manim.Scene):
    def __init__(self, my_map: Map):
        super().__init__()
        self.my_map: Map = my_map

    def construct(self) -> None:
        hubs = [
            mobj
            for hub in self.my_map.hubs
            for mobj in (
                manim.Square(side_length=0.75, fill_opacity=1)
                .set_fill(hub.color)
                .set_sheen_direction(manim.DOWN)
                .set_stroke(hub.color)
                .shift(manim.RIGHT * hub.x + manim.UP * hub.y),
                manim.Text(
                    hub.name.replace("_", "_\n"),
                    font_size=36,
                    font="Monospace",
                    weight=manim.BOLD,
                )
                .scale(0.2)
                .shift(manim.RIGHT * hub.x + manim.UP * hub.y)
                .set_color(
                    "#ffffff" if color_util.is_dark(hub.color) else "#000000"
                ),
            )
        ]
        connections = []
        for h1 in self.my_map.hubs:
            for conn in h1.connections:
                if h1.id < conn.hub_idx:
                    hub2 = self.my_map.hubs[conn.hub_idx]
                    connections.append(
                        manim.Line(start=[h1.x, h1.y, 0], end=[hub2.x, hub2.y, 0])
                    )

        group = manim.VGroup(*connections, *hubs)
        group.move_to(manim.ORIGIN)

        self.add(group)
        self.wait()
