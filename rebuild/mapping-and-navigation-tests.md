<!--
title: "Mapping and navigation: repairs and tests"
description: "What a copy of the mapping and navigation files repairs, and how to test it -- the list of repairs, two small programs that the original lacks, and tests with expected results."
part: rebuild
status: draft
order: 67
group: The robot programs
-->
# Mapping and navigation: repairs and tests

A copy of the packages `slam` and `navigation` can follow the original in everything, or it can leave out the original's faults. This page draws the line between the two and says how to check either copy. The first list of repairs is safe, because no other program of the robot notices it. The second list changes how the robot draws its map or moves its legs. Take that list one repair at a time, because nobody has tried it on a robot.

This page rests on the maker's files, on the source of the public programs, and on runs of the start files in a stand-in for the launch system on a PC. Nothing was run on the robot. Read first: [mapping and navigation set-up](mapping-and-navigation-setup.md), which holds the files and settings that are repaired and tested here.

The drawing shows where the two added programs stand. `scan_resample` serves only two readers, and `stop_after_goal` speaks only when a goal has ended.

```mermaid
flowchart LR
  L["lidar and its filter"] -->|"/scan"| R["scan_resample<br/>(added)"]
  R -->|"/scan_fixed"| S["/slam_toolbox"]
  R -->|"/scan_fixed"| O["/rf2o_laser_odometry"]
  L -->|"/scan"| N["Nav2: /amcl and<br/>both obstacle maps"]
  N -->|"state of the goal"| G["stop_after_goal<br/>(added)"]
  N -->|"velocity"| W["walking program<br/>/controller"]
  G -->|"stop"| W
```

## How to choose what to repair

