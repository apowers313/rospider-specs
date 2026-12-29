<!--
title: "Mapping and navigation: maps and views"
description: "The files that mapping leaves behind and a person looks at -- form and place of the maps, a first map by hand, the program map_save, and the eight view files of RViz with every display."
part: rebuild
status: draft
order: 67
group: The robot programs
-->
# Mapping and navigation: maps and views

A stored map carries the floor from mapping, which draws it, to navigation, which finds its way on it. A view shows both to a person: it is a settings file for RViz, the viewer of ROS 2, and a click in it can send the robot to a place.

Public programs write and read the maps, so three things are left for you to make: a map of your own floor, the small program `map_save` that stores a map when a button is pressed, and eight view files. Remember one thing: the maker's program always saves under the name `map_01`, and so replaces the map of that name.

This page rests on the files of the examined robot and on the source of the public programs, which were read. Nothing here was run on the robot. Read first: [mapping and navigation set-up](mapping-and-navigation-setup.md), which holds the start files and settings of the two packages, `slam` and `navigation`, that these things belong to.

The drawing shows one map on its way from top to bottom. A view stands at both ends: its button saves the map, and later a click in it gives the goal.

```mermaid
flowchart TB
  M["mapping program<br/>/slam_toolbox"] -->|"/map"| V1["view while mapping<br/>(RViz)"]
  V1 -->|"button Save Map"| S["map_save"]
  S -->|"runs"| C["map_saver_cli"]
  M -->|"/map"| C
  C -->|"writes"| F["map_01.pgm<br/>map_01.yaml"]
  F -->|"read at start"| N["navigation<br/>(Nav2)"]
  N -->|"/map, paths"| V2["view while navigating<br/>(RViz)"]
  V2 -->|"goal"| N
```

## How a map gets from the lidar to a goal

Follow one map. The desktop icon SLAM starts three things that matter here: the mapping program `/slam_toolbox`, a view, and `map_save`. The mapping program publishes the growing map on the topic `/map`; a topic is a named stream of messages that any program can read. The view draws it while you walk the robot around.

You then press the button "Save Map" in the view. It calls a service, a named request that a ROS 2 program answers, and `map_save` answers this one. It starts `map_saver_cli`, a ready-made command of Nav2, the public navigation software. That command takes the map from `/map` and writes two files, a picture and a text.

Later you start navigation with the name of that map. Nav2 loads the two files and takes the robot to stand at the point 0, 0 of the map, which is where mapping began. Another view shows the map, the obstacles and the planned path. You click a goal in it, and Nav2 walks the robot there.

Three things follow:

- Save the map while mapping still runs, because the saver takes it from the mapping program.
- The name is the only link between the two halves. The desktop icon Navigation opens `map_01`, so that name must exist.
- A view holds no map, only what to draw and where a click goes. You can therefore make all eight by hand, but the topic of the click must be right.

How this is known: Hiwonder's code and the source of the public programs; not tried.

## What you need

