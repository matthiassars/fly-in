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
            for name, h in self.my_map.hubs.items()
            for mobj in (
                manim.Square(side_length=0.75, fill_opacity=1)
                .set_fill(h.color)
                .set_sheen_direction(manim.DOWN)
                .set_stroke(h.color)
                .shift(manim.RIGHT * h.x + manim.UP * h.y),
                manim.Text(
                    name.replace("_", "_\n"),
                    font_size=36,
                    font="Monospace",
                    weight=manim.BOLD,
                )
                .scale(0.2)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
                .set_color(
                    "#ffffff" if color_util.is_dark(h.color) else "#000000"
                ),
            )
        ]
        connections = [
            manim.Line(start=[h[0].x, h[0].y, 0], end=[h[1].x, h[1].y, 0])
            for c in self.my_map.connections
            if (h := [self.my_map.hubs[name] for name in c.hubs])
        ]

        group = manim.VGroup(*connections, *hubs)
        group.move_to(manim.ORIGIN)

        self.add(group)
        self.wait()
