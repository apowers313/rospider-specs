<!--
title: Mapping and navigation set-up
description: "How to make the packages slam and navigation again -- every launch file step by step, every setting of slam_toolbox, Nav2, RTAB-Map and the lidar odometry, and what goes wrong in the original."
part: rebuild
status: draft
order: 66
group: The robot programs
-->
# Mapping and navigation set-up

The packages `slam` and `navigation` let the robot draw a map of a floor and then walk to places on it. Public programs do nearly all the work. slam_toolbox draws a flat map from the lidar, the scanner that measures distances around the robot. RTAB-Map draws one in three dimensions with the depth camera as well. Nav2 finds the way and steers. You make what the maker wrote around them: launch files, settings, a small program that saves a map, views and four maps. The [walking program](../api/walking.md) (`/controller`) turns the result into steps. Remember one consequence: at the goal Nav2 sends a velocity of zero, and this robot answers zero by stepping on the spot, so something else must stop the legs.

This page rests on the maker's files as they are on the examined robot and on the source of the public programs at the installed versions. **None of it was run on the robot.** What a program does with a setting is therefore read, not seen. Where a sentence begins with "in your copy", it repairs a fault of the original. All repairs stand in [one list](mapping-and-navigation-tests.md#how-to-choose-what-to-repair), which says what an exact copy leaves out. Read first: [ROS 2 set-up](ros-setup.md), which sets up the shell and the names that all of this uses.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows navigation on a stored map. The left side works out where the robot is, the right side where it goes, and they meet in the planner. While mapping, slam_toolbox stands in the place of `/map_server` and `/amcl`, and you send the velocities.

```mermaid
flowchart TB
  I["motion sensor"] -->|"/imu"| E["/ekf_filter_node<br/>position filter"]
  O["/rf2o_laser_odometry<br/>lidar odometry"] -->|"/odom_rf2o"| E
  L["lidar and its filter"] -->|"/scan"| O
  L -->|"/scan"| A["/amcl<br/>finds the place on the map"]
  M["/map_server<br/>stored map"] -->|"/map"| A
  E -->|"odom to base"| A
  A -->|"map to odom"| P["/planner_server<br/>global map"]
  M -->|"/map"| P
  L -->|"/scan"| P
  G["your goal"] -->|"/goal_pose"| B["/bt_navigator<br/>works through the goal"]
  B -->|"asks for a path"| P
  P -->|"path"| C["/controller_server<br/>follower, local map"]
  C -->|"/controller/cmd_vel"| W["/controller<br/>walking program"]
```

## How a goal becomes steps

Each box is a *node*, a running program with a name; the arrows are mostly *topics*, named channels for messages ([ROS 2 basics](../api/ros2-basics.md)). A *launch file* starts several nodes with their settings. First you make a map with `slam.launch.py` while you walk the robot about, and save it.

Now follow one goal on that map. You start `navigation.launch.py`. It starts the robot's own programs anew, puts legs and arm into the pose for mapping, and 10 s later starts one process that holds all of Nav2. `/map_server` loads the map, and `/amcl` finds the robot's place on it. At first it takes the robot to stand at the point 0, 0, which is where the map was begun.

You send a place to `/goal_pose`. `/bt_navigator` asks `/planner_server` for a path once a second. The planner works on the *global map*: the stored map, plus what the lidar saw within 2.5 m, brought up to date every 2 s, with a margin of 0.3 m around everything.

`/controller_server` follows the path and sends 4 commands a second. If the path leads off by more than 0.5 rad, it first turns the robot. Then its *follower*, a public program called TEB, chooses speeds of at most 0.06 m/s and 0.2 rad/s. The commands go straight to `/controller/cmd_vel`, the velocity topic of the walking program. Within 0.2 m and 0.3 rad of the goal it ends with a velocity of zero.

