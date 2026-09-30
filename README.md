*This project has been created as part of the 42 curriculum by msars.*

# &#x1F681; Fly-in

![](img/the_impossible_dream.gif)

## Description

A Python profram to find drone routes for a given map.

## Instructions

Run the program with
```
uv run -m fly_in [-n] <map_file_path>
```
`<map_file_path>` should be the path of a valid map file, in the sense of the subject text. For non-valid maps an error is thrown.

The program prints a series of log messages representing the drone movements. Without the flag `-n` or `--no video`, also a MP4 video file with a visual representation is put in the directory `./video/`.

With the first run, `uv` installs all the necessary packages fist.

### Makefile Rules

The program can also be run with make as:
```
make run MAP=<map_file_path>
```
(The `--no-video` flag is not accessible here.)
The usual other `make` rules `install`, `debug`, `clean`, `lint`, and `lint-strict` are implemented as well.

### Example

An example for a simple map file is:
```
nb_drones: 2

start_hub: start 0 0 [color=#005f00]
hub: hub 2 1 [max_drones=2 zone=priority color=#00001f]
end_hub: goal 4 0 [color=rainbow]

connection: start-hub [max_link_capacity=2]
connection: hub-goal
```
![](img/simple_map.gif)


## Algorithm

## Visual Representation

## Resources

