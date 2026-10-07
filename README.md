*This project has been created as part of the 42 curriculum by msars.*

# 🚁 Fly-in

![Demo animation of the "challenger" map](img/the_impossible_dream.gif)

## Description

A Python program that finds drone routes for a given map. It minimizes the number of turns while respecting capacity constraints.

## Instructions

Run the program with:
```
uv run -m fly_in [-n] <map_file_path>
```
`<map_file_path>` should be the path to a valid map file, as defined in the subject text. See that text for the specific requirements, or the example below.

For invalid maps, an error is thrown.

The program prints a series of log messages that represent the drone movements to `stdout`. Without the `-n` / `--no-video` flag, an MP4 video file with a visual representation is also rendered and saved in `./video/`. Rendering can take a little while for more complex maps or higher numbers of drones.

On the first run, `uv` installs all necessary packages.

Error and info messages are printed to `stderr`, so the number of turns can be determined easily with:
```
uv run -m fly_in <map_file_path> | wc -l
```

### `make` Rules

The program can also be run with make as:
```
make run MAP=<map_file_path>
```
(The `--no-video` flag is not accessible here.)

`make install` installs the necessary packages without running the program.

`make debug` runs the program in the `pdb` debugger.

`make clean` removes all Python and Manim artifacts, but leaves the created video files in `video/`. `make clean-all` also removes those.

`make lint` and `make lint-strict` check the Python files with `flake8` and `mypy`.

### Map Colors

The program accepts the following values for the `color` key in a map file:
* A 6-digit hexadecimal value starting with `#` (e.g. `#00002f`).
* A color name as defined in the [SVG 1.1 specification](#ref_svg) (e.g. `red`). This is equivalent to the CSS3 color names.
* A color name from the [XKCD color survey](#ref_xkcd) (e.g. `peasoup` or `babypukegreen`). Randall Munroe, the creator of XKCD, ran an internet survey in 2010 with 222,500 participants, which produced a list of 922 color names.
* The word `rainbow`.

The color names should be written without spaces, `_`, `-`, or any other special characters.

See the [Appendix](#appendix-colors) for a full list. If it isn't one of those, an error message is printed and the program defaults to white.

### Example

#### Map File

An example for a simple map file:
```
nb_drones: 3

start_hub: start 0 0 [color=bluishgreen]
hub: priority_hub 1 0 [zone=priority color=greenishblue max_drones=2]
hub: restricted_hub 1 1 [zone=restricted color=peasoup]
hub: blocked_hub 1 -1 [zone=blocked color=babypukegreen]
end_hub: goal 2 0 [color=rainbow]

connection: start-priority_hub [max_link_capacity=2]
connection: start-restricted_hub
connection: start-blocked_hub
connection: priority_hub-goal [max_link_capacity=2]
connection: restricted_hub-goal
connection: blocked_hub-goal
```

This produces the log output:

![```> $ uv run -m fly_in custom_maps/00_simple_map.txt
D1-priority_hub
D3-priority_hub D2-priority_hub D1-goal
D3-goal D2-goal
Video file ready at 'video/00_simple_map.mp4'.```](img/output.png)

and the video:

![Animation of above simple map](img/simple_map.gif)

## Algorithm

In short, the algorithm is prioritized planning for multi-agent pathfinding. Drones are routed one at a time. The routes are determined by a BFS/Dijkstra-style algorithm. It plans backward: drones are handled from last to first, and each path is searched from the destination to the start.

We start with the last drone and look at the end hub. We determine the distance to the end hub's neighbors: 1 or 2, depending on whether the neighbor is a restricted hub. We then look at the unvisited neighbors of those hubs, and so on, until the start hub is reached. This gives us the shortest path between the start and end hubs.

We record the system's states in a `list` of `dict[int, Hub]`s: each of these dictionaries describes the state of the system: keys are drone IDs and values are hubs.

Once we have the last drone's path, we add it to our states. Then we add the penultimate drone. To find its path, we take the capacity constraints for the hubs and connections into account. We repeat this until we reach the first drone.

When there is a tie between equivalent shortest paths, we choose the hub with zone type "priority" first. When there is still a tie, we choose the least visited hub first.

## Visual Representation

The solution is visualized using the package community edition of "Manim". Manim was originally created by Grant "3blue1brown" Sanderson. I chose a procedure that creates MP4 video files because I couldn't find a way to make readable, fast, and good-looking OpenGL renderings. The OpenGL version of the original Manim needs FFmpeg, which is not installed at 42 Berlin. The resulting videos are smooth and readable, although rendering can take a while, especially for more complex maps or higher numbers of drones.

The hubs' capacities are represented by the square sizes: smallest for a capacity of 1, biggest for the start and end hubs (which have infinite capacity) and a medium size otherwise. To avoid drones overlapping completely in hubs with capacity > 1, some randomness is added to their positions.

The connections' capacities are represented by the line thickness: thin for a capacity of 1, thick for bigger capacities.

The hubs' zone types are represented by the edge colors of the squares: blue for priority, red/orange for restricted, grey for blocked.

I wrote the visualizer before I wrote the path finding algorithm. This helped me a lot working on the algorithm.

## Resources

* <a id="ref_buck"></a>Jamis Buck, *Mazes for Programmers*, The Pragmatic Programmers (2015)
* <a id="ref_cs50"></a>*Search*, CS50's Introduction to Artificial Intelligence with Python (2020), <https://www.youtube.com/watch?v=WbzNRTTrX0g>
* <a id="ref_manim"></a><https://docs.manim.community/en/stable/>
* <a id="ref_3b1b"></a><https://www.youtube.com/@3blue1brown>
* <a id="ref_svg"></a><https://www.w3.org/TR/SVG11/types.html#ColorKeywords>
* <a id="ref_xkcd"></a><https://blog.xkcd.com/2010/05/03/color-survey-results/>

LLMs, mainly Claude, were used to brainstorm ideas and to help with Python and Manim syntax, `uv` setup, and debugging."

## Appendix: Colors

### Rainbow

![](img/colors_rainbow.svg)


### SVG 1.1 (CSS3) Colors

![](img/colors_svg.svg)

### XKCD Colors

![](img/colors_xkcd.svg)