import manim

from map import Map
import color_util


class FlyInAnimation(manim.Scene):
    def __init__(self, my_map: Map):
        super().__init__()
        self.my_map: Map = my_map

    def construct(self) -> None:
        map_obj = []
        for h1 in self.my_map.hubs:
            for c in h1.connections:
                h2 = c.hub
                if h1.id < h2.id:
                    map_obj += manim.Line(
                        start=[h1.x, h1.y, 0], end=[h2.x, h2.y, 0]
                    )
        for h in self.my_map.hubs:
            map_obj += (
                manim.Square(side_length=0.75, fill_opacity=1)
                .set_fill(h.color)
                .set_sheen_direction(manim.DOWN)
                .set_stroke(h.color)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
            )
            map_obj += (
                manim.Text(
                    h.name.replace("_", "_\n"),
                    font_size=36,
                    font="Monospace",
                    weight=manim.BOLD,
                )
                .scale(0.2)
                .shift(manim.RIGHT * h.x + manim.UP * h.y)
                .set_color(
                    "#ffffff" if color_util.is_dark(h.color) else "#000000"
                )
            )
        group = manim.VGroup(*map_obj)
        group.move_to(manim.ORIGIN)

        self.add(group)
        self.wait()
