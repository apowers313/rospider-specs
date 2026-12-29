<!--
title: Launch tree
description: "Every launch file from power-on downwards -- its arguments, what it hands on, each program it starts with name, settings, renamed topics and conditions, the position filter's settings, and tests for a copy."
part: rebuild
status: draft
order: 50
group: The robot programs
-->
# Launch tree

The launch files turn a set of separate programs into one running robot. Each is a small Python file that tells ROS 2 which programs to start, with which names and settings, and which other launch files to include. One runs at power-on and pulls in twenty more; most of the others are started by hand. You write these files anew. The programs that they start are ready-made ROS packages or come from the pages after this one, so begin here to see which program does what. Remember that the programs find each other only by name, so a copy works with original parts only if every program, node and topic is named exactly as here.

This page rests on the launch and settings files, all read on the examined robot, and on the nodes, topics and settings that it listed while it ran on 2026-12-29. The maker's public copy is the same except where a sentence says otherwise. The files that nobody starts at power-on were read, not run.

Read first: [start-up chain](start-up-chain.md) for what comes before the first launch file, and [ROS 2 set-up](ros-setup.md) for the shell environment.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows the files of a normal start. Every arrow means "includes", and the second line in a box says what the file brings.

```mermaid
flowchart LR
  B["bringup.launch.py<br/>started at power-on"] --> C["controller.launch.py<br/>everything that moves"]
  B --> D["depth_camera.launch.py"]
  B --> L["lidar.launch.py<br/>scan filter"]
  B --> A["start_app.launch.py<br/>dances"]
  B --> J["joystick_control.launch.py<br/>gamepad"]
  B --> I["init_pose.launch.py<br/>start pose"]
  C --> F["imu_filter.launch.py<br/>motion sensor"]
  C --> O["odom_publisher.launch.py"]
  C --> S["three files:<br/>servos, arm, walking"]
  O --> R["robot_description.launch.py<br/>robot model"]
  O --> K["ros_robot_controller.launch.py<br/>board driver"]
  D --> U["aurora930_launch.py<br/>camera driver"]
  L --> E["ld19.launch.py<br/>lidar driver"]
  A --> M["five files:<br/>modes of the phone app"]
```

## How the launch files work together

Follow one start, and with it one setting. At power-on a script runs `bringup.launch.py`. ROS 2 makes a list of what the file asks for: programs to start, and other launch files to include. The entries of an included file join the same start, and that file can include more, so the list grows into a tree. Each program that is started makes one or more nodes, the named members of the [ROS 2 network](../api/ros2-basics.md).

One branch is `controller.launch.py`. It has an argument, a setting that whoever starts the file may give, called `base_frame`. That is the name of the coordinate frame fixed to the robot, and its default is `base_footprint`. The file hands the value to `servo_controller.launch.py`. That file gives it to the servo program (`/controller_manager`) as the parameter `base_frame`, and the servo program writes it into the header of the joint states. Nobody typed the name at power-on; the default at the top travelled down.

To find an included file, most launch files read the environment variable `need_compile`. The robot has it set to `False`, so they take the files from the source folders. An edit of a launch or settings file there works at the next start without a build.