This has three consequences. The robot reacts late to anything new: the follower has a *local map* of its own surroundings, but by a fault in the settings that map is probably empty. So only the planner avoids what is not on the stored map, after up to 3 s. The follower also believes that the robot moves as fast as it is told, though the body [probably moves faster](../api/walking.md#controllercmd_vel-topic). And between two looks at the map the robot's place rests on the lidar odometry, the movement worked out from the scans, not on the legs.

How this is known: Hiwonder's code and the source of [Nav2](../overview/references.md#nav2-source); not tried.

## What you need

To build this chain, take the public programs in the versions below, because the settings were written for them. The [container image](../software/container.md) already holds them. The first five rows are ready-made ROS packages, the last three are built from source. The ordinary package archive no longer holds these versions; [ROS 2 set-up](ros-setup.md#what-you-need) says which dated copy of the archive has which package.

| Program | Version on the examined robot | What it does here |
|---|---|---|
| `ros-humble-navigation2`, `ros-humble-nav2-bringup` | 1.1.14 | Nav2: place, path and following |
| `ros-humble-slam-toolbox` | 2.6.8 | the flat map |
| `ros-humble-robot-localization` | 3.5.3 | the position filter |
| `ros-humble-laser-filters` | 2.0.7 | cleans the lidar's scan |
| `ros-humble-rtabmap-ros` and its parts | 0.22.1; `rtabmap-msgs` and `rtabmap-python` 0.21.4 | the map in three dimensions |
| `rf2o_laser_odometry` | commit b38c68e, one file changed ([source](third-party-software.md#lidar-odometry-rf2o_laser_odometry)) | the lidar odometry |
| `teb_local_planner` | commit 630a22e ([source](third-party-software.md)) | the follower TEB |
| `costmap_converter` | commit 9565858 ([source](third-party-software.md)) | gives TEB the obstacles as shapes |

You also need the maker's packages `controller`, `peripherals` and `servo_controller`, and the stored poses `slam` and `init_horizontal` ([stored motion files](stored-motion-files.md)). The environment variables `need_compile`, `HOST` and `MASTER` must be set ([ROS 2 set-up](ros-setup.md)). The four files that a person starts for mapping and navigation read all three and end with an error if one is missing, also when the names are given as arguments. The files that they include, and the four that open a view, read only `need_compile`. Four read none: `localization.launch.py`, the two `rtabmap.launch.py` and the lidar odometry's file.

How this is known: measured, the list of installed packages and the checksums of the third-party files.

## The two packages

What you write yourself goes into two Python packages of the build type `ament_python`, version 0.0.0. `navigation` has no program of its own. `slam` has one command, `map_save`, which calls the function `main` of the module `slam.map_save`. The table is the list of files to make; every folder lies under `/home/ubuntu/ros2_ws/src/`.

| Folder | Files |
|---|---|
| `slam/launch` | `slam.launch.py`, `rtabmap_slam.launch.py`, `rviz_slam.launch.py`, `rviz_rtabmap.launch.py` |
| `slam/launch/include` | `robot.launch.py`, `slam_base.launch.py`, `rtabmap.launch.py` |
| `slam/config` | `slam.yaml` |
| `slam/maps` | `map_01`, `map_011`, `map_03`, `map_09`, each as `.yaml` and `.pgm` |
| `slam/rviz` | `slam.rviz`, `slam_desktop.rviz`, `rtabmap.rviz` |
| `navigation/launch` | `navigation.launch.py`, `rtabmap_navigation.launch.py`, `rviz_navigation.launch.py`, `rviz_rtabmap_navigation.launch.py`, `rtabmapviz.launch.py` |
| `navigation/launch/include` | `bringup.launch.py`, `localization.launch.py`, `navigation_base.launch.py`, `rtabmap.launch.py` |
| `navigation/config` | `nav2_params.yaml`, `nav2_controller_teb.yaml`, `nav2_controller_dwb.yaml` |
| `navigation/rviz` | `navigation.rviz`, `navigation_desktop.rviz`, `navigation_controller.rviz`, `navigation_transport.rviz`, `rtabmap.rviz` |

Leave out `rtabmapviz.launch.py`, because it cannot work. It names the program `rtabmapviz` of `rtabmap_ros`, which the installed version calls `rtabmap_viz` of `rtabmap_viz`, and it listens to `/depth_cam/color/...`, where nothing publishes. For completeness: it gives that program `queue_size` 20, `frame_id` `depth_cam_link`, `subscribe_depth` true and `use_sim_time` (`false` unless an argument of that name is given), and no node name. It renames `rgb/image` to `/depth_cam/color/image_raw`, `rgb/camera_info` to `/depth_cam/color/camera_info` and `depth/image` to `/depth_cam/depth/image_raw`, and sets the environment variable `RCUTILS_CONSOLE_STDOUT_LINE_BUFFERED` to 1. The folder `slam/maps` of the original also holds a `.gitignore`, a general list of files that the version control Git should skip. No program reads it and the build does not install it, so leave it out too. Each package also has the marker file `resource/<package>`, a `setup.cfg` that puts programs into `lib/<package>`, and three style tests that you can leave out ([package files](launch-tree.md#package-files)).

The launch files must also find each other. The set-up file of each package installs these folders under the same names into `share/slam` and `share/navigation`. A launch file takes its files from there only if `need_compile` is exactly `True`. As shipped it is `False`, and every path begins with `/home/ubuntu/ros2_ws/src/`. `localization.launch.py` is the exception: it asks for the installed place of `navigation` in either case, so the package must have been built once. With `True` the maps too are read from `share/slam/maps`, while `map_save` always writes into the source folder. So a new map is found only after the next build. In your copy read maps from the source folder in both cases.

The original names no dependencies in `package.xml`. Name them in yours:

- Both packages: `launch`, `launch_ros`, `nav2_common`, `rviz2`, `rtabmap_sync`, `rtabmap_slam`, `rtabmap_rviz_plugins`, `slam_toolbox` (the views need its panel), `controller` and `peripherals`.
- Only `slam`: `rclpy`, `std_srvs`, `sensor_msgs` and `nav2_map_server`. Only `navigation`: `slam`, `navigation2`, `nav2_rviz_plugins`, `teb_local_planner` and `costmap_converter`.
- `navigation` with the added program [`stop_after_goal`](mapping-and-navigation-tests.md#add-a-stop-after-each-goal): also `rclpy`, `action_msgs`, `geometry_msgs` and `kinematics_msgs`.

How this is known: Hiwonder's code; the list of files is measured.

## The launch files step by step

A person starts one of four of these launch files: `slam.launch.py` or `rtabmap_slam.launch.py` to map, `navigation.launch.py` or `rtabmap_navigation.launch.py` to walk to a goal. The two with `rtabmap` in the name use the map in three dimensions. Each of the four includes `robot.launch.py` for the robot's own programs, and also the files for its own job. The sections below follow that order and say what each file does with its arguments. The lidar odometry's file and the position filter's settings belong to the package `controller` and are on [launch tree](launch-tree.md#lidar-odometry).

Start each file by declaring its arguments. The folded tables give them with their defaults, and the environment variables that each file reads:

<details>
<summary>Arguments, defaults and variables of the launch files: seven of slam, then nine of navigation</summary>

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,arguments,environment where=package:slam sort=name notes=no -->
| Launch file | Arguments | Environment variables read |
|---|---|---|
| robot.launch.py | sim=true; master_name=/; robot_name=/; depth_camera_name=depth_cam; use_joy=true; use_depth_camera=false; action_name=slam; rtabmap_name=false | need_compile |
| rtabmap.launch.py | use_sim_time=false; qos=2 | does not apply |
| rtabmap_slam.launch.py | sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); rtabmap_name=true | HOST; MASTER; need_compile |
| rviz_rtabmap.launch.py | does not apply | need_compile |
| rviz_slam.launch.py | does not apply | need_compile |
| slam.launch.py | enable_save=true; slam_method=slam_toolbox; sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile |
| slam_base.launch.py | enable_save=true; use_sim_time=false; map_frame=map; odom_frame=odom; base_frame=base_footprint; scan_topic=scan | need_compile |
<!-- END GENERATED -->

The nine of `navigation`:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,arguments,environment where=package:navigation sort=name notes=no -->
| Launch file | Arguments | Environment variables read |
|---|---|---|
| bringup.launch.py | rtabmap=false; namespace=(empty); use_namespace=false; map=(the file navigation/maps/map_01.yaml); use_sim_time=false; autostart=true; params_file=(the file navigation/config/nav2_params.yaml); log_level=info; use_teb=true | need_compile |
| localization.launch.py | namespace=(empty); map (required); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false | does not apply |
| navigation.launch.py | sim=false; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); use_teb=true | HOST; MASTER; need_compile |
| navigation_base.launch.py | namespace=(empty); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false; use_teb=true | need_compile |
| rtabmap.launch.py | use_sim_time=false; qos=2 | does not apply |
| rtabmap_navigation.launch.py | sim=false; map=(empty); master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile |
| rtabmapviz.launch.py | does not apply | does not apply |
| rviz_navigation.launch.py | does not apply | need_compile |
| rviz_rtabmap_navigation.launch.py | does not apply | need_compile |
<!-- END GENERATED -->
</details>

### How the files read their arguments

Many entries of these files wait 2, 5 or 10 s, and [what is set inside a group is gone by then](launch-tree.md#how-arguments-travel). The original gets around this, and your copy must too. Each file builds its list in a function that runs at the start (`OpaqueFunction`). In the files that hold a wait, that function reads the arguments at once as texts, declares each with this text as its default, and hands finished texts to the files it includes. So an entry that waits already carries its values. Only the two `rtabmap.launch.py` and the lidar odometry's file have a plain list, because nothing waits inside them.

Such a function reads a value before the declaration of that argument has been carried out, so a default in the declaration alone comes too late. In three files of the original this shows: `bringup.launch.py`, `localization.launch.py` and `navigation_base.launch.py` read `use_namespace` so, and `localization.launch.py` also `params_file`. Started without these values, they end with the error that the launch configuration does not exist. Every maker's file that includes them hands the values over. In your copy give the default at the reading as well, and each part can also be started alone.

The four files that a person starts put all entries into one group (`GroupAction`) that begins with a name space, the robot's name. `robot.launch.py` does the same for all its entries but the lidar odometry. With the name `/` these groups change nothing, so your copy can leave them out.

One value is looked up late: `use_depth_camera`, after the 2 s. It works from the command line, but a file that hands it over inside a group loses it. Your copy can read it at once like the others.

All values are texts, `'true'` and not Python's `True`. How a text is compared differs, and a wrong spelling then does something without a message:

| Argument | What counts |
|---|---|
| `sim` | only `true` switches the simulated clock on; anything else is `false`. The files hand on `use_sim_time` = `true` or `false`, never the text as given |
| `use_teb` | only `true` takes TEB; anything else, also `True`, takes DWB |
| `enable_save` | only `false` changes the list of names |
| `use_joy`, `use_depth_camera`, and `rtabmap` of `bringup.launch.py` | `true` or `1`, `false` or `0`, in capitals or not. Anything else ends the start with an error |
| `use_sim_time`, `autostart`, `qos` | handed to a program and read as YAML, so `true` becomes a truth value and `2` a number |
| `use_namespace` | read and not used |

A value on the command line reaches every file below, also if the file that you start does not list it. So `navigation.launch.py action_name:=init_horizontal` works, and so do `use_joy`, `depth_camera_name`, `rtabmap_name`, `log_level`, `qos` for the 3-D files and `use_teb` for `rtabmap_navigation.launch.py`. Your copy loses this wherever it hands over a fixed value that the original does not hand over.

None of these files starts a program again when it ends. slam_toolbox, the two programs of RTAB-Map, Nav2's shared process and the viewer write to the screen. The lidar odometry does not.

### The robot's parts: `robot.launch.py`

This file is the common beginning. It takes the place of the robot's normal start, so the robot's own programs [must be stopped before](../software/operations.md#stop-the-robots-programs).

1. At once: the depth camera (`depth_camera.launch.py`) and the lidar odometry (`rf2o_laser_odometry.launch.py`).
2. After 2 s, in this order: `controller.launch.py` (board driver, servo, arm and walking programs, motion sensor, position filter), `lidar.launch.py`, `joystick_control.launch.py`, `init_pose.launch.py`.

Two arguments leave parts out. If `use_joy` is `false`, the gamepad program is missing. If `use_depth_camera` is `true`, the lidar is missing and nothing publishes `/scan`, so do not use it. With one robot, where the robot's and the leader's name are both `/`, the file hands on these values:

| To | Values |
|---|---|
| `depth_camera.launch.py` | `depth_camera_name` = `depth_cam`, `tf_prefix` empty |
| `controller.launch.py` | `namespace` empty, `use_namespace` = `false`, `frame_prefix` empty, `odom_frame` = `odom`, `base_frame` = `base_footprint`, `map_frame` = `map`, `imu_frame` = `imu_link`, `use_sim_time` = `true` if `sim` is `true`, else `false` |
| `lidar.launch.py` | `lidar_frame` = `lidar_frame`, `scan_topic` = `/scan`, `scan_raw` = `/scan_raw` |
| `joystick_control.launch.py` | `remap_cmd_vel` = `/controller/cmd_vel`, `slam` = `true`, `rtabmap` = its own argument `rtabmap_name`, `max_linear` = 0.03 and `max_angular` = 0.4 (0.02 and 0.5 if `sim` is `true`). `max_linear` and `max_angular` have no effect, because the gamepad program does not read them |
| `init_pose.launch.py` | `namespace` empty, `use_namespace` = `false`, `action_name` = its own argument of that name |
| `rf2o_laser_odometry.launch.py` | `lidar_frame` = `lidar_frame`, `scan_topic` = `/scan`, `scan_raw` = `/scan`. That file reads none of them; it reads `scan`, `odom`, `base_frame` and `odom_frame`, [which it does not declare](launch-tree.md#lidar-odometry) |

**A trap lies in `sim`**, which says whether programs follow a simulated clock. Its default is `true`. The four files that a person starts, and `vllm_track.launch.py`, hand over a value of their own. The maker's four files for picking and carrying (`automatic_pick` in two packages, `intelligent_pick`, `automatic_transport`) do not, so the default holds for them. In the original it does no harm, because `use_sim_time` = `true` [never reaches the position filter](launch-tree.md#everything-that-moves-controllerlaunchpy). If your copy hands it to the filter, make `false` the default of `sim` here. Otherwise the filter waits for a clock that nobody sends, and those examples have no `/odom`.

Two programs command the legs at about the same moment: the gamepad program asks for the stance `DEFAULT_POSE_M`, and `init_pose` plays the stored pose. Most likely `DEFAULT_POSE_M` comes last. `init_pose` waits only for the servo program and sends its pose for 1 s, while the gamepad program also waits for the arm and walking programs, and its stance takes 2 s (inferred).

For the legs the order matters little. The stored pose `slam` and `DEFAULT_POSE_M` differ by at most 4 counts at any leg servo, about 1 degree, and `init_horizontal` differs from it by at most 15 counts, 3.6 degrees ([positions of the poses](../api/stored-motions.md), [positions of the stance](walking-program-leg-geometry.md)). Only the stored pose moves the arm. And `init_pose` sends its positions past the walking program, which therefore walks from its own stance in either case.

### Who starts it with what

The four files differ in three things: which pose the robot takes, what the gamepad's Start button does, and when the mapping or navigation programs follow. The first two are the arguments in the table. The gamepad program gets `slam` = `true` in every row.

| File | `action_name` | `rtabmap_name` | Then |
|---|---|---|---|
| `slam.launch.py` | `slam` (the default) | `false` | after 5 s `slam_base.launch.py` |
| `rtabmap_slam.launch.py` | `init_horizontal` | `true` | after 10 s `rtabmap.launch.py` of `slam` |
| `navigation.launch.py` | `slam` (the default) | `false` | after 10 s `bringup.launch.py` |
| `rtabmap_navigation.launch.py` | `init_horizontal` | `false`, so the Start button takes the arm pose of 2-D mapping | at once `rtabmap.launch.py` of `navigation`, after 10 s `bringup.launch.py` |

All waits count from the start of the file and are fixed: no file checks that the earlier programs are ready. In the list of each file `robot.launch.py` stands first. In `rtabmap_navigation.launch.py` the entry that waits comes second and `rtabmap.launch.py` last.

If the robot's programs take longer than these waits, mapping and navigation should still come up, because the public programs wait for the robot's frames themselves (read in their source, not tried). slam_toolbox holds each scan back until the position filter sends the frame `odom`. In Nav2 the follower's program is switched on first and stays there until its local map can place the robot in `odom`. Meanwhile it prints twice a second that it timed out waiting for a transform. The planner then does the same with `map`, for as long as `/amcl` or RTAB-Map has not placed the robot. Nothing gives up, so if that line does not end, look for the missing `/odom` or `/scan`. The two files `rtabmap.launch.py` are handed only `use_sim_time`, so `qos` keeps its default 2. `rtabmap_navigation.launch.py` hands `bringup.launch.py` the values listed under [navigation](#navigation-bringuplaunchpy-and-its-two-parts) and `rtabmap` = `true`, but no `use_teb`, so the TEB follower is used unless the command line says otherwise.

### 2-D mapping: `slam.launch.py` and `slam_base.launch.py`

The flat map needs only one more program, slam_toolbox. The two files bring its settings to it:

1. `slam.launch.py` works only with `slam_method` = `slam_toolbox`. With any other value the file ends with an error and nothing starts. The original has no message for this: Python stops because a variable was never given a value (`UnboundLocalError`). In your copy stop with a message that names the wrong value.
2. It hands `slam_base.launch.py` the values `use_sim_time`, `map_frame` = `map`, `odom_frame` = `odom`, `base_frame` = `base_footprint`, `scan_topic` = `/scan` and `enable_save`.
3. `slam_base.launch.py` makes a copy of `slam.yaml` with Nav2's helper `RewrittenYaml` (`convert_types` true). It asks for four new values, the three frame names and `use_sim_time`. The helper only replaces what is there: as `slam.yaml` has no `use_sim_time`, that value is lost. `scan_topic` is not among the four, so the program keeps the topic of the file.
4. It starts `sync_slam_toolbox_node` of `slam_toolbox` with the node name `slam_toolbox` and this copy.

In the original `enable_save` changes nothing. The file prepares a list of new names, in which `/tf`, `/tf_static`, `/map` and `/map_metadata` lose their slash. If `enable_save` is `false`, the list also turns the service `/slam_toolbox/save_map` into `/save_map`. But the file never gives the list to the node. In your copy hand the list over; then the program `map_save` can own the name. The other four entries change nothing without a name space.

### Navigation: `bringup.launch.py` and its two parts

Navigation loads eleven programs into one shared process, and three files divide that work. The first is the `bringup.launch.py` of the package `navigation`, not the file of the same name that runs at power-on. `navigation.launch.py` hands it `use_sim_time`, `map` = `/home/ubuntu/ros2_ws/src/slam/maps/<map>.yaml`, `params_file` = the path of `nav2_params.yaml`, `namespace` = `/`, `use_namespace` = `false`, `autostart` = `true` and `use_teb`. Hand it `rtabmap` = `false` as well, which the original does not; the reason stands below, under the argument that leaks.

If nobody hands over a `map`, the original's default is `maps/map_01.yaml` in the folder of `navigation`, where no maps are. In your copy make it `/home/ubuntu/ros2_ws/src/slam/maps/map_01.yaml`.

All three files set the environment variable `RCUTILS_LOGGING_BUFFERED_STREAM` to 1, so that lines of output appear at once. `bringup.launch.py` hands both parts `namespace`, `use_namespace`, `use_sim_time`, `autostart` and `params_file`; `localization.launch.py` also gets `map`, and `navigation_base.launch.py` also `use_teb`. It does not hand over `container_name`, which both parts have as an argument. So a value for it on the command line sends the loading to a process of that name, while the process itself is always called `nav2_container`; do not give one. `bringup.launch.py` starts:

1. The process `component_container_isolated` of `rclcpp_components`, node name `nav2_container`, with `nav2_params.yaml` and `autostart`. Its command line ends with `--ros-args --log-level` and the argument `log_level`, `info` by default. `/tf` is renamed to `tf` and `/tf_static` to `tf_static`; its output goes to the screen.
2. `localization.launch.py`, unless `rtabmap` is `true`. It loads into that process, in this order, `/map_server` (class `nav2_map_server::MapServer`), `/amcl` (class `nav2_amcl::AmclNode`) and `/lifecycle_manager_localization` (class `nav2_lifecycle_manager::LifecycleManager`), the first two with the same two names changed. The part of each class name before the colons is also the name of its package. Both get `nav2_params.yaml` and then, stronger, `use_sim_time`; `/map_server` also gets `yaml_filename` = the map's path. The third gets `use_sim_time`, `autostart` and `node_names`, and no changed names.
3. `navigation_base.launch.py`. It loads eight more programs, in the order of the table. Each gets `nav2_params.yaml`, except the first and the last. The last column leaves out what the first seven share: `/tf` becomes `tf`, and `/tf_static` becomes `tf_static`. The eighth, the manager, gets no changed names at all.

| Node | Class to load | Settings file | Other names changed |
|---|---|---|---|
| `controller_server` | `nav2_controller::ControllerServer` | only `nav2_controller_teb.yaml`, or `nav2_controller_dwb.yaml` if `use_teb` is not `true` | `cmd_vel` to `/controller/cmd_vel` |
| `smoother_server` | `nav2_smoother::SmootherServer` | `nav2_params.yaml` | none |
| `planner_server` | `nav2_planner::PlannerServer` | `nav2_params.yaml` | none |
| `behavior_server` | `behavior_server::BehaviorServer` of `nav2_behaviors` | `nav2_params.yaml` | `cmd_vel` to `/controller/cmd_vel` |
| `bt_navigator` | `nav2_bt_navigator::BtNavigator` | `nav2_params.yaml` | none |
| `waypoint_follower` | `nav2_waypoint_follower::WaypointFollower` | `nav2_params.yaml` | none |
| `velocity_smoother` | `nav2_velocity_smoother::VelocitySmoother` | `nav2_params.yaml` | `cmd_vel` to `cmd_vel_nav`, `cmd_vel_smoothed` to `cmd_vel` |
| `lifecycle_manager_navigation` | `nav2_lifecycle_manager::LifecycleManager` | `use_sim_time`, `autostart`, `node_names` | none |

The two lifecycle managers switch the other programs on, in the order of their list `node_names`. It is `map_server`, `amcl` for the first. For the second it is `controller_server`, `smoother_server`, `planner_server`, `behavior_server`, `bt_navigator`, `waypoint_follower`, `velocity_smoother`.

The settings of the two obstacle maps arrive by another way. The local and the global map live inside `controller_server` and `planner_server` but are nodes of their own. A loaded program is handed only the block of its own name, so their settings do not come that way. They reach the maps because the process itself was started with `nav2_params.yaml`. So **give the file to the process as well**, or both maps run with Nav2's defaults (inferred). The settings files of the two followers hold no name that `nav2_params.yaml` also sets for that node, so nothing has to win. With `sim:=true` only `/map_server`, `/amcl` and the two managers follow a simulated clock; the other programs keep the `false` of their settings file.

The shared process must also be found by its name. The original addresses it by joining `namespace` and `nav2_container` without a slash between them. That gives `/nav2_container` only because `namespace` arrives as `/`. Nav2's own file puts a slash between them and expects an empty `namespace`; with `/` that would make `//nav2_container`, which ROS 2 refuses as a name. The carrying examples hand over `/` as well. In your copy take all slashes off the end of `namespace`, then join it, one slash and `nav2_container`: `/`, an empty text and `/robot_1` then give `/nav2_container`, `/nav2_container` and `/robot_1/nav2_container`. Start the process itself in the same name space, which the original does not do. Otherwise the loading waits for ever for a process of that name.

#### An argument that leaks

The gamepad's file also has an argument named `rtabmap`, and [arguments are shared](launch-tree.md#how-the-launch-files-work-together). So in the original `navigation.launch.py rtabmap_name:=true` reaches `bringup.launch.py` as `rtabmap`, and Nav2 starts without `/map_server` and `/amcl` (worked out, not tried).

If you know Nav2's own launch files, these differ in four points. Both senders of velocities go to the walking program directly, so the velocity smoother has no work. The settings files are handed over as they are, without replacing `use_sim_time` or adding a name space. The follower has a file of its own. And there is no way without the shared process.

### 3-D mapping and navigation: the two files `rtabmap.launch.py`

RTAB-Map takes over two jobs of the 2-D way: it draws the map, and it finds the robot's place on it. Both files start two programs with the settings [below](#rtab-map), and the names `rgb/image` = `/depth_cam/rgb/image_raw`, `rgb/camera_info` = `/depth_cam/rgb/camera_info`, `depth/image` = `/depth_cam/depth/image_raw`, `odom` = `/odom`, `/tf` = `tf`, `/tf_static` = `tf_static`.

Neither gets a node name in the launch file, so they run under their own, `/rgbd_sync` and `/rtabmap`.

1. `rgbd_sync` of `rtabmap_sync` joins a color picture and a depth picture that lie at most 10 ms apart and publishes them on `/rgbd_image`.
2. `rtabmap` of `rtabmap_slam` reads `/rgbd_image`, `/scan` and `/odom` and publishes `/map`, `/mapData`, `/mapGraph` and the transform from `map` to `odom`.

The map is the file `/home/ubuntu/.ros/rtabmap.db`, because neither launch file sets another. **The mapping file deletes the old map first**, because it starts `rtabmap` with the argument `-d`. The new map is complete when the program is ended with Ctrl+C. The navigation file starts `rtabmap` without `-d`, with two settings that make it only look for its place. Nav2 then gets its map and its place from RTAB-Map, and `bringup.launch.py` runs with `rtabmap` = `true`. The argument `map` is handed on as a full path, as in `navigation.launch.py`, but no program reads it. Its default is empty, which makes the path end in `maps/.yaml`.

How this is known: Hiwonder's code for all launch files; the effects of the public programs from their source ([slam_toolbox](../overview/references.md#slam-toolbox-source), [Nav2](../overview/references.md#nav2-source), [rtabmap_ros](../overview/references.md#introlab-rtabmap-ros-source)).

## Movement from the lidar and the position filter

With the programs running, mapping and navigation need to know how the robot moved since the last scan. The maker's walking odometry, which would work this out from the commanded speeds, is switched off. So the position filter joins two other sources: the lidar and the motion sensor.

**The lidar odometry** compares each scan with the one before. It runs a loop of 5 turns a second, takes the newest scan in each, and publishes `/odom_rf2o` (`nav_msgs/msg/Odometry`, frames `odom` and `base_footprint`). It sends no transform, the message that places one frame in another. Its node gets `--log-level WARN` and these eight settings. The two that must not change are `publish_tf` and `init_pose_from_topic`; the third column is the program's own default:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:laser-odometry -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| laser_scan_topic | /scan | /scan |
| odom_topic | /odom_rf2o | /odom_rf2o |
| publish_tf | false | true |
| base_frame_id | base_footprint | base_link |
| odom_frame_id | odom | odom |
| init_pose_from_topic | (empty) | /base_pose_ground_truth |
| freq | 5.0 | 10.0 |
| verbose | true | none |

- **publish_tf:** It must be false, because the position filter sends the same transform.
- **init_pose_from_topic:** It must be empty; with any text the program waits for a first position on that topic.
- **freq:** Turns of the program's loop in a second. It uses at most one scan in each turn, so about every second scan of the lidar.
- **verbose:** No effect: the program does not read a setting of this name.
<!-- END GENERATED -->

**The position filter** `/ekf_filter_node` gets `config/ekf.yaml` of the package `controller`, in which each `namespace/` is replaced by nothing. It publishes `/odom` and the transform from `odom` to `base_footprint`, 30 times a second, in the plane only. The whole file is on [launch tree](launch-tree.md#the-position-filter); the settings that decide are:

| What | Value |
|---|---|
| From `/odom_rf2o` | forward speed and turning speed, both as they are |
| From `/imu` | direction (yaw), counted from its first reading, and turning speed |

It follows that **steps to the side are not seen**, because the lidar odometry always reports a sideways speed of 0 and the filter does not take it. After a sideways walk the map or `/amcl` must put the place right.

### Why the signs of the lidar odometry are turned

The robot's copy of this program publishes the negative of x, of y and of the forward speed. The mounting of the lidar is not the reason, for it faces forward. The reason is that the program ignores the field `angle_min`, the direction in which a scan begins. With n readings over the angle F it gives reading i the direction `-F/2 + i * F / (n - 1)`, which is right for a scan that begins at `-F/2`. The robot's lidar driver begins at 0 and covers F = 2 pi, so the true direction is `i * F / (n - 1)`, half a turn more. The program thus sees the whole world turned by half a turn. A step ahead looks to it like a step back, while a turn to the left stays a turn to the left. Turning x, y and forward speed around puts this right (worked out from both sources, not tried).

So the rule for a rebuild is: with a lidar driver that begins its scans at 0, change the signs; with one that begins at -pi, do not. One error stays: the lidar sits t = 0.102 m ahead of the body's middle, and the program allows for that on the wrong side. The published place is off by `2 * (R(a) - 1) * t` after a turn by the angle a, where R(a) turns a vector by a: 0 without a turn, 0.41 m after half a turn. It does no harm here, because the filter uses only the speeds.

### Scans of changing length

The lidar's scans do not all have the same number of readings, and the lidar odometry is not made for that. It takes the number from its first scan and copies that many from every later one. Of a longer scan it drops the last readings; of a shorter one it reads up to five places beyond the end, and what stands there is not defined (read in the source, not seen). A repaired copy can give it scans of one length, from [a small added program](mapping-and-navigation-tests.md#the-program-that-gives-every-scan-the-same-length). slam_toolbox needs them even more.

How this is known: Hiwonder's code and the robot's changed file; the filter's settings are also measured on the running robot.

## Settings of slam_toolbox

Once the movement is known, slam_toolbox draws the map. Its settings decide how fine the 2-D map is and which scans go into it. The file `slam.yaml` holds one block, `/**` with `ros__parameters`, so it holds for any node name.

The maker started from the program's public sample and changed little. The map has cells of 0.05 m, as in the sample. It is brought up to date every 2 s instead of 5, takes readings up to 12 m instead of 20, and may take a scan after 0.03 m of movement instead of 0.5 m. `minimum_laser_range` has no effect. In this table and all settings tables below, the third column is the public sample or, where a section says so, the program's own default. Lengths are in meters, times in seconds and angles in radians, unless a note under the table says otherwise.

<details>
<summary>All 52 settings of slam_toolbox (slam.yaml)</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:slam-toolbox -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| solver_plugin | solver_plugins::CeresSolver | solver_plugins::CeresSolver |
| ceres_linear_solver | SPARSE_NORMAL_CHOLESKY | SPARSE_NORMAL_CHOLESKY |
| ceres_preconditioner | SCHUR_JACOBI | SCHUR_JACOBI |
| ceres_trust_strategy | LEVENBERG_MARQUARDT | LEVENBERG_MARQUARDT |
| ceres_dogleg_type | TRADITIONAL_DOGLEG | TRADITIONAL_DOGLEG |
| ceres_loss_function | None | None |
| odom_frame | odom | odom |
| map_frame | map | map |
| base_frame | base_footprint | base_footprint |
| scan_topic | scan | /scan |
| use_map_saver | true | true |
| mode | mapping | mapping |
| debug_logging | false | false |
| throttle_scans | 1 | 1 |
| transform_publish_period | 0.02 | 0.02 |
| map_update_interval | 2.0 | 5.0 |
| resolution | 0.05 | 0.05 |
| max_laser_range | 12.0 | 20.0 |
| minimum_laser_range | 0.01 | not set |
| minimum_time_interval | 0.01 | 0.5 |
| transform_timeout | 0.2 | 0.2 |
| tf_buffer_duration | 30.0 | 30.0 |
| stack_size_to_use | 40000000 | 40000000 |
| enable_interactive_mode | true | true |
| use_scan_matching | true | true |
| use_scan_barycenter | true | true |
| minimum_travel_distance | 0.03 | 0.5 |
| minimum_travel_heading | 0.3 | 0.5 |
| scan_buffer_size | 100 | 10 |
| scan_buffer_maximum_scan_distance | 12.0 | 10.0 |
| link_match_minimum_response_fine | 0.1 | 0.1 |
| link_scan_maximum_distance | 1.5 | 1.5 |
| loop_search_maximum_distance | 3.0 | 3.0 |
| do_loop_closing | true | true |
| loop_match_minimum_chain_size | 10 | 10 |
| loop_match_maximum_variance_coarse | 3.0 | 3.0 |
| loop_match_minimum_response_coarse | 0.35 | 0.35 |
| loop_match_minimum_response_fine | 0.45 | 0.45 |
| correlation_search_space_dimension | 0.5 | 0.5 |
| correlation_search_space_resolution | 0.01 | 0.01 |
| correlation_search_space_smear_deviation | 0.1 | 0.1 |
| loop_search_space_dimension | 8.0 | 8.0 |
| loop_search_space_resolution | 0.05 | 0.05 |
| loop_search_space_smear_deviation | 0.03 | 0.03 |
| distance_variance_penalty | 0.5 | 0.5 |
| angle_variance_penalty | 1.0 | 1.0 |
| fine_search_angle_offset | 0.00349 | 0.00349 |
| coarse_search_angle_offset | 0.349 | 0.349 |
| coarse_angle_resolution | 0.0349 | 0.0349 |
| minimum_angle_penalty | 0.9 | 0.9 |
| minimum_distance_penalty | 0.5 | 0.5 |
| use_response_expansion | true | true |

- **odom_frame, map_frame, base_frame:** The launch file writes its argument of the same name here.
- **scan_topic:** Without a slash, so that a name space would go in front.
- **use_map_saver:** It makes the program offer /slam_toolbox/save_map itself.
- **max_laser_range:** The program uses it as the farthest reading that marks a wall. It accepts it only up to the scan's own range_max, 25.
- **minimum_laser_range:** No effect: version 2.6.8 of the program does not read a setting of this name.
- **minimum_travel_heading:** It has less effect than its name says: the program first drops every scan that is less than about 0.027 m from the last one it took, so turning on the spot adds nothing to the map.
<!-- END GENERATED -->
</details>

Not every scan goes into the map. A scan is used if it passes four tests, in this order:

1. at least 0.01 s have passed since the last one used;
2. the filter's place is at least 0.027 m from it (the root of 0.8 times the square of `minimum_travel_distance`), so turning on the spot adds nothing to the map;
3. it is at least the fifth scan since the start;
4. **it has as many readings as the very first scan.**

The last test is the trouble. The robot's scans have 501 to 506 readings, and the program keeps only those that equal the first. In three recorded walks 504 readings came 61 times in 100, 503 came 22, 505 came 15, and 501, 502 and 506 together 2. So one start of mapping uses six scans in ten and another, by bad luck, one in a hundred (inferred; the rejection was read in the source, not seen). A scan dropped for its length counts as the last one in the first two tests, so the robot must move on before the next can be taken.

The cure is to bring all scans to one length before either program reads them. The original does not do this. This spec has a design for [a program that does](mapping-and-navigation-tests.md#the-program-that-gives-every-scan-the-same-length).

How this is known: the robot's file, the source of version 2.6.8, and scans counted in the recordings of 2026-12-28.

## Settings of Nav2

With a map stored, Nav2 takes over. Its settings follow in the order in which a goal uses them: the robot's place, the obstacle maps, the goal, the path, and the follower. The first four stand in `nav2_params.yaml`, the follower's in a file of its own.

`nav2_params.yaml` holds one block for each node name below; under it stands `ros__parameters`. The two obstacle maps have one level more: `local_costmap`, `local_costmap`, `ros__parameters`, and the same with `global_costmap`. Write `use_sim_time: false` into each block but that of `waypoint_follower`. Each of the two follower files holds one block, `controller_server`, also with `use_sim_time: false`. The original also has blocks that hold nothing but `use_sim_time: false`. They change nothing, so leave them out. `nav2_params.yaml` has nine:

- at the top: `amcl_map_client`, `amcl_rclcpp_node`, `bt_navigator_navigate_through_poses_rclcpp_node`, `bt_navigator_navigate_to_pose_rclcpp_node` and `planner_server_rclcpp_node`;
- under `local_costmap`: `local_costmap_client` and `local_costmap_rclcpp_node`; under `global_costmap`: `global_costmap_client` and `global_costmap_rclcpp_node`.

Each follower file has one, `controller_server_rclcpp_node`. The [sums of the values](settings-and-calibration-tests.md#files-written-by-a-person) tell whether your files are complete, also after the repair of the local map. They leave out `use_sim_time`, so these blocks do not count. [A test of its own](mapping-and-navigation-tests.md#without-a-robot) counts that key. The order of the blocks has no effect. The original's order in `nav2_params.yaml` is `amcl`, `bt_navigator`, `local_costmap`, `global_costmap`, `map_server`, `map_saver`, `planner_server`, `smoother_server`, `behavior_server`, `waypoint_follower`, `velocity_smoother`, with each empty block near the one that it is named after. Its remarks are settings of the public sample that are switched off, so nothing is lost without them.

### Finding the place: `/amcl`

`/amcl` compares the scans with the stored map and holds many guesses of the robot's place at once. The robot has 100 to 500 of them (`min_particles`, `max_particles`), a quarter of the sample's number or less, which saves computing time. It takes the robot to stand at 0, 0 with direction 0 from the start. If the robot stands elsewhere, tell it on `/initialpose`.

<details>
<summary>All 41 settings of /amcl</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:place-finder -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| alpha1 | 0.5 | 0.2 |
| alpha2 | 0.5 | 0.2 |
| alpha3 | 0.2 | 0.2 |
| alpha4 | 0.2 | 0.2 |
| alpha5 | 0.2 | 0.2 |
| base_frame_id | base_footprint | base_footprint |
| beam_skip_distance | 0.5 | 0.5 |
| beam_skip_error_threshold | 0.9 | 0.9 |
| beam_skip_threshold | 0.3 | 0.3 |
| do_beamskip | false | false |
| global_frame_id | map | map |
| lambda_short | 0.1 | 0.1 |
| laser_likelihood_max_dist | 2.0 | 2.0 |
| laser_max_range | 10.0 | 100.0 |
| laser_min_range | 0.2 | -1.0 |
| laser_model_type | likelihood_field | likelihood_field |
| max_beams | 60 | 60 |
| max_particles | 500 | 2000 |
| min_particles | 100 | 500 |
| odom_frame_id | odom | odom |
| pf_err | 0.05 | 0.05 |
| pf_z | 0.99 | 0.99 |
| recovery_alpha_fast | 0.0 | 0.0 |
| recovery_alpha_slow | 0.0 | 0.0 |
| resample_interval | 1 | 1 |
| robot_model_type | nav2_amcl::DifferentialMotionModel | nav2_amcl::DifferentialMotionModel |
| save_pose_rate | 0.5 | 0.5 |
| sigma_hit | 0.2 | 0.2 |
| tf_broadcast | true | true |
| transform_tolerance | 0.5 | 1.0 |
| update_min_a | 0.1 | 0.2 |
| update_min_d | 0.1 | 0.25 |
| z_hit | 0.5 | 0.5 |
| z_max | 0.05 | 0.05 |
| z_rand | 0.5 | 0.5 |
| z_short | 0.05 | 0.05 |
| scan_topic | scan | scan |
| set_initial_pose | true | not set; the program's default is false |
| initial_pose.x | 0.0 | not set; the program's default is 0.0 |
| initial_pose.y | 0.0 | not set; the program's default is 0.0 |
| initial_pose.yaw | 0.0 | not set; the program's default is 0.0 |

- **set_initial_pose:** So the program takes the point where mapping began as the robot's place, without being told.
<!-- END GENERATED -->
</details>

### The two obstacle maps

Knowing the place is not enough; the robot must also know what is in the way. Nav2 keeps two maps of that (it calls them costmaps), each built from layers:

| | Local map | Global map |
|---|---|---|
| Used by | the follower | the planner |
| Covers | a square of 3 by 3 m that moves with the robot | the stored map |
| Size of a cell | 0.2 m | 0.1 m |
| Brought up to date | once a second | every 2 s |
| Layers | obstacles, margin | stored map, obstacles, margin |
| Margin around obstacles (`inflation_radius`) | 0.2 m | 0.3 m |

In both the robot is a point of 1 cm radius (2 cm with Nav2's own margin), so only the inflation, 0.2 and 0.3 m, keeps the legs from obstacles. Those margins leave little room, because [the feet stand up to 0.22 m from the middle](../api/walking.md#other-interfaces-of-the-walking-node).

The settings of the local map hold a fault. In the original this map probably stays empty, reports no error, and the follower steers by the path alone (inferred). The block `scan` with its two entries has the same indent as `obstacle_layer`, one level too high. To Nav2 the names are then `scan.topic` and `scan.data_type`, which nobody reads. The layer still knows from `observation_sources` that there is a source called `scan`, and fills in defaults: topic `scan`, which in the name space of the local map is `/local_costmap/scan`; greatest height 0; no clearing. Nothing publishes there.

Write `nav2_params.yaml` first in the original's form, with the fault, compare its sum, and let the robot walk with it. Then repair it, as a step of its own from the [second list of repairs](mapping-and-navigation-tests.md#repairs-that-change-how-the-robot-maps-or-walks). Put the `scan` block of the global map, all nine entries, inside `obstacle_layer`, and leave out the two rows `scan.topic` and `scan.data_type` of the local map. Then the robot steers around things that the stored map does not hold, which the original most likely does not (inferred). Try it first with room on all sides. Nobody has seen this follower work with a filled local map, so better values for the other settings are not known: start with the robot's. Two of them now begin to work: TEB tries to keep its path 0.26 m from obstacles (`min_obstacle_dist`), and one cell of the map is already 0.2 m wide. If the robot then stops or swings in a passage that it walked through before, this repair is the first suspect. The maker's public copy has no such fault. It uses a voxel layer in place of the obstacle layer, with these entries and `publish_voxel_map` true, `origin_z` 0.0, `z_resolution` 0.05, `z_voxels` 16, `max_obstacle_height` 2.0 and `mark_threshold` 0.

<details>
<summary>All settings of the local map (22) and the global map (27)</summary>

The local map, block `local_costmap`:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:local-map -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| update_frequency | 1.0 | 5.0 |
| publish_frequency | 1.0 | 2.0 |
| global_frame | odom | odom |
| robot_base_frame | base_footprint | base_link |
| rolling_window | true | true |
| width | 3 | 3 |
| height | 3 | 3 |
| resolution | 0.2 | 0.05 |
| robot_radius | 0.01 | 0.22 |
| transform_tolerance | 0.5 | not set; the program's default is 0.3 |
| plugins | [obstacle_layer, inflation_layer] | [voxel_layer, inflation_layer] |
| obstacle_layer.plugin | nav2_costmap_2d::ObstacleLayer | not set; the sample uses a voxel layer |
| obstacle_layer.enabled | true | not set; the sample uses a voxel layer |
| obstacle_layer.observation_sources | scan | not set; the sample uses a voxel layer |
| scan.topic | /scan | not set |
| scan.data_type | LaserScan | not set |
| inflation_layer.plugin | nav2_costmap_2d::InflationLayer | nav2_costmap_2d::InflationLayer |
| inflation_layer.cost_scaling_factor | 5.0 | 3.0 |
| inflation_layer.inflation_radius | 0.2 | 0.55 |
| static_layer.plugin | nav2_costmap_2d::StaticLayer | nav2_costmap_2d::StaticLayer |
| static_layer.map_subscribe_transient_local | true | true |
| always_send_full_costmap | true | true |

- **width, height:** In meters.
- **robot_radius:** Nav2 adds 0.01 m to it (its default footprint_padding).
- **scan.topic, scan.data_type:** No effect: it stands one level too high, beside obstacle_layer and not inside it, so no layer reads it.
- **static_layer.plugin, static_layer.map_subscribe_transient_local:** No effect: plugins does not name this layer.
<!-- END GENERATED -->

The global map, block `global_costmap`:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:global-map -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| update_frequency | 0.5 | 1.0 |
| publish_frequency | 1.0 | 1.0 |
| global_frame | map | map |
| robot_base_frame | base_footprint | base_link |
| robot_radius | 0.01 | 0.22 |
| resolution | 0.1 | 0.05 |
| transform_tolerance | 0.5 | not set; the program's default is 0.3 |
| track_unknown_space | true | true |
| plugins | [static_layer, obstacle_layer, inflation_layer] | [static_layer, obstacle_layer, inflation_layer] |
| obstacle_layer.plugin | nav2_costmap_2d::ObstacleLayer | nav2_costmap_2d::ObstacleLayer |
| obstacle_layer.enabled | true | true |
| obstacle_layer.observation_sources | scan | scan |
| obstacle_layer.scan.topic | /scan | /scan |
| obstacle_layer.scan.max_obstacle_height | 2.0 | 2.0 |
| obstacle_layer.scan.clearing | true | true |
| obstacle_layer.scan.marking | true | true |
| obstacle_layer.scan.data_type | LaserScan | LaserScan |
| obstacle_layer.scan.raytrace_max_range | 3.0 | 3.0 |
| obstacle_layer.scan.raytrace_min_range | 0.0 | 0.0 |
| obstacle_layer.scan.obstacle_max_range | 2.5 | 2.5 |
| obstacle_layer.scan.obstacle_min_range | 0.0 | 0.0 |
| static_layer.plugin | nav2_costmap_2d::StaticLayer | nav2_costmap_2d::StaticLayer |
| static_layer.map_subscribe_transient_local | true | true |
| inflation_layer.plugin | nav2_costmap_2d::InflationLayer | nav2_costmap_2d::InflationLayer |
| inflation_layer.cost_scaling_factor | 5.0 | 3.0 |
| inflation_layer.inflation_radius | 0.3 | 0.55 |
| always_send_full_costmap | true | true |

- **robot_radius:** Nav2 adds 0.01 m to it (its default footprint_padding).
<!-- END GENERATED -->
</details>

### Goals and behavior tree: `/bt_navigator`

`/bt_navigator` decides what is done next for a goal. It follows a *behavior tree*, a file that says which step comes next and what to try when one fails. The settings name no tree, so Nav2's default holds: `navigate_to_pose_w_replanning_and_recovery.xml` of `nav2_bt_navigator`. That tree plans anew once a second. If following fails, it clears the local map and tries again. If that fails, it goes in turn through clearing both maps, a turn by 1.57 rad, a wait of 5 s and 0.30 m backward at 0.05 m/s, up to 6 times in all. So a robot that is stuck moves by itself, also backward. Its six settings:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:goal-manager -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| global_frame | map | map |
| robot_base_frame | base_footprint | base_link |
| odom_topic | /odom | /odom |
| bt_loop_duration | 100 | 10 |
| default_server_timeout | 20 | 20 |
| plugin_lib_names | the 47 names of the public sample, in its order | the same 47 names |

- **bt_loop_duration, default_server_timeout:** In milliseconds.
- **plugin_lib_names:** No effect, so it may be left out: bt_navigator of Nav2 1.1.14 loads the same 47 libraries by default, two of them at another place in the list.
<!-- END GENERATED -->

<details>
<summary>The 47 library names, if you want to write them out all the same</summary>

Take them from the block `bt_navigator` of the sample file `nav2_bringup/params/nav2_params.yaml` in [Nav2](../overview/references.md#nav2-source) 1.1.14, or from this list, which is in order. Write `nav2_` before each and `_bt_node` behind it. Only the 29th, `path_expiring_timer_condition`, has nothing behind it.

- 1 to 10: `compute_path_to_pose_action`, `compute_path_through_poses_action`, `smooth_path_action`, `follow_path_action`, `spin_action`, `wait_action`, `assisted_teleop_action`, `back_up_action`, `drive_on_heading`, `clear_costmap_service`; 11 to 20: `is_stuck_condition`, `goal_reached_condition`, `goal_updated_condition`, `globally_updated_goal_condition`, `is_path_valid_condition`, `initial_pose_received_condition`, `reinitialize_global_localization_service`, `rate_controller`, `distance_controller`, `speed_controller`
- 21 to 30: `truncate_path_action`, `truncate_path_local_action`, `goal_updater_node`, `recovery_node`, `pipeline_sequence`, `round_robin_node`, `transform_available_condition`, `time_expired_condition`, `path_expiring_timer_condition`, `distance_traveled_condition`
- 31 to 40: `single_trigger`, `goal_updated_controller`, `is_battery_low_condition`, `navigate_through_poses_action`, `navigate_to_pose_action`, `remove_passed_goals_action`, `planner_selector`, `controller_selector`, `goal_checker_selector`, `controller_cancel`; 41 to 47: `path_longer_on_approach`, `wait_cancel`, `spin_cancel`, `back_up_cancel`, `assisted_teleop_cancel`, `drive_on_heading_cancel`, `is_battery_charging_condition`

</details>

### Planner, recovery and the programs without work

The tree calls two of the remaining programs: `planner_server` for the path and `behavior_server` for the turn, the wait and the walk backward. `waypoint_follower` walks through several places one after the other. `smoother_server` and `velocity_smoother` run but have no work, and nothing starts a `map_saver`; so 21 of the 49 settings have no effect.

Both recovery movements have a weakness. The turn runs at 0.1 rad/s, because `min_rotational_vel` and `max_rotational_vel` are equal. At that speed 1.57 rad take 15.7 s, but the tree allows 10 s. So the turn ends as failed after about 1 rad, unless the robot turns faster than it is told (inferred). And walking backward is blind: the lidar sees nothing from 120 to 240 degrees.

<details>
<summary>All 49 settings of the other Nav2 programs; the name before the colon is the block</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:servers -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| map_server: yaml_filename | (empty) | (empty) |
| planner_server: expected_planner_frequency | 1.0 | 20.0 |
| planner_server: planner_plugins | [GridBased] | [GridBased] |
| planner_server: GridBased.plugin | nav2_navfn_planner/NavfnPlanner | nav2_navfn_planner/NavfnPlanner |
| planner_server: GridBased.tolerance | 0.5 | 0.5 |
| planner_server: GridBased.use_astar | false | false |
| planner_server: GridBased.allow_unknown | true | true |
| smoother_server: smoother_plugins | [simple_smoother] | [simple_smoother] |
| smoother_server: simple_smoother.plugin | nav2_smoother::SimpleSmoother | nav2_smoother::SimpleSmoother |
| smoother_server: simple_smoother.tolerance | 1.0e-10 | 1.0e-10 |
| smoother_server: simple_smoother.max_its | 1000 | 1000 |
| smoother_server: simple_smoother.do_refinement | true | true |
| behavior_server: costmap_topic | local_costmap/costmap_raw | local_costmap/costmap_raw |
| behavior_server: footprint_topic | local_costmap/published_footprint | local_costmap/published_footprint |
| behavior_server: cycle_frequency | 10.0 | 10.0 |
| behavior_server: behavior_plugins | [spin, backup, drive_on_heading, assisted_teleop, wait] | [spin, backup, drive_on_heading, assisted_teleop, wait] |
| behavior_server: spin.plugin | nav2_behaviors/Spin | nav2_behaviors/Spin |
| behavior_server: backup.plugin | nav2_behaviors/BackUp | nav2_behaviors/BackUp |
| behavior_server: drive_on_heading.plugin | nav2_behaviors/DriveOnHeading | nav2_behaviors/DriveOnHeading |
| behavior_server: wait.plugin | nav2_behaviors/Wait | nav2_behaviors/Wait |
| behavior_server: assisted_teleop.plugin | nav2_behaviors/AssistedTeleop | nav2_behaviors/AssistedTeleop |
| behavior_server: global_frame | odom | odom |
| behavior_server: robot_base_frame | base_footprint | base_link |
| behavior_server: transform_tolerance | 1.5 | 0.1 |
| behavior_server: simulate_ahead_time | 2.0 | 2.0 |
| behavior_server: max_rotational_vel | 0.1 | 1.0 |
| behavior_server: min_rotational_vel | 0.1 | 0.4 |
| behavior_server: rotational_acc_lim | 1.2 | 3.2 |
| waypoint_follower: loop_rate | 20 | 20 |
| waypoint_follower: stop_on_failure | false | false |
| waypoint_follower: waypoint_task_executor_plugin | wait_at_waypoint | wait_at_waypoint |
| waypoint_follower: wait_at_waypoint.plugin | nav2_waypoint_follower::WaitAtWaypoint | nav2_waypoint_follower::WaitAtWaypoint |
| waypoint_follower: wait_at_waypoint.enabled | true | true |
| waypoint_follower: wait_at_waypoint.waypoint_pause_duration | 200 | 200 |
| velocity_smoother: smoothing_frequency | 20.0 | 20.0 |
| velocity_smoother: scale_velocities | false | false |
| velocity_smoother: feedback | OPEN_LOOP | OPEN_LOOP |
| velocity_smoother: max_velocity | [0.05, 0.0, 0.3] | [0.26, 0.0, 1.0] |
| velocity_smoother: min_velocity | [0.0, 0.0, -0.3] | [-0.26, 0.0, -1.0] |
| velocity_smoother: max_accel | [0.05, 0.0, 0.3] | [2.5, 0.0, 3.2] |
| velocity_smoother: max_decel | [-0.05, 0.0, -0.3] | [-2.5, 0.0, -3.2] |
| velocity_smoother: odom_topic | odom | odom |
| velocity_smoother: odom_duration | 0.1 | 0.1 |
| velocity_smoother: deadband_velocity | [0.0, 0.0, 0.0] | [0.0, 0.0, 0.0] |
| velocity_smoother: velocity_timeout | 1.0 | 1.0 |
| map_saver: save_map_timeout | 5.0 | 5.0 |
| map_saver: free_thresh_default | 0.25 | 0.25 |
| map_saver: occupied_thresh_default | 0.65 | 0.65 |
| map_saver: map_subscribe_transient_local | true | true |

- **map_server: yaml_filename:** No effect: the launch file hands over the path of the map file after this one.
- **smoother_server: smoother_plugins, smoother_server: simple_smoother.plugin, smoother_server: simple_smoother.tolerance, smoother_server: simple_smoother.max_its, smoother_server: simple_smoother.do_refinement:** No effect on a goal: the behavior tree in use asks for no smoothing.
- **waypoint_follower: wait_at_waypoint.waypoint_pause_duration:** In milliseconds.
- **velocity_smoother: smoothing_frequency, velocity_smoother: scale_velocities, velocity_smoother: feedback, velocity_smoother: max_velocity, velocity_smoother: min_velocity, velocity_smoother: max_accel, velocity_smoother: max_decel, velocity_smoother: odom_topic, velocity_smoother: odom_duration, velocity_smoother: deadband_velocity, velocity_smoother: velocity_timeout:** No effect on this robot: the program runs, but nothing sends it velocities and nothing listens to it.
- **map_saver: save_map_timeout, map_saver: free_thresh_default, map_saver: occupied_thresh_default, map_saver: map_subscribe_transient_local:** No effect: nothing starts a node of this name.
<!-- END GENERATED -->
</details>

### The path follower TEB, used by default

The follower turns the path into velocities, so its settings decide how the robot walks. It walks ahead and turns, at up to 0.06 m/s and 0.2 rad/s; it does not walk sideways, because `max_vel_y` is 0 by default. It gives up a goal if it moved less than 0.1 m in 20 s. `nav2_controller_teb.yaml` holds the block `controller_server`. All that begins with `FollowPath` stands one level deeper, under that name. Two programs share it: the outer one (`RotationShimController`) turns the robot first, the inner one is TEB. The third column is here what a program uses when the file says nothing. The notes under the table name 20 settings without an effect, most of them because `enable_homotopy_class_planning` is false.

<details>
<summary>All 97 settings of the follower TEB (nav2_controller_teb.yaml)</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:follower-teb -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| odom_topic | /odom | odom |
| controller_frequency | 4.0 | 20.0 |
| transform_tolerance | 0.5 | none |
| progress_checker_plugin | progress_checker | progress_checker |
| progress_checker.plugin | nav2_controller::SimpleProgressChecker | nav2_controller::SimpleProgressChecker |
| progress_checker.required_movement_radius | 0.1 | 0.5 |
| progress_checker.movement_time_allowance | 20.0 | 10.0 |
| goal_checker_plugins | [goal_checker] | [goal_checker] |
| goal_checker.stateful | true | true |
| goal_checker.plugin | nav2_controller::SimpleGoalChecker | nav2_controller::SimpleGoalChecker |
| goal_checker.xy_goal_tolerance | 0.2 | 0.25 |
| goal_checker.yaw_goal_tolerance | 0.3 | 0.25 |
| controller_plugins | [FollowPath] | [FollowPath] |
| controller_plugin_types | [nav2_rotation_shim_controller::RotationShimController] | none |
| FollowPath.plugin | nav2_rotation_shim_controller::RotationShimController | dwb_core::DWBLocalPlanner |
| FollowPath.angular_dist_threshold | 0.5 | 0.785 |
| FollowPath.forward_sampling_distance | 0.3 | 0.5 |
| FollowPath.rotate_to_heading_angular_vel | 0.2 | 1.8 |
| FollowPath.max_angular_accel | 0.3 | 3.2 |
| FollowPath.simulate_ahead_time | 0.3 | 1.0 |
| FollowPath.primary_controller | teb_local_planner::TebLocalPlannerROS | none |
| FollowPath.teb_autosize | 1.0 | 1.0 |
| FollowPath.dt_ref | 0.8 | 0.3 |
| FollowPath.dt_hysteresis | 0.25 | 0.1 |
| FollowPath.max_samples | 30 | 500 |
| FollowPath.global_plan_overwrite_orientation | true | true |
| FollowPath.allow_init_with_backwards_motion | false | false |
| FollowPath.max_global_plan_lookahead_dist | 3.0 | 1 |
| FollowPath.global_plan_viapoint_sep | 0.3 | -1 |
| FollowPath.global_plan_prune_distance | 1.0 | 1 |
| FollowPath.exact_arc_length | false | false |
| FollowPath.feasibility_check_no_poses | 2 | 5 |
| FollowPath.publish_feedback | false | false |
| FollowPath.max_vel_x | 0.06 | 0.4 |
| FollowPath.max_vel_theta | 0.2 | 0.3 |
| FollowPath.acc_lim_x | 0.1 | 0.5 |
| FollowPath.acc_lim_theta | 0.3 | 0.5 |
| FollowPath.footprint_model.type | circular | point |
| FollowPath.footprint_model.radius | 0.01 | none |
| FollowPath.free_goal_vel | false | false |
| FollowPath.min_obstacle_dist | 0.26 | 0.5 |
| FollowPath.inflation_dist | 0.6 | 0.6 |
| FollowPath.include_costmap_obstacles | true | true |
| FollowPath.costmap_obstacles_behind_robot_dist | 1.0 | 1.5 |
| FollowPath.obstacle_poses_affected | 15 | 25 |
| FollowPath.dynamic_obstacle_inflation_dist | 0.6 | 0.6 |
| FollowPath.include_dynamic_obstacles | true | true |
| FollowPath.costmap_converter_plugin | costmap_converter::CostmapToPolygonsDBSMCCH | (empty) |
| FollowPath.costmap_converter_spin_thread | false | true |
| FollowPath.costmap_converter_rate | 5 | 5 |
| FollowPath.no_inner_iterations | 2 | 5 |
| FollowPath.no_outer_iterations | 1 | 4 |
| FollowPath.optimization_activate | true | true |
| FollowPath.optimization_verbose | false | false |
| FollowPath.penalty_epsilon | 0.1 | 0.05 |
| FollowPath.obstacle_cost_exponent | 4.0 | 1.0 |
| FollowPath.weight_max_vel_x | 0.5 | 2 |
| FollowPath.weight_max_vel_theta | 0.5 | 1 |
| FollowPath.weight_acc_lim_x | 0.5 | 1 |
| FollowPath.weight_acc_lim_theta | 10.5 | 1 |
| FollowPath.weight_kinematics_nh | 1000.0 | 1000 |
| FollowPath.weight_kinematics_forward_drive | 1000.0 | 1 |
| FollowPath.weight_kinematics_turning_radius | 1.0 | 1 |
| FollowPath.weight_optimaltime | 1.0 | 1 |
| FollowPath.weight_shortest_path | 0.0 | 0 |
| FollowPath.weight_obstacle | 50.0 | 50 |
| FollowPath.weight_inflation | 0.2 | 0.1 |
| FollowPath.weight_dynamic_obstacle | 10.0 | 50 |
| FollowPath.weight_dynamic_obstacle_inflation | 0.2 | 0.1 |
| FollowPath.weight_viapoint | 50.0 | 1 |
| FollowPath.weight_adapt_factor | 2.0 | 2.0 |
| FollowPath.enable_homotopy_class_planning | false | true |
| FollowPath.enable_multithreading | true | true |
| FollowPath.max_number_classes | 4 | 5 |
| FollowPath.selection_cost_hysteresis | 5.0 | 1.0 |
| FollowPath.selection_prefer_initial_plan | 1.0 | 0.95 |
| FollowPath.selection_obst_cost_scale | 1.0 | 100.0 |
| FollowPath.selection_alternative_time_cost | true | false |
| FollowPath.roadmap_graph_no_samples | 15 | 15 |
| FollowPath.roadmap_graph_area_width | 5.0 | 6 |
| FollowPath.roadmap_graph_area_length_scale | 1.0 | 1.0 |
| FollowPath.h_signature_prescaler | 0.5 | 1 |
| FollowPath.h_signature_threshold | 0.1 | 0.1 |
| FollowPath.obstacle_heading_threshold | 0.45 | 0.45 |
| FollowPath.switching_blocking_period | 0.0 | 0.0 |
| FollowPath.viapoints_all_candidates | true | true |
| FollowPath.delete_detours_backwards | true | true |
| FollowPath.max_ratio_detours_duration_best_duration | 3.0 | 3.0 |
| FollowPath.visualize_hc_graph | false | false |
| FollowPath.visualize_with_time_as_z_axis_scale | 0.0 | 0.0 |
| FollowPath.shrink_horizon_backup | true | true |
| FollowPath.shrink_horizon_min_duration | 10.0 | 10 |
| FollowPath.oscillation_recovery | true | true |
| FollowPath.oscillation_v_eps | 0.05 | 0.1 |
| FollowPath.oscillation_omega_eps | 0.1 | 0.1 |
| FollowPath.oscillation_recovery_min_duration | 10.0 | 10 |
| FollowPath.oscillation_filter_duration | 10.0 | 10 |

- **transform_tolerance, controller_plugin_types:** No effect: Nav2 1.1.14 does not read a setting of this name in this program.
- **FollowPath.teb_autosize:** Write it as 1.0. The program declares a floating-point number here, so the word true would be refused.
- **FollowPath.max_vel_x:** The file sets no limit for walking backward, so the program's own holds: 0.2 m/s. The strong weight_kinematics_forward_drive keeps it from being used much.
- **FollowPath.costmap_converter_plugin:** It turns the obstacles of the local map into shapes. As that map is empty on this robot, it has nothing to turn.
- **FollowPath.costmap_converter_rate:** No effect: this version of the program does not read it; it always uses 5.
- **FollowPath.enable_multithreading, FollowPath.max_number_classes, FollowPath.selection_cost_hysteresis, FollowPath.selection_prefer_initial_plan, FollowPath.selection_obst_cost_scale, FollowPath.selection_alternative_time_cost, FollowPath.roadmap_graph_area_width, FollowPath.roadmap_graph_area_length_scale, FollowPath.h_signature_prescaler, FollowPath.h_signature_threshold, FollowPath.obstacle_heading_threshold, FollowPath.switching_blocking_period, FollowPath.viapoints_all_candidates, FollowPath.delete_detours_backwards, FollowPath.max_ratio_detours_duration_best_duration, FollowPath.visualize_hc_graph:** No effect: enable_homotopy_class_planning is false.
- **FollowPath.roadmap_graph_no_samples:** No effect: the program reads roadmap_graph_samples instead.
<!-- END GENERATED -->
</details>

### The path follower DWB, with `use_teb:=false`

DWB is Nav2's own follower, the other choice. Its settings are close to the public sample. It walks only ahead, at up to 0.08 m/s, and sends 10 commands a second. `nav2_controller_dwb.yaml` holds the block `controller_server` too.

<details>
<summary>All 53 settings of the follower DWB (nav2_controller_dwb.yaml)</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:follower-dwb -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| controller_frequency | 10.0 | 20.0 |
| min_x_velocity_threshold | 0.001 | 0.001 |
| min_y_velocity_threshold | 0.0 | 0.5 |
| min_theta_velocity_threshold | 0.001 | 0.001 |
| failure_tolerance | 0.3 | 0.3 |
| progress_checker_plugin | progress_checker | progress_checker |
| goal_checker_plugins | [general_goal_checker] | [general_goal_checker] |
| controller_plugins | [FollowPath] | [FollowPath] |
| progress_checker.plugin | nav2_controller::SimpleProgressChecker | nav2_controller::SimpleProgressChecker |
| progress_checker.required_movement_radius | 0.3 | 0.5 |
| progress_checker.movement_time_allowance | 20.0 | 10.0 |
| general_goal_checker.stateful | true | true |
| general_goal_checker.plugin | nav2_controller::SimpleGoalChecker | nav2_controller::SimpleGoalChecker |
| general_goal_checker.xy_goal_tolerance | 0.15 | 0.25 |
| general_goal_checker.yaw_goal_tolerance | 0.25 | 0.25 |
| FollowPath.plugin | dwb_core::DWBLocalPlanner | dwb_core::DWBLocalPlanner |
| FollowPath.debug_trajectory_details | true | true |
| FollowPath.min_vel_x | 0.0 | 0.0 |
| FollowPath.min_vel_y | 0.0 | 0.0 |
| FollowPath.max_vel_x | 0.08 | 0.26 |
| FollowPath.max_vel_y | 0.0 | 0.0 |
| FollowPath.max_vel_theta | 0.25 | 1.0 |
| FollowPath.min_speed_xy | 0.0 | 0.0 |
| FollowPath.max_speed_xy | 0.8 | 0.26 |
| FollowPath.min_speed_theta | 0.0 | 0.0 |
| FollowPath.acc_lim_x | 2.5 | 2.5 |
| FollowPath.acc_lim_y | 0.0 | 0.0 |
| FollowPath.acc_lim_theta | 3.2 | 3.2 |
| FollowPath.decel_lim_x | -2.5 | -2.5 |
| FollowPath.decel_lim_y | 0.0 | 0.0 |
| FollowPath.decel_lim_theta | -3.2 | -3.2 |
| FollowPath.vx_samples | 20 | 20 |
| FollowPath.vy_samples | 5 | 5 |
| FollowPath.vtheta_samples | 20 | 20 |
| FollowPath.sim_time | 1.7 | 1.7 |
| FollowPath.linear_granularity | 0.05 | 0.05 |
| FollowPath.angular_granularity | 0.025 | 0.025 |
| FollowPath.transform_tolerance | 0.2 | 0.2 |
| FollowPath.xy_goal_tolerance | 0.15 | 0.25 |
| FollowPath.trans_stopped_velocity | 0.25 | 0.25 |
| FollowPath.short_circuit_trajectory_evaluation | true | true |
| FollowPath.stateful | true | true |
| FollowPath.critics | [RotateToGoal, Oscillation, BaseObstacle, GoalAlign, PathAlign, PathDist, GoalDist] | [RotateToGoal, Oscillation, BaseObstacle, GoalAlign, PathAlign, PathDist, GoalDist] |
| FollowPath.BaseObstacle.scale | 0.02 | 0.02 |
| FollowPath.PathAlign.scale | 32.0 | 32.0 |
| FollowPath.PathAlign.forward_point_distance | 0.1 | 0.1 |
| FollowPath.GoalAlign.scale | 24.0 | 24.0 |
| FollowPath.GoalAlign.forward_point_distance | 0.1 | 0.1 |
| FollowPath.PathDist.scale | 32.0 | 32.0 |
| FollowPath.GoalDist.scale | 24.0 | 24.0 |
| FollowPath.RotateToGoal.scale | 32.0 | 32.0 |
| FollowPath.RotateToGoal.slowing_factor | 5.0 | 5.0 |
| FollowPath.RotateToGoal.lookahead_time | -1.0 | -1.0 |

- **FollowPath.min_vel_x:** No walking backward while it follows a path.
- **FollowPath.max_vel_y:** No walking sideways.
<!-- END GENERATED -->
</details>

How this is known: the robot's three files; which settings have an effect from the source of Nav2 1.1.14 and of [teb_local_planner](../overview/references.md#tu-dortmund-teb-local-planner-source).

## RTAB-Map

The 3-D way needs no `slam.yaml` and no `/amcl`; the settings of RTAB-Map stand in its two launch files. Two things are easy to get wrong. RTAB-Map's own settings, those with a slash in the name, are texts even where they look like numbers; handed over as numbers or truth values they are refused. Write them in the launch file as Python texts, such as `'0.2'` and `'true'`. The launch system keeps such a text a text, and reads only the value of an argument, such as `qos`, as a number. And `Grid/Sensor` = `'true'` does not mean "use the lidar": it becomes 1, so the floor map comes from the depth pictures, up to 5 m, and not from the lidar. For mapping, 6 of the 28 settings have no effect. For navigation ten of them are missing and two are added: `Mem/IncrementalMemory` and `Mem/InitWMWithAllNodes`, which make the program use the stored map and add nothing to it. The third column is again the program's own default.

<details>
<summary>All settings of RTAB-Map for mapping (28) and for navigation (20)</summary>

For mapping, in `slam/launch/include/rtabmap.launch.py`:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:3-d-mapping -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| frame_id | base_footprint | base_link |
| use_sim_time | false | false |
| subscribe_rgbd | true | false |
| subscribe_scan | true | false |
| use_action_for_goal | true | false |
| qos_scan | 2 | 0 |
| qos_image | 2 | 0 |
| qos_imu | 2 | 0 |
| queue_size | 50 | 10 |
| Reg/Strategy | '1' | 0 |
| Reg/Force3DoF | 'true' | false |
| RGBD/NeighborLinkRefining | 'true' | false |
| Grid/RangeMin | '0.2' | 0.0 |
| Optimizer/GravitySigma | '0' | 0.3 |
| Vis/CorType | '0' | 0 |
| OdomF2M/MaxSize | '4000' | 2000 |
| Vis/MaxFeatures | '2000' | 1000 |
| Optimizer/Slam2D | 'true' | none |
| grid_size | '20' | none |
| Grid/Sensor | 'true' | 1 |
| RGBD/ProximityPathMaxNeighbors | '10' | 0 |
| proj_max_ground_height | '0.01' | none |
| proj_max_ground_angle | '10' | none |
| proj_min_cluster_size | '10' | none |
| rgbd_sync: approx_sync | true | true |
| rgbd_sync: approx_sync_max_interval | 0.01 | 0.0 |
| rgbd_sync: use_sim_time | false | false |
| rgbd_sync: qos | 2 | 0 |

- **use_action_for_goal:** Goals that RTAB-Map itself is given go to the Nav2 action navigate_to_pose.
- **qos_scan, qos_image, qos_imu, rgbd_sync: qos:** 2 means best effort; the launch argument qos sets it.
- **queue_size:** The program warns that the name is now sync_queue_size, and uses the value.
- **Reg/Strategy:** 1 joins two places by their lidar scans, 0 by their pictures.
- **Optimizer/GravitySigma:** It keeps the motion sensor out of the map.
- **OdomF2M/MaxSize:** No effect: it belongs to RTAB-Map's own odometry program, which is not started.
- **Optimizer/Slam2D, grid_size, proj_max_ground_height, proj_max_ground_angle, proj_min_cluster_size:** No effect in the installed version 0.22.1 (inferred): the name is from an older version, and the program no longer declares it.
- **Grid/Sensor:** The program reads the word true as 1, which means: make the floor map from the depth pictures and not from the lidar.
- **rgbd_sync: approx_sync_max_interval:** In seconds.
<!-- END GENERATED -->

For navigation, in `navigation/launch/include/rtabmap.launch.py`:

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=setting,value,sample_value where=group:3-d-navigation -->
| Setting | Value on the robot | In the public software |
|---|---|---|
| frame_id | base_footprint | base_link |
| use_sim_time | false | false |
| subscribe_rgbd | true | false |
| subscribe_scan | true | false |
| use_action_for_goal | true | false |
| qos_scan | 2 | 0 |
| qos_image | 2 | 0 |
| qos_imu | 2 | 0 |
| Reg/Strategy | '1' | 0 |
| Reg/Force3DoF | 'true' | false |
| RGBD/NeighborLinkRefining | 'True' | false |
| Grid/RangeMin | '0.2' | 0.0 |
| Optimizer/GravitySigma | '0' | 0.3 |
| Grid/Sensor | 'true' | 1 |
| Mem/IncrementalMemory | 'False' | true |
| Mem/InitWMWithAllNodes | 'True' | false |
| rgbd_sync: approx_sync | true | true |
| rgbd_sync: approx_sync_max_interval | 0.01 | 0.0 |
| rgbd_sync: use_sim_time | false | false |
| rgbd_sync: qos | 2 | 0 |

- **use_action_for_goal:** Goals that RTAB-Map itself is given go to the Nav2 action navigate_to_pose.
- **qos_scan, qos_image, qos_imu, rgbd_sync: qos:** 2 means best effort; the launch argument qos sets it.
- **Reg/Strategy:** 1 joins two places by their lidar scans, 0 by their pictures.
- **Optimizer/GravitySigma:** It keeps the motion sensor out of the map.
- **Grid/Sensor:** The program reads the word true as 1, which means: make the floor map from the depth pictures and not from the lidar.
- **Mem/IncrementalMemory:** It uses the stored map and adds nothing to it.
- **rgbd_sync: approx_sync_max_interval:** In seconds.
<!-- END GENERATED -->
</details>

How this is known: the robot's two files, the source of RTAB-Map and rtabmap_ros 0.22.1, and for the texts the source of [launch_ros](../overview/references.md#ros2-launch-ros-source).

## Maps and views

Two kinds of files are left to make, and both have [a page of their own](mapping-and-navigation-maps-and-views.md). A flat map is a gray picture and a small text file beside it, in `slam/maps`. Navigation needs one named `map_01` before it can start; that page gives [the form of both files](mapping-and-navigation-maps-and-views.md#maps), the four maps of the robot, a first map by hand and the program `map_save`. One trap: with the original's `free_thresh: 0.25` unknown places count as free floor, so write 0.19 into your own maps once navigation has worked with the original's value. A view shows a person the map and the robot in the program RViz. Eight view files belong to the two packages, and four launch files open one each. What every display shows, its class and its look, and what a click publishes, are under [views](mapping-and-navigation-maps-and-views.md#views).

## Giving a goal from a program

With files, settings and a map in place, a program can send the robot somewhere, and it needs no maker's code for this. Publish a `geometry_msgs/msg/PoseStamped` in the frame `map` on `/goal_pose`, or use the action `/navigate_to_pose` (`nav2_msgs/action/NavigateToPose`), a request that also reports progress and can be canceled. Navigation must be running, and the way must be free, because the robot walks at once. This asks for the point 1 m along the map's x axis (neither way was tried on the robot):

```sh
ros2 action send_goal /navigate_to_pose nav2_msgs/action/NavigateToPose "{pose: {header: {frame_id: map}, pose: {position: {x: 1.0, y: 0.0}, orientation: {w: 1.0}}}}"
```

Ctrl+C in that shell cancels the goal. After the goal, or after a cancel, [stop the robot](../api/walking.md#stop-the-robot), because Nav2 only sends zero.

The maker's language model examples go through a node of their own, `/navigation_controller`. If you want to run them, keep these names ([how that node works](large-model-programs-places-and-carrying.md)):

| Name | Type | Meaning |
|---|---|---|
| `/navigation_controller/set_pose` (service) | `interfaces/srv/SetPose2D` | goal: x and y in meters, roll, pitch and yaw in degrees, on the map; replies at once |
| `/nav_goal` (topic) | `geometry_msgs/msg/PoseStamped` | the same goal in the frame `map`; the node also takes one from a view |
| `/navigation_controller/reach_goal` (topic) | `std_msgs/msg/Bool` | `true` when the goal is reached; nothing is sent when it was given up, canceled after 600 s, or failed |
| `/navigation_controller/init_finish` (service) | `std_srvs/srv/Empty` | exists once Nav2 is ready |

How this is known: Hiwonder's code and Nav2's source; not tried.

## Several robots under names

All of this holds for one robot without a name of its own. The variables `HOST` and `MASTER` are meant to name the robot and its leader. With `HOST` other than `/` the original should not work, and `MASTER` alone changes nothing. In a rebuild keep the arguments `robot_name` and `master_name`, because other files hand them over, and let `robot.launch.py` stop with a clear error message if one of them is not `/`. Give each robot its own ROS domain number instead ([ROS 2 basics](../api/ros2-basics.md)).

The reason lies in the waits. Each file puts the name round its entries as a group, but the entries that wait 2, 5 or 10 s start after the group has ended, and the name has then gone. `MASTER` only makes the name of one frame, which is handed to `controller.launch.py` and not used there. What becomes of each part, and which texts the files make from a name, is in [two tables](mapping-and-navigation-tests.md#what-a-robots-name-does-in-the-original).

How this is known: worked out from Hiwonder's launch files and the rules of [launch](../overview/references.md#ros2-launch-source) and [launch_ros](../overview/references.md#ros2-launch-ros-source).

## Check your copy

The tests stand on [a page of their own](mapping-and-navigation-tests.md#check-your-copy), in the order in which you can do them: with files alone, on the robot on a support, and on the floor. That page also has the list of repairs, so that you know in which points a repaired copy differs from the original on purpose.

## What a rebuild should not copy, and what it must

An exact copy also has the original's faults. The four below are read from the files, not seen. The worst for the user is that the legs go on stepping at the goal.

<!-- BEGIN GENERATED problems page=rebuild/mapping-and-navigation-setup.md -->
### Mapping takes only scans that are as long as its first one

- **Affects:** `slam_toolbox`, 2-D mapping
- **What you see:** The terminal of the mapping program prints again and again how many range readings a scan contains and how many it expected. The map grows slowly or in jumps, and one start of the program is much worse than the next.
- **Why:** The lidar's scans have 501 to 506 readings, a little different from turn to turn. slam_toolbox 2.6.8 fixes the number at its first scan and drops every scan with another number. In the recorded walks that keeps 61 of 100 scans if the first had 504 readings, 22 if it had 503, 15 if it had 505, and almost none if it had 501, 502 or 506.
- **What to do:** Start mapping again when that line is printed for most scans. In a rebuild, bring every scan to one fixed number of readings before it reaches the program.
- **Known by:** inferred
- **Evidence:** pending: recordings of 2026-12-28, the topic /scan of three walks; [slam-toolbox-source](../overview/references.md#slam-toolbox-source) lib/karto_sdk/src/Karto.cpp, Validate; [slam-toolbox-source](../overview/references.md#slam-toolbox-source) src/laser_utils.cpp, makeLaser

### Two programs answer the button Save Map

- **Affects:** the desktop icon SLAM, service `/slam_toolbox/save_map`
- **What you see:** A map saved with the button of the view lies under the name `map_01` in `slam/maps`, and possibly a second time under the typed name in the folder in which the mapping program was started.
- **Why:** Both `slam_toolbox` and the maker's `map_save` offer the service. The launch file prepares another name for the first of them when `enable_save` is false, but does not hand it over.
- **What to do:** Save the map with the command in the applications page instead of the button.
- **Known by:** inferred
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/slam/launch/include/slam_base.launch.py; [maker-code](../overview/references.md#maker-code) src/slam/slam/map_save.py; [slam-toolbox-source](../overview/references.md#slam-toolbox-source) src/map_saver.cpp

### After a goal the legs probably go on stepping

- **Affects:** navigation
- **What you see:** The robot has reached its goal, or the goal was canceled, and it still lifts its feet on the spot.
- **Why:** Nav2 ends every goal with a velocity of zero, and the walking program treats zero as a command to step on the spot. Nothing in the maker's navigation files sends the stop.
- **What to do:** After every goal, cancel or end of navigation send a `Traveling` message with `gait` 0.
- **Known by:** inferred
- **Evidence:** [nav2-source](../overview/references.md#nav2-source) nav2_controller/src/controller_server.cpp, publishZeroVelocity; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function cmd_vel; [maker-code](../overview/references.md#maker-code) src/navigation/launch/include/navigation_base.launch.py

### Mapping and navigation do not work under a robot's name

- **Affects:** `HOST` in `.typerc` other than `/`
- **What you see:** With `HOST` set to a name such as `robot_1`, navigation never starts, and mapping cannot place its scans.
- **Why:** The launch files join the names wrongly: the camera programs get the name twice, the programs that start after a wait get none, the process for Nav2 is looked for under a name that lacks a slash, the settings files hold fixed names, and the lidar's frame never gets the name.
- **What to do:** Leave both at `/`, and give each robot its own ROS domain number instead.
- **Known by:** inferred
- **Evidence:** [ros2-launch-source](../overview/references.md#ros2-launch-source) launch/launch/actions/group_action.py; [maker-code](../overview/references.md#maker-code) src/slam/launch/slam.launch.py; [maker-code](../overview/references.md#maker-code) src/slam/launch/include/robot.launch.py; [maker-code](../overview/references.md#maker-code) src/navigation/launch/include/navigation_base.launch.py, container_name_full; [ros2-launch-ros-source](../overview/references.md#ros2-launch-ros-source) launch_ros/launch_ros/actions/push_ros_namespace.py
<!-- END GENERATED -->

### What else to leave out, and what to keep

Also leave out `rtabmapviz.launch.py` and the misplaced `scan` block. Settings marked as without effect may go too, because a copy works the same without them. But the published sums count them, so keep them if you want to compare. Do copy the following, because other parts rely on it:

- the package, file and argument names, because the examples that carry objects, `vllm_track` and `vllm_navigation` include these files;
- the folder `slam/maps` with the names `map_01` and `map_03`, and the frames `map`, `odom` and `base_footprint`;
- the direct way from Nav2 to `/controller/cmd_vel`, and the turned signs together with the lidar driver;
- the low speeds, which suit a robot that takes one step in a second.

The original also lacks a program that stops the legs when a goal ends. This spec has a [design for one](mapping-and-navigation-tests.md#add-a-stop-after-each-goal).

### Where the maker's public copy differs

If you start from the maker's public code, you get other values in 46 settings. It runs the same programs with finer maps and higher rates, which suits a faster computer. For the Jetson Nano, the robot's computer, take the robot's values. The public `slam.yaml` also sets `num_threads: 6`, which slam_toolbox 2.6.8 does not read. How this is known: Hiwonder's public code, held against the robot's files.

<details>
<summary>The 46 settings that differ between the robot and the public copy</summary>

<!-- BEGIN GENERATED table file=data/api/mapping-and-navigation-settings.yaml columns=group,setting,value,public_value where=differs_from_public:yes notes=no -->
| Group | Setting | Value on the robot | In Hiwonder's public copy |
|---|---|---|---|
| slam-toolbox | ceres_loss_function | None | HuberLoss |
| slam-toolbox | scan_buffer_size | 100 | 20 |
| slam-toolbox | link_match_minimum_response_fine | 0.1 | 1.0 |
| place-finder | max_particles | 500 | 2000 |
| place-finder | min_particles | 100 | 500 |
| place-finder | transform_tolerance | 0.5 | 1.0 |
| place-finder | update_min_a | 0.1 | 0.05 |
| goal-manager | default_server_timeout | 20 | 200 |
| local-map | update_frequency | 1.0 | 5.0 |
| local-map | publish_frequency | 1.0 | 2.0 |
| local-map | resolution | 0.2 | 0.05 |
| local-map | transform_tolerance | 0.5 | not set |
| local-map | plugins | [obstacle_layer, inflation_layer] | [voxel_layer, inflation_layer] |
| local-map | obstacle_layer.plugin | nav2_costmap_2d::ObstacleLayer | not set |
| local-map | obstacle_layer.enabled | true | not set |
| local-map | obstacle_layer.observation_sources | scan | not set |
| local-map | scan.topic | /scan | not set |
| local-map | scan.data_type | LaserScan | not set |
| local-map | inflation_layer.inflation_radius | 0.2 | 0.15 |
| global-map | update_frequency | 0.5 | 1.0 |
| global-map | resolution | 0.1 | 0.05 |
| global-map | transform_tolerance | 0.5 | not set |
| global-map | inflation_layer.inflation_radius | 0.3 | 0.15 |
| servers | planner_server: expected_planner_frequency | 1.0 | 2.0 |
| servers | behavior_server: transform_tolerance | 1.5 | 0.1 |
| servers | behavior_server: rotational_acc_lim | 1.2 | 0.5 |
| servers | velocity_smoother: max_velocity | [0.05, 0.0, 0.3] | [0.05, 0.0, 0.2] |
| servers | velocity_smoother: min_velocity | [0.0, 0.0, -0.3] | [0.0, 0.0, -0.2] |
| follower-teb | controller_frequency | 4.0 | 10.0 |
| follower-teb | transform_tolerance | 0.5 | not set |
| follower-teb | goal_checker.xy_goal_tolerance | 0.2 | 0.15 |
| follower-teb | goal_checker.yaw_goal_tolerance | 0.3 | 0.25 |
| follower-teb | FollowPath.angular_dist_threshold | 0.5 | 0.78 |
| follower-teb | FollowPath.dt_ref | 0.8 | 0.7 |
| follower-teb | FollowPath.max_samples | 30 | 50 |
| follower-teb | FollowPath.max_global_plan_lookahead_dist | 3.0 | 2.0 |
| follower-teb | FollowPath.feasibility_check_no_poses | 2 | 5 |
| follower-teb | FollowPath.costmap_converter_spin_thread | false | true |
| follower-teb | FollowPath.no_inner_iterations | 2 | 3 |
| follower-teb | FollowPath.no_outer_iterations | 1 | 2 |
| follower-teb | FollowPath.oscillation_v_eps | 0.05 | 0.1 |
| follower-dwb | general_goal_checker.xy_goal_tolerance | 0.15 | 0.05 |
| follower-dwb | general_goal_checker.yaw_goal_tolerance | 0.25 | 0.1 |
| follower-dwb | FollowPath.max_vel_x | 0.08 | 0.05 |
| follower-dwb | FollowPath.sim_time | 1.7 | 10.0 |
| 3-d-mapping | rgbd_sync: approx_sync_max_interval | 0.01 | 0.008 |
<!-- END GENERATED -->
</details>

**Next:** [maps and views](mapping-and-navigation-maps-and-views.md), the files that are still missing; navigation cannot start without a map. The two desktop starters are on [helper scripts](helper-scripts.md).

## Open questions

None of this was seen running, so a rebuild can match the files but not yet the behavior.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How a goal becomes steps:** with the robot on a stand start `navigation.launch.py map:=map_01`, save `ros2 node list`, `ros2 topic list -t` and `ros2 param dump` of each node, and enter what differs from this page.
- TODO(robot-on): **Settings of slam_toolbox:** start mapping, walk 2 m, and count the lines "LaserRangeScan contains" in its terminal beside the scans on `/scan`. It settles how many scans mapping loses.
- TODO(robot-on): **Settings of Nav2:** with navigation running and the robot standing, run `ros2 topic info /local_costmap/scan -v` and `ros2 param get /local_costmap/local_costmap obstacle_layer.scan.topic`. Expected are no publisher and `scan`.
- TODO(robot-on): **Movement from the lidar and the position filter:** on the floor with 1 m free, walk 5 counted steps ahead and then turn by hand, and save `/odom_rf2o` and `/odom`. It settles the signs and how far the distance is right.
- TODO(robot-on): **How a goal becomes steps:** only after `gait` 0 has stopped a walk on the stand: on the floor with 2 m free, away from edges, somebody beside the robot, send a goal 0.5 m ahead and watch whether the legs go on stepping when it is reached; then send `gait` 0.
- TODO(robot-on): **RTAB-Map:** with the robot on a stand and a copy made of the old map, which the start deletes, start `rtabmap_slam.launch.py` and save its first 200 lines. They say which settings it took and from what it makes the floor map.
- TODO(robot-on): **Movement from the lidar and the position filter:** let the lidar odometry run for a minute and note whether its first scan had more readings than later ones and what `/odom_rf2o` does then.
- TODO(robot-on): **The robot's parts: `robot.launch.py`:** on a stand, watch in which stance the legs end after the start, `DEFAULT_POSE_M` or that of the stored pose. Use `rtabmap_slam.launch.py`, where the two differ most: servo 9 near 410 or near 395.
- TODO(robot-on): **Who starts it with what:** with the robot on a stand, because the start moves legs and arm, start `navigation.launch.py` and note how many seconds pass until its terminal says that the managed nodes are active, and how often the line about a missing transform comes before.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>26 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/slam/launch/include/robot.launch.py
  - src/slam/launch/include/slam_base.launch.py
  - src/slam/launch/rtabmap_slam.launch.py
  - src/slam/launch/rviz_rtabmap.launch.py
  - src/slam/launch/rviz_slam.launch.py
  - src/slam/launch/slam.launch.py
  - src/navigation/launch/include/bringup.launch.py
  - src/navigation/launch/include/localization.launch.py
  - src/navigation/launch/include/navigation_base.launch.py
  - src/navigation/launch/include/navigation_base.launch.py the remapping of cmd_vel
  - src/navigation/launch/include/rtabmap.launch.py
  - src/navigation/launch/navigation.launch.py
  - src/navigation/launch/rtabmap_navigation.launch.py
  - src/navigation/launch/rtabmapviz.launch.py
  - src/navigation/launch/rviz_navigation.launch.py
  - src/navigation/launch/rviz_rtabmap_navigation.launch.py
  - src/driver/controller/launch/rf2o_laser_odometry.launch.py
  - src/slam/slam/map_save.py
  - src/navigation/launch/include/navigation_base.launch.py, container_name_full

  </details>

- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](../overview/references.md#ros2-launch-source)): launch/launch/actions/group_action.py
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](../overview/references.md#ros2-launch-ros-source)): launch_ros/launch_ros/actions/push_ros_namespace.py
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
  - lib/karto_sdk/src/Karto.cpp, Validate
  - src/laser_utils.cpp, makeLaser
  - src/map_saver.cpp
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))
  - nav2_bt_navigator/src/bt_navigator.cpp, the default list
  - nav2_controller/src/controller_server.cpp, publishZeroVelocity
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([details](../overview/references.md#introlab-rtabmap-ros-source))
- [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([details](../overview/references.md#tu-dortmund-teb-local-planner-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source)): src/CLaserOdometry2DNode.cpp

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