Make the exact copy first and compare its settings files with the [published sums](settings-and-calibration-tests.md#files-written-by-a-person), because a sum can only find a slip in a file that has not been changed yet. Then make the repairs of the first list. The result starts the same programs with the same names at the same times as the original, and this is the copy that the rest of this spec has in mind.

Go on to the second list when that copy maps and walks. After each repair do the tests that belong to it. If the robot then behaves worse, you know which change did it, and you can take it back.

### Repairs that no other program notices

These twelve change nothing in normal use. Each one closes a trap that opens when somebody gives an argument, saves a map or opens a view:

| In the original | In the copy | Told in full |
|---|---|---|
| `robot.launch.py` has `sim` = `true` as its default | `false` | [the robot's parts](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy) |
| the list of new names for slam_toolbox is made and not handed over | hand it over | [2-D mapping](mapping-and-navigation-setup.md#2-d-mapping-slamlaunchpy-and-slam_baselaunchpy) |
| `navigation.launch.py` hands no `rtabmap` to `bringup.launch.py` | hand over `false` | [an argument that leaks](mapping-and-navigation-setup.md#an-argument-that-leaks) |
| the shared process is looked for under a name without a slash | join the names with one slash, and start the process under the same name space | [navigation](mapping-and-navigation-setup.md#navigation-bringuplaunchpy-and-its-two-parts) |
| with `need_compile` = `True` maps come from the installed folder | always from the source folder, where `map_save` writes | [the two packages](mapping-and-navigation-setup.md#the-two-packages) |
| the default of `map` in `bringup.launch.py` is a file that does not exist | `map_01.yaml` in the source folder `slam/maps` | [navigation](mapping-and-navigation-setup.md#navigation-bringuplaunchpy-and-its-two-parts) |
| the three files of Nav2 cannot be started alone, because they read arguments too early | give the default at the reading as well | [how the files read their arguments](mapping-and-navigation-setup.md#how-the-files-read-their-arguments) |
| a robot's name other than `/` leads to a start that hangs | stop with a clear error | [several robots](mapping-and-navigation-setup.md#several-robots-under-names) |
| `map_save` answers 0 after a failure | 0 or 255 | [the program map_save](mapping-and-navigation-maps-and-views.md#the-program-map_save) |
| views ask for `/map` and the robot model as volatile | transient local | [delivery settings](mapping-and-navigation-maps-and-views.md#delivery-settings) |
| `package.xml` names no dependencies | name them | [the two packages](mapping-and-navigation-setup.md#the-two-packages) |
| `rtabmapviz.launch.py`, and settings blocks that hold only `use_sim_time` | leave them out | [the two packages](mapping-and-navigation-setup.md#the-two-packages) |

### Repairs that change how the robot maps or walks

These four change what the robot does, so they are worth the most and need the most care (none was tried on the robot):

| In the original | In the copy | What changes |
|---|---|---|
| `free_thresh: 0.25` in a saved map | [0.19](mapping-and-navigation-maps-and-views.md#what-the-two-files-hold) | paths no longer lead through places that the lidar never saw |
| the block `scan` of the local map stands one level too high | [inside `obstacle_layer`, with nine entries](mapping-and-navigation-setup.md#the-two-obstacle-maps) | the follower steers around things that are not on the stored map |
| scans of changing length | [`scan_resample`](#the-program-that-gives-every-scan-the-same-length) | mapping uses all scans, not only those as long as the first |
| nothing stops the legs at the goal | [`stop_after_goal`](#add-a-stop-after-each-goal) | the robot stands still after a goal |

How this is known: Hiwonder's code; the effects from the source of the public programs.

## The program that gives every scan the same length

[Mapping loses many scans](mapping-and-navigation-setup.md#scans-of-changing-length), because they do not all have the same number of readings. The cure is to bring all scans to one length before the two programs that suffer from it read them. The original has no such program. This is this spec's own design, not tried on the robot. Make it a program `scan_resample` of the package `slam`, with the node name `scan_resample`, and let `robot.launch.py` start it at once.

1. It reads `/scan` and publishes `/scan_fixed`, both `sensor_msgs/msg/LaserScan`, reliable, last 5. `/scan` stays as it is for all other programs.
2. It always gives N = 504 readings, the most frequent number on the examined robot. With n readings in the scan, new reading i is the old reading number `floor(i * (n - 1) / (N - 1) + 0.5)`, both counted from 0. It takes the nearest reading and never a mean, because a mean of two walls is a wall that does not exist. NaN and infinity are copied as they are. A scan with fewer than 2 readings is dropped.
3. `intensities` are treated like the readings if there are as many of them. In every other case, also if the list is empty, the new list is empty.
4. `angle_increment` becomes `(angle_max - angle_min) / (N - 1)` and `time_increment` becomes `scan_time / (N - 1)`. The header, both end angles, `scan_time` and both range limits stay.

Two programs read `/scan_fixed`. The lidar odometry gets it from `robot.launch.py`, which hands `scan` = `/scan_fixed` to its launch file. slam_toolbox gets it from `slam_base.launch.py`, which puts `scan_topic` = `/scan_fixed` among the names that it [replaces at the start](mapping-and-navigation-setup.md#2-d-mapping-slamlaunchpy-and-slam_baselaunchpy). So `slam.yaml` itself stays as it is and keeps its published sum.

`/amcl`, both obstacle maps and RTAB-Map stay on `/scan` on purpose. `/amcl` takes the number of readings from each scan anew, and the obstacle maps and RTAB-Map turn each scan into points by itself, so a changing length does not harm them.

How this is known: the design is this spec's own; how the readers treat a scan is from the source of [Nav2](../overview/references.md#nav2-source) 1.1.14 (for `/amcl` read, for the rest inferred).

## Add a stop after each goal

The second added program ends the [stepping on the spot](mapping-and-navigation-setup.md#after-a-goal-the-legs-probably-go-on-stepping) that Nav2's last velocity of zero sets off. This design is this spec's own too and was not tried. Make a program and node `stop_after_goal` in the package `navigation`, started by `navigation_base.launch.py`. On `/controller/traveling` and `/controller/cmd_vel` (`geometry_msgs/msg/Twist`) it uses the usual delivery, reliable and volatile, and keeps the last 10 messages. The package then [needs four more dependencies](mapping-and-navigation-setup.md#the-two-packages).

1. It reads `/navigate_to_pose/_action/status` and `/navigate_through_poses/_action/status` (`action_msgs/msg/GoalStatusArray`, reliable, transient local, last 1). A goal runs while its status is 1, 2 or 3 (accepted, executing, canceling).
2. When the last running goal of both has ended, for whatever reason, it waits 0.5 s, so that Nav2's own last velocity of zero comes first. That is also longer than the 0.2 s between two waypoints.
3. It gives the stop up if within the wait a goal runs again, a message arrives on `/controller/traveling`, or a velocity other than zero arrives on `/controller/cmd_vel`. Another program, such as a picking example, then has the legs.
4. Otherwise it sends one `kinematics_msgs/msg/Traveling` on `/controller/traveling` with `gait` 0, `time` 1.0 and all else 0.

It does not help if Nav2 itself dies, because then no status comes. The [stop by hand](../api/walking.md#stop-the-robot) stays necessary.

How this is known: the design is this spec's own; the behavior that it answers is from the source of Nav2 and Hiwonder's code.

## What a robot's name does in the original

One repair of the first list stops the start if the robot has a name other than `/`. This section shows what it replaces, for a reader who wants the names to work or needs an exact copy. The cause is on [several robots under names](mapping-and-navigation-setup.md#several-robots-under-names). With `HOST` = `robot_1` the parts end up as follows (inferred):

| Part | What it gets | What it should have |
|---|---|---|
| Camera programs, started at once | the name twice, `/robot_1/robot_1/...`, because two files add it | `/robot_1/...` |
| Lidar odometry, started at once | `/robot_1/rf2o_laser_odometry`, but the topics `/scan`, `/odom_rf2o` and frames without the name | all with the name |
| Everything that starts after 2 s | no name, as `/controller` and `/ekf_filter_node` | `/robot_1/...` |
| slam_toolbox | `/slam_toolbox`, frames `robot_1/map`, `robot_1/odom`, `robot_1/base_footprint`, scans from `/scan` | `/robot_1/slam_toolbox`, `/robot_1/scan` |
| Scans | topic `/robot_1/scan`, where nobody listens; the frame stays `lidar_frame` | `robot_1/lidar_frame` |
| Nav2's process | runs as `/nav2_container`, but is looked for as `robot_1nav2_container`; the start waits for ever | `/robot_1/nav2_container` |
| Nav2's settings | fixed `/scan`, `/odom`, `map` | names with the prefix |
| Velocities | gamepad `/robot_1/controller/cmd_vel`, walking program and Nav2 `/controller/cmd_vel` | `/robot_1/controller/cmd_vel` |

The next table holds the texts behind this. Here `N` stands for a `robot_name` and `M` for a `master_name` other than `/`:

| File | Texts that it hands on |
|---|---|
| `robot.launch.py`, names | `namespace` = `N`, `use_namespace` = `true`, `frame_prefix` and `tf_prefix` = `N/` |
| `robot.launch.py`, frames | `N/odom`, `N/base_footprint`, `N/imu_link`, `N/lidar_frame`; `map_frame` = `N/map` if both names are equal, else `M/map`, which is `//map` for the leader `/` |
| `robot.launch.py`, topics | `/N/scan`, `/N/scan_raw`, `/N/controller/cmd_vel`; only the lidar odometry gets `scan_raw` = `/scan` |
| `slam.launch.py` | `map_frame` = `N/map`, `odom_frame` = `N/odom`, `base_frame` = `N/base_footprint`; `scan_topic` = `N//scan`, a slip that does no harm, because nothing reads it |
| `navigation.launch.py`, `rtabmap_navigation.launch.py` | `namespace` = `N`, `use_namespace` = `true` |

How this is known: worked out from Hiwonder's launch files and the rules of [launch](../overview/references.md#ros2-launch-source) and [launch_ros](../overview/references.md#ros2-launch-ros-source); not tried.

## Check your copy

These tests tell a wrong copy from a good one: first the files and the start on paper, then the programs and their names, then single settings, then what the robot does. The expected results come from the files and the sources named above; nobody has run them on the original.

### Without a robot

For these you need only your files. The start files can be run in a stand-in for the launch system, a small program of your own that writes down what would be started and when. Let it follow the rules on [how arguments travel](launch-tree.md#how-arguments-travel).

| Test | Expected |
|---|---|
| The sums of the four settings files, before any repair | those in [settings and calibration: tests](settings-and-calibration-tests.md#files-written-by-a-person) |
| The sum of `nav2_params.yaml` with the local map repaired | 152 values, `3c9490e8a79df672` |
| How often `use_sim_time: false` stands in each file, because the sums leave this key out | `nav2_params.yaml` 10 times, in every block but `waypoint_follower` (the original 19 times, with its nine empty blocks); each follower file once (the original twice); `ekf.yaml` once; `slam.yaml` not at all |
| `slam.launch.py slam_method:=other` | an error, and nothing starts, not even the camera |
| `slam.launch.py` with `HOST` or `MASTER` not set, also with `robot_name:=/ master_name:=/` | an error in the original. A copy that starts all the same is no worse |
| `bringup.launch.py` of `navigation` started alone, without arguments | original: an error, because `use_namespace` does not exist. Repaired copy: the shared process and eleven programs |
| What `bringup.launch.py` hands on | `localization.launch.py`: `namespace`, `map`, `params_file`, `use_sim_time`, `use_namespace`, `autostart`. `navigation_base.launch.py`: the same without `map`, and `use_teb` |
| Changed names of the two lifecycle managers | none |
| `slam.launch.py`, order of the start | at once depth camera, lidar odometry; after 2 s `controller`, `lidar`, `joystick_control`, `init_pose`; after 5 s `slam_toolbox` |
| `slam.launch.py use_depth_camera:=True` and `use_joy:=0` | no lidar; no gamepad program |
| `navigation.launch.py use_teb:=True`, with a capital T | the DWB file, because only `true` chooses TEB |
| `navigation.launch.py action_name:=init_horizontal` | `init_pose.launch.py` gets `init_horizontal` |
| `navigation.launch.py rtabmap_name:=true` | original: no `/map_server`, `/amcl` and their manager. Repaired copy: all eleven programs |
| The name of the process to which `navigation_base.launch.py` loads for `namespace` `/`, empty and `/robot_1` | `/nav2_container`, `/nav2_container`, `/robot_1/nav2_container` in a repaired copy; never two slashes |
| `scan_resample` with 503 readings and 10 values in `intensities` | 504 readings, `intensities` empty |
| `scan_resample` with scans of 501, 504 and 506 readings in which each reading is its own number | 504 readings each; numbers 0, 126, 252, 378 and 503 of them are 0, 125, 250, 376, 500; then 0, 126, 252, 378, 503; then 0, 127, 253, 380, 505 |
| `stop_after_goal`: publish the status 2 and then 4 | one stop 0.5 s after the 4, and none if a velocity of 0.05 m/s comes 0.2 s after the 4 |

### On the robot, standing on a support

The start moves legs and arm, so put the robot on a stand with the feet clear, the arm free to move and hands off. Then [stop the robot's own programs](../software/operations.md#stop-the-robots-programs), because each launch file starts its own. Give no goal here, and have a hand near the power switch.

| Test | Expected |
|---|---|
| `slam.launch.py` runs; `ros2 node list` | besides the board, servo, arm, walking, sensor, camera and lidar programs: `/slam_toolbox`, `/rf2o_laser_odometry`, `/ekf_filter_node`, `/joystick_control`, `/init_pose`; none of the app programs |
| `navigation.launch.py` runs, after 20 s | the same without `/slam_toolbox`, and these 14: `/nav2_container`, `/map_server`, `/amcl`, `/lifecycle_manager_localization`, the eight of the [table](mapping-and-navigation-setup.md#navigation-bringuplaunchpy-and-its-two-parts), `/local_costmap/local_costmap`, `/global_costmap/global_costmap` |
| the same lists in a copy with the two added programs | also `/scan_resample` in both, and `/stop_after_goal` in the second |
| the same list, helper nodes that the public programs make themselves (read in their source) | `/bt_navigator_navigate_to_pose_rclcpp_node`, `/bt_navigator_navigate_through_poses_rclcpp_node`, four more `/transform_listener_impl_<number>`, one `/launch_ros_<number>`, and with TEB a second `/nav2_container`, which is its obstacle converter. Do not count these as errors |
| `ros2 lifecycle get /controller_server`, and the other programs that a manager switches on | `active [3]` |
| `robot.launch.py` included without `sim`; `ros2 param get /ekf_filter_node use_sim_time` | False, and `/odom` is published |
| `ros2 param get /slam_toolbox minimum_travel_distance` | 0.03 |
| `ros2 param get /amcl max_particles` | 500 |
| `ros2 param get /controller_server FollowPath.max_vel_x` | 0.06; with `use_teb:=false` 0.08 |
| `ros2 param get /local_costmap/local_costmap resolution` | 0.2. If it says 0.1, the process did not get `nav2_params.yaml` |
| `rtabmap_slam.launch.py` runs; `ros2 param get /rtabmap Reg/Strategy` and `ros2 param get /rtabmap qos_scan` | the first a string, 1; the second an integer, 2 |
| `ros2 topic info /controller/cmd_vel -v` during navigation | publishers `/controller_server`, `/behavior_server` (several times) and the gamepad program; not `/velocity_smoother` |
| `ros2 topic info /local_costmap/scan` | original: 0 publishers, 1 subscriber. Repaired copy: the topic does not exist |
| Repaired copy, robot standing, a box 0.5 m ahead; look at `/local_costmap/costmap` | cells of value 100 at the box within 2 s. The original should show none |
| `ros2 run tf2_ros tf2_echo map base_footprint`, right after the start of navigation | 0, 0 and no turn, until the scans correct it |
| Feed `/odom_rf2o` with turning 0.2 rad/s and forward 0 | `/odom` turns to the left |
| `rtabmap_slam.launch.py` started, then ended with Ctrl+C | `/home/ubuntu/.ros/rtabmap.db` is new. The old map is gone, so keep a copy of it first |

### On the floor

Do these last, with 1 m free on all sides, somebody beside the robot and the [stop](../api/walking.md#stop-the-robot) typed ready in a second shell, after it has worked on the stand.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

| Test | Expected |
|---|---|
| A counted walk of 5 steps ahead while `/odom_rf2o` is watched | `twist.twist.linear.x` above 0 and `pose.pose.position.x` rising. If both fall, the signs are wrong |
| Mapping started on a scan of 504 readings; ten scans later, scans with 503, 504, 505 and 504 readings, the robot 0.05 m further at each | slam_toolbox uses the second and the fourth; for the others it prints that they contain 503 and 505 readings and that it expected 504. A copy that brings all scans to one length uses all four |

How this is known: worked out from the files and sources, not run on the original. The rows on the start files were run in a stand-in on a PC with the original's files and with a copy made from this spec.

**Next:** [maps and views](mapping-and-navigation-maps-and-views.md), which has the tests of the maps, of `map_save` and of the views.

## Open questions

All expected results are worked out and none is measured. The readings that would settle them on the original are listed on [mapping and navigation set-up](mapping-and-navigation-setup.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **On the robot, standing on a support:** run the rows of this table on the original and enter what differs.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](../overview/references.md#ros2-launch-source))
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](../overview/references.md#ros2-launch-ros-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