This has three consequences. You can change a setting for one start on the command line, without editing a file. But a value given at the top can also reach files that nobody had in mind, which is why [one argument is dangerous](#app-launch-files). And the tree starts everything at once, so the programs sort out their order themselves, by [waiting for services](ros-setup-processes.md#who-waits-for-whom-at-the-start).

How this is known: Hiwonder's code.

## What you need

To make the tree you need these packages of the ROS archive for Ubuntu, the maker's programs, and the launch files. The original has 31, and two of them you can leave out. All of it runs in [the container](../software/container.md).

| Package | Version on the examined robot | Used for |
|---|---|---|
| `launch`, `launch_ros` | 1.0.6, 0.19.7 | reading the launch files and starting nodes |
| `nav2_common` | 1.1.14 | replacing text in a settings file (`ReplaceString`) |
| `robot_localization` | 3.5.3 | the position filter |
| `imu_filter_madgwick` | 2.1.4 | orientation from the motion sensor |
| `laser_filters` | 2.0.7 | cleaning the lidar's scan |
| `joint_state_publisher`, `joint_state_publisher_gui` | 2.4.0 | joint angles for the model; the sliders |
| `robot_state_publisher`, `xacro` | 3.0.3, 2.0.8 | frames from the robot model |
| `tf2_ros` | 0.25.6 | the camera's two fixed frames |
| `rosbridge_server` | 2.0.1 | ROS for programs without ROS |
| `rviz2` | 11.2.12 | views on a screen |
| `usb_cam` | 0.8.1 | only for a robot with a USB camera |

The camera driver, the lidar driver, `web_video_server`, `imu_calib` and `rf2o_laser_odometry` are built from source on the robot; where to get them is on [third-party software](third-party-software.md).

Some of the 31 files stand on the page of the program that they start. The table says where to find each; the ending `.launch.py` is left out except where a name differs:

| Files | Described in |
|---|---|
| `bringup` | [start-up chain](start-up-chain.md#the-package-bringup) |
| `controller`, `odom_publisher`, `robot_description`, `imu_filter`, `usb_cam`, `move_controller`, `arm_kinematics_node`, `init_pose`, `joystick_control`, `rf2o_laser_odometry` | this page |
| `display`, `rviz`, `lidar_view`, `imu_view` | [views on a screen](launch-tree-views.md) |
| `cspc`, `kinematics_node` | this page; leftovers that you need not make |
| `start_app` and the six files of the app's modes | [this page](#app-launch-files) in short; in full on [app programs: package and launch files](app-programs-launch-files.md) |
| `servo_controller` | [servo program](servo-program.md#launch-file) |
| `ros_robot_controller` | [board driver](board-driver-program.md#launch-file) |
| `lidar`, `ld19` | [lidar and camera integration](lidar-and-camera-integration.md#start-the-lidar) |
| `depth_camera`, `aurora930_launch.py` | [the same page](lidar-and-camera-integration.md#start-the-camera), with [the 24 settings and their types](lidar-and-camera-integration.md#arguments-of-the-camera) |
| `teleop_key_control` | [keyboard program](gamepad-and-keyboard-programs.md#the-keyboard-program) |

How this is known: the files from Hiwonder's code; the versions measured ([container-packages.txt](../evidence/2026-12-29-computer-and-container/container-packages.txt)).

## The programs of a normal start

When all entries have been carried out, the programs below run. The last column matters most for a copy, because it says who gives the node its name.

| Started by | Program (package) | What it does | Node name comes from |
|---|---|---|---|
| `bringup.launch.py` | `startup_check` (`bringup`) | beeps after 100 s | the program: `startup` |
| `bringup.launch.py` | `ros2 launch rosbridge_server ...`, a process of its own | ROS for programs without ROS | its own launch file |
| `bringup.launch.py` | `web_video_server` | pictures in a web browser | the program |
| `imu_filter.launch.py` | `apply_calib` (`imu_calib`) | corrects the motion sensor's readings | the launch file: `imu_calib` |
| `imu_filter.launch.py` | `imu_filter_madgwick_node` (`imu_filter_madgwick`) | adds the orientation | the launch file: `imu_filter` |
| `robot_description.launch.py` | `joint_state_publisher` | collects the joint angles | the launch file, same name |
| `robot_description.launch.py` | `robot_state_publisher` | turns angles into frames | the launch file, same name |
| `ros_robot_controller.launch.py` | `ros_robot_controller` | the board driver | the program |
| `controller.launch.py` | `ekf_node` (`robot_localization`) | the position filter | the launch file: `ekf_filter_node` |
| `controller.launch.py` | `oled_show` (`controller`) | two lines on the display | the program |
| `servo_controller.launch.py` | `servo_controller` | the servo program | the program: two nodes |
| `arm_kinematics_node.launch.py` | `search_kinematics_solutions` (`arm_kinematics`) | calculates arm positions | the program: `arm_kinematics` |
| `move_controller.launch.py` | `move_controller` (`controller`) | the walking program (`/controller`) | the program: three nodes |
| `aurora930_launch.py` | `aurora930_node`, two `static_transform_publisher` | camera driver, fixed frames | the programs |
| `ld19.launch.py` | `ldlidar_stl_ros2_node` | lidar driver | the launch file: `LD19` |
| `lidar.launch.py` | `scan_to_scan_filter_chain` (`laser_filters`) | cleans the scan | the program |
| `start_app.launch.py` | `perform_actions` (`app`) | the dances | the program |
| the five app files | `lidar_controller`, `line_following`, `hand_trajectory`, `hand_gesture`, `intelligent_kick`, `self_balancing` (`app`) | modes of the phone app | the programs |
| `joystick_control.launch.py` | `joystick_control` (`peripherals`) | the gamepad | the program |
| `init_pose.launch.py` | `init_pose` (`controller`) | plays the start pose, then stays idle | the program |

All of them stay running except two: `startup_check` ends after 100 s and `oled_show` after a few seconds.

**Give a node name only where the table says so.** One process can hold several nodes, and a name in the launch file renames all of them. A name for `servo_controller`, for example, would rename both of its nodes and cut off every program that looks for `/controller_manager`. The nodes that each process holds are on [processes and start order](ros-setup-processes.md#how-a-program-serves-its-nodes).

How this is known: Hiwonder's code; the node names measured on 2026-12-29.

## Rules that hold for every launch file

The files are alike in four points: where they look, how arguments travel, in which order things start, and what they do with a name space. The sections after this one name only what is special to each file.

### Where files are looked for

Most files need the variable `need_compile`, and a launch stops with an error if it does not exist. A file with a plain list reads it when the file is loaded, so even `--show-args` fails without it. A file that [builds its list at the start](#how-arguments-travel) reads it only then, so there `--show-args` works without it. Seven files of this tree never read it: `move_controller`, `joystick_control`, `teleop_key_control`, `rf2o_laser_odometry`, `arm_kinematics_node`, `ros_robot_controller` and `aurora930_launch.py`.

- With exactly `True`, other launch files and settings files come from the installed packages (`share` folder).
- With any other value they come from the source folders below `/home/ubuntu/ros2_ws/src`.

Programs always come from the installed packages. The source folders are:

| Package | Folder below `/home/ubuntu/ros2_ws/src` |
|---|---|
| `bringup`, `peripherals`, `app` | same name |
| `controller`, `servo_controller`, `ros_robot_controller`, `arm_kinematics` | `driver/` and the name |
| `rospider_description` | `simulations/rospider_description` |

Leave the variable at `False` with the original files, because three of them [fail with `True`](#what-a-rebuild-should-not-copy-and-what-it-must).

### How arguments travel

Once a file is found, its arguments decide what it starts. Each argument is declared with a default, so nearly every file can be started alone. The exceptions are [three parts of navigation](mapping-and-navigation-setup.md#how-the-files-read-their-arguments), which read a value before it is declared. Two files read arguments that they do not declare: `aurora930_launch.py` and `rf2o_laser_odometry.launch.py`. A value given to them works all the same. `--show-args` also prints a description of each argument. In the original only the three arguments of `rviz.launch.py` and the four of `cspc.launch.py` have one. No program reads it, so write what you like.

An argument that switches something on or off accepts only `true`, `1`, `false` and `0`, in capital or small letters; any other text stops the launch. This holds for `enable_odom`, `use_gui`, `use_rviz` and, in `rviz.launch.py`, `use_namespace` (`IfCondition` and `UnlessCondition`). `controller.launch.py` is the exception: it compares `use_namespace` with exactly `false`, so `False` counts as true there. With an empty `namespace` the position filter's frames then become `/odom` and so on, with a slash in front. In a copy compare in small letters.

Arguments are shared between files, because an included file does not get a room of its own. This works in two directions:

- **Downwards:** a value set higher up reaches every file below that has an argument of the same name and is not given another.
- **Onwards:** a value handed to an included file stays set for the entries that follow.

So the order of the entries matters. Each one, with everything that it includes, is carried out before the next one looks a value up.

A group (`GroupAction`) is the exception: what is set inside it ends with it. Entries that wait on a timer inside a group start after the group has ended. They see only what was set outside it, on the command line or by an earlier timer. This is how ROS 2's launch system works, not the maker's choice.

`bringup.launch.py`, `controller.launch.py`, `move_controller.launch.py`, `init_pose.launch.py`, the app files and [those of mapping and navigation](mapping-and-navigation-setup.md#how-the-files-read-their-arguments) build their whole list in a function that runs only at the start (`OpaqueFunction`), and the declarations of their arguments with it. ROS 2 lists arguments without running that function. So `ros2 launch controller controller.launch.py --show-args` prints `No arguments.` although the file has nine. Values given on the command line work all the same.

### Order, restarts and output

At power-on all entries start at once, in the order of the list. Nothing waits for the entry before it, no program is started again when it ends, and none ends the others.

Every program writes its output to the screen, except the two `static_transform_publisher` and `rf2o_laser_odometry`, whose entries say nothing about it.

### Name spaces

A name space is a text in front of node and topic names, which keeps several robots apart. `namespace` and `use_namespace` stand in many of these files, but none of them puts its nodes under a name. Only two do anything with them: `controller.launch.py` puts the name in front of the position filter's frames, and `rviz.launch.py` in front of names in the view.

Whoever wants a name space must put it round the include, and inside the timer if there is one. [The mapping files](mapping-and-navigation-setup.md#several-robots-under-names) put it outside the timer, where it is lost.

How this is known, for all four rules: Hiwonder's code. How arguments, groups and `--show-args` behave was read in the source of [`launch` 1.0.6](../overview/references.md#ros2-launch-source) and of [`ros2 launch`](../overview/references.md#ros2-launch-ros-source); it was not tried on the robot.

## The first file: `bringup.launch.py`

This file stands at the top, and it has no arguments. Its nine entries, their order and what they are given are on [start-up chain](start-up-chain.md#the-package-bringup). Only `init_pose.launch.py` is given arguments: `namespace` empty, `use_namespace` `false`, `action_name` with the value `init`.

## Everything that moves: `controller.launch.py`

The largest branch below it is this file of the package `controller`, which starts all that is needed to move. Nearly all examples start it too, when they are run without the normal start. Its nine arguments:

| Argument | Default | Used for |
|---|---|---|
| `namespace` | empty | handed to `odom_publisher.launch.py`; frames of the position filter |
| `use_namespace` | `false` | the same; the comparison is with the text `false` |
| `use_sim_time` | `false` | the position filter only |
| `enable_odom` | `true` | whether the position filter starts at all; nothing else |
| `map_frame` | `map` | nothing |
| `odom_frame` | `odom` | handed on, but the position filter does not get it |
| `base_frame` | `base_footprint` | handed to three files; the position filter does not get it |
| `imu_frame` | `imu_link` | handed on to the board driver: frame of the motion sensor's messages |
| `frame_prefix` | empty | handed on to `robot_state_publisher`: text in front of every frame name |

Its entries, in this order:

1. `peripherals/launch/imu_filter.launch.py`, without arguments.
2. `controller/launch/odom_publisher.launch.py` with `namespace`, `use_namespace`, `imu_frame`, `frame_prefix`, `base_frame`, `odom_frame`.
3. The [position filter](#the-position-filter), if `enable_odom` is true.
4. `oled_show` of the package `controller`: the two lines on the display; see [start-up chain](start-up-chain.md#the-program-startup_check).
5. `servo_controller/launch/servo_controller.launch.py` with `base_frame`; see [servo program](servo-program.md#launch-file).
6. `arm_kinematics/launch/arm_kinematics_node.launch.py`, without arguments.
7. `controller/launch/move_controller.launch.py` with `base_frame`, which that file does not know.

**`use_sim_time:=true` never reaches the position filter.** `use_sim_time` tells a program to take its time from a simulator. Inside entry 2 the value `false` is handed to the robot model, and because [arguments travel onwards](#how-arguments-travel), it is still `false` when the filter reads it in entry 3. So the original's filter always runs on the computer's clock, also under the maker's files for picking and carrying, which ask for `true`.

In a copy, read the value before the includes and give it to the filter directly. Do it only together with `sim` = `false` as the default of the mapping package's `robot.launch.py`. Some examples start that file without `sim`, and its original default `true` would then leave the filter waiting for a clock that [nobody sends](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy).

How this is known: Hiwonder's code.

### The position filter

The third entry is specified here in full. The filter estimates where the robot is and which way it faces. It joins the motion sensor (`/imu`) and, while mapping, the movement worked out from the lidar (`/odom_rf2o`). It sends the result as the topic `/odom` and as the transform (place and turn of one frame in another) from `odom` to `base_footprint`.

- **Program:** `ekf_node` of `robot_localization` 3.5.3, node name `ekf_filter_node`.
- **Renamed topics:** `odometry/filtered` to `odom`, `cmd_vel` to `controller/cmd_vel`, `/tf` to `tf`, `/tf_static` to `tf_static`.
- **Settings:** the file `controller/config/ekf.yaml`, valid for any node name (`/**`), and then `use_sim_time` from the argument.

Before the file is used, `ReplaceString` makes a temporary copy in which the text `namespace/` is replaced: by nothing if `use_namespace` is `false`, otherwise by the name space and a slash. It takes the path as `source_file` and the pairs of old and new text as the dictionary `replacements`. So the frames below read `odom` in a normal start and `robot_1/odom` for a robot named `robot_1`. The single values of the file, by job:

| Job | Settings and values |
|---|---|
| Time and rate | `use_sim_time` false; `frequency` 30.0 Hz; `sensor_timeout` 0.1 s; `transform_time_offset` 0.0 s; `transform_timeout` 0.0 s |
| What it sends | `two_d_mode` true; `publish_tf` true; `publish_acceleration` false; `permit_corrected_publication` false |
| Frames | `map_frame` `namespace/map`; `odom_frame` `namespace/odom`; `base_link_frame` `namespace/base_footprint`; `world_frame` `namespace/odom` |
| Input from the lidar | `odom0` `odom_rf2o`; `odom0_queue_size` 10; `odom0_differential` false; `odom0_relative` false; `odom0_pose_use_child_frame` false |
| Input from the motion sensor | `imu0` `imu`; `imu0_queue_size` 10; `imu0_nodelay` false; `imu0_differential` false; `imu0_relative` true; `imu0_remove_gravitational_acceleration` true |
| Velocity commands as input, off | `use_control` false; `stamped_control` false; `control_timeout` 0.2 s |
| Fault finding, off | `print_diagnostics` false; `debug` false; `debug_out_file` `/path/to/debug/file.txt`, a placeholder that no program opens while `debug` is false; leave it out |

Write the numbers without the units. What each setting does is on [sensor interfaces](../api/sensor-interfaces.md#settings-of-the-position-filter).

Four settings are lists. They have 15 places: x, y, z, roll, pitch, yaw, then the six speeds in the same order, then the accelerations x, y, z. The first two choose which values of an input the filter uses, the other two say how uncertain it is:

| Setting | Value |
|---|---|
| `odom0_config` | true at places 7 (forward speed) and 12 (turning rate about z); false elsewhere |
| `imu0_config` | true at places 6 (yaw) and 12 (turning rate about z); false elsewhere |
| `process_noise_covariance` | 15 x 15, written in full, zero but for the diagonal: 0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.2, 0.01, 0.01, 0.015 |
| `initial_estimate_covariance` | 15 x 15, zero but for the diagonal: 1e-9 everywhere; write `1.0e-9` ([why](settings-and-calibration.md#the-form-of-a-settings-file)) |

Five more lists stand in the file but take effect only if `use_control` is true. Each has six places: speeds x, y, z, roll, pitch, yaw. Write every zero of these lists and of the two covariances as `0.0`, because ROS 2 [refuses a list](file-formats.md#rules-for-all-text-files) that mixes whole numbers and fractions.

| Setting | Value |
|---|---|
| `control_config` | true, false, false, false, false, true |
| `acceleration_limits` | 1.3, 0.0, 0.0, 0.0, 0.0, 3.4 |
| `deceleration_limits` | 1.3, 0.0, 0.0, 0.0, 0.0, 4.5 |
| `acceleration_gains` | 0.8, 0.0, 0.0, 0.0, 0.0, 0.9 |
| `deceleration_gains` | 1.0, 0.0, 0.0, 0.0, 0.0, 1.0 |

Two things follow. After a normal start only the motion sensor feeds the filter, so `/odom` turns but does not move. And the filter sends nothing at all until the first `/imu` message comes.

When your file is written, compare it by its [sum of values](settings-and-calibration-tests.md#files-written-by-a-person). The same table has sums for the settings files of the servos, start pose, lidar filter and USB camera.

How this is known: `ekf.yaml` and the launch file, read. The values that the running filter listed agree with it ([reading of the parameters](../evidence/2026-12-29-computer-and-container/ros-parameters.txt)). It did not list the five lists of the last table, `imu0_nodelay`, `odom0_pose_use_child_frame`, `stamped_control` and `debug_out_file`.

## Model and board driver: `odom_publisher.launch.py`

The second entry of `controller.launch.py` has a misleading name: it starts the robot model and the board driver (`/ros_robot_controller`). Its arguments are `namespace` (empty), `use_namespace` (`false`), `odom_frame` (`odom`), `base_frame` (`base_footprint`), `imu_frame` (`imu_link`) and `frame_prefix` (empty). It includes two files:

1. `rospider_description/launch/robot_description.launch.py` with `frame_prefix`, `use_namespace` and `namespace` as received, and `use_gui`, `use_rviz` and `use_sim_time` all `false`.
2. `ros_robot_controller/launch/ros_robot_controller.launch.py` with `imu_frame`; see [board driver](board-driver-program.md#launch-file).

It also prepares, but does not start, the program that gave the file its name. A rebuild can leave [that program](#the-odometry-program-that-is-switched-off) out.

How this is known: Hiwonder's code.

## The robot model: `robot_description.launch.py`

The first of these two files, in the package `rospider_description`, starts the programs that turn the model file into frames. What they do, and the model itself, is on [robot description](robot-description.md). By default the file also opens sliders and a view on the screen; the normal start switches both off:

| Argument | Default | At power-on |
|---|---|---|
| `use_gui` | `true` | `false` |
| `use_rviz` | `true` | `false` |
| `use_sim_time` | `true` | `false` |

Its other arguments have the same value in both cases: `frame_prefix` and `namespace` are empty, `use_namespace` is `false`.

It starts two programs always and two things on request:

1. `joint_state_publisher`, always, also beside the sliders. Parameters: `source_list` = `['/controller_manager/joint_states']`, `rate` = 20.0.
2. `robot_state_publisher`, always. Parameters: `robot_description` = the output of the command `xacro <folder>/urdf/rospider.xacro`, `frame_prefix`, `use_sim_time`. The path of the model file is also given as an argument, which the program does not need. Renamed: `/tf` to `tf`, `/tf_static` to `tf_static`.
3. `joint_state_publisher_gui`, the sliders, if `use_gui` is true, with the node name `joint_state_publisher_gui`. It needs this name, because the program calls itself `joint_state_publisher` like the first one. Renamed: `/joint_states` to `joint_controller`.
4. `rviz.launch.py`, if `use_rviz` is true, with `namespace`, `use_namespace` and `rviz_config` = the package's `rviz/view.rviz`.

**Never use the sliders beside the robot's programs,** because by the code their first message [ends the servo program](servo-program.md#the-topic-joint_controller).

**Give `use_sim_time:=false` whenever you start the file by hand without a simulator,** because the default waits for a clock that nobody sends (inferred).

**In a copy, mark the model as text** (`ParameterValue` of `launch_ros` with `value_type=str`); the program gets the same value. The original hands the model over *without* that mark, so the launch system first tries to read it as YAML, the format of the settings files. That works only because the finished model holds no colon followed by a space. One such colon, for example in a comment of yours, would stop the whole start.

How this is known: Hiwonder's code; the parameters measured; the sliders' own node name from [their source](../overview/references.md#ros-joint-state-publisher-source).

## Sensor launch files

Beside the model, three chains bring in the sensors: motion sensor, lidar and camera. The first is specified here, the other two in full on other pages.

### Motion sensor: `imu_filter.launch.py`

The first entry of `controller.launch.py` has no arguments and starts two programs in a chain: one corrects the readings, the next adds an orientation. The meaning of their settings is on [small devices](small-devices-integration.md#from-the-chip-to-imu).

| | `apply_calib` of `imu_calib` | `imu_filter_madgwick_node` of `imu_filter_madgwick` 2.1.4 |
|---|---|---|
| Node name | `imu_calib` | `imu_filter` |
| Parameters | `calib_file` = `config/imu_calib.yaml` of `peripherals`, [found as above](#where-files-are-looked-for) | `fixed_frame` `imu_link`, `use_mag` false, `publish_tf` false, `world_frame` `enu`, `orientation_stddev` 0.05 |
| Renamed | `raw` to `ros_robot_controller/imu_raw`; `corrected` to `imu_corrected` | `/imu/data_raw` to `imu_corrected`; `imu/data` to `imu`; `/tf` to `tf` |

The renamed topics join the two to each other and to the board driver. Without them [the chain is cut](ros-setup.md#remappings-at-power-on).

### Lidar and depth camera

`lidar.launch.py` and `include/ld19.launch.py` are on [lidar and camera integration](lidar-and-camera-integration.md#start-the-lidar) with arguments, parameters, names and the filter file. They always start the LD19 driver: the variable `LIDAR_TYPE` of the shell set-up is read by no launch file. `depth_camera.launch.py` and `include/aurora930_launch.py` are on [the same page](lidar-and-camera-integration.md#start-the-camera). Three points decide how a copy of the camera files is written:

- The first file compares the variable `DEPTH_CAMERA_TYPE` with `aurora`. *Every* other word starts the USB camera, and a missing variable stops the launch.
- It hands `camera_name` and `tf_prefix` on, but the second file reads neither, so no prefix is put on the camera's frames. To `usb_cam.launch.py` it hands nothing.
- Each of the 24 settings of the driver can be changed from the command line by its own name, for example `ros2 launch peripherals depth_camera.launch.py ir_enable:=true` (not tried on the robot).

HAZARD: Leave the setting `update_file_path` empty, because the camera driver [starts a firmware write](lidar-and-camera-integration.md#start-the-camera) as soon as it holds any sign (not tried on the robot).

### USB camera: `include/usb_cam.launch.py`

A robot with a plain USB camera takes this file instead. It starts `usb_cam_node_exe` of `usb_cam` 0.8.1 under the name `usb_cam`, with `config/usb_cam_param.yaml` and then `pixel_format` `yuyv2rgb`, which overrides the file. The settings are on [sensors](../hardware/sensors.md#the-usb-cameras-driver). The topics are renamed to those of the depth camera's color picture, so the programs that use it find it under the same name:

| Program's own name | Name on the robot |
|---|---|
| `image_raw` | `/depth_cam/rgb/image_raw` |
| `image_raw/compressed` | `/depth_cam/rgb/image_compressed` |
| `image_raw/compressedDepth` | `/depth_cam/rgb/compressedDepth` |
| `image_raw/theora` | `/depth_cam/rgb/image_raw/theora` |
| `camera_info` | `/depth_cam/rgb/camera_info` |

The lens file `config/camera_info.yaml` is in the usual form of ROS's camera calibration: 640 x 480, model `plumb_bob`, five distortion values, camera name `narrow_stereo`. Its keys, the original's numbers and the way to measure are on [camera calibrations](camera-calibrations.md). The numbers belong to one lens, so make your own with ROS's `camera_calibration`. Until then a focal length of 520 pixels, the center 320, 240 and no distortion are of the right size for the maker's camera (inferred).

### Another lidar: `include/cspc.launch.py`

This is a leftover; leave it out. It would start `sclidar` of the package `sclidar_ros2`, which the robot does not have, as `sclidar_scan_publisher`, with `scan` renamed to `scan_raw`. Its parameters come from arguments: `port` from `serial_port` (`/dev/ttyTHS1`), `baudrate` from `serial_baudrate` (230400), `version` (4) and `frame_id` (`lidar_frame`). In the public code the file is named `sclidar.launch.py` and its port is `/dev/lidar`.

How this is known: the files on the robot. What the USB camera and the other lidar do was not tried.

## Motion launch files

After the sensors come the programs behind the robot's motion. Four short files start them: walking, arm calculation, start pose and gamepad. None of them uses the name space arguments that it declares.

| File (package) | Arguments and defaults | Starts |
|---|---|---|
| `move_controller.launch.py` (`controller`) | `namespace` empty, `use_namespace` `false` | `move_controller` of `controller`, without parameters |
| `arm_kinematics_node.launch.py` (`arm_kinematics`) | none | `search_kinematics_solutions` of `arm_kinematics`, without parameters |
| `init_pose.launch.py` (`controller`) | `namespace` empty, `use_namespace` `false`, `action_name` empty | `init_pose` of `controller` with `config/init_pose.yaml`; see [the start pose](stored-motion-files.md#the-start-pose) |
| `joystick_control.launch.py` (`peripherals`) | `init` = `true`, `slam` = `false`, `rtabmap` = `true`, `remap_cmd_vel` = `controller/cmd_vel` | `joystick_control` of `peripherals` with the first three as parameters, and `controller/cmd_vel` renamed to the fourth |

The rename in `joystick_control.launch.py` reaches both nodes in the gamepad's process. It must, because the second one sends the velocities. The file also reads `max_linear` (0.04) and `max_angular` (0.3) and does nothing with them, so they do not limit the speed.

`kinematics/launch/kinematics_node.launch.py` is dead; leave it out. It names a program `search_kinematics_solutions` in the package `kinematics`, which has none.

How this is known: Hiwonder's code.

## App launch files

The last branch brings the modes of the maker's phone app. `start_app.launch.py` of the package `app` has no arguments. It starts the program `perform_actions` without parameters and then includes five files in this order: `lidar_node`, `line_following_node`, `hand_gesture`, `intelligent_kick_node`, `self_balancing_node`. A sixth, `object_tracking_node`, is started by nobody. All six names end in `.launch.py`.

Each of the six has one argument, `debug`, default `false`. With `debug:=true` it first starts what the mode needs, such as `controller.launch.py`, so that the mode can be tried alone. Which file starts and includes what is in the table on [app programs: package and launch files](app-programs-launch-files.md#one-launch-file-for-each-mode).

All that a mode's file starts stands in one group (`GroupAction`), so nothing that its includes set [reaches the next mode](#how-arguments-travel). What comes from above does reach every mode, and that is the danger:

HAZARD: Do not give `debug:=true` to `bringup.launch.py` or `start_app.launch.py`. It would reach every mode, and each would start the servo and walking programs once more, so that several programs command the same legs (inferred, not tried).

The same page holds the package `app` with its tests, and names the page of each program.

How this is known: Hiwonder's code.

## Launch files for looking and driving

Nearly everything so far starts at power-on. Five more files are started by a person. `display.launch.py`, `rviz.launch.py`, `lidar_view.launch.py` and `imu_view.launch.py` show the model and the sensors on a screen. They are on [views on a screen](launch-tree-views.md), with the program `tf_broadcaster_imu` and the three view files. `teleop_key_control.launch.py`, for driving with the keyboard, is on [gamepad and keyboard programs](gamepad-and-keyboard-programs.md#the-keyboard-program).

## Lidar odometry

One file serves map making and navigation only. `controller/launch/rf2o_laser_odometry.launch.py`, started by the mapping files, gives the position filter its second input, the movement worked out from the scans. It starts `rf2o_laser_odometry_node` of the package `rf2o_laser_odometry`, with [the maker's change of signs](third-party-software.md#lidar-odometry-rf2o_laser_odometry), under the name `rf2o_laser_odometry` and with an empty name space. Messages below the level WARN are suppressed (`--ros-args --log-level WARN`).

Four of its parameters can be set through arguments, which the file does not declare:

| Parameter | Value | From the undeclared argument |
|---|---|---|
| `laser_scan_topic` | `/scan` | `scan` |
| `odom_topic` | `/odom_rf2o` | `odom` |
| `base_frame_id` | `base_footprint` | `base_frame` |
| `odom_frame_id` | `odom` | `odom_frame` |

The other four are fixed: `publish_tf` false, `init_pose_from_topic` empty, `freq` 5.0 and `verbose` true. What they do is on [mapping and navigation set-up](mapping-and-navigation-setup.md#movement-from-the-lidar-and-the-position-filter). The mapping files hand over `lidar_frame`, `scan_topic` and `scan_raw`, none of which this file reads.

How this is known: Hiwonder's code, not tried.

## Package files

The launch files reach the robot as parts of ROS packages, and four of these are described here. All four are of the kind `ament_python`, version 0.0.0. Each has a marker file `resource/<package>` and a `setup.cfg` that puts programs into `lib/<package>`. What a package installs into its `share` folder must keep its folders, because [the launch files](#where-files-are-looked-for) and the model file look there.

| Package | Installs besides `package.xml` | Programs: name = module |
|---|---|---|
| `bringup` | `launch` | `startup_check` = `bringup.startup_check` |
| `peripherals` | `launch`, `launch/include`, `config`, `rviz` | `joystick_control`, `teleop_key_control`, `tf_broadcaster_imu` = the modules of the same names |
| `rospider_description` | `launch`, `urdf`, `rviz`, `meshes/body`, `meshes/arm`, `meshes/common`, `meshes/gripper` | none |
| `controller` | `launch`, `config` (only `*.yaml`) | `move_controller`, `init_pose`, `oled_show` = the modules of the same names; `odom_publisher` = `controller.odom_publisher_node` |

Each program is the function `main` of its module. The original manifests name few dependencies. `bringup` has `rclpy`; `rospider_description` has `urdf`, `joint_state_publisher`, `joint_state_publisher_gui`, `robot_state_publisher`, `rviz2` and `xacro`; the other two name none. In a copy name what the launch files use as well: `launch`, `launch_ros`, `nav2_common`, `robot_localization`, `laser_filters`, `imu_filter_madgwick`, `tf2_ros` and `usb_cam`.

**Do not let `controller` name `peripherals`.** The two need each other: `controller.launch.py` includes a file of `peripherals`, and the gamepad program in `peripherals` imports a module of `controller`. If both name the other, `colcon` finds a circle and refuses to build (inferred). So let `peripherals` name `controller`, and write the other need into a comment. This is the only circle among the maker's packages; every other need can be named. With more names than the original the packages also stand [in another order on the search path](ros-setup.md#the-environment-that-results), which does no harm.

The robot does not need three things in the originals, so you can leave them out: three style tests in each package, the folder name `lib/jetrover_description` in the `setup.cfg` of `rospider_description`, which has no program, and the device rules in `peripherals/scripts`, which the robot does not use as they are ([helper scripts](helper-scripts.md#device-rules)).

How this is known: Hiwonder's code (`setup.py`, `package.xml`, `setup.cfg` of the four packages); the circle from a search of all imports and launch files of the workspace.

## The odometry program that is switched off

One installed program is started by nothing: `odom_publisher` of the package `controller`, which adds up commanded velocities. Its entry in `odom_publisher.launch.py` is commented out. A rebuild does not need it; it is described so that nobody searches for it.

If started from there it would be the node `odom_publisher` with `config/calibrate_params.yaml` (`linear_correction_factor` 1.5 and `angular_correction_factor` 1.05, for any node name). The launch file would give it `base_frame_id`, `odom_frame_id` and `pub_odom_topic` (true).

- It takes the last `geometry_msgs/msg/Twist` on `controller/cmd_vel` as the speed vx, vy (m/s) and w (rad/s). It needs the variable `MACHINE_TYPE`.
- About every 0.02 s, with dt the time since the last round and a the heading: `x = x + (vx cos a - vy sin a) dt`, `y = y + (vx sin a + vy cos a) dt`, then `a = a + 1.05 w dt`.
- It then publishes `nav_msgs/msg/Odometry` on `odom_raw` (queue 1) with 1.5 x and 1.5 y as the place, a as the heading, the uncorrected speeds, and fixed covariances, a smaller set while all speeds are 0.
- By the code, using its topic `set_odom` (`geometry_msgs/msg/Pose2D`) or its service `controller/load_calibrate_param` (`std_srvs/srv/Trigger`) ends the program with an error. A publisher on `set_pose` (`geometry_msgs/msg/PoseWithCovarianceStamped`) belongs to the first and so never sends.
- When it is ready it offers the service `/odom_publisher/init_finish` (`std_srvs/srv/Trigger`, always success) and writes `start` to the log in bold green, after a line with the two factors.

Without the launch file its parameters have these defaults: `pub_odom_topic` true, `base_frame_id` `base_footprint`, `odom_frame_id` `odom`, both factors 1.0. A sixth, `machine_type`, takes the value of `MACHINE_TYPE` and is used for nothing.

The covariances are 6 x 6 tables in the order x, y, z, roll, pitch, yaw, the same for the place and the speeds. Everything beside the diagonal is 0, with one exception:

| Diagonal | x | y | z, roll, pitch | yaw |
|---|---|---|---|---|
| while it moves | 0.001 | 0.001 | 1000000 | 1000 |
| while all speeds are 0 | 0.000000001 | 0.001 | 1000000 | 0.000000001 |

In the second row the place y-z, the ninth of the 36 numbers, also holds 0.000000001. It looks like a slip, because the value for y is the unchanged 0.001.

How this is known: Hiwonder's code, not tried.

## Check your copy

Begin with the seven tests that need no robot. Do the first one away from it, because a copy that fails this test starts everything that moves:

| Test | Expected result |
|---|---|
| Unset `need_compile` and launch `controller.launch.py` | an error that names the missing variable; no program starts |
| `ros2 launch peripherals joystick_control.launch.py --show-args` | four arguments: `init`, `slam`, `rtabmap`, `remap_cmd_vel`. A copy with plain defaults shows `'true'`, `'false'`, `'true'`, `'controller/cmd_vel'`. The original shows `LaunchConfig('init')` and so on, because each argument takes its own launch setting as default |
| `ros2 launch controller controller.launch.py --show-args`, away from the robot | `No arguments.` if the file builds its list at the start, as the original does; the same without `need_compile` |
| `colcon list --topological-order` in your workspace | all packages, each after those that it names; an error means that `controller` and `peripherals` name each other (inferred) |
| On a computer away from the robot, with an empty program in place of each real one: start `controller.launch.py` with `use_sim_time:=true` and print what `ekf_node` was given | `use_sim_time` false, as the original; true in a copy with [the repair](#everything-that-moves-controllerlaunchpy) |
| Prepare the position filter's file with `use_namespace` `true` and `namespace` `robot_1` | `map_frame`, `odom_frame`, `base_link_frame`, `world_frame` = `robot_1/map`, `robot_1/odom`, `robot_1/base_footprint`, `robot_1/odom` |
| Put a comment with a colon and a space, such as `<!-- note: test -->`, inside the model and start `robot_description.launch.py` with `use_gui`, `use_rviz` and `use_sim_time` `false` | a copy that marks the model as text starts both programs; the original way stops with an error about YAML (inferred) |

Then put the robot on a stand with the arm free, because the start moves all joints, and start it as at power-on. These commands only read:

| Test | Expected result |
|---|---|
| `ros2 node list` four minutes after the start (`startup_check` alone lives for 100 s after a load time of up to half a minute) | the names of [the examined robot](../evidence/2026-12-29-computer-and-container/ros-nodes.txt), with six `/controller_client`, four `/joint_control`, four `/step_controller`; no `/startup`, no `/oled_show`, no `/rf2o_laser_odometry`; two `/static_transform_publisher_` with random endings |
| `ros2 param get /ekf_filter_node world_frame`, then `frequency` | `odom`, `30.0` |
| `ros2 param get /imu_calib calib_file` | `/home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml`, with `need_compile` `False` |
| `ros2 param get /joint_state_publisher rate`, then `source_list` | `20.0`, `['/controller_manager/joint_states']` |
| `ros2 topic list` | none of `/raw`, `/corrected`, `/odometry/filtered`, `/scan_filtered`, `/imu/data` |
| `ros2 topic hz` on `/scan`, `/joint_states`, `/diagnostics` | about 10, 21 and 1 a second |
| `ros2 topic info /odom_rf2o` | 0 publishers, 1 subscriber |

The list of topics is the quickest test of the renaming: each of the five names there shows that a renamed topic was forgotten.

How this is known: the running values were measured on 2026-12-29; the results of the first seven tests were worked out from the code and the source of ROS 2's launch system. The entries, parameters and renamed topics of all files on this page were also compared with a copy written from it, by running both in a stand-in for the launch system.

## What a rebuild should not copy, and what it must

The originals hold a few faults that a copy should drop, and many names that it must keep. Leave these out:

- The missing import in `lidar_view.launch.py`, `imu_view.launch.py` and [`servo_controller.launch.py`](servo-program.md#limits-and-known-problems). They call `get_package_share_directory` without importing it, so with `need_compile` `True` they stop with an error. The third one takes the whole normal start with it.
- Arguments that do nothing: `map_frame`, `app`, `lidar_frame`, `max_linear`, `max_angular`, and the name space pair where it is not used. If the mapping files hand one over, that does no harm, because a file ignores an argument that it does not know.
- The last lines of most files, which let plain `python3` start them as well as `ros2 launch`. Nothing on the robot uses that.
- The *driver's* message with a second parent for the frame `rgb_camera_link` ([how](lidar-and-camera-integration.md#what-a-rebuild-should-not-copy)). Keep both `static_transform_publisher` of the launch file; the test of the node names expects two.

Keep these, because original programs rely on them:

- every program name, node name and renamed topic on this page;
- `need_compile`, `False` as well as `True`, because the maker's other launch files read it;
- the argument names that the mapping files hand over: `namespace`, `use_namespace`, `frame_prefix`, `odom_frame`, `base_frame`, `map_frame`, `imu_frame`, `use_sim_time`, `depth_camera_name`, `tf_prefix`, `lidar_frame`, `scan_raw`, `scan_topic`, `action_name`, `slam`, `rtabmap`, `remap_cmd_vel`, `max_linear`, `max_angular`. Accepting those that do nothing costs nothing;
- the [source folders](#where-files-are-looked-for), which other launch files name in full.

How this is known: Hiwonder's code.

**Next:** [board driver program](board-driver-program.md). The pages now follow a movement upward from the control board: the board driver, the servo program, the walking program, and then the programs that command it.

## Open questions

Nothing here keeps a copy from starting. What is open is whether the maker's way of handing over the model really stops at a colon in a comment, which matters only to somebody who edits the original's model.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The robot model:** in the container, without starting anything, load the output of `xacro` on a copy of the model with the comment `note: test` in it as YAML with Python, and note whether that fails.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](../overview/references.md#ros2-launch-source))
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](../overview/references.md#ros2-launch-ros-source))
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
