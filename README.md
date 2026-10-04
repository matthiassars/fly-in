*This project has been created as part of the 42 curriculum by msars.*

# 🚁 Fly-in

![Demo animation of the "challenger" map](img/the_impossible_dream.gif)

## Description

A Python program that finds drone routes for a given map. It minimizes the number of turns, while respecting capacity constraints.

## Instructions

Run the program with
```
uv run -m fly_in [-n] <map_file_path>
```
`<map_file_path>` should be the path of a valid map file as defined in the subject text. See the subject text for the specific requirements, or see below for an example.

One addition to the map file specifications: the color key accepts can be any of the following:
* A 6-digit hexadecimal value starting with `#` (e.g. `#00002f`).
* A color name as defined in the [SVG 1.1 specification](#ref_svg) (e.g. `red`). This is equal with the CSS3 color names.
* A color name from de [XKCD color survery](#ref_xkcd), a  (e.g. `babypuke`). Randall Munroe, the creator of XKCD, ran an internet survey in 2010 which got 222,500 participants and resulted in a list of 922 color names.
* The word `rainbow`.

See the [Appendix](#appendix-colors) for a full list. If it isn't one of those, an error message is printed and the program defaults to the color white.

For non-valid maps an error is thrown.

The program prints a series of log messages to `stdout` representing the drone movements. Without the `-n` / `--no-video` flag, an MP4 video file with a visual representation is also rendered and saved in `./video/`. Rendering can take a little while for more complex maps or higher numbers of drones.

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

`make debug` runs the program through the debugger `pdb`.

`make clean` removes all Python and Manim artifacts, but leaves the created video files in `video/`. `make clean-all` also removes those.

`make lint` and `make lint-strict` check the Python files with `flake8` and `mypy`.

### Example

#### Map File

An example for a simple map file is:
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

In short, the algorithm is prioritized planning for multi-agent pathfinding. Drones are routed one at a time. The routes are determined by a BFS/Dijkstra-style algorithm. It plans backward in time, from the last drone to the first and from the destination to the start.

We start with the last drone and look at the end hub. We determine the distance to the end hub's neighbors, which is 1 or 2, depending on whether the neighbor is a restricted hub or not. For these neighbors, we look at their own neighbors that haven't been visited yet, and so on. We do this until the start hub is reached, and from this we know the shortest path between the start hub and end hub.

We record the system's states in a `list` of `dict[int, Hub]`s: each of these dictionaries describes the state of the system: keys are drone IDs and values are hubs.

Knowing the path of the last drone, we add it to our states. Then we add the penultimate drone. To find the path, we take the capacity constraints for the hubs and connections into account. This we repeat until the first drone.

When there is a tie between equivalent shortest paths, we choose the hub with zone type "priority" first. When there is still a tie, we choose the least visited hub first.

## Visual Representation

The solution is visualized using the package "Manim" (the Community Edition), which was created by Grant "3blue1brown" Anderson. I chose for a procedure that creates MP4 video files, because I couldn't find a way to make readable, fast enough and good-looking OpenGL renderings. Grant Anderson's OpenGL version needs FFmpeg, which is not installed at 42 Berlin. The resulting videos are smooth and readable, although it can take a little while to render, especially for more complex maps or higher numbers of drones.

The hub's capacities are represented by the square sizes: smallest for a capacity of 1, biggest for the start and end hubs (which have infinite capacity) and a medium size otherwise. To avoid drones overlapping completely in hubs with capacity > 1, some randomness is added to their positions.

The connections' capacities are represented by the line thickness: thin for a capacity of 1, thick for bigger capacities.

The hub's zone types are represented by the edge colors of the squares: blue for priority, red/orange for restricted, grey for blocked.

## Resources

* <a id="ref_buck"></a>Jamis Buck, *Mazes for Programmers*, The Pragmatic Programmers (2015)
* <a id="ref_cs50"></a>*Search*, CS50's Introduction to Artificial Intelligence with Python (2020), <https://www.youtube.com/watch?v=WbzNRTTrX0g>
* <a id="ref_manim"></a><https://docs.manim.community/en/stable/>
* <a id="ref_3b1b"></a><https://www.youtube.com/@3blue1brown>
* <a id="ref_svg"></a><https://www.w3.org/TR/SVG11/types.html#ColorKeywords>
* <a id="ref_xkcd"></a><https://blog.xkcd.com/2010/05/03/color-survey-results/>

LLMs, mainly Claude, were were used to brainstorm ideas and to help with Python and Manim syntax, setting up `uv`, and debugging.

## Appendix: Colors

### Rainbow

<table style="table-layout: fixed; width: 25%;">
<tr>
<td style="background: linear-gradient(to bottom, #ff0000, #ff7f00, #ffff00, #00df00, #0000ff, #7f00ff);"><code>rainbow</code>
</td>
</tr>
</table>

### SVG 1.1 (CSS3) Colors

<table style="table-layout: fixed; width: 100%;">
<tr>
<td style="background-color: #000000;"><code>black</code></td>
<td style="background-color: #006300;"><code>darkgreen</code></td>
<td style="background-color: #007f00;"><code>green</code></td>
<td style="background-color: #7f0000;"><code>maroon</code></td>
</tr>
<tr>
<td style="background-color: #00007f;"><code>navy</code></td>
<td style="background-color: #00007f;"><code>navyblue</code></td>
<td style="background-color: #00008a;"><code>darkblue</code></td>
<td style="background-color: #8a0000;"><code>darkred</code></td>
</tr>
<tr>
<td style="background-color: #181870;"><code>midnightblue</code></td>
<td style="background-color: #218a21;"><code>forestgreen</code></td>
<td style="background-color: #4a0082;"><code>indigo</code></td>
<td style="background-color: #2f4f4f;"><code>darkslategrey</code></td>
</tr>
<tr>
<td style="background-color: #0000cd;"><code>mediumblue</code></td>
<td style="background-color: #8a4413;"><code>saddlebrown</code></td>
<td style="background-color: #546b2f;"><code>darkolivegreen</code></td>
<td style="background-color: #b12121;"><code>firebrick</code></td>
</tr>
<tr>
<td style="background-color: #a52a2a;"><code>brown</code></td>
<td style="background-color: #7f7f00;"><code>olive</code></td>
<td style="background-color: #7f007f;"><code>purple</code></td>
<td style="background-color: #007f7f;"><code>teal</code></td>
</tr>
<tr>
<td style="background-color: #0000ff;"><code>blue</code></td>
<td style="background-color: #00ff00;"><code>lime</code></td>
<td style="background-color: #ff0000;"><code>red</code></td>
<td style="background-color: #2d8a56;"><code>seagreen</code></td>
</tr>
<tr>
<td style="background-color: #483d8a;"><code>darkslateblue</code></td>
<td style="background-color: #008a8a;"><code>darkcyan</code></td>
<td style="background-color: #8a008a;"><code>darkmagenta</code></td>
<td style="background-color: #6b8d22;"><code>olivedrab</code></td>
</tr>
<tr>
<td style="background-color: #a0512c;"><code>sienna</code></td>
<td style="background-color: #dc143b;"><code>crimson</code></td>
<td style="background-color: #31cd31;"><code>limegreen</code></td>
<td style="background-color: #686868;"><code>dimgrey</code></td>
</tr>
<tr>
<td style="background-color: #ff4400;"><code>orangered</code></td>
<td style="background-color: #b7850b;"><code>darkgoldenrod</code></td>
<td style="background-color: #d2681d;"><code>chocolate</code></td>
<td style="background-color: #3bb271;"><code>mediumseagreen</code></td>
</tr>
<tr>
<td style="background-color: #c61584;"><code>mediumvioletred</code></td>
<td style="background-color: #9300d3;"><code>darkviolet</code></td>
<td style="background-color: #7cfc00;"><code>lawngreen</code></td>
<td style="background-color: #1fb1aa;"><code>lightseagreen</code></td>
</tr>
<tr>
<td style="background-color: #4682b3;"><code>steelblue</code></td>
<td style="background-color: #7eff00;"><code>chartreuse</code></td>
<td style="background-color: #7f7f7f;"><code>grey</code></td>
<td style="background-color: #00ff7e;"><code>springgreen</code></td>
</tr>
<tr>
<td style="background-color: #707f90;"><code>slategrey</code></td>
<td style="background-color: #d01f90;"><code>violetred</code></td>
<td style="background-color: #cd5b5b;"><code>indianred</code></td>
<td style="background-color: #4168e1;"><code>royalblue</code></td>
</tr>
<tr>
<td style="background-color: #ff8c00;"><code>darkorange</code></td>
<td style="background-color: #6959cd;"><code>slateblue</code></td>
<td style="background-color: #cd843f;"><code>peru</code></td>
<td style="background-color: #00f99a;"><code>mediumspringgreen</code></td>
</tr>
<tr>
<td style="background-color: #892be2;"><code>blueviolet</code></td>
<td style="background-color: #9931cc;"><code>darkorchid</code></td>
<td style="background-color: #778799;"><code>lightslategrey</code></td>
<td style="background-color: #9acd30;"><code>yellowgreen</code></td>
</tr>
<tr>
<td style="background-color: #5e9ea0;"><code>cadetblue</code></td>
<td style="background-color: #daa51f;"><code>goldenrod</code></td>
<td style="background-color: #00ced1;"><code>darkturquoise</code></td>
<td style="background-color: #ffa500;"><code>orange</code></td>
</tr>
<tr>
<td style="background-color: #ff1492;"><code>deeppink</code></td>
<td style="background-color: #ff6347;"><code>tomato</code></td>
<td style="background-color: #1d90ff;"><code>dodgerblue</code></td>
<td style="background-color: #00bfff;"><code>deepskyblue</code></td>
</tr>
<tr>
<td style="background-color: #ff7e4f;"><code>coral</code></td>
<td style="background-color: #7b68ed;"><code>mediumslateblue</code></td>
<td style="background-color: #ffd700;"><code>gold</code></td>
<td style="background-color: #8ebb8e;"><code>darkseagreen</code></td>
</tr>
<tr>
<td style="background-color: #bb8e8e;"><code>rosybrown</code></td>
<td style="background-color: #adff2f;"><code>greenyellow</code></td>
<td style="background-color: #bcb66b;"><code>darkkhaki</code></td>
<td style="background-color: #66cdaa;"><code>mediumaquamarine</code></td>
</tr>
<tr>
<td style="background-color: #9270db;"><code>mediumpurple</code></td>
<td style="background-color: #db7092;"><code>palevioletred</code></td>
<td style="background-color: #ba54d3;"><code>mediumorchid</code></td>
<td style="background-color: #6395ed;"><code>cornflowerblue</code></td>
</tr>
<tr>
<td style="background-color: #48d1cc;"><code>mediumturquoise</code></td>
<td style="background-color: #f97f72;"><code>salmon</code></td>
<td style="background-color: #ef7f7f;"><code>lightcoral</code></td>
<td style="background-color: #3fe0cf;"><code>turquoise</code></td>
</tr>
<tr>
<td style="background-color: #8470ff;"><code>lightslateblue</code></td>
<td style="background-color: #f3a45f;"><code>sandybrown</code></td>
<td style="background-color: #e8967a;"><code>darksalmon</code></td>
<td style="background-color: #a9a9a9;"><code>darkgrey</code></td>
</tr>
<tr>
<td style="background-color: #00ffff;"><code>aqua</code></td>
<td style="background-color: #00ffff;"><code>cyan</code></td>
<td style="background-color: #ff00ff;"><code>fuchsia</code></td>
<td style="background-color: #ff00ff;"><code>magenta</code></td>
</tr>
<tr>
<td style="background-color: #ffff00;"><code>yellow</code></td>
<td style="background-color: #90ed90;"><code>lightgreen</code></td>
<td style="background-color: #d2b38c;"><code>tan</code></td>
<td style="background-color: #ffa07a;"><code>lightsalmon</code></td>
</tr>
<tr>
<td style="background-color: #ff68b3;"><code>hotpink</code></td>
<td style="background-color: #ddb787;"><code>burlywood</code></td>
<td style="background-color: #da70d6;"><code>orchid</code></td>
<td style="background-color: #97fb97;"><code>palegreen</code></td>
</tr>
<tr>
<td style="background-color: #bfbfbf;"><code>silver</code></td>
<td style="background-color: #87ceea;"><code>skyblue</code></td>
<td style="background-color: #eddd82;"><code>lightgoldenrod</code></td>
<td style="background-color: #87cef9;"><code>lightskyblue</code></td>
</tr>
<tr>
<td style="background-color: #7effd3;"><code>aquamarine</code></td>
<td style="background-color: #afc4dd;"><code>lightsteelblue</code></td>
<td style="background-color: #dda0dd;"><code>plum</code></td>
<td style="background-color: #ed82ed;"><code>violet</code></td>
</tr>
<tr>
<td style="background-color: #efe58c;"><code>khaki</code></td>
<td style="background-color: #add8e5;"><code>lightblue</code></td>
<td style="background-color: #d8bfd8;"><code>thistle</code></td>
<td style="background-color: #ffb5c0;"><code>lightpink</code></td>
</tr>
<tr>
<td style="background-color: #afe0e5;"><code>powderblue</code></td>
<td style="background-color: #d3d3d3;"><code>lightgrey</code></td>
<td style="background-color: #ede8aa;"><code>palegoldenrod</code></td>
<td style="background-color: #f4ddb2;"><code>wheat</code></td>
</tr>
<tr>
<td style="background-color: #ffbfca;"><code>pink</code></td>
<td style="background-color: #ffddad;"><code>navajowhite</code></td>
<td style="background-color: #afeded;"><code>paleturquoise</code></td>
<td style="background-color: #ffdab8;"><code>peachpuff</code></td>
</tr>
<tr>
<td style="background-color: #dcdcdc;"><code>gainsboro</code></td>
<td style="background-color: #ffe3b5;"><code>moccasin</code></td>
<td style="background-color: #ffe3c4;"><code>bisque</code></td>
<td style="background-color: #ffeacd;"><code>blanchedalmond</code></td>
</tr>
<tr>
<td style="background-color: #f9ead7;"><code>antiquewhite</code></td>
<td style="background-color: #ffeed4;"><code>papayawhip</code></td>
<td style="background-color: #e5e5f9;"><code>lavender</code></td>
<td style="background-color: #ffe3e1;"><code>mistyrose</code></td>
</tr>
<tr>
<td style="background-color: #f4f4dc;"><code>beige</code></td>
<td style="background-color: #f9f9d2;"><code>lightgoldenrodyellow</code></td>
<td style="background-color: #fff9cd;"><code>lemonchiffon</code></td>
<td style="background-color: #f9efe5;"><code>linen</code></td>
</tr>
<tr>
<td style="background-color: #fff7dc;"><code>cornsilk</code></td>
<td style="background-color: #fcf4e5;"><code>oldlace</code></td>
<td style="background-color: #f4f4f4;"><code>whitesmoke</code></td>
<td style="background-color: #efffef;"><code>honeydew</code></td>
</tr>
<tr>
<td style="background-color: #e0ffff;"><code>lightcyan</code></td>
<td style="background-color: #ffffe0;"><code>lightyellow</code></td>
<td style="background-color: #fff4ed;"><code>seashell</code></td>
<td style="background-color: #ffeff4;"><code>lavenderblush</code></td>
</tr>
<tr>
<td style="background-color: #eff7ff;"><code>aliceblue</code></td>
<td style="background-color: #fff9ef;"><code>floralwhite</code></td>
<td style="background-color: #f4fff9;"><code>mintcream</code></td>
<td style="background-color: #efffff;"><code>azure</code></td>
</tr>
<tr>
<td style="background-color: #f7f7ff;"><code>ghostwhite</code></td>
<td style="background-color: #ffffef;"><code>ivory</code></td>
<td style="background-color: #fff9f9;"><code>snow</code></td>
<td style="background-color: #ffffff;"><code>white</code></td>
</tr>
</table>

### XKCD Colors

<table style="table-layout: fixed; width: 100%;">
<tr>
<td style="background-color: #000000;"><code>black</code></td>
<td style="background-color: #1d0200;"><code>verydarkbrown</code></td>
<td style="background-color: #070d0d;"><code>almostblack</code></td>
<td style="background-color: #00022e;"><code>darknavyblue</code></td>
</tr>
<tr>
<td style="background-color: #002d04;"><code>darkforestgreen</code></td>
<td style="background-color: #03012d;"><code>midnight</code></td>
<td style="background-color: #000133;"><code>verydarkblue</code></td>
<td style="background-color: #020035;"><code>midnightblue</code></td>
</tr>
<tr>
<td style="background-color: #062e03;"><code>verydarkgreen</code></td>
<td style="background-color: #000435;"><code>darknavy</code></td>
<td style="background-color: #410200;"><code>deepbrown</code></td>
<td style="background-color: #3c0008;"><code>darkmaroon</code></td>
</tr>
<tr>
<td style="background-color: #014600;"><code>racinggreen</code></td>
<td style="background-color: #4a0100;"><code>mahogany</code></td>
<td style="background-color: #4b0101;"><code>driedblood</code></td>
<td style="background-color: #040348;"><code>nightblue</code></td>
</tr>
<tr>
<td style="background-color: #341c02;"><code>darkbrown</code></td>
<td style="background-color: #044a05;"><code>bottlegreen</code></td>
<td style="background-color: #0b4008;"><code>huntergreen</code></td>
<td style="background-color: #01153e;"><code>navy</code></td>
</tr>
<tr>
<td style="background-color: #054907;"><code>darkgreen</code></td>
<td style="background-color: #001146;"><code>navyblue</code></td>
<td style="background-color: #06470c;"><code>forestgreen</code></td>
<td style="background-color: #05480d;"><code>britishracinggreen</code></td>
</tr>
<tr>
<td style="background-color: #411900;"><code>chocolatebrown</code></td>
<td style="background-color: #3d1c02;"><code>chocolate</code></td>
<td style="background-color: #154406;"><code>forrestgreen</code></td>
<td style="background-color: #2a0134;"><code>verydarkpurple</code></td>
</tr>
<tr>
<td style="background-color: #280137;"><code>midnightpurple</code></td>
<td style="background-color: #0b5509;"><code>forest</code></td>
<td style="background-color: #02590f;"><code>deepgreen</code></td>
<td style="background-color: #3f012c;"><code>darkplum</code></td>
</tr>
<tr>
<td style="background-color: #030764;"><code>darkblue</code></td>
<td style="background-color: #1b2431;"><code>dark</code></td>
<td style="background-color: #0a481e;"><code>pinegreen</code></td>
<td style="background-color: #34013f;"><code>darkviolet</code></td>
</tr>
<tr>
<td style="background-color: #380835;"><code>eggplant</code></td>
<td style="background-color: #36013f;"><code>deeppurple</code></td>
<td style="background-color: #05472a;"><code>evergreen</code></td>
<td style="background-color: #373e02;"><code>darkolive</code></td>
</tr>
<tr>
<td style="background-color: #02066f;"><code>darkroyalblue</code></td>
<td style="background-color: #3d0734;"><code>aubergine</code></td>
<td style="background-color: #770001;"><code>blood</code></td>
<td style="background-color: #35063e;"><code>darkpurple</code></td>
</tr>
<tr>
<td style="background-color: #040273;"><code>deepblue</code></td>
<td style="background-color: #1f0954;"><code>darkindigo</code></td>
<td style="background-color: #680018;"><code>claret</code></td>
<td style="background-color: #6e1005;"><code>reddybrown</code></td>
</tr>
<tr>
<td style="background-color: #610023;"><code>burgundy</code></td>
<td style="background-color: #840000;"><code>darkred</code></td>
<td style="background-color: #650021;"><code>maroon</code></td>
<td style="background-color: #430541;"><code>eggplantpurple</code></td>
</tr>
<tr>
<td style="background-color: #3c4d03;"><code>darkolivegreen</code></td>
<td style="background-color: #042e60;"><code>marine</code></td>
<td style="background-color: #35530a;"><code>navygreen</code></td>
<td style="background-color: #490648;"><code>deepviolet</code></td>
</tr>
<tr>
<td style="background-color: #850e04;"><code>indianred</code></td>
<td style="background-color: #980002;"><code>bloodred</code></td>
<td style="background-color: #8c000f;"><code>crimson</code></td>
<td style="background-color: #005249;"><code>darkbluegreen</code></td>
</tr>
<tr>
<td style="background-color: #653700;"><code>brown</code></td>
<td style="background-color: #014d4e;"><code>darkteal</code></td>
<td style="background-color: #9a0200;"><code>deepred</code></td>
<td style="background-color: #742802;"><code>chestnut</code></td>
</tr>
<tr>
<td style="background-color: #089404;"><code>truegreen</code></td>
<td style="background-color: #0a5f38;"><code>spruce</code></td>
<td style="background-color: #7b0323;"><code>winered</code></td>
<td style="background-color: #343837;"><code>charcoal</code></td>
</tr>
<tr>
<td style="background-color: #01386a;"><code>marineblue</code></td>
<td style="background-color: #4e0550;"><code>plumpurple</code></td>
<td style="background-color: #363737;"><code>darkgrey</code></td>
<td style="background-color: #8f1402;"><code>brickred</code></td>
</tr>
<tr>
<td style="background-color: #544e03;"><code>greenbrown</code></td>
<td style="background-color: #7b002c;"><code>bordeaux</code></td>
<td style="background-color: #1f3b4d;"><code>darkbluegrey</code></td>
<td style="background-color: #580f41;"><code>plum</code></td>
</tr>
<tr>
<td style="background-color: #730039;"><code>merlot</code></td>
<td style="background-color: #00555a;"><code>deepteal</code></td>
<td style="background-color: #028f1e;"><code>emeraldgreen</code></td>
<td style="background-color: #0504aa;"><code>royalblue</code></td>
</tr>
<tr>
<td style="background-color: #030aa7;"><code>cobaltblue</code></td>
<td style="background-color: #a90308;"><code>darkishred</code></td>
<td style="background-color: #7f2b0a;"><code>reddishbrown</code></td>
<td style="background-color: #9d0216;"><code>carmine</code></td>
</tr>
<tr>
<td style="background-color: #60460f;"><code>mudbrown</code></td>
<td style="background-color: #0c1793;"><code>royal</code></td>
<td style="background-color: #4b006e;"><code>royalpurple</code></td>
<td style="background-color: #045c5a;"><code>darkturquoise</code></td>
</tr>
<tr>
<td style="background-color: #645403;"><code>olivebrown</code></td>
<td style="background-color: #388004;"><code>darkgrassgreen</code></td>
<td style="background-color: #380282;"><code>indigo</code></td>
<td style="background-color: #2b5d34;"><code>pine</code></td>
</tr>
<tr>
<td style="background-color: #004577;"><code>prussianblue</code></td>
<td style="background-color: #4b5d16;"><code>armygreen</code></td>
<td style="background-color: #4b6113;"><code>camouflagegreen</code></td>
<td style="background-color: #3c4142;"><code>charcoalgrey</code></td>
</tr>
<tr>
<td style="background-color: #019529;"><code>irishgreen</code></td>
<td style="background-color: #8b3103;"><code>rustbrown</code></td>
<td style="background-color: #8c0034;"><code>redwine</code></td>
<td style="background-color: #80013f;"><code>wine</code></td>
</tr>
<tr>
<td style="background-color: #2a7e19;"><code>treegreen</code></td>
<td style="background-color: #922b05;"><code>brownred</code></td>
<td style="background-color: #5d1451;"><code>grapepurple</code></td>
<td style="background-color: #014182;"><code>darkishblue</code></td>
</tr>
<tr>
<td style="background-color: #9f2305;"><code>burntred</code></td>
<td style="background-color: #0a437a;"><code>twilightblue</code></td>
<td style="background-color: #606602;"><code>mudgreen</code></td>
<td style="background-color: #214761;"><code>darkslateblue</code></td>
</tr>
<tr>
<td style="background-color: #048243;"><code>junglegreen</code></td>
<td style="background-color: #005f6a;"><code>petrol</code></td>
<td style="background-color: #29465b;"><code>darkgreyblue</code></td>
<td style="background-color: #009337;"><code>kelleygreen</code></td>
</tr>
<tr>
<td style="background-color: #720058;"><code>richpurple</code></td>
<td style="background-color: #9a3001;"><code>auburn</code></td>
<td style="background-color: #750851;"><code>velvet</code></td>
<td style="background-color: #696006;"><code>greenybrown</code></td>
</tr>
<tr>
<td style="background-color: #8b2e16;"><code>redbrown</code></td>
<td style="background-color: #820747;"><code>redpurple</code></td>
<td style="background-color: #2000b1;"><code>ultramarine</code></td>
<td style="background-color: #7a5901;"><code>poopbrown</code></td>
</tr>
<tr>
<td style="background-color: #aa2704;"><code>rustred</code></td>
<td style="background-color: #015482;"><code>deepseablue</code></td>
<td style="background-color: #7b5804;"><code>shitbrown</code></td>
<td style="background-color: #9e003a;"><code>cranberry</code></td>
</tr>
<tr>
<td style="background-color: #be0119;"><code>scarlet</code></td>
<td style="background-color: #05696b;"><code>darkaqua</code></td>
<td style="background-color: #1f6357;"><code>darkgreenblue</code></td>
<td style="background-color: #287c37;"><code>darkishgreen</code></td>
</tr>
<tr>
<td style="background-color: #02ab2e;"><code>kellygreen</code></td>
<td style="background-color: #526525;"><code>camogreen</code></td>
<td style="background-color: #696112;"><code>greenishbrown</code></td>
<td style="background-color: #010fcc;"><code>trueblue</code></td>
</tr>
<tr>
<td style="background-color: #7f5e00;"><code>poop</code></td>
<td style="background-color: #7f5f00;"><code>shit</code></td>
<td style="background-color: #15b01a;"><code>green</code></td>
<td style="background-color: #a13905;"><code>russet</code></td>
</tr>
<tr>
<td style="background-color: #419c03;"><code>grassygreen</code></td>
<td style="background-color: #673a3f;"><code>purplebrown</code></td>
<td style="background-color: #6a6e09;"><code>brownishgreen</code></td>
<td style="background-color: #735c12;"><code>mud</code></td>
</tr>
<tr>
<td style="background-color: #990147;"><code>purplered</code></td>
<td style="background-color: #7f5112;"><code>mediumbrown</code></td>
<td style="background-color: #6f6c0a;"><code>brownygreen</code></td>
<td style="background-color: #017371;"><code>darkaquamarine</code></td>
</tr>
<tr>
<td style="background-color: #3f9b0b;"><code>grassgreen</code></td>
<td style="background-color: #677a04;"><code>olivegreen</code></td>
<td style="background-color: #e50000;"><code>red</code></td>
<td style="background-color: #964e02;"><code>warmbrown</code></td>
</tr>
<tr>
<td style="background-color: #0203e2;"><code>pureblue</code></td>
<td style="background-color: #017374;"><code>deepturquoise</code></td>
<td style="background-color: #885f01;"><code>poobrown</code></td>
<td style="background-color: #155084;"><code>lightnavy</code></td>
</tr>
<tr>
<td style="background-color: #01a049;"><code>emerald</code></td>
<td style="background-color: #920a4e;"><code>mulberry</code></td>
<td style="background-color: #7f4e1e;"><code>milkchocolate</code></td>
<td style="background-color: #6f7c00;"><code>poopgreen</code></td>
</tr>
<tr>
<td style="background-color: #910951;"><code>reddishpurple</code></td>
<td style="background-color: #af2f0d;"><code>rustyred</code></td>
<td style="background-color: #960056;"><code>darkmagenta</code></td>
<td style="background-color: #706c11;"><code>browngreen</code></td>
</tr>
<tr>
<td style="background-color: #a83c09;"><code>rust</code></td>
<td style="background-color: #0add08;"><code>vibrantgreen</code></td>
<td style="background-color: #c0022f;"><code>lipstickred</code></td>
<td style="background-color: #6e750e;"><code>olive</code></td>
</tr>
<tr>
<td style="background-color: #7d7103;"><code>uglybrown</code></td>
<td style="background-color: #990f4b;"><code>berry</code></td>
<td style="background-color: #a0450e;"><code>burntumber</code></td>
<td style="background-color: #6c7a0e;"><code>murkygreen</code></td>
</tr>
<tr>
<td style="background-color: #6b4247;"><code>purplishbrown</code></td>
<td style="background-color: #1e488f;"><code>cobalt</code></td>
<td style="background-color: #11875d;"><code>darkseagreen</code></td>
<td style="background-color: #758000;"><code>shitgreen</code></td>
</tr>
<tr>
<td style="background-color: #886806;"><code>muddybrown</code></td>
<td style="background-color: #ab1239;"><code>rogue</code></td>
<td style="background-color: #9e3623;"><code>brownishred</code></td>
<td style="background-color: #1805db;"><code>ultramarineblue</code></td>
</tr>
<tr>
<td style="background-color: #a03623;"><code>brick</code></td>
<td style="background-color: #748500;"><code>swampgreen</code></td>
<td style="background-color: #4da409;"><code>lawngreen</code></td>
<td style="background-color: #b00149;"><code>raspberry</code></td>
</tr>
<tr>
<td style="background-color: #a50055;"><code>violetred</code></td>
<td style="background-color: #be013c;"><code>rosered</code></td>
<td style="background-color: #9a6200;"><code>rawsienna</code></td>
<td style="background-color: #5c8b15;"><code>sapgreen</code></td>
</tr>
<tr>
<td style="background-color: #9d0759;"><code>darkfuchsia</code></td>
<td style="background-color: #016795;"><code>peacockblue</code></td>
<td style="background-color: #a0025c;"><code>deepmagenta</code></td>
<td style="background-color: #08787f;"><code>deepaqua</code></td>
</tr>
<tr>
<td style="background-color: #fe0002;"><code>fireenginered</code></td>
<td style="background-color: #b0054b;"><code>purplishred</code></td>
<td style="background-color: #ac4f06;"><code>cinnamon</code></td>
<td style="background-color: #751973;"><code>darkishpurple</code></td>
</tr>
<tr>
<td style="background-color: #6c3461;"><code>grape</code></td>
<td style="background-color: #01b44c;"><code>shamrock</code></td>
<td style="background-color: #728f02;"><code>darkyellowgreen</code></td>
<td style="background-color: #3a18b1;"><code>indigoblue</code></td>
</tr>
<tr>
<td style="background-color: #2138ab;"><code>sapphire</code></td>
<td style="background-color: #cf0234;"><code>cherry</code></td>
<td style="background-color: #8f7303;"><code>poo</code></td>
<td style="background-color: #0804f9;"><code>primaryblue</code></td>
</tr>
<tr>
<td style="background-color: #76424e;"><code>brownishpurple</code></td>
<td style="background-color: #26538d;"><code>duskblue</code></td>
<td style="background-color: #01ff07;"><code>brightgreen</code></td>
<td style="background-color: #9e0168;"><code>redviolet</code></td>
</tr>
<tr>
<td style="background-color: #5ca904;"><code>leafgreen</code></td>
<td style="background-color: #0c06f7;"><code>strongblue</code></td>
<td style="background-color: #0aff02;"><code>flurogreen</code></td>
<td style="background-color: #657432;"><code>muddygreen</code></td>
</tr>
<tr>
<td style="background-color: #ff000d;"><code>brightred</code></td>
<td style="background-color: #b75203;"><code>burntsiena</code></td>
<td style="background-color: #b04e0f;"><code>burntsienna</code></td>
<td style="background-color: #047495;"><code>seablue</code></td>
</tr>
<tr>
<td style="background-color: #5cb200;"><code>kermitgreen</code></td>
<td style="background-color: #017b92;"><code>ocean</code></td>
<td style="background-color: #a75e09;"><code>rawumber</code></td>
<td style="background-color: #937c00;"><code>babypoop</code></td>
</tr>
<tr>
<td style="background-color: #c04e01;"><code>burntorange</code></td>
<td style="background-color: #08ff08;"><code>fluorescentgreen</code></td>
<td style="background-color: #667e2c;"><code>dirtygreen</code></td>
<td style="background-color: #2e5a88;"><code>lightnavyblue</code></td>
</tr>
<tr>
<td style="background-color: #03719c;"><code>oceanblue</code></td>
<td style="background-color: #02c14d;"><code>shamrockgreen</code></td>
<td style="background-color: #947706;"><code>pukebrown</code></td>
<td style="background-color: #ca0147;"><code>ruby</code></td>
</tr>
<tr>
<td style="background-color: #b16002;"><code>orangeybrown</code></td>
<td style="background-color: #c14a09;"><code>brickorange</code></td>
<td style="background-color: #b25f03;"><code>orangishbrown</code></td>
<td style="background-color: #7a9703;"><code>uglygreen</code></td>
</tr>
<tr>
<td style="background-color: #638b27;"><code>mossygreen</code></td>
<td style="background-color: #021bf9;"><code>richblue</code></td>
<td style="background-color: #b26400;"><code>umber</code></td>
<td style="background-color: #1e9167;"><code>viridian</code></td>
</tr>
<tr>
<td style="background-color: #9b7a01;"><code>yellowishbrown</code></td>
<td style="background-color: #0cff0c;"><code>neongreen</code></td>
<td style="background-color: #6f7632;"><code>olivedrab</code></td>
<td style="background-color: #c65102;"><code>darkorange</code></td>
</tr>
<tr>
<td style="background-color: #ec2d01;"><code>tomatored</code></td>
<td style="background-color: #029386;"><code>teal</code></td>
<td style="background-color: #0a888a;"><code>darkcyan</code></td>
<td style="background-color: #58bc08;"><code>froggreen</code></td>
</tr>
<tr>
<td style="background-color: #536267;"><code>gunmetal</code></td>
<td style="background-color: #8e7618;"><code>hazel</code></td>
<td style="background-color: #464196;"><code>blueberry</code></td>
<td style="background-color: #0b8b87;"><code>greenishblue</code></td>
</tr>
<tr>
<td style="background-color: #1bfc06;"><code>highlightergreen</code></td>
<td style="background-color: #a9561e;"><code>sienna</code></td>
<td style="background-color: #667c3e;"><code>militarygreen</code></td>
<td style="background-color: #a87900;"><code>bronze</code></td>
</tr>
<tr>
<td style="background-color: #836539;"><code>dirtbrown</code></td>
<td style="background-color: #c45508;"><code>rustorange</code></td>
<td style="background-color: #985e2b;"><code>sepia</code></td>
<td style="background-color: #31668a;"><code>uglyblue</code></td>
</tr>
<tr>
<td style="background-color: #734a65;"><code>dirtypurple</code></td>
<td style="background-color: #be6400;"><code>orangebrown</code></td>
<td style="background-color: #f7022a;"><code>cherryred</code></td>
<td style="background-color: #4e5481;"><code>dusk</code></td>
</tr>
<tr>
<td style="background-color: #b96902;"><code>brownorange</code></td>
<td style="background-color: #510ac9;"><code>violetblue</code></td>
<td style="background-color: #0343df;"><code>blue</code></td>
<td style="background-color: #9f8303;"><code>diarrhea</code></td>
</tr>
<tr>
<td style="background-color: #548d44;"><code>ferngreen</code></td>
<td style="background-color: #698339;"><code>swamp</code></td>
<td style="background-color: #af6f09;"><code>caramel</code></td>
<td style="background-color: #875f42;"><code>cocoa</code></td>
</tr>
<tr>
<td style="background-color: #3b5b92;"><code>denimblue</code></td>
<td style="background-color: #658b38;"><code>mossgreen</code></td>
<td style="background-color: #516572;"><code>slate</code></td>
<td style="background-color: #01889f;"><code>tealblue</code></td>
</tr>
<tr>
<td style="background-color: #10a674;"><code>bluishgreen</code></td>
<td style="background-color: #dc4d01;"><code>deeporange</code></td>
<td style="background-color: #3b638c;"><code>denim</code></td>
<td style="background-color: #21fc0d;"><code>electricgreen</code></td>
</tr>
<tr>
<td style="background-color: #4e518b;"><code>twilight</code></td>
<td style="background-color: #2242c7;"><code>blueblue</code></td>
<td style="background-color: #59656d;"><code>slategrey</code></td>
<td style="background-color: #8f9805;"><code>babypoopgreen</code></td>
</tr>
<tr>
<td style="background-color: #929901;"><code>peasoup</code></td>
<td style="background-color: #b27a01;"><code>goldenbrown</code></td>
<td style="background-color: #cb0162;"><code>deeppink</code></td>
<td style="background-color: #39ad48;"><code>mediumgreen</code></td>
</tr>
<tr>
<td style="background-color: #ac7e04;"><code>mustardbrown</code></td>
<td style="background-color: #2fef10;"><code>vividgreen</code></td>
<td style="background-color: #89a203;"><code>vomitgreen</code></td>
<td style="background-color: #7e4071;"><code>bruise</code></td>
</tr>
<tr>
<td style="background-color: #f43605;"><code>orangishred</code></td>
<td style="background-color: #cd5909;"><code>rustyorange</code></td>
<td style="background-color: #728639;"><code>khakigreen</code></td>
<td style="background-color: #f4320c;"><code>vermilion</code></td>
</tr>
<tr>
<td style="background-color: #7a6a4f;"><code>greyishbrown</code></td>
<td style="background-color: #4f9153;"><code>lightforestgreen</code></td>
<td style="background-color: #598556;"><code>darksage</code></td>
<td style="background-color: #0339f8;"><code>vibrantblue</code></td>
</tr>
<tr>
<td style="background-color: #874c62;"><code>darkmauve</code></td>
<td style="background-color: #7f684e;"><code>darktaupe</code></td>
<td style="background-color: #5cac2d;"><code>grass</code></td>
<td style="background-color: #889717;"><code>babyshitgreen</code></td>
</tr>
<tr>
<td style="background-color: #a88905;"><code>darkmustard</code></td>
<td style="background-color: #ca6b02;"><code>brownyorange</code></td>
<td style="background-color: #25a36f;"><code>tealgreen</code></td>
<td style="background-color: #0f9b8e;"><code>bluegreen</code></td>
</tr>
<tr>
<td style="background-color: #0cb577;"><code>greenteal</code></td>
<td style="background-color: #7e1e9c;"><code>purple</code></td>
<td style="background-color: #bb3f3f;"><code>dullred</code></td>
<td style="background-color: #475f94;"><code>duskyblue</code></td>
</tr>
<tr>
<td style="background-color: #1fa774;"><code>jade</code></td>
<td style="background-color: #d5174e;"><code>lipstick</code></td>
<td style="background-color: #c20078;"><code>magenta</code></td>
<td style="background-color: #107ab0;"><code>niceblue</code></td>
</tr>
<tr>
<td style="background-color: #a00498;"><code>barneypurple</code></td>
<td style="background-color: #84b701;"><code>darklime</code></td>
<td style="background-color: #7ebd01;"><code>darklimegreen</code></td>
<td style="background-color: #8a6e45;"><code>dirt</code></td>
</tr>
<tr>
<td style="background-color: #b66325;"><code>copper</code></td>
<td style="background-color: #50a747;"><code>midgreen</code></td>
<td style="background-color: #ab9004;"><code>babypoo</code></td>
<td style="background-color: #fd3c06;"><code>redorange</code></td>
</tr>
<tr>
<td style="background-color: #d90166;"><code>darkhotpink</code></td>
<td style="background-color: #876e4b;"><code>dullbrown</code></td>
<td style="background-color: #ff073a;"><code>neonred</code></td>
<td style="background-color: #a24857;"><code>lightmaroon</code></td>
</tr>
<tr>
<td style="background-color: #94ac02;"><code>barfgreen</code></td>
<td style="background-color: #7f7053;"><code>greybrown</code></td>
<td style="background-color: #f10c45;"><code>pinkishred</code></td>
<td style="background-color: #152eff;"><code>vividblue</code></td>
</tr>
<tr>
<td style="background-color: #51b73b;"><code>leafygreen</code></td>
<td style="background-color: #c87606;"><code>dirtyorange</code></td>
<td style="background-color: #2baf6a;"><code>jadegreen</code></td>
<td style="background-color: #a8415b;"><code>lightburgundy</code></td>
</tr>
<tr>
<td style="background-color: #276ab3;"><code>midblue</code></td>
<td style="background-color: #a2653e;"><code>earth</code></td>
<td style="background-color: #2cfa1f;"><code>radioactivegreen</code></td>
<td style="background-color: #ae8b0c;"><code>yellowybrown</code></td>
</tr>
<tr>
<td style="background-color: #c44240;"><code>reddish</code></td>
<td style="background-color: #828344;"><code>drab</code></td>
<td style="background-color: #3d9973;"><code>oceangreen</code></td>
<td style="background-color: #f5054f;"><code>pinkred</code></td>
</tr>
<tr>
<td style="background-color: #ad900d;"><code>babyshitbrown</code></td>
<td style="background-color: #40a368;"><code>greenish</code></td>
<td style="background-color: #3b719f;"><code>mutedblue</code></td>
<td style="background-color: #8eab12;"><code>peagreen</code></td>
</tr>
<tr>
<td style="background-color: #b79400;"><code>yellowbrown</code></td>
<td style="background-color: #fe4b03;"><code>bloodorange</code></td>
<td style="background-color: #5d06e9;"><code>blueviolet</code></td>
<td style="background-color: #de0c62;"><code>cerise</code></td>
</tr>
<tr>
<td style="background-color: #a5a502;"><code>puke</code></td>
<td style="background-color: #96b403;"><code>boogergreen</code></td>
<td style="background-color: #25ff29;"><code>hotgreen</code></td>
<td style="background-color: #35ad6b;"><code>seaweedgreen</code></td>
</tr>
<tr>
<td style="background-color: #b29705;"><code>brownyellow</code></td>
<td style="background-color: #1fb57a;"><code>darkseafoam</code></td>
<td style="background-color: #01c08d;"><code>greenblue</code></td>
<td style="background-color: #5d21d0;"><code>purpleblue</code></td>
</tr>
<tr>
<td style="background-color: #5a06ef;"><code>bluepurple</code></td>
<td style="background-color: #33b864;"><code>coolgreen</code></td>
<td style="background-color: #b9484e;"><code>dustyred</code></td>
<td style="background-color: #71aa34;"><code>leaf</code></td>
</tr>
<tr>
<td style="background-color: #fe420f;"><code>orangered</code></td>
<td style="background-color: #9aae07;"><code>pukegreen</code></td>
<td style="background-color: #4f738e;"><code>metallicblue</code></td>
<td style="background-color: #5fa052;"><code>mutedgreen</code></td>
</tr>
<tr>
<td style="background-color: #94a617;"><code>peasoupgreen</code></td>
<td style="background-color: #40fd14;"><code>poisongreen</code></td>
<td style="background-color: #87a922;"><code>avocadogreen</code></td>
<td style="background-color: #699d4c;"><code>flatgreen</code></td>
</tr>
<tr>
<td style="background-color: #952e8f;"><code>warmpurple</code></td>
<td style="background-color: #21c36f;"><code>algaegreen</code></td>
<td style="background-color: #20c073;"><code>darkmintgreen</code></td>
<td style="background-color: #894585;"><code>lighteggplant</code></td>
</tr>
<tr>
<td style="background-color: #ac7434;"><code>leather</code></td>
<td style="background-color: #bf9005;"><code>ochre</code></td>
<td style="background-color: #533cc6;"><code>bluewithahintofpurple</code></td>
<td style="background-color: #2bb179;"><code>blueygreen</code></td>
</tr>
<tr>
<td style="background-color: #ef4026;"><code>tomato</code></td>
<td style="background-color: #2c6fbb;"><code>mediumblue</code></td>
<td style="background-color: #0652ff;"><code>electricblue</code></td>
<td style="background-color: #3c73a8;"><code>flatblue</code></td>
</tr>
<tr>
<td style="background-color: #4e7496;"><code>cadetblue</code></td>
<td style="background-color: #b59410;"><code>darkgold</code></td>
<td style="background-color: #5edc1f;"><code>greenapple</code></td>
<td style="background-color: #e17701;"><code>pumpkin</code></td>
</tr>
<tr>
<td style="background-color: #2976bb;"><code>bluish</code></td>
<td style="background-color: #5539cc;"><code>blurple</code></td>
<td style="background-color: #ff5b00;"><code>brightorange</code></td>
<td style="background-color: #0485d1;"><code>cerulean</code></td>
</tr>
<tr>
<td style="background-color: #b5485d;"><code>darkrose</code></td>
<td style="background-color: #749551;"><code>drabgreen</code></td>
<td style="background-color: #49759c;"><code>dullblue</code></td>
<td style="background-color: #9cbb04;"><code>brightolive</code></td>
</tr>
<tr>
<td style="background-color: #56ae57;"><code>darkpastelgreen</code></td>
<td style="background-color: #84597e;"><code>dullpurple</code></td>
<td style="background-color: #436bad;"><code>frenchblue</code></td>
<td style="background-color: #0cdc73;"><code>tealishgreen</code></td>
</tr>
<tr>
<td style="background-color: #a2a415;"><code>vomit</code></td>
<td style="background-color: #86775f;"><code>brownishgrey</code></td>
<td style="background-color: #7f8f4e;"><code>camo</code></td>
<td style="background-color: #63a950;"><code>fern</code></td>
</tr>
<tr>
<td style="background-color: #f8481c;"><code>reddishorange</code></td>
<td style="background-color: #3f829d;"><code>dirtyblue</code></td>
<td style="background-color: #9dc100;"><code>snotgreen</code></td>
<td style="background-color: #895b7b;"><code>duskypurple</code></td>
</tr>
<tr>
<td style="background-color: #8fae22;"><code>ickygreen</code></td>
<td style="background-color: #658d6d;"><code>slategreen</code></td>
<td style="background-color: #9c6d57;"><code>brownish</code></td>
<td style="background-color: #b2713d;"><code>claybrown</code></td>
</tr>
<tr>
<td style="background-color: #fa4224;"><code>orangeyred</code></td>
<td style="background-color: #056eee;"><code>ceruleanblue</code></td>
<td style="background-color: #4c9085;"><code>dustyteal</code></td>
<td style="background-color: #a8b504;"><code>mustardgreen</code></td>
</tr>
<tr>
<td style="background-color: #70b23f;"><code>nastygreen</code></td>
<td style="background-color: #6ba353;"><code>offgreen</code></td>
<td style="background-color: #7a687f;"><code>purplishgrey</code></td>
<td style="background-color: #0e87cc;"><code>waterblue</code></td>
</tr>
<tr>
<td style="background-color: #0165fc;"><code>brightblue</code></td>
<td style="background-color: #805b87;"><code>mutedpurple</code></td>
<td style="background-color: #94b21c;"><code>sicklygreen</code></td>
<td style="background-color: #3eaf76;"><code>darkseafoamgreen</code></td>
</tr>
<tr>
<td style="background-color: #9d7651;"><code>mocha</code></td>
<td style="background-color: #18d17b;"><code>seaweed</code></td>
<td style="background-color: #cb7723;"><code>brownishorange</code></td>
<td style="background-color: #1d5dec;"><code>azul</code></td>
</tr>
<tr>
<td style="background-color: #3a2efe;"><code>lightroyalblue</code></td>
<td style="background-color: #bf9b0c;"><code>ocher</code></td>
<td style="background-color: #c69c04;"><code>ocre</code></td>
<td style="background-color: #769958;"><code>moss</code></td>
</tr>
<tr>
<td style="background-color: #3c9992;"><code>sea</code></td>
<td style="background-color: #507b9c;"><code>stormyblue</code></td>
<td style="background-color: #fb2943;"><code>strawberry</code></td>
<td style="background-color: #54ac68;"><code>algae</code></td>
</tr>
<tr>
<td style="background-color: #825f87;"><code>dustypurple</code></td>
<td style="background-color: #c9643b;"><code>terracotta</code></td>
<td style="background-color: #76cd26;"><code>applegreen</code></td>
<td style="background-color: #fc2647;"><code>pinkyred</code></td>
</tr>
<tr>
<td style="background-color: #99cc04;"><code>slimegreen</code></td>
<td style="background-color: #61de2a;"><code>toxicgreen</code></td>
<td style="background-color: #6241c7;"><code>blueypurple</code></td>
<td style="background-color: #d3494e;"><code>fadedred</code></td>
</tr>
<tr>
<td style="background-color: #65fe08;"><code>brightlimegreen</code></td>
<td style="background-color: #6b7c85;"><code>battleshipgrey</code></td>
<td style="background-color: #661aee;"><code>purplyblue</code></td>
<td style="background-color: #3778bf;"><code>windowsblue</code></td>
</tr>
<tr>
<td style="background-color: #cb9d06;"><code>yellowochre</code></td>
<td style="background-color: #cf524e;"><code>darkcoral</code></td>
<td style="background-color: #647d8e;"><code>greyblue</code></td>
<td style="background-color: #b66a50;"><code>clay</code></td>
</tr>
<tr>
<td style="background-color: #bfac05;"><code>muddyyellow</code></td>
<td style="background-color: #5b7c99;"><code>slateblue</code></td>
<td style="background-color: #bd6c48;"><code>adobe</code></td>
<td style="background-color: #5a7d9a;"><code>steelblue</code></td>
</tr>
<tr>
<td style="background-color: #f97306;"><code>orange</code></td>
<td style="background-color: #a6814c;"><code>coffee</code></td>
<td style="background-color: #acbb0d;"><code>snot</code></td>
<td style="background-color: #06c2ac;"><code>turquoise</code></td>
</tr>
<tr>
<td style="background-color: #6ecb3c;"><code>apple</code></td>
<td style="background-color: #90b134;"><code>avocado</code></td>
<td style="background-color: #c85a53;"><code>darksalmon</code></td>
<td style="background-color: #c74767;"><code>deeprose</code></td>
</tr>
<tr>
<td style="background-color: #32bf84;"><code>greenishteal</code></td>
<td style="background-color: #a0bf16;"><code>grossgreen</code></td>
<td style="background-color: #a57e52;"><code>puce</code></td>
<td style="background-color: #ab7e4c;"><code>tanbrown</code></td>
</tr>
<tr>
<td style="background-color: #94568c;"><code>purplish</code></td>
<td style="background-color: #cb6843;"><code>terracota</code></td>
<td style="background-color: #cb416b;"><code>darkpink</code></td>
<td style="background-color: #fe2f4a;"><code>lightishred</code></td>
</tr>
<tr>
<td style="background-color: #9d5783;"><code>lightplum</code></td>
<td style="background-color: #601ef9;"><code>purplishblue</code></td>
<td style="background-color: #77ab56;"><code>asparagus</code></td>
<td style="background-color: #77926f;"><code>greengrey</code></td>
</tr>
<tr>
<td style="background-color: #7d7f7c;"><code>mediumgrey</code></td>
<td style="background-color: #8d8468;"><code>browngrey</code></td>
<td style="background-color: #fa2a55;"><code>redpink</code></td>
<td style="background-color: #48c072;"><code>darkmint</code></td>
</tr>
<tr>
<td style="background-color: #0d75f8;"><code>deepskyblue</code></td>
<td style="background-color: #d9544d;"><code>palered</code></td>
<td style="background-color: #866f85;"><code>purplegrey</code></td>
<td style="background-color: #5f34e7;"><code>purpleyblue</code></td>
</tr>
<tr>
<td style="background-color: #63b365;"><code>boringgreen</code></td>
<td style="background-color: #826d8c;"><code>greypurple</code></td>
<td style="background-color: #98568d;"><code>purpleish</code></td>
<td style="background-color: #6f828a;"><code>steelgrey</code></td>
</tr>
<tr>
<td style="background-color: #06b1c4;"><code>turquoiseblue</code></td>
<td style="background-color: #c9b003;"><code>brownishyellow</code></td>
<td style="background-color: #74a662;"><code>dullgreen</code></td>
<td style="background-color: #5e819d;"><code>greyishblue</code></td>
</tr>
<tr>
<td style="background-color: #75b84f;"><code>turtlegreen</code></td>
<td style="background-color: #6832e3;"><code>burple</code></td>
<td style="background-color: #13bbaf;"><code>topaz</code></td>
<td style="background-color: #4b57db;"><code>warmblue</code></td>
</tr>
<tr>
<td style="background-color: #b5c306;"><code>bile</code></td>
<td style="background-color: #6258c4;"><code>iris</code></td>
<td style="background-color: #ad8150;"><code>lightbrown</code></td>
<td style="background-color: #997570;"><code>reddishgrey</code></td>
</tr>
<tr>
<td style="background-color: #fe2c54;"><code>reddishpink</code></td>
<td style="background-color: #2dfe54;"><code>brightlightgreen</code></td>
<td style="background-color: #9b8f55;"><code>darkkhaki</code></td>
<td style="background-color: #0bf77d;"><code>mintygreen</code></td>
</tr>
<tr>
<td style="background-color: #fb7d07;"><code>pumpkinorange</code></td>
<td style="background-color: #b6c406;"><code>babypukegreen</code></td>
<td style="background-color: #ac1db8;"><code>barney</code></td>
<td style="background-color: #af884a;"><code>darktan</code></td>
</tr>
<tr>
<td style="background-color: #04f489;"><code>turquoisegreen</code></td>
<td style="background-color: #ceb301;"><code>mustard</code></td>
<td style="background-color: #c2b709;"><code>oliveyellow</code></td>
<td style="background-color: #9db92c;"><code>sickgreen</code></td>
</tr>
<tr>
<td style="background-color: #5e9b8a;"><code>greyteal</code></td>
<td style="background-color: #9e43a2;"><code>mediumpurple</code></td>
<td style="background-color: #a4bf20;"><code>pea</code></td>
<td style="background-color: #856798;"><code>darklavender</code></td>
</tr>
<tr>
<td style="background-color: #b17261;"><code>pinkishbrown</code></td>
<td style="background-color: #4984b8;"><code>coolblue</code></td>
<td style="background-color: #12e193;"><code>aquagreen</code></td>
<td style="background-color: #a442a0;"><code>uglypurple</code></td>
</tr>
<tr>
<td style="background-color: #5684ae;"><code>offblue</code></td>
<td style="background-color: #24bca8;"><code>tealish</code></td>
<td style="background-color: #87fd05;"><code>brightlime</code></td>
<td style="background-color: #d5ab09;"><code>burntyellow</code></td>
</tr>
<tr>
<td style="background-color: #db5856;"><code>pastelred</code></td>
<td style="background-color: #983fb2;"><code>purply</code></td>
<td style="background-color: #42b395;"><code>greenyblue</code></td>
<td style="background-color: #887191;"><code>greyishpurple</code></td>
</tr>
<tr>
<td style="background-color: #b5ce08;"><code>greenyellow</code></td>
<td style="background-color: #9bb53c;"><code>booger</code></td>
<td style="background-color: #5f9e8f;"><code>dullteal</code></td>
<td style="background-color: #89fe05;"><code>limegreen</code></td>
</tr>
<tr>
<td style="background-color: #1ef876;"><code>spearmint</code></td>
<td style="background-color: #65ab7c;"><code>tea</code></td>
<td style="background-color: #5a86ad;"><code>dustyblue</code></td>
<td style="background-color: #738595;"><code>steel</code></td>
</tr>
<tr>
<td style="background-color: #ff028d;"><code>hotpink</code></td>
<td style="background-color: #c2be0e;"><code>pukeyellow</code></td>
<td style="background-color: #ad03de;"><code>vibrantpurple</code></td>
<td style="background-color: #ff0789;"><code>strongpink</code></td>
</tr>
<tr>
<td style="background-color: #a88f59;"><code>darksand</code></td>
<td style="background-color: #69d84f;"><code>freshgreen</code></td>
<td style="background-color: #6140ef;"><code>purpleishblue</code></td>
<td style="background-color: #703be7;"><code>bluishpurple</code></td>
</tr>
<tr>
<td style="background-color: #76a973;"><code>dustygreen</code></td>
<td style="background-color: #ff474c;"><code>lightred</code></td>
<td style="background-color: #d0c101;"><code>uglyyellow</code></td>
<td style="background-color: #9a0eea;"><code>violet</code></td>
</tr>
<tr>
<td style="background-color: #069af3;"><code>azure</code></td>
<td style="background-color: #ff0490;"><code>electricpink</code></td>
<td style="background-color: #9900fa;"><code>vividpurple</code></td>
<td style="background-color: #c7c10c;"><code>vomityellow</code></td>
</tr>
<tr>
<td style="background-color: #d5b60a;"><code>darkyellow</code></td>
<td style="background-color: #ba6873;"><code>duskyrose</code></td>
<td style="background-color: #8ffe09;"><code>acidgreen</code></td>
<td style="background-color: #748b97;"><code>bluishgrey</code></td>
</tr>
<tr>
<td style="background-color: #665fd1;"><code>darkperiwinkle</code></td>
<td style="background-color: #6d5acf;"><code>lightindigo</code></td>
<td style="background-color: #5170d7;"><code>cornflowerblue</code></td>
<td style="background-color: #916e99;"><code>fadedpurple</code></td>
</tr>
<tr>
<td style="background-color: #7ea07a;"><code>greenygrey</code></td>
<td style="background-color: #d8863b;"><code>dullorange</code></td>
<td style="background-color: #d2bd0a;"><code>mustardyellow</code></td>
<td style="background-color: #fe019a;"><code>neonpink</code></td>
</tr>
<tr>
<td style="background-color: #247afd;"><code>clearblue</code></td>
<td style="background-color: #dbb40c;"><code>gold</code></td>
<td style="background-color: #ff9408;"><code>tangerine</code></td>
<td style="background-color: #9dff00;"><code>brightyellowgreen</code></td>
</tr>
<tr>
<td style="background-color: #cdc50a;"><code>dirtyyellow</code></td>
<td style="background-color: #fd4659;"><code>watermelon</code></td>
<td style="background-color: #da467d;"><code>darkishpink</code></td>
<td style="background-color: #3ae57f;"><code>weirdgreen</code></td>
</tr>
<tr>
<td style="background-color: #4efd54;"><code>lightneongreen</code></td>
<td style="background-color: #20f986;"><code>wintergreen</code></td>
<td style="background-color: #ae7181;"><code>mauve</code></td>
<td style="background-color: #ac9362;"><code>darkbeige</code></td>
</tr>
<tr>
<td style="background-color: #7bb274;"><code>fadedgreen</code></td>
<td style="background-color: #719f91;"><code>greyishteal</code></td>
<td style="background-color: #8d5eb7;"><code>deeplavender</code></td>
<td style="background-color: #61e160;"><code>lightishgreen</code></td>
</tr>
<tr>
<td style="background-color: #fe02a2;"><code>shockingpink</code></td>
<td style="background-color: #b0dd16;"><code>yellowishgreen</code></td>
<td style="background-color: #86a17d;"><code>greygreen</code></td>
<td style="background-color: #82a67d;"><code>greyishgreen</code></td>
</tr>
<tr>
<td style="background-color: #978a84;"><code>warmgrey</code></td>
<td style="background-color: #fc5a50;"><code>coral</code></td>
<td style="background-color: #947e94;"><code>purpleygrey</code></td>
<td style="background-color: #cf6275;"><code>rose</code></td>
</tr>
<tr>
<td style="background-color: #adf802;"><code>lemongreen</code></td>
<td style="background-color: #6fc276;"><code>softgreen</code></td>
<td style="background-color: #87ae73;"><code>sage</code></td>
<td style="background-color: #05ffa6;"><code>brightseagreen</code></td>
</tr>
<tr>
<td style="background-color: #a8ff04;"><code>electriclime</code></td>
<td style="background-color: #00fbb0;"><code>greenishturquoise</code></td>
<td style="background-color: #658cbb;"><code>fadedblue</code></td>
<td style="background-color: #fd5956;"><code>grapefruit</code></td>
</tr>
<tr>
<td style="background-color: #f0833a;"><code>dustyorange</code></td>
<td style="background-color: #c0737a;"><code>dustyrose</code></td>
<td style="background-color: #53fe5c;"><code>lightbrightgreen</code></td>
<td style="background-color: #ffad01;"><code>orangeyellow</code></td>
</tr>
<tr>
<td style="background-color: #fcb001;"><code>yelloworange</code></td>
<td style="background-color: #9c6da5;"><code>darklilac</code></td>
<td style="background-color: #fe01b1;"><code>brightpink</code></td>
<td style="background-color: #b1916e;"><code>palebrown</code></td>
</tr>
<tr>
<td style="background-color: #aaa662;"><code>khaki</code></td>
<td style="background-color: #8ee53f;"><code>kiwigreen</code></td>
<td style="background-color: #f2ab15;"><code>squash</code></td>
<td style="background-color: #88b378;"><code>sagegreen</code></td>
</tr>
<tr>
<td style="background-color: #ad0afd;"><code>brightviolet</code></td>
<td style="background-color: #3d7afd;"><code>lightishblue</code></td>
<td style="background-color: #448ee4;"><code>darkskyblue</code></td>
<td style="background-color: #f5bf03;"><code>golden</code></td>
</tr>
<tr>
<td style="background-color: #929591;"><code>grey</code></td>
<td style="background-color: #feb308;"><code>amber</code></td>
<td style="background-color: #c27e79;"><code>brownishpink</code></td>
<td style="background-color: #de7e5d;"><code>darkpeach</code></td>
</tr>
<tr>
<td style="background-color: #b2996e;"><code>dust</code></td>
<td style="background-color: #feb209;"><code>saffron</code></td>
<td style="background-color: #ffab0f;"><code>yellowishorange</code></td>
<td style="background-color: #9b5fc0;"><code>amethyst</code></td>
</tr>
<tr>
<td style="background-color: #3e82fc;"><code>dodgerblue</code></td>
<td style="background-color: #d46a7e;"><code>pinkish</code></td>
<td style="background-color: #f9bc08;"><code>goldenrod</code></td>
<td style="background-color: #ff724c;"><code>pinkishorange</code></td>
</tr>
<tr>
<td style="background-color: #c83cb9;"><code>purpleypink</code></td>
<td style="background-color: #be03fd;"><code>brightpurple</code></td>
<td style="background-color: #c69f59;"><code>camel</code></td>
<td style="background-color: #a4be5c;"><code>lightolivegreen</code></td>
</tr>
<tr>
<td style="background-color: #01f9c6;"><code>brightteal</code></td>
<td style="background-color: #cb00f5;"><code>hotpurple</code></td>
<td style="background-color: #8fb67b;"><code>lichen</code></td>
<td style="background-color: #ff6f52;"><code>orangepink</code></td>
</tr>
<tr>
<td style="background-color: #966ebd;"><code>deeplilac</code></td>
<td style="background-color: #8756e4;"><code>purpley</code></td>
<td style="background-color: #f504c9;"><code>hotmagenta</code></td>
<td style="background-color: #fcc006;"><code>marigold</code></td>
</tr>
<tr>
<td style="background-color: #02d8e9;"><code>aquablue</code></td>
<td style="background-color: #c1f80a;"><code>chartreuse</code></td>
<td style="background-color: #ff6163;"><code>coralpink</code></td>
<td style="background-color: #bbf90f;"><code>yellowgreen</code></td>
</tr>
<tr>
<td style="background-color: #ca7b80;"><code>dirtypink</code></td>
<td style="background-color: #13eac9;"><code>aqua</code></td>
<td style="background-color: #c6f808;"><code>greenyyellow</code></td>
<td style="background-color: #c77986;"><code>oldpink</code></td>
</tr>
<tr>
<td style="background-color: #cd7584;"><code>uglypink</code></td>
<td style="background-color: #fc824a;"><code>orangish</code></td>
<td style="background-color: #a66fb5;"><code>softpurple</code></td>
<td style="background-color: #fdb915;"><code>orangeyyellow</code></td>
</tr>
<tr>
<td style="background-color: #ddd618;"><code>pissyellow</code></td>
<td style="background-color: #c4a661;"><code>sandybrown</code></td>
<td style="background-color: #02ccfe;"><code>brightskyblue</code></td>
<td style="background-color: #aa23ff;"><code>electricpurple</code></td>
</tr>
<tr>
<td style="background-color: #cdfd02;"><code>greenishyellow</code></td>
<td style="background-color: #ff7855;"><code>melon</code></td>
<td style="background-color: #bc13fe;"><code>neonpurple</code></td>
<td style="background-color: #9cef43;"><code>kiwi</code></td>
</tr>
<tr>
<td style="background-color: #ffa62b;"><code>mango</code></td>
<td style="background-color: #c87f89;"><code>oldrose</code></td>
<td style="background-color: #cba560;"><code>sandbrown</code></td>
<td style="background-color: #2ee8bb;"><code>aquamarine</code></td>
</tr>
<tr>
<td style="background-color: #cc7a8b;"><code>duskypink</code></td>
<td style="background-color: #f0944d;"><code>fadedorange</code></td>
<td style="background-color: #96ae8d;"><code>greenishgrey</code></td>
<td style="background-color: #fb5581;"><code>warmpink</code></td>
</tr>
<tr>
<td style="background-color: #cfff04;"><code>neonyellow</code></td>
<td style="background-color: #ed0dd9;"><code>fuchsia</code></td>
<td style="background-color: #fd8d49;"><code>orangeish</code></td>
<td style="background-color: #c94cbe;"><code>pinkypurple</code></td>
</tr>
<tr>
<td style="background-color: #a484ac;"><code>heather</code></td>
<td style="background-color: #acbf69;"><code>lightolive</code></td>
<td style="background-color: #75fd63;"><code>lightergreen</code></td>
<td style="background-color: #d1768f;"><code>mutedpink</code></td>
</tr>
<tr>
<td style="background-color: #6488ea;"><code>softblue</code></td>
<td style="background-color: #ffc512;"><code>sunflower</code></td>
<td style="background-color: #a9be70;"><code>tangreen</code></td>
<td style="background-color: #efb435;"><code>macaroniandcheese</code></td>
</tr>
<tr>
<td style="background-color: #bff128;"><code>yellowygreen</code></td>
<td style="background-color: #89a0b0;"><code>blueygrey</code></td>
<td style="background-color: #a5a391;"><code>cement</code></td>
<td style="background-color: #ccad60;"><code>desert</code></td>
</tr>
<tr>
<td style="background-color: #fec615;"><code>goldenyellow</code></td>
<td style="background-color: #ce5dae;"><code>purplishpink</code></td>
<td style="background-color: #ada587;"><code>stone</code></td>
<td style="background-color: #85a3b2;"><code>bluegrey</code></td>
</tr>
<tr>
<td style="background-color: #6a79f7;"><code>cornflower</code></td>
<td style="background-color: #ac86a8;"><code>dustylavender</code></td>
<td style="background-color: #d725de;"><code>purplepink</code></td>
<td style="background-color: #aaff32;"><code>lime</code></td>
</tr>
<tr>
<td style="background-color: #04d9ff;"><code>neonblue</code></td>
<td style="background-color: #ffda03;"><code>sunfloweryellow</code></td>
<td style="background-color: #b9a281;"><code>taupe</code></td>
<td style="background-color: #a552e6;"><code>lightishpurple</code></td>
</tr>
<tr>
<td style="background-color: #d0e429;"><code>sicklyyellow</code></td>
<td style="background-color: #95a3a6;"><code>coolgrey</code></td>
<td style="background-color: #2afeb7;"><code>greenishcyan</code></td>
<td style="background-color: #ba9e88;"><code>mushroom</code></td>
</tr>
<tr>
<td style="background-color: #a8a495;"><code>greyish</code></td>
<td style="background-color: #afa88b;"><code>bland</code></td>
<td style="background-color: #a6c875;"><code>lightmossgreen</code></td>
<td style="background-color: #ff964f;"><code>pastelorange</code></td>
</tr>
<tr>
<td style="background-color: #ff796c;"><code>salmon</code></td>
<td style="background-color: #fedf08;"><code>dandelion</code></td>
<td style="background-color: #bffe28;"><code>lemonlime</code></td>
<td style="background-color: #a87dc2;"><code>wisteria</code></td>
</tr>
<tr>
<td style="background-color: #fe46a5;"><code>barbiepink</code></td>
<td style="background-color: #c88d94;"><code>greyishpink</code></td>
<td style="background-color: #f36196;"><code>mediumpink</code></td>
<td style="background-color: #d0fe1d;"><code>limeyellow</code></td>
</tr>
<tr>
<td style="background-color: #d767ad;"><code>palemagenta</code></td>
<td style="background-color: #c9ae74;"><code>sandstone</code></td>
<td style="background-color: #f6688e;"><code>rosypink</code></td>
<td style="background-color: #0bf9ea;"><code>brightaqua</code></td>
</tr>
<tr>
<td style="background-color: #c3909b;"><code>greypink</code></td>
<td style="background-color: #ff08e8;"><code>brightmagenta</code></td>
<td style="background-color: #fdaa48;"><code>lightorange</code></td>
<td style="background-color: #76ff7b;"><code>lightgreen</code></td>
</tr>
<tr>
<td style="background-color: #53fca1;"><code>seagreen</code></td>
<td style="background-color: #c7ac7d;"><code>toupe</code></td>
<td style="background-color: #d1b26f;"><code>tan</code></td>
<td style="background-color: #d58a94;"><code>dustypink</code></td>
</tr>
<tr>
<td style="background-color: #a55af4;"><code>lighterpurple</code></td>
<td style="background-color: #ef1de7;"><code>pinkpurple</code></td>
<td style="background-color: #56fca2;"><code>lightgreenblue</code></td>
<td style="background-color: #fdb147;"><code>butterscotch</code></td>
</tr>
<tr>
<td style="background-color: #9af764;"><code>lightgrassgreen</code></td>
<td style="background-color: #c292a1;"><code>lightmauve</code></td>
<td style="background-color: #d648d7;"><code>pinkishpurple</code></td>
<td style="background-color: #df4ec8;"><code>purpleishpink</code></td>
</tr>
<tr>
<td style="background-color: #fe7b7c;"><code>salmonpink</code></td>
<td style="background-color: #d99b82;"><code>pinkishtan</code></td>
<td style="background-color: #beae8a;"><code>putty</code></td>
<td style="background-color: #d5869d;"><code>dullpink</code></td>
</tr>
<tr>
<td style="background-color: #cfaf7b;"><code>fawn</code></td>
<td style="background-color: #ffa756;"><code>paleorange</code></td>
<td style="background-color: #fffd01;"><code>brightyellow</code></td>
<td style="background-color: #00ffff;"><code>cyan</code></td>
</tr>
<tr>
<td style="background-color: #b1d27b;"><code>paleolivegreen</code></td>
<td style="background-color: #82cbb2;"><code>paleteal</code></td>
<td style="background-color: #78d1b6;"><code>seafoamblue</code></td>
<td style="background-color: #ffdf22;"><code>sunyellow</code></td>
</tr>
<tr>
<td style="background-color: #bccb7a;"><code>greenishtan</code></td>
<td style="background-color: #c875c4;"><code>orchid</code></td>
<td style="background-color: #8f8ce7;"><code>perrywinkle</code></td>
<td style="background-color: #fd798f;"><code>carnation</code></td>
</tr>
<tr>
<td style="background-color: #0ffef9;"><code>brightturquoise</code></td>
<td style="background-color: #b9cc81;"><code>paleolive</code></td>
<td style="background-color: #8cfd7e;"><code>eastergreen</code></td>
<td style="background-color: #8b88f8;"><code>lavenderblue</code></td>
</tr>
<tr>
<td style="background-color: #fe828c;"><code>blushpink</code></td>
<td style="background-color: #d3b683;"><code>verylightbrown</code></td>
<td style="background-color: #63f7b4;"><code>lightgreenishblue</code></td>
<td style="background-color: #8e82fe;"><code>periwinkle</code></td>
</tr>
<tr>
<td style="background-color: #fff917;"><code>sunnyyellow</code></td>
<td style="background-color: #ffff14;"><code>yellow</code></td>
<td style="background-color: #c9d179;"><code>greenishbeige</code></td>
<td style="background-color: #a9f971;"><code>springgreen</code></td>
</tr>
<tr>
<td style="background-color: #b1ff65;"><code>palelimegreen</code></td>
<td style="background-color: #ff69af;"><code>bubblegumpink</code></td>
<td style="background-color: #aefd6c;"><code>lightlime</code></td>
<td style="background-color: #b36ff6;"><code>lighturple</code></td>
</tr>
<tr>
<td style="background-color: #f4d054;"><code>maize</code></td>
<td style="background-color: #f7879a;"><code>rosepink</code></td>
<td style="background-color: #26f7fd;"><code>brightlightblue</code></td>
<td style="background-color: #e78ea5;"><code>pigpink</code></td>
</tr>
<tr>
<td style="background-color: #aeff6e;"><code>keylime</code></td>
<td style="background-color: #76fda8;"><code>lightbluishgreen</code></td>
<td style="background-color: #b790d4;"><code>palepurple</code></td>
<td style="background-color: #ffb16d;"><code>apricot</code></td>
</tr>
<tr>
<td style="background-color: #d94ff5;"><code>heliotrope</code></td>
<td style="background-color: #c8aca9;"><code>pinkishgrey</code></td>
<td style="background-color: #f29e8e;"><code>blush</code></td>
<td style="background-color: #b9ff66;"><code>lightlimegreen</code></td>
</tr>
<tr>
<td style="background-color: #7af9ab;"><code>seafoamgreen</code></td>
<td style="background-color: #ff6cb5;"><code>bubblegum</code></td>
<td style="background-color: #c95efb;"><code>brightlilac</code></td>
<td style="background-color: #cbf85f;"><code>pear</code></td>
</tr>
<tr>
<td style="background-color: #e2ca76;"><code>sand</code></td>
<td style="background-color: #f1f33f;"><code>offyellow</code></td>
<td style="background-color: #ff9a8a;"><code>peachypink</code></td>
<td style="background-color: #8f99fb;"><code>periwinkleblue</code></td>
</tr>
<tr>
<td style="background-color: #ff7fa7;"><code>carnationpink</code></td>
<td style="background-color: #eedc5b;"><code>dullyellow</code></td>
<td style="background-color: #c760ff;"><code>brightlavender</code></td>
<td style="background-color: #80f9ad;"><code>seafoam</code></td>
</tr>
<tr>
<td style="background-color: #de9dac;"><code>fadedpink</code></td>
<td style="background-color: #fe86a4;"><code>rosa</code></td>
<td style="background-color: #8cff9e;"><code>babygreen</code></td>
<td style="background-color: #9be5aa;"><code>hospitalgreen</code></td>
</tr>
<tr>
<td style="background-color: #ffb07c;"><code>peach</code></td>
<td style="background-color: #7efbb3;"><code>lightbluegreen</code></td>
<td style="background-color: #f7d560;"><code>lightmustard</code></td>
<td style="background-color: #bf77f6;"><code>lightpurple</code></td>
</tr>
<tr>
<td style="background-color: #fc86aa;"><code>pinky</code></td>
<td style="background-color: #9dbcd4;"><code>lightgreyblue</code></td>
<td style="background-color: #8fff9f;"><code>mintgreen</code></td>
<td style="background-color: #75bbfd;"><code>skyblue</code></td>
</tr>
<tr>
<td style="background-color: #befd73;"><code>palelime</code></td>
<td style="background-color: #c071fe;"><code>easterpurple</code></td>
<td style="background-color: #fffd37;"><code>sunshineyellow</code></td>
<td style="background-color: #fdff38;"><code>lemonyellow</code></td>
</tr>
<tr>
<td style="background-color: #fddc5c;"><code>lightgold</code></td>
<td style="background-color: #90e4c1;"><code>lightteal</code></td>
<td style="background-color: #90fda9;"><code>foamgreen</code></td>
<td style="background-color: #dd85d7;"><code>lavenderpink</code></td>
</tr>
<tr>
<td style="background-color: #7bc8f6;"><code>lightblue</code></td>
<td style="background-color: #b7e1a1;"><code>lightgreygreen</code></td>
<td style="background-color: #fea993;"><code>lightsalmon</code></td>
<td style="background-color: #41fdfe;"><code>brightcyan</code></td>
</tr>
<tr>
<td style="background-color: #fffe40;"><code>canaryyellow</code></td>
<td style="background-color: #98f6b0;"><code>lightseagreen</code></td>
<td style="background-color: #7ef4cc;"><code>lightturquoise</code></td>
<td style="background-color: #7bfdc7;"><code>lightaquamarine</code></td>
</tr>
<tr>
<td style="background-color: #8ab8fe;"><code>carolinablue</code></td>
<td style="background-color: #ff81c0;"><code>pink</code></td>
<td style="background-color: #fafe4b;"><code>bananayellow</code></td>
<td style="background-color: #fce166;"><code>sandyellow</code></td>
</tr>
<tr>
<td style="background-color: #c4fe82;"><code>lightpeagreen</code></td>
<td style="background-color: #c0fa8b;"><code>pistachio</code></td>
<td style="background-color: #f1da7a;"><code>sandy</code></td>
<td style="background-color: #b1fc99;"><code>palelightgreen</code></td>
</tr>
<tr>
<td style="background-color: #fdde6c;"><code>palegold</code></td>
<td style="background-color: #7bf2da;"><code>tiffanyblue</code></td>
<td style="background-color: #ccfd7f;"><code>lightyellowgreen</code></td>
<td style="background-color: #82cafc;"><code>sky</code></td>
</tr>
<tr>
<td style="background-color: #c2ff89;"><code>lightyellowishgreen</code></td>
<td style="background-color: #ffb19a;"><code>palesalmon</code></td>
<td style="background-color: #ff63e9;"><code>candypink</code></td>
<td style="background-color: #f075e6;"><code>purplypink</code></td>
</tr>
<tr>
<td style="background-color: #b0ff9d;"><code>pastelgreen</code></td>
<td style="background-color: #9ffeb0;"><code>mint</code></td>
<td style="background-color: #fdff52;"><code>lemon</code></td>
<td style="background-color: #faee66;"><code>yellowish</code></td>
</tr>
<tr>
<td style="background-color: #c48efd;"><code>liliac</code></td>
<td style="background-color: #fa5ff7;"><code>lightmagenta</code></td>
<td style="background-color: #ffe36e;"><code>yellowtan</code></td>
<td style="background-color: #b2fba5;"><code>lightpastelgreen</code></td>
</tr>
<tr>
<td style="background-color: #c1fd95;"><code>celery</code></td>
<td style="background-color: #a6fbb2;"><code>lightmintgreen</code></td>
<td style="background-color: #bcecac;"><code>lightsage</code></td>
<td style="background-color: #c79fef;"><code>lavender</code></td>
</tr>
<tr>
<td style="background-color: #c5c9c7;"><code>silver</code></td>
<td style="background-color: #fb5ffc;"><code>violetpink</code></td>
<td style="background-color: #fbdd7e;"><code>wheat</code></td>
<td style="background-color: #6dedfd;"><code>robinsegg</code></td>
</tr>
<tr>
<td style="background-color: #bcf5a6;"><code>washedoutgreen</code></td>
<td style="background-color: #bdf8a3;"><code>teagreen</code></td>
<td style="background-color: #a7ffb5;"><code>lightseafoamgreen</code></td>
<td style="background-color: #ca9bf7;"><code>babypurple</code></td>
</tr>
<tr>
<td style="background-color: #a0febf;"><code>lightseafoam</code></td>
<td style="background-color: #fdee73;"><code>sandyyellow</code></td>
<td style="background-color: #fdff63;"><code>canary</code></td>
<td style="background-color: #a2bffe;"><code>pastelblue</code></td>
</tr>
<tr>
<td style="background-color: #b7c9e2;"><code>lightbluegrey</code></td>
<td style="background-color: #e6daa6;"><code>beige</code></td>
<td style="background-color: #8cffdb;"><code>lightaqua</code></td>
<td style="background-color: #caa0ff;"><code>pastelpurple</code></td>
</tr>
<tr>
<td style="background-color: #fcf679;"><code>straw</code></td>
<td style="background-color: #cea2fd;"><code>lilac</code></td>
<td style="background-color: #fdb0c0;"><code>softpink</code></td>
<td style="background-color: #fffe71;"><code>pastelyellow</code></td>
</tr>
<tr>
<td style="background-color: #a2cffe;"><code>babyblue</code></td>
<td style="background-color: #fffd74;"><code>butteryellow</code></td>
<td style="background-color: #b6ffbb;"><code>lightmint</code></td>
<td style="background-color: #befdb7;"><code>celadon</code></td>
</tr>
<tr>
<td style="background-color: #fffd78;"><code>custard</code></td>
<td style="background-color: #a5fbd5;"><code>paleturquoise</code></td>
<td style="background-color: #ceaefa;"><code>paleviolet</code></td>
<td style="background-color: #c8ffb0;"><code>lightlightgreen</code></td>
</tr>
<tr>
<td style="background-color: #fffe7a;"><code>lightyellow</code></td>
<td style="background-color: #c7fdb5;"><code>palegreen</code></td>
<td style="background-color: #8af1fe;"><code>robineggblue</code></td>
<td style="background-color: #fcfc81;"><code>yellowishtan</code></td>
</tr>
<tr>
<td style="background-color: #e6f2a2;"><code>lightkhaki</code></td>
<td style="background-color: #ffff7e;"><code>banana</code></td>
<td style="background-color: #feff7f;"><code>fadedyellow</code></td>
<td style="background-color: #b1d1fc;"><code>powderblue</code></td>
</tr>
<tr>
<td style="background-color: #ffff81;"><code>butter</code></td>
<td style="background-color: #fffa86;"><code>manilla</code></td>
<td style="background-color: #98eff9;"><code>robinseggblue</code></td>
<td style="background-color: #ffb2d0;"><code>powderpink</code></td>
</tr>
<tr>
<td style="background-color: #ffff84;"><code>paleyellow</code></td>
<td style="background-color: #c1c6fc;"><code>lightperiwinkle</code></td>
<td style="background-color: #fdc1c5;"><code>palerose</code></td>
<td style="background-color: #ffb7ce;"><code>babypink</code></td>
</tr>
<tr>
<td style="background-color: #d6b4fc;"><code>lightviolet</code></td>
<td style="background-color: #ffbacd;"><code>pastelpink</code></td>
<td style="background-color: #ffd8b1;"><code>lightpeach</code></td>
<td style="background-color: #cffdbc;"><code>verypalegreen</code></td>
</tr>
<tr>
<td style="background-color: #d8dcd6;"><code>lightgrey</code></td>
<td style="background-color: #fff39a;"><code>darkcream</code></td>
<td style="background-color: #d1ffbd;"><code>verylightgreen</code></td>
<td style="background-color: #ffc5cb;"><code>lightrose</code></td>
</tr>
<tr>
<td style="background-color: #ffe5ad;"><code>palepeach</code></td>
<td style="background-color: #fef69e;"><code>buff</code></td>
<td style="background-color: #fbeeac;"><code>lighttan</code></td>
<td style="background-color: #dfc5fe;"><code>lightlavender</code></td>
</tr>
<tr>
<td style="background-color: #b8ffeb;"><code>paleaqua</code></td>
<td style="background-color: #acfffc;"><code>lightcyan</code></td>
<td style="background-color: #fefcaf;"><code>parchment</code></td>
<td style="background-color: #ffcfdc;"><code>palepink</code></td>
</tr>
<tr>
<td style="background-color: #efc0fe;"><code>lightlavendar</code></td>
<td style="background-color: #e4cbff;"><code>palelilac</code></td>
<td style="background-color: #ffd1df;"><code>lightpink</code></td>
<td style="background-color: #b7fffa;"><code>palecyan</code></td>
</tr>
<tr>
<td style="background-color: #bdf6fe;"><code>paleskyblue</code></td>
<td style="background-color: #c3fbf4;"><code>duckeggblue</code></td>
<td style="background-color: #fffeb6;"><code>lightbeige</code></td>
<td style="background-color: #ffffb6;"><code>creme</code></td>
</tr>
<tr>
<td style="background-color: #edc8ff;"><code>lightlilac</code></td>
<td style="background-color: #c4fff7;"><code>eggshellblue</code></td>
<td style="background-color: #eecffe;"><code>palelavender</code></td>
<td style="background-color: #fffcc4;"><code>eggshell</code></td>
</tr>
<tr>
<td style="background-color: #ffffc2;"><code>cream</code></td>
<td style="background-color: #f6cefc;"><code>verylightpurple</code></td>
<td style="background-color: #c6fcff;"><code>lightskyblue</code></td>
<td style="background-color: #cafffb;"><code>lightlightblue</code></td>
</tr>
<tr>
<td style="background-color: #feffca;"><code>ecru</code></td>
<td style="background-color: #fff9d0;"><code>pale</code></td>
<td style="background-color: #ffffcb;"><code>ivory</code></td>
<td style="background-color: #fed0fc;"><code>palemauve</code></td>
</tr>
<tr>
<td style="background-color: #d0fefe;"><code>paleblue</code></td>
<td style="background-color: #d6fffa;"><code>ice</code></td>
<td style="background-color: #d4ffff;"><code>reallylightblue</code></td>
<td style="background-color: #d5ffff;"><code>verylightblue</code></td>
</tr>
<tr>
<td style="background-color: #d6fffe;"><code>verypaleblue</code></td>
<td style="background-color: #d7fffe;"><code>iceblue</code></td>
<td style="background-color: #ffffe4;"><code>offwhite</code></td>
<td style="background-color: #fff4f2;"><code>verylightpink</code></td>
</tr>
<tr>
<td style="background-color: #fdfdfe;"><code>palegrey</code></td>
<td style="background-color: #ffffff;"><code>white</code></td>
</tr>
</table>
