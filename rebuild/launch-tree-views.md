<!--
title: "Launch tree: views on a screen"
description: "How to write the launch files that show the robot on a screen -- the model with sliders, the lidar's scan, the tilt of the motion sensor, the program that turns the tilt into a frame, and the three view files."
part: rebuild
status: draft
order: 65
group: The robot programs
-->
# Launch tree: views on a screen

Four launch files show the robot as a drawing on a screen: its model with sliders for the joints, the lidar's scan around it, and the tilt that the motion sensor measures. A launch file is a small Python file
that starts ROS 2 programs with their settings. The robot works without them, and nothing starts them at power-on. You write the files, three settings files for the viewer, and one small program for the tilt.
The viewer itself, RViz 2, is a ready-made ROS package. Remember that two of the four start drivers of their own, so they do not go together with the running robot.

This page rests on the maker's launch files, view files and program, which were read and not run on the robot.

Read first: [robot description](robot-description.md) for the model that all four views draw, and [launch tree](launch-tree.md) for how launch files find each other and hand on arguments.

The drawing shows on the left the four files, in the middle what each one starts, and with thick arrows what then flows to RViz. All four also start RViz itself.

```mermaid
flowchart LR
  W["rviz.launch.py"] --> V["RViz 2 with<br/>a view file"]
  D["display.launch.py"] --> G["sliders and<br/>robot_state_publisher"]
  L["lidar_view.launch.py"] --> S["lidar.launch.py<br/>lidar driver and filter"]
  L --> R["robot_description.launch.py"]
  I["imu_view.launch.py"] --> R
  I --> K["ros_robot_controller.launch.py<br/>board driver"]
  I --> T["imu_filter.launch.py and<br/>tf_broadcaster_imu"]
  K ==>|readings| T
  G ==>|model| V
  S ==>|scan| V
  R ==>|model| V
  T ==>|tilt| V
```

## How a tilt of the robot reaches the screen

Follow one reading of the motion sensor through `imu_view.launch.py`. The board driver (`/ros_robot_controller`) publishes it. Two filter programs correct it and add an orientation, and the result is the topic `/imu`. The program `tf_broadcaster_imu`
turns each message into a transform, the turn between the frames `imu_link` and `imu_frame`. A frame is a set of axes with a name; `imu_link` belongs to the robot model. RViz holds `imu_frame` still and draws the model where the
transform puts it. So the drawn robot tilts with the real one.

The other views are simpler, because the model or the scan goes to RViz as it is.