All of this software is ready-made ROS 2 packages, and the [container image](../software/container.md) already holds it. Take these versions, because the descriptions on this page hold for them. [ROS 2 set-up](ros-setup.md#what-you-need) says from which dated copy of the package archive to get them.

| Package | Version on the examined robot | What it is needed for |
|---|---|---|
| `ros-humble-nav2-map-server` | 1.1.14 | writes and reads the maps |
| `ros-humble-slam-toolbox` | 2.6.8 | makes the map; brings the view's panel with the button and the type of the service |
| `ros-humble-rviz2`, `ros-humble-rviz-common`, `ros-humble-rviz-default-plugins` | 11.2.12 | the viewer and its usual displays |
| `ros-humble-nav2-rviz-plugins` | 1.1.14 | Nav2's panel and goal tool in the four files that begin with `navigation` |
| `ros-humble-rtabmap-rviz-plugins` | 0.22.1 | two displays in the two files named `rtabmap.rviz` |

`map_save` also needs `rclpy` and `std_srvs`, which are part of ROS 2. How the two packages are laid out and what they must name as dependencies is on [the two packages](mapping-and-navigation-setup.md#the-two-packages).

How this is known: measured, the [list of installed packages](../evidence/2026-12-29-computer-and-container/container-packages.txt).

## Maps

The map comes first, because navigation cannot start without one: until a map is stored, it ends with a missing file. The maps lie in `~/ros2_ws/src/slam/maps` in the container. Each is a pair of files with the same name, a gray picture `.pgm` and a text file `.yaml`.

### What the two files hold

Nav2's `map_saver_cli` writes both. The picture (PGM, type `P5`, 255 levels) has one pixel for each cell, a square of floor of 0.05 m. Its gray value says what is there: 0 is an obstacle, 254 is free floor, 205 is not known. The text file has seven lines and says how to read the picture:

| Line in the robot's files | What it says |
|---|---|
| `image: map_01.pgm` | the name of the picture beside it |
| `mode: trinary` | a cell is one of three things: obstacle, free or not known |
| `resolution: 0.05` | width of a cell in meters |
| `origin`: `[-10.7, -9.91, 0]` | place of the lower left corner, x and y in meters, and its turn, always a plain 0; x and y differ from map to map |
| `negate: 0` | the same in all four files |
| `occupied_thresh: 0.65` | a cell whose share of black is above this is an obstacle |
| `free_thresh: 0.25` | a cell whose share of black is below this is free floor |

The share of black is (255 - gray value) / 255, so 0 for white and 1 for black.

**In your own maps change the last line to `free_thresh: 0.19` after saving,** as soon as navigation has worked once with the original's 0.25. This order belongs to the [second list of repairs](mapping-and-navigation-tests.md#repairs-that-change-how-the-robot-maps-or-walks), because the change makes the robot choose other paths. With 0.25 all unknown cells come back as free floor, so a path may lead through places that the lidar never saw (inferred; [why](file-formats.md#maps)). The same page gives both files byte by byte. One detail matters only for an exact copy: the last line of the robot's text files has no line feed.

### From a cell to a place on the floor

You need this step to draw into a map or to read a place out of it. The point 0, 0 is where mapping began, x points to the right in the picture and y up. The middle of a cell lies at

`x = origin_x + (c + 0.5) * 0.05` and `y = origin_y + (H - r - 0.5) * 0.05`, in meters.

Here `c` is the column and `r` the row of the cell, both counted from 0 and `r` from the top, `H` is the height of the picture in cells, and `origin_x` and `origin_y` are the first two values of `origin`.

### The robot's four maps

Do not try to copy the maps that are on the robot, because they show rooms of the maker's and are of no use elsewhere. Only two of their names count: the desktop icon and most examples open `map_01`, and one example opens `map_03`. Make a map of your own floor and save it under `map_01`. The table serves to recognize the originals:

| Map | Cells, wide by high | Origin x, y (m) | Size of the picture file (bytes) |
|---|---|---|---|
| `map_01` | not known; 161040 cells in all | -10.7, -9.91 | 161055 |
| `map_011` | 402 by 318 | -10.9, -8.86 | 127851 |
| `map_03` | 151 by 483 | -1.28, -13.7 | 72948 |
| `map_09` | 63 by 59 | -0.734, -2.37 | 3730 |

The map named `map_01` in the public code is another one: 311 by 464 cells, origin -3.09, -7.47.

### A first map by hand

You may want to see navigation start before you have mapped anything. An empty room drawn by hand is enough for that (not tried on the robot). Take care with the last two steps:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

1. Write the picture `map_01.pgm`: the lines `P5`, `100 100` and `255`, then 10000 bytes, 0 for the outermost cells and 254 for the rest. The file has 10015 bytes in all. If a map of that name is stored already, keep a copy of it first.
2. Write the seven lines of `map_01.yaml` beside it as in the table above, with `origin: [-2.5, -2.5, 0]`.
3. Rest the robot on a stand with its legs and arm free, because the start of navigation moves them.
4. [Stop the robot's programs](../software/operations.md#stop-the-robots-programs) and [start navigation](../api/maker-applications.md#mapping-and-navigation).

The two files describe an empty room of 5 by 5 m with the robot in the middle. Give no goal on it, because the map does not show your floor. Replace it as soon as you have a real one.

How this is known: the file sizes and the text files were read on the examined robot. The widths and heights come from the public pictures, which are the robot's but for `map_01`.

## The program `map_save`

A real map needs something that stores it, and it must do so while mapping still runs. The [SLAM starter](helper-scripts.md#the-slam-starter), the script behind the desktop icon, therefore runs `map_save` beside the mapping program, so that a button in the view can do it. `map_save` is one node, `map_save_node`; a node is a running ROS 2 program under its own name.

### What it offers

Other programs reach it only through two services:

| Service | Type | Request | Reply |
|---|---|---|---|
| `/slam_toolbox/save_map` | `slam_toolbox/srv/SaveMap` | `name`, of type `std_msgs/msg/String` | `result`, a `uint8`: 0 saved, 1 no map yet, 255 failed |
| `~/init_finish` | `std_srvs/srv/Trigger` | empty | `success` true |

The `~` stands for the node's own name, so the second service is `/map_save_node/init_finish`.

### What it does

The original does the following. Its command replaces the stored `map_01` without asking, so copy the two files first if you want to keep them.

1. At the start it offers both services and writes the word `start` to its log, at the level INFO and in bright green (`ESC[1;32m` before the word, `ESC[0m` after it).
2. On each call of `/slam_toolbox/save_map` it writes `save map` to its log in the same way. Then it runs this command in a shell, in the folder `~/ros2_ws/src/slam/maps` (not tried on the robot):

   ```sh
   ros2 run nav2_map_server map_saver_cli -f "map_01" --ros-args -p map_subscribe_transient_local:=true
   ```

3. It waits for the end of the command and replies with `result` 0, whatever happened. It ignores the name in the request.
4. On each call of `~/init_finish` it replies `success` true.

The parameter at the end of the command asks for the kind of delivery that ROS 2 calls [transient local](../api/ros2-basics.md#delivery-settings). The saver then also gets a map that was sent before it started.

### Two programs answer the same call

slam_toolbox offers `/slam_toolbox/save_map` as well, so one press of the button reaches both programs. slam_toolbox saves under the typed name in the folder in which it was started, and `map_save` replaces `map_01` (inferred; [known problem](mapping-and-navigation-setup.md#two-programs-answer-the-button-save-map)). Let only one of them own the name in your copy. If that is to be `map_save`, [give the mapping program the other name](mapping-and-navigation-setup.md#2-d-mapping-slamlaunchpy-and-slam_baselaunchpy) that its start file already prepares.

The button tells you nothing about success either way. The panel does not look at the result, and only prints a warning if no answer came within 5 s. Look into the folder after saving.

In a rebuild return a true result: 0 if the command ended with exit code 0, else 255. You cannot return 1, because the exit code does not tell a missing map from another failure.

How this is known: Hiwonder's code, and the source of [slam_toolbox](../overview/references.md#slam-toolbox-source) 2.6.8 for its service and its panel.

## Views

With a map stored, a view lets you look at it and use it. A view file names the topics to draw, the look of each, and the topic on which a click publishes. It holds nothing else that matters, so make the files by hand: open RViz, add the displays below from the menu "Add", set their topics, and save under the file's name.

### What all eight share

Set these once and start each file from the result:

- the fixed frame `map`, which is the coordinate system that everything is drawn in
- background 48, 48, 48 and 30 pictures a second
- a grid of 1 m cells and the scan `/scan`
- a view that circles the middle
- the panel of slam_toolbox, with the button "Save Map"
- a tool that gives a start position on `/initialpose` (uncertainty 0.25, 0.25 and 0.0685) and one that gives a point on `/clicked_point`

### Which file shows what

Find the row by what starts the view. The files whose names begin with `slam` or `navigation` are for a flat floor map. The two named `rtabmap.rviz` are for the 3-D map of RTAB-Map, the second mapping program.

| File | Opened by | Shown besides grid and scan |
|---|---|---|
| `slam/rviz/slam.rviz` | `rviz_slam.launch.py` | robot model, `/map`, coordinate frames (off) |
| `slam/rviz/slam_desktop.rviz` | the desktop icon SLAM | robot model, `/map` |
| `slam/rviz/rtabmap.rviz` | `rviz_rtabmap.launch.py` | robot model, `/map`, frames (off), RTAB-Map's cloud `/mapData` and graph `/mapGraph` |
| `navigation/rviz/navigation.rviz` | `rviz_navigation.launch.py` | robot model, `/map`, both obstacle maps, paths `/global_plan` and `/local_plan`, `/waypoints` |
| `navigation/rviz/navigation_desktop.rviz` | the desktop icon Navigation | `/map`, both obstacle maps, paths `/plan` and `/local_plan`, `/waypoints`, `/odom`, the outline on both maps; robot model and goal (off) |
| `navigation/rviz/navigation_controller.rviz` | `llm_control_progress.launch.py`, a language model example, [when it navigates](large-model-programs-functions-and-demonstrations.md) | as `navigation.rviz`, but with `/plan` in place of `/global_plan` and `/path_point` in place of `/waypoints`, and the camera picture |
| `navigation/rviz/navigation_transport.rviz` | [the transport examples](example-programs-transport.md#the-map-view) | as `navigation_controller.rviz`, but with the picture `/automatic_pick/image_result` |
| `navigation/rviz/rtabmap.rviz` | `rviz_rtabmap_navigation.launch.py` | robot model, `/map`, cloud, graph and `/plan` |

"Off" means that the display is in the file but switched off. These topics need a word:

- **Obstacle maps** are Nav2's two pictures of what the robot must keep away from: `/global_costmap/costmap` for the planner and `/local_costmap/costmap` for the program that follows the path. The outline is the robot's footprint on each of them, `/local_costmap/published_footprint` and `/global_costmap/published_footprint`, [a point of 1 cm radius](mapping-and-navigation-setup.md#the-two-obstacle-maps) in Nav2's settings.
- **Paths:** `/plan` is the planner's path. `/global_plan` and `/local_plan` come from the TEB follower, the program that follows the path: the path it was given, and what it means to do next.
- **`/odom`** is the robot's estimate of its own movement, and `/path_point` is a flag at the goal. `/waypoints` carries markers too. Nav2's panel in the same view sends them, when you choose several places there, so without that panel the display stays empty.
- **The robot model** comes from `robot_description`, and the camera picture from `/depth_cam/rgb/image_raw`.

### Where a click on a goal goes

While navigation runs, the goal tool makes the robot walk, so its topic is the one setting of a view that you must get right. In six files it publishes on `/goal_pose`, which Nav2 reads.

In `navigation_controller.rviz` and `navigation_transport.rviz` it publishes on `/nav_goal`, because there a program of the maker takes the goal and not Nav2. With the wrong topic that program never hears of the goal. The four files that begin with `navigation` also have Nav2's own goal tool, which goes straight to Nav2.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

This concerns every goal, because Nav2 ends each one with a velocity of zero. [Stop the robot](../api/walking.md#stop-the-robot) yourself when it has arrived.

### Delivery settings

A display stays empty if it asks for a [kind of delivery](../api/ros2-basics.md#delivery-settings) that its topic does not offer, or if it comes too late for a message that is sent only once. The originals ask for this:

| Topic | Files | Asks for |
|---|---|---|
| `/scan` | the four that begin with `navigation` | best effort |
| `/map` | the five of `navigation` | transient local, the kind that late listeners need |
| `/map` | the three of `slam` | volatile, so nothing that was sent earlier |
| `/scan` | the other four | reliable and volatile |
| `/map_updates`, which belongs to the display of `/map` | the four that begin with `navigation` | best effort and transient local |
| all other displays, also `/map_updates` in the other four | all | reliable and volatile |
| `/global_costmap/costmap_updates` and `/local_costmap/costmap_updates`, which belong to the displays of the obstacle maps | the four that begin with `navigation` | reliable and volatile |

`/map` is asked for as reliable, except in `navigation_controller.rviz` and `navigation_transport.rviz`. There the choice is left to the system (`System Default`), which works as well.

Each keeps the last 5 messages, but `/map` and `/map_updates` keep 1 in the four files that begin with `navigation`.

Change two of these in your files, so that a view opened late still shows everything: ask for the robot model, and in the files of `slam` for `/map`, as transient local ([why](launch-tree-views.md#the-view-files)).

### The four start files

The maker gives four of the views a start file of their own. Each only runs `rviz2 rviz2 -d <file>`, where the second word is ignored:

| Start file, with the ending `.launch.py` | Opens |
|---|---|
| `rviz_slam` | `slam.rviz` |
| `rviz_rtabmap` | `rtabmap.rviz` of `slam` |
| `rviz_navigation` | `navigation.rviz` |
| `rviz_rtabmap_navigation` | `rtabmap.rviz` of `navigation` |

### Class and look of each display

RViz names each display by a class, which stands in the menu "Add" and as `Class` in the file. You need the class to add the right display. The look changes nothing but the picture, so follow it only if your copy is to look alike.

<details>
<summary>Classes, sizes and colors of all displays, panels and tools (10 rows)</summary>

| Shown | Class | Look |
|---|---|---|
| Grid | `rviz_default_plugins/Grid` | 10 by 10 cells in `slam.rviz` and `slam_desktop.rviz`, 100 by 100 elsewhere; gray 160, 160, 164; Alpha 0.5 |
| Scan | `rviz_default_plugins/LaserScan` | colored by intensity; flat squares of 0.04 m in the same two files, points of 3 pixels elsewhere |
| Robot model, frames | `rviz_default_plugins/RobotModel`, `rviz_default_plugins/TF` | as RViz makes them |
| `/map`, obstacle maps | `rviz_default_plugins/Map` | Alpha 0.7; color scheme `map`, but `costmap` for the global obstacle map in `navigation.rviz` and for the local one in the other three. |
| Paths | `rviz_default_plugins/Path` | flat bands 0.03 m wide, the planner's green (25, 255, 0), the local one blue (0, 0, 255); in `rtabmap.rviz` a thin green line |
| `/waypoints`, `/path_point` | `rviz_default_plugins/MarkerArray` | the message decides |
| Outlines, goal, `/odom`, picture | `Polygon`, `Pose`, `Odometry` and `Image` of `rviz_default_plugins` | outline green on the local and red (246, 97, 81) on the global map; the last 10 arrows of `/odom` |
| Cloud, graph | `rtabmap_rviz_plugins/MapCloud`, `rtabmap_rviz_plugins/MapGraph` | squares of 0.01 m in the camera's colors |
| Panels | `slam_toolbox::SlamToolboxPlugin` in all files, `nav2_rviz_plugins/Navigation 2` in the four that begin with `navigation` | beside RViz's own Displays, Selection, Tool Properties, Views and Time |
| Tools | `Interact`, `MoveCamera`, `Select`, `FocusCamera`, `Measure`, `SetInitialPose`, `SetGoal` and `PublishPoint` of `rviz_default_plugins`, then `nav2_rviz_plugins/GoalTool` in the four that begin with `navigation` | in this order |

</details>

The displays keep the names that RViz gives them, which are their classes. In the four files that begin with `navigation` the two obstacle maps and the two paths lie in two groups (class `rviz_common/Group`), `global` and `local`, each with its map first. The same four files draw `/map` behind everything else (`Draw Behind` true). For every other map that is false.

The view circles from 5 to 14 m away. It looks straight down in `slam_desktop.rviz` and the four files that begin with `navigation`, and at a slant in the other three. The exact start of each view is in the folded table. No program depends on it.

<details>
<summary>Order of the displays, start of the view and window of all eight files</summary>

This is the order in the panel Displays. "Common four" stands for grid, scan, robot model, `/map`.

| File | Order of the displays |
|---|---|
| `slam.rviz` | grid, robot model, `/map`, scan, frames |
| `slam_desktop.rviz` | grid, robot model, `/map`, scan |
| `rtabmap.rviz` of `slam` | common four, cloud, graph, frames |
| `navigation.rviz` | common four, `global`, `local`, `/waypoints` |
| `navigation_desktop.rviz` | common four, `global`, `local`, `/waypoints`, goal, `/odom`, outline on the local map, outline on the global map |
| `navigation_controller.rviz`, `navigation_transport.rviz` | common four, `global`, `local`, `/path_point`, picture |
| `rtabmap.rviz` of `navigation` | common four, cloud, graph, `/plan` |

The orbit view starts here, relative to the fixed frame:

| File | Distance (m) | Point looked at: x, y, z (m) | Pitch, yaw (rad) | Window |
|---|---|---|---|---|
| `slam.rviz` | 7.374 | 0.222, -0.422, -0.010 | 0.385, 1.170 | 1850 x 1016 |
| `slam_desktop.rviz` | 11.977 | -0.227, -0.062, -0.037 | 1.540, 3.130 | 1210 x 686 |
| `rtabmap.rviz` of `slam` | 5.017 | 1.934, 0.235, -0.823 | 0.720, 3.675 | 1210 x 656 |
| `navigation.rviz` | 14.205 | 0.746, -1.233, -0.064 | 1.570, 3.140 | 1850 x 1016 |
| `navigation_desktop.rviz` | 5.563 | 1.145, -0.603, -0.084 | 1.570, 3.130 | 926 x 1016 |
| `navigation_controller.rviz` | 7.517 | -0.008, 0.514, -0.104 | 1.570, 3.105 | 1850 x 1016 |
| `navigation_transport.rviz` | 5.890 | 1.369, -0.510, -0.102 | 1.570, 3.105 | 925 x 1016 |
| `rtabmap.rviz` of `navigation` | 8.643 | 0.532, -0.260, -0.274 | 1.060, 2.370 | 1850 x 1016 |

</details>

### Writing a view file without a screen

If you have no screen at hand, you can write a view as text, because a view file is YAML. RViz fills in every key that is missing with its own default (inferred), so give only what differs. These are the places of the values above:

<details>
<summary>Keys of a view file (17 rows)</summary>

| Value | Key |
|---|---|
| panels | `Panels`, a list; each entry has `Class` and `Name` |
| displays | `Visualization Manager`, `Displays`, a list; each entry has `Class`, `Name`, and `Enabled` and `Value`, both true or both false. A group has a list `Displays` of its own |
| fixed frame, background, pictures a second | `Visualization Manager`, `Global Options`: `Fixed Frame`, `Background Color` as the text `48; 48; 48`, `Frame Rate` |
| topic of a display or tool | `Topic`: `Value`, `Reliability Policy` (`Reliable`, `Best Effort` or `System Default`), `Durability Policy` (`Volatile` or `Transient Local`), `History Policy` `Keep Last`, `Depth` |
| the updates of a map | `Update Topic`, with the same keys |
| robot model | `Description Topic` in place of `Topic`, and `Description Source` `Topic` |
| grid | `Cell Size`, `Plane Cell Count`, `Color`, `Alpha` |
| scan and cloud | `Style` (`Flat Squares` or `Points`), `Size (m)`, `Size (Pixels)`, `Color Transformer` (`Intensity` for the scan, `RGB8` for the cloud) |
| maps | `Color Scheme`, `Alpha`, `Draw Behind` |
| paths | `Line Style` (`Billboards` for flat bands, `Lines` for a thin line), `Line Width`, `Color` |
| `/odom` | `Keep` 10 |
| outline | `Color` |
| tools | `Visualization Manager`, `Tools`, a list; each entry has `Class`, and `Topic` if it publishes |
| uncertainty of the start position | `Covariance x`, `Covariance y`, `Covariance yaw` of the tool `SetInitialPose` |
| source of the frames | `Visualization Manager`, `Transformation`, `Current`, `Class`: `rviz_default_plugins/TF` |
| the view | `Visualization Manager`, `Views`, `Current`: `Class` `rviz_default_plugins/Orbit`, `Target Frame` `<Fixed Frame>`, `Distance`, `Focal Point` with `X`, `Y`, `Z`, `Pitch`, `Yaw` |
| window | `Window Geometry`: `Width`, `Height` |

</details>

How this is known: the robot's eight files, read; not opened. The sender of `/waypoints` is from the source of [Nav2](../overview/references.md#nav2-source) 1.1.14, `nav2_rviz_plugins`. In the public code four of them differ in displays that are switched on and in layout.

## Check your copy

With maps, program and views made, these tests tell a wrong copy from a good one. None needs a robot. The first three find a wrong map file or a wrong reading of it, the last three a fault in the program or a view.

| Test | Expected |
|---|---|
| Map `map_011`: the cell that holds the point 0, 0 | column 218, row 140; free floor (254) |
| Map `map_09`: the same | column 14, row 11; free floor (254) |
| The pictures `map_011`, `map_03` and `map_09` from [Hiwonder's code](../overview/references.md#maker-code), and your four text files, against the published [SHA-256 sums](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) | equal; the text files only without a line feed at the end. The public `map_01` differs in picture and text |
| `map_save` runs without mapping; call `/slam_toolbox/save_map` with any name | the original answers `result` 0 although nothing was saved; a copy that returns a true result answers 255 |
| Each view file read as YAML; under `Tools` the `Topic` of `SetGoal` | `/nav_goal` in `navigation_controller.rviz` and `navigation_transport.rviz`, `/goal_pose` in the other six |
| Each view file opened with `rviz2 -d` | no message about a class that could not be loaded; the displays of [the table of files](#which-file-shows-what) are listed |

The sums compare copies of the maker's text files. Your own maps have other values, so the sums say nothing about them.

How this is known: the cells were worked out and looked up in the public pictures; the rest was not run.

## What a rebuild should not copy, and what it must

Four habits of the original mislead whoever uses it, so do better (they are also in the [list of all repairs](mapping-and-navigation-tests.md#how-to-choose-what-to-repair)):

- `free_thresh: 0.25` in a map file, which [turns unknown places into free floor](file-formats.md#a-stored-map-comes-back-without-its-unknown-places). Write 0.19.
- The reply `result` 0 after a failed save. Return the true result.
- Two programs behind `/slam_toolbox/save_map`. Keep one.
- The delivery setting volatile for the robot model, and for `/map` in the files of `slam`. Ask for transient local.

These names must stay, because other programs use them: the folder `slam/maps` with `map_01` and `map_03`, the service `/slam_toolbox/save_map`, the fixed frame `map`, and the goal topics `/goal_pose` and `/nav_goal`, each in its own files.

**Next:** [maker's shared libraries](maker-libraries.md), on which the modes of the phone app are built, or [helper scripts](helper-scripts.md) for the two desktop starters that use the views and `map_save`.

## Open questions

One small thing is missing. It does not stop a rebuild, because it concerns only one of the maker's own maps.

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Maps:** the width and height in the first lines of `map_01.pgm` on the robot: `head -c 15 ~/ros2_ws/src/slam/maps/map_01.pgm`.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>7 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

  </details>

- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
