*This project has been created as part of the 42 curriculum by msars.*

# &#x1F681; Fly-in

![](img/the_impossible_dream.gif)

## Description

A Python program to find drone routes for a given map. It minimizes the the number of turns, while taking into capacity constrains into account.

## Instructions

Run the program with
```
uv run -m fly_in [-n] <map_file_path>
```
`<map_file_path>` should be the path of a valid map file, in the sense of the subject text. See the subject text for the specific requirements, or see below for an example.

There's one thing to add to the map file specifications: the `color` key can be any css3 color: as a color name or 3- or 6- digit hexadecimal representation starting with `#`, or the word `rainbow.` If it isn't one of those, an error message is printed and the program defaults to the color white.

For non-valid maps an error is thrown.

The program prints a series of log messages to `stdout` representing the drone movements. Without the flag `-n` or `--no video`, also a MP4 video file with a visual representation is rendered and saved in the directory `./video/`. Rendering can take a little while for more complex maps or higher numbers of drones.

With the first run, `uv` installs all the necessary packages fist.

Error and info messages are printed to `sterr`, such that the number of turns can be determined easily with.
```
uv run -m fly_in <map_file_path> | wc -l
```

### Makefile Rules

The program can also be run with make as:
```
make run MAP=<map_file_path>
```
(The `--no-video` flag is not accessible here.)

`make install` installs the necessary packages without running the program.

`make debug` runs the program through the debugger `pdb`.

`make clean` removes all Python and Manim artifacts, but leaves the created video files in `video/`. `make clean-all` also removes thoes.

`make lint` and `make lint-strict` check the Python files with `flake8` and `mypy`.

### Example

#### Map File

An example for a simple map file is:
```
nb_drones: 3

start_hub: start 0 0 [color=darkgreen]
hub: restricted_hub 1 1 [zone=restricted color=navy]
hub: priority_hub 1 0 [zone=priority color=navy max_drones=2]
hub: blocked_hub 1 -1 [zone=blocked color=navy]
end_hub: goal 2 0 [color=rainbow]

connection: start-priority_hub [max_link_capacity=2]
connection: start-restricted_hub
connection: start-blocked_hub
connection: priority_hub-goal [max_link_capacity=2]
connection: restricted_hub-goal
connection: blocked_hub-goal
```



![](img/output.png)

![](img/simple_map.gif)

## Algorithm

In short: the algorithm for the drone movements is prioritized planning for multi-agent pathfinding. Drones are routed one at a time. The routs are determined by a BFS/Dijkstra-style algorithm. It plans backward in time, from the last drone to the first and from the destination to the start.

We start with the last drone and look at the end hub. We determine the distance to the end hub's neighbors, which is 1 or 2, depending on whether the hub is restricted or not. For these neighbors, we look at their neighbors that are not neighbors of the end hub, etc. We do this until the start hub is reached, and from this we know the shortest path between the start hub and end hub.

We record the systems states in a `list` of `dict[int, Hub]`s: each of these dictionaries describes the state of the system: keys are drone ids, values are the hubs.

Knowing the path of the last drone, we add it to our states. Then we add the penultimate drone. To find the path, we take the capacity constrains for the hubs and connections into account. This we repeat until the first drone.

When there is a tie between equivalent shortest paths, we choose the hub with zone type "priority" first. When there is still a tie, we choose the least visited hub first.

## Visual Representation

The solution is visualized using the package "Manim" (the Community Edition), which was created by Grant "3blue1brown" Anderson. I chose for a procedure that creates MP4 video files, because I could find a way to make readable, fast enough and good-looking OpenGL renderings. Grant Andersons' OpenGL version needs ffmpeg, which is not installed at 42 Berlin. The resulting videos are smooth and readable, although it can take a little while to render, especially for more complex maps or higher numbers of drones.

The hub's capacities are represented by the square sizes: smallest for a capacity of 1, biggest for the start and end hubs (which have infinite capacity) and a medium size otherwise. To avoid full overlapping of the drones, for capacities > 1, a some randomness is added to the drones' positions in the hubs.

The connections' capacities are represented by the line thickness: thin for a capacity of 1, thick for bigger capacities.

The hub's zone types are represented by the edge colors of the squares: blue for priority, red/orange for restricted, grey for blocked.

## Resources

* Jamis Buck, *Mazes for Programmers*, The Pragmatic Programmers (2015)
* *Search* &ndash; *CS50's Introduction to Artificial Intelligence with Python* (2020), <https://www.youtube.com/watch?v=WbzNRTTrX0g>
* <https://docs.manim.community/en/stable/>
* <https://www.youtube.com/@3blue1brown>
* <https://pypi.org/project/webcolors/>
* <https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value>

LLMs, mainly Claude, were used to bounce ideas, to help with Python and Manim syntax, setting up UV, and debugging.