This has one consequence. `lidar_view.launch.py` starts the lidar driver a second time, and `imu_view.launch.py` the board driver, if the robot's programs already run. So [stop the robot's programs](../software/operations.md#stop-the-robots-programs) before you use either.
`imu_view.launch.py` moves nothing by itself, but servos can be commanded through the driver that it starts.

How this is known: [Hiwonder's code](../overview/references.md#maker-code) (`src/peripherals/launch`, `src/simulations/rospider_description/launch`).

## What you need

All of it runs in [the container](../software/container.md), which needs a screen.

| Part | Version on the examined robot | Where it comes from |
|---|---|---|
| `rviz2` | 11.2.12 | the ROS archive for Ubuntu |
| `joint_state_publisher_gui`, for the sliders | 2.4.0 | the same |
| `robot_state_publisher` | 3.0.3 | the same |
| The robot model | -- | [robot description](robot-description.md) |
| `robot_description.launch.py`, `imu_filter.launch.py` | -- | [launch tree](launch-tree.md) |
| `lidar.launch.py`; `ros_robot_controller.launch.py` | -- | [lidar and camera integration](lidar-and-camera-integration.md#start-the-lidar); [board driver](board-driver-program.md#launch-file) |

The first two launch files below belong to the package `rospider_description`, the other two and the program to `peripherals`; both are under [package files](launch-tree.md#package-files).

How this is known: versions measured ([container-packages.txt](../evidence/2026-12-29-computer-and-container/container-packages.txt)); the rest from Hiwonder's code.

## Views of the model

The first two files need no running robot, because they show only the model.

`display.launch.py` shows the model with a slider for each joint. Its arguments are `frame_prefix` (empty), `use_sim_time` (`true`), `namespace` (empty) and `use_namespace` (`false`). It starts:

1. `joint_state_publisher_gui`, without a node name and with nothing renamed, so its node carries the program's own name `joint_state_publisher`;
2. `robot_state_publisher` under the node name `robot_state_publisher`, with the same three parameters and the same superfluous argument, the path of the model file, as in [`robot_description.launch.py`](launch-tree.md#the-robot-model-robot_descriptionlaunchpy), but here the original does mark the model as text, and nothing is renamed;
3. after 5 s the command `rviz2 rviz2 -d <folder>/rviz/view.rviz`; the second `rviz2` is superfluous.

Use it away from the robot. While the robot's programs run, its sliders are a second source of joint positions on `/joint_states`.

`rviz.launch.py` opens a view and ends the whole launch when the view is closed. Its arguments are `namespace` (empty), `use_namespace` (`false`) and `rviz_config` (`rviz/view.rviz` of the package). Before use, `ReplaceString` of `nav2_common` replaces text in a copy of the settings file, and with a name space the topics are renamed. It works through the pairs in the order given, so `robot_1/` must stand before `robot_1`, or its slash is left over:

| `use_namespace` | Replaced | Topics renamed |
|---|---|---|
| false | `robot_1/` and `robot_1` by nothing | none |
| true | `<robot_namespace>` by `/` and the name space; `robot_1` by the name space | `/tf`, `/tf_static`, `/goal_pose`, `/clicked_point`, `/initialpose`, each to the same name without the slash |

Here `use_namespace` is read as a condition, so `true`, `1`, `false` and `0` are allowed in capital or small letters, and [any other text stops the launch](launch-tree.md#how-arguments-travel).

The view is started as a node: program `rviz2` of the package `rviz2`, with `-d` and the changed file as arguments, no node name and no name space of its own. So with `use_namespace` true the renamed topics follow a name space only if somebody puts one round the include. Alone they stay `/tf` and so on. The three view files of this page hold neither of the texts, so with them the replacing changes nothing.

How this is known: Hiwonder's code; the order of replacing from [Nav2's source](../overview/references.md#nav2-source), the name of the sliders' node from [theirs](../overview/references.md#ros-joint-state-publisher-source).

## Views of the sensors

The other two files add a real sensor to the model. Neither has arguments.

`lidar_view.launch.py` shows the lidar's scan around the model. It starts, in this order:

1. `robot_description.launch.py` with `use_gui`, `use_rviz`, `use_sim_time` and `use_namespace` `false` and `frame_prefix` and `namespace` empty;
2. `lidar.launch.py`;
3. RViz with `rviz/lidar_view.rviz`, again as a node: program `rviz2` of the package `rviz2` with the arguments `-d` and the file, without a name.

`imu_view.launch.py` lets the drawn robot tilt with the real one. It starts, in this order:

1. `ros_robot_controller.launch.py` with `imu_frame` = `imu_frame`, so that the raw messages carry this other frame name;
2. `robot_description.launch.py` as in `lidar_view.launch.py`;
3. `tf_broadcaster_imu` of `peripherals`, without a node name in the launch file (the program calls itself `tf_broadcaster_imu`), with the parameters `imu_topic` = `imu`, `imu_frame` = `imu_frame`, `imu_link` = `imu_link`;
4. `imu_filter.launch.py`, with two arguments that this file does not know and that change nothing: `imu_raw_topic` = `/ros_robot_controller/imu_raw` and `imu_topic` = `imu`;
5. RViz as in `lidar_view.launch.py`, with `rviz/imu_view.rviz`.

How this is known: Hiwonder's code.

## The program `tf_broadcaster_imu`

The third entry is the one program that you write for these views. It has the three parameters just named, with the same values as defaults, and listens to `sensor_msgs/msg/Imu` on the topic in `imu_topic` (queue 1). For each message it sends one transform on `/tf`:

- parent = the text in `imu_link`, child = the text in `imu_frame`, time = now, offset 0;
- rotation = the *inverse* of the message's orientation, so (-x, -y, -z, w), with all four signs turned if w would be below 0. An orientation of all zeros gives (0, 0, 0, 1).

It sends the inverse, and the view keeps `imu_frame` still, so the robot hanging on `imu_link` shows the measured tilt. When it is ready it writes `start` to the log.

What it sends always has length 1. The filter before it also gives length 1, so the rule above is all that the robot needs. The original takes a detour over a turning matrix, which falsifies the angle if the length is far from 1: (0, 0, 0.5, 1) gives (0, 0, -0.5257, 0.8507) and not (0, 0, -0.4472, 0.8944). In yours divide by the length first.

How this is known: Hiwonder's code; the results by running its calculation for nine orientations.

## The view files

Each view reads a settings file of RViz 2. No program depends on what is in them, so yours may look different. All three have frame rate 30, background (48, 48, 48), a grid of 10 cells of 1 m, a robot model from the topic `robot_description`, an orbit view and the standard tools. They differ in what they show:

| File | Fixed frame | Shows besides grid and model | Window |
|---|---|---|---|
| `rospider_description/rviz/view.rviz` | `base_footprint` | frames, on, size 0.4 | 1200 x 846 |
| `peripherals/rviz/lidar_view.rviz` | `base_footprint` | laser scan from `/scan`, best effort, flat squares of 0.01 m, colored by intensity; frames, off, size 1 | 1850 x 1016 |
| `peripherals/rviz/imu_view.rviz` | `imu_frame` | frames, on, size 1, but only `imu_frame` and `imu_link` of them | 1855 x 1056 |

They also differ in where the orbit view stands at the start:

| File | Distance (m) | Point looked at: x, y, z (m) | Pitch, yaw (rad) |
|---|---|---|---|
| `view.rviz` | 1.505 | -0.173, -0.081, 0.236 | 0.285, 0.210 |
| `lidar_view.rviz` | 6.396 | 0.149, -0.411, 0.186 | 0.430, 1.405 |
| `imu_view.rviz` | 1.387 | -0.034, -0.070, 0.170 | 0.290, 0.395 |

Where frames are drawn, they have axes and arrows but no names. All three files list the same panels and tools. If you write a file by hand and do not save it from RViz, you need the class of each part. A wrong one makes RViz leave that part out:

| Part | Class |
|---|---|
| Panels Displays, Selection, Tool Properties, Views, Time | `rviz_common/` and the panel's name |
| Grid, robot model, laser scan, frames | `rviz_default_plugins/` and `Grid`, `RobotModel`, `LaserScan`, `TF` |
| Tools Interact, Move Camera, Select, Focus Camera, Measure | `rviz_default_plugins/` and `Interact`, `MoveCamera`, `Select`, `FocusCamera`, `Measure` |
| 2D Pose Estimate, sends to `/initialpose` | `rviz_default_plugins/SetInitialPose` |
| 2D Goal Pose, sends to `/goal_pose` | `rviz_default_plugins/SetGoal` |
| Publish Point, sends to `/clicked_point` | `rviz_default_plugins/PublishPoint` |
| Orbit view | `rviz_default_plugins/Orbit` |

You also need the names under which the values stand. The file is YAML. Its first level holds `Panels`, a list, then `Visualization Manager` and `Window Geometry`. A name in the table with a colon stands one level below the word before the colon:

| Place in the file | Names and values |
|---|---|
| `Visualization Manager`, `Global Options` | `Background Color` (`48; 48; 48`), `Fixed Frame`, `Frame Rate` |
| `Visualization Manager`, `Displays`, a list | in every entry `Class`, `Name`, `Enabled` and `Value`, the last two always equal |
| the grid's entry | `Cell Size` 1, `Plane Cell Count` 10, `Plane` `XY`, `Reference Frame` `<Fixed Frame>` |
| the robot model's entry | `Description Source` `Topic`, `Description Topic`: `Value` `robot_description`, `Visual Enabled` true, `Collision Enabled` false |
| the frames' entry | `Marker Scale` (the size), `Show Axes`, `Show Arrows`, `Show Names`, `Frames`: `All Enabled`, and there for each frame its name: `Value` |
| the laser scan's entry | `Topic`: `Value` `/scan`, `Style` `Flat Squares`, `Size (m)`, `Color Transformer` `Intensity`, `Channel Name` `intensity`, `Position Transformer` `XYZ` |
| every topic, beside `Value` | `Depth` 5, `History Policy` `Keep Last`, `Reliability Policy` (`Reliable` or `Best Effort`), `Durability Policy` (`Volatile` or `Transient Local`) |
| `Visualization Manager`, `Tools`, a list | `Class`, and for the three that send `Topic`: `Value` |
| `Visualization Manager`, `Views`, `Current` | `Class`, `Distance`, `Focal Point`: `X`, `Y`, `Z`, `Pitch`, `Yaw`, `Target Frame` `<Fixed Frame>` |
| `Window Geometry` | `Width`, `Height` |

RViz fills in every other name with its own default.

Change one thing in yours. The model's topic asks for the delivery setting "volatile" in all three, but `robot_state_publisher` sends the model once, so a view opened later may stay empty (inferred). Ask for "transient local", which also delivers what was sent before.

How this is known: Hiwonder's view files, read.

## Check your copy

This test needs neither a robot nor a screen. It finds a wrong sign, which would tilt the drawn robot the wrong way:

| Send `tf_broadcaster_imu` the orientation x, y, z, w | Expected from `imu_link` to `imu_frame` |
|---|---|
| 0, 0, 0.7071, 0.7071 | 0, 0, -0.7071, 0.7071 |
| 0.1, 0.2, 0.3, -0.9274 | 0.1, 0.2, 0.3, 0.9274 |
| 0, 0, 0, 0 | 0, 0, 0, 1 |

The names can be seen on any computer with a screen. Start each of the two model files alone, `robot_description.launch.py` with `use_sim_time:=false`, and run `ros2 node list` (not tried):

| Started | Nodes of the model |
|---|---|
| `display.launch.py` | `/joint_state_publisher` (the sliders), `/robot_state_publisher` |
| `robot_description.launch.py` | `/joint_state_publisher`, `/joint_state_publisher_gui`, `/robot_state_publisher` |

How this is known: the turns by running the original's calculation, the names worked out from the code. The entries, parameters and renamed topics of the four files were also compared with a copy written from this description, by running both in a stand-in for the launch system.

## What a rebuild should not copy

The originals of `lidar_view.launch.py` and `imu_view.launch.py` call `get_package_share_directory` without importing it. With the environment variable `need_compile` set to `True` they stop with an error; with `False`, as on the robot, they do not reach that place. Import it in yours.

How this is known: Hiwonder's code.

**Next:** [mapping and navigation set-up](mapping-and-navigation-setup.md), which puts the lidar's scans and the frames of the model to work.

## Open questions

Nothing here keeps a copy from working. What is open is whether the maker's own view shows the model at all when it is opened late.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The view files:** with a screen and the robot's programs running, open `rviz2 -d` with the maker's `view.rviz` and note whether the robot model appears.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
