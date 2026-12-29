<!--
title: ROS 2 launch files
description: "The launch files of the maker's workspace -- which one to start for a job, what each starts, its arguments and environment variables, and which are used at every start of the robot."
part: api
status: draft
order: 21
group: ROS 2 reference
-->
# ROS 2 launch files

A launch file starts a set of the robot's programs with one command and gives each its name and settings. At power-on
`bringup.launch.py` starts all of the robot's normal programs. For a further job you start another file by hand. Four to know:
`slam.launch.py` makes a map, `navigation.launch.py` walks on it, `teleop_key_control.launch.py` lets you drive with the keyboard, and
`lidar_view.launch.py` shows what the lidar, the scanner that measures distances, sees. Remember one thing: most files that you start by hand bring
their own servo and walking programs, and these already run after power-on. So stop the robot's programs first, unless the file needs them, and expect
the legs to move.

What each file does was read in the maker's code. The files of a normal start were also seen at work on the examined robot; of the others, none was
started. To print the list on your own robot, use [this command](#the-list-as-the-robot-printed-it).

Read first: [ROS 2 basics](ros2-basics.md) for nodes and topics, which are the running programs and the named channels between them.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

## How one launch file starts many programs

A launch file can include others, so one command often starts a whole tree. The drawing shows three starts, and every arrow means "starts". See that
all three arrive at `controller.launch.py`, the file that starts everything needed to move. So a file that you start beside the normal programs can
bring a second copy of them.

```mermaid
flowchart TB
  power(["Power-on"]) --> bringup["bringup.launch.py"]
  map(["You: make a map"]) --> slam["slam.launch.py"]
  walk(["You: a walking example"]) --> tripod["tripod_gait.launch.py"]
  bringup --> app["start_app.launch.py<br/>phone app's programs"]
  bringup --> parts["Files for camera,<br/>lidar, gamepad<br/>and a stored pose"]
  bringup --> controller["controller.launch.py"]
  slam --> robot["robot.launch.py"]
  slam -- "after 5 s" --> base["slam_base.launch.py<br/>map maker"]
  robot -- "camera at once,<br/>rest after 2 s" --> parts
  robot -- "after 2 s" --> controller
  tripod --> controller
  controller --> programs["Board driver,<br/>servo program, arm and<br/>walking programs"]
```

Follow the start of map making. In [the container](../software/container.md), where the robot's ROS 2 programs run, you type
`ros2 launch slam slam.launch.py`. The first `slam` is the package, the unit in which ROS 2 keeps programs that belong together; the second word is the
file. `slam.launch.py` includes `robot.launch.py`, which takes the place of the robot's normal start. It starts the camera at once, and with it
`rf2o_laser_odometry.launch.py`, whose program works out movement from the lidar's scans.

Two seconds later come `controller.launch.py`, the lidar, the gamepad program and the program that moves the robot into a stored pose.
`controller.launch.py` in turn starts the board driver (`/ros_robot_controller`), the servo program (`/controller_manager`), the arm calculation (`/arm_kinematics`) and the
walking program (`/controller`). From now on the robot moves, because the stored pose is played and the gamepad program takes a stance of its own. Five
seconds after the command, `slam_base.launch.py` starts `slam_toolbox`, which makes the map from the scans.

This has three consequences:

- **The robot's programs can run twice.** A normal start already went through `controller.launch.py`. If you do not stop those programs, two sets command
  the same servos. Two board drivers then also read from the control board's one serial port, and
  [each takes bytes from the other](control-layers.md#when-two-sources-command-at-once).
- **A harmless name can hide the walking program.** `oled.launch.py` only writes on the display, yet it starts the servo and walking programs too. So look at the
  column "Can move the robot", not at the name.
- **Ending the command ends only what it started.** Programs that ran before go on, and so does a walk that they are still carrying out.

Which file includes which, for all of them, is under [what each one starts](#what-each-one-starts). How the files hand settings to each other is on
[launch tree](../rebuild/launch-tree.md), and the start from power-on is on [start-up](../software/startup.md#what-starts-what).

How this is known: [Hiwonder's code](../overview/references.md#maker-code) (`src/slam/launch/slam.launch.py`, `src/slam/launch/include/robot.launch.py`,
`src/driver/controller/launch/controller.launch.py`). This start was not tried on the robot.

## Launch files by job

Because a second copy does harm, two questions decide how you start a file: which one does your job, and must the robot's normal programs be stopped for
it? The files of this first table do not run after a normal start:

| Job | Package | Launch file and arguments | Robot's normal programs | More on |
|---|---|---|---|---|
| Make a map | `slam` | `slam.launch.py slam_method:=slam_toolbox` | stop first | [maker applications](maker-applications.md#mapping-and-navigation), [Hiwonder's manual, chapter 5](../overview/references.md#maker-manual-chapter-5) |
| Navigate on the map `map_01` | `navigation` | `navigation.launch.py map:=map_01` | stop first | [maker applications](maker-applications.md#mapping-and-navigation), [Hiwonder's manual, chapter 5](../overview/references.md#maker-manual-chapter-5) |
| Drive with the keyboard | `peripherals` | `teleop_key_control.launch.py` | leave running; it needs the walking program | [walking](walking.md) |
| Follow an object | `app` | `object_tracking_node.launch.py` | leave running | [maker applications](maker-applications.md), [how to start it](../rebuild/app-programs-launch-files.md#start-object-tracking-by-hand) |
| Voice commands with the ring of microphones | `xf_mic_asr_offline` | `voice_control_move.launch.py` | stop first | [sound](../hardware/sound.md) |
| Lidar, with a display | `peripherals` | `lidar_view.launch.py` | stop first | [lidar](../hardware/lidar.md) |
| Motion sensor, with a display | `peripherals` | `imu_view.launch.py` | stop first | [motion sensor](../hardware/imu.md) |
| Robot model on a screen, with sliders for the joints | `rospider_description` | `display.launch.py` | stop first; it adds a second source of joint positions | [mechanical](../hardware/mechanical.md) |

The jobs of the second table are already done after a normal start. If one program has failed there, you can often [restart only that one](../software/operations.md#restart-one-program).
Otherwise start one of these files by hand only when you want that part alone, and after you have stopped the robot's programs:

| Job | Package | Launch file | More on |
|---|---|---|---|
| Start all of the robot's normal programs | `bringup` | `bringup.launch.py` | [start-up](../software/startup.md) |
| Phone app programs | `app` | `start_app.launch.py` | [maker applications](maker-applications.md) |
| Hand gestures | `app` | `hand_gesture.launch.py` | [maker applications](maker-applications.md) |
| Keep the body level | `app` | `self_balancing_node.launch.py` | [maker applications](maker-applications.md) |
| Walking, servos, arm calculation, motion sensor and position filter, without sensors, app and gamepad | `controller` | `controller.launch.py` | [walking](walking.md) |
| Board driver only | `ros_robot_controller` | `ros_robot_controller.launch.py` | [servo control](servo-control.md) |
| Joint angles to servo positions only; needs the driver | `servo_controller` | `servo_controller.launch.py` | [servo control](servo-control.md) |
| Arm calculation only | `arm_kinematics` | `arm_kinematics_node.launch.py` | [arm](manipulator.md) |
| Motion sensor filters; need the driver | `peripherals` | `imu_filter.launch.py` | [motion sensor](../hardware/imu.md) |
| Depth camera | `peripherals` | `depth_camera.launch.py` | [depth camera](../hardware/depth-camera.md) |

How this is known: each file is on the examined robot (measured). The README of Hiwonder's code names the files for the normal programs, the phone app, following an object, hand
gestures, keeping the body level, mapping, navigation, the lidar display and the depth camera. The other jobs were read in the launch files.

## Starting a launch file by hand

When you have chosen a file, start it in the order below. It begins with where the robot stands, because the legs can move as soon as you give the command.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot -->
- HAZARD: **Starting a launch file can move the robot at once.** Do not start `bringup.launch.py`, a walking example or another launch file that you have not read, while the robot stands on a table, is held in the hand or has something in reach of its legs and arm. `bringup.launch.py` also starts `init_pose`, which plays a stored motion on all servos; the walking examples begin to walk without being asked; `self_balancing_node.launch.py` with `debug:=true` takes a stance and begins to balance after about 2 seconds; the mapping launch files start the gamepad program with `slam` true, which moves the legs into another stance at once. Most of these files also start the servo and walking programs, a second time if the robot's own programs are still running. Read what the file starts, put the robot on the floor or on a support with its legs free, stop the robot's programs if the file starts them itself, and only then start it. To recover: If the robot walks, publish a `Traveling` message on `/controller/traveling` with `gait` 0 and `time` 1.0 before you end the programs. Ctrl+C ends only the programs that this launch file started, and some of the walking examples send no stop when they end that way: if the robot's own programs run as well, the robot walks on until it gets the stop. A servo keeps its last commanded position when the programs end. Read from the code. The stored motion at the start of `bringup.launch.py` was also observed on 2026-12-28; the other files were not started. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

1. **Look the file up** in [the groups below](#the-launch-files-in-groups). If it can move the robot, put the robot on the floor, or on a support with its legs free.
2. **Stop the robot's programs** if the file starts its own, as most examples do ([how](../software/operations.md#stop-the-robots-programs)). Leave them running
   for a file that needs them, such as `teleop_key_control.launch.py`. The column "Conflicts with" of [the last list](#arguments-and-environment-variables) tells it for every file.
3. **Open a shell** in [the container](../software/container.md#getting-a-shell-with-ros-ready). It loads the maker's settings, and most launch files stop with an error without them.
4. **List the arguments, then start the file.** The first command starts nothing. On the examined robot only `bringup.launch.py` and the camera's `aurora930_launch.py` have been started by hand:

   ```sh
   ros2 launch <package> <launch file> --show-args     # only lists the arguments
   ros2 launch <package> <launch file>                 # starts it; Ctrl+C ends it
   ```

   Give an argument as `name:=value` at the end of the second command. For `controller.launch.py` and some others the first command prints `No arguments.` although they have some
   ([launch tree](../rebuild/launch-tree.md#how-arguments-travel)). For many others it shows `LaunchConfig('name')` in place of the default, so look the values up in the tables below.
5. **Check that it runs.** Type `ros2 node list` in a second shell and look for the nodes that [the file starts](#what-each-one-starts). What a file prints when it works is not recorded yet.
6. **End it.** If the robot walks, [stop the walk](walking.md#stop-the-robot) from the second shell first, because some walking examples send no stop when they end. Then press Ctrl+C.
7. **Bring the normal programs back** if you stopped them. The [command for that](../software/operations.md#start-the-robots-programs-again) moves the joints too.

How this is known: the commands are standard ROS 2 ([ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation)). The two starts by hand were made on 2026-12-28
and are told on [operations](../software/operations.md). What is left running after Ctrl+C has not been
checked on the robot.

## The launch files in groups

If no job above names the file you want, look for it here. First come the 22 files of the normal start. All others follow by package, because each package serves one kind of job: maps,
examples, speech, views. The tables hold 106 of the 109 launch files, and the other three stand [at the end](#three-single-files). One file belongs to a public package, all others to
the maker's workspace.

"Can move the robot" is yes if a file can make a joint move or go limp, also when it only starts a program that can be told to do so. An argument is written `name=default`. If its name
stands alone, its value is on [parameters](ros2-parameters.md).

How this is known, for all tables of this section: Hiwonder's code. The row of `rosbridge_websocket_launch.xml` is inferred.

### Used at every start of the robot

These 22 files run at each power-on, because `bringup.launch.py` starts the others. Use the table to find which file brings a part of the running robot.

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,package,purpose,moves_robot,arguments where=starts_at_boot:yes sort=name -->
| Launch file | Package | Purpose | Can move the robot | Arguments |
|---|---|---|---|---|
| arm_kinematics_node.launch.py | arm_kinematics | Starts the services that calculate arm positions; they move nothing. | no | does not apply |
| aurora930_launch.py | peripherals | Starts the driver of the depth camera and the two fixed frames of the camera. | no | does not apply |
| bringup.launch.py | bringup | Starts all of the robot's normal programs and moves the robot into its start pose. | yes | does not apply |
| controller.launch.py | controller | Starts everything needed to command the legs and the arm: control board driver, robot model, motion sensor filter, position filter, servo, arm and walking programs, and two lines on the display. | yes | namespace=(empty); use_namespace=false; use_sim_time=false; enable_odom=true; map_frame=map; odom_frame=odom; base_frame=base_footprint; imu_frame=imu_link; frame_prefix=(empty) |
| depth_camera.launch.py | peripherals | Starts the camera that the variable DEPTH_CAMERA_TYPE names: aurora for the depth camera, usb_cam for a plain USB camera. | no | depth_camera_name=depth_cam; tf_prefix=(empty); app=false |
| hand_gesture.launch.py | app | Starts the phone app's hand sign mode: the program that recognizes hands and the one that acts on them; with debug:=true also the camera, the walking and arm programs, and a picture window. | yes | debug=false |
| imu_filter.launch.py | peripherals | Starts the correction and the filter of the motion sensor's readings. | no | does not apply |
| init_pose.launch.py | controller | Moves the robot into a stored pose once, named by action_name. | yes | namespace=(empty); use_namespace=false; action_name=(empty) |
| intelligent_kick_node.launch.py | app | Starts the phone app's ball kicking mode; with debug:=true also the camera, the walking and arm programs, and a picture window in which you click the color. | yes | debug=false |
| joystick_control.launch.py | peripherals | Starts gamepad control. | yes | init=true; slam=false; rtabmap=true; remap_cmd_vel=controller/cmd_vel |
| ld19.launch.py | peripherals | Starts the driver of the lidar. | no | lidar_frame=lidar_frame; scan_raw=scan_raw |
| lidar.launch.py | peripherals | Starts the lidar and the filter that turns its raw scan into /scan. | no | lidar_frame=lidar_frame; scan_raw=scan_raw; scan_topic=scan |
| lidar_node.launch.py | app | Starts the phone app's lidar modes (avoid, follow, guard); with debug:=true also the lidar and the walking and arm programs. | yes | debug=false |
| line_following_node.launch.py | app | Starts the phone app's line following mode; with debug:=true also the lidar, the camera, the walking and arm programs, and a picture window in which you click the color. | yes | debug=false |
| move_controller.launch.py | controller | Starts the walking program alone. | yes | namespace=(empty); use_namespace=false |
| odom_publisher.launch.py | controller | Starts the control board driver and the robot model. | yes | namespace=(empty); use_namespace=false; odom_frame=odom; base_frame=base_footprint; imu_frame=imu_link; frame_prefix=(empty) |
| robot_description.launch.py | rospider_description | Starts the programs that publish the robot model and its frames; with use_gui and use_rviz also sliders and a view. | no | use_gui=true; use_rviz=true; frame_prefix=(empty); use_sim_time=true; namespace=(empty); use_namespace=false |
| ros_robot_controller.launch.py | ros_robot_controller | Starts the driver of the control board alone. | yes | imu_frame=imu_link |
| rosbridge_websocket_launch.xml | rosbridge_server | Starts the bridge that lets web pages and programs without ROS 2, among them the phone app, use topics and services. | yes | port; url_path; retry_startup_delay; fragment_timeout; delay_between_messages; max_message_size; unregister_timeout; use_compression; call_services_in_new_thread; default_call_service_timeout; send_action_goals_in_new_thread; params_timeout; bson_only_mode |
| self_balancing_node.launch.py | app | Starts the phone app's balancing mode; with debug:=true also the walking and arm programs. | yes | debug=false |
| servo_controller.launch.py | servo_controller | Starts the servo program, which turns joint and servo commands into orders for the control board. | yes | base_frame=(empty) |
| start_app.launch.py | app | Starts all programs behind the phone app: the five modes a client enters, the helper hand_trajectory of the hand sign mode, and the dances. | yes | does not apply |

- **aurora930_launch.py:** Its settings are read from arguments that are not declared, so --show-args does not list them. The public code has the file under the name aurora930.launch.py, with infrared pictures switched on.
- **bringup.launch.py:** The script start_node.sh runs it at power-on. It also opens the bridge for web clients, which it starts as a separate command and not as an include, and the picture server.
- **controller.launch.py:** The argument map_frame is accepted and not used.
- **depth_camera.launch.py:** The argument app is accepted and not used.
- **imu_filter.launch.py:** It needs the control board driver, which delivers the readings.
- **init_pose.launch.py:** Without action_name it plays the stored motion 01, which the settings file names. At power-on bringup.launch.py asks for the motion init.
- **joystick_control.launch.py:** It reads max_linear and max_angular, which robot.launch.py passes to it, but hands them to nothing: they do not limit the speed.
- **ld19.launch.py:** The argument lidar_frame is accepted and not used; the frame is always lidar_frame.
- **odom_publisher.launch.py:** By its name it would also start the program odom_publisher; that line is commented out, and with it the settings file controller/config/calibrate_params.yaml has no effect.
- **robot_description.launch.py:** With use_gui on, the sliders publish on /joint_controller; by the code such a message ends the servo program (see known problems). The robot's own start switches both off; started by hand without arguments, both are on.
- **rosbridge_websocket_launch.xml:** It moves nothing by itself; the robot moves when a program that uses the bridge sends a motion command. bringup.launch.py starts it as a separate command. `ros2 launch rosbridge_server rosbridge_websocket_launch.xml --show-args` lists every argument. Reasoning: The arguments given are those that set how messages are passed on, with the port. They are read in the public source of version 2.0.1, the version installed on the robot; the installed file itself was not read.
- **self_balancing_node.launch.py:** The manual starts it with debug:=true, which also makes it begin to balance without a request.
- **servo_controller.launch.py:** It needs the control board driver to have any effect.
<!-- END GENERATED -->

The argument `debug:=true` of the phone app's modes also starts the parts that a mode needs, so use it only for one mode alone and with the robot's programs
stopped. Never give it to `bringup.launch.py` or `start_app.launch.py`: it would reach every mode, and each would start the servo and walking programs once more (inferred;
[launch tree](../rebuild/launch-tree.md#app-launch-files)).

### Mapping and navigation

The packages `slam` and `navigation` hold the files that make a map and walk on it. To make a map you start `slam.launch.py` (2-D) or `rtabmap_slam.launch.py` (3-D). The other files
are parts that these include, and two views in RViz, ROS's viewer for maps and sensor data. The maker's manual runs that viewer [on a second computer](ros2-basics.md#from-another-computer):

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot,arguments where=starts_at_boot:no,package:slam sort=name -->
| Launch file | Purpose | Can move the robot | Arguments |
|---|---|---|---|
| robot.launch.py | Starts the robot's parts for mapping and navigation: walking, camera, lidar, gamepad, movement from lidar scans, and a pose. | yes | sim=true; master_name=/; robot_name=/; depth_camera_name=depth_cam; use_joy=true; use_depth_camera=false; action_name=slam; rtabmap_name=false |
| rtabmap.launch.py | Starts RTAB-Map for making a new 3-D map; an older map of the same name is deleted at the start. | no | use_sim_time=false; qos=2 |
| rtabmap_slam.launch.py | Makes a 3-D map with the depth camera and the lidar while you walk the robot about. | yes | sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); rtabmap_name=true |
| rviz_rtabmap.launch.py | Opens a view (RViz) for watching a 3-D map being made. | no | does not apply |
| rviz_slam.launch.py | Opens a view (RViz) for watching a 2-D map being made. | no | does not apply |
| slam.launch.py | Makes a 2-D map with the lidar while you walk the robot about. | yes | enable_save=true; slam_method=slam_toolbox; sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| slam_base.launch.py | Starts slam_toolbox, which makes a 2-D map from the lidar scans. | no | enable_save=true; use_sim_time=false; map_frame=map; odom_frame=odom; base_frame=base_footprint; scan_topic=scan |

- **robot.launch.py:** Its default for sim is true. The mapping and navigation files and vllm_track.launch.py pass false; the files for picking and carrying pass nothing, so true holds there, without effect in the original. With use_depth_camera true the lidar is left out, and nothing then publishes /scan. The camera starts at once, the other parts 2 s later.
- **rtabmap.launch.py:** qos is the delivery setting of pictures and scans: 2 means best effort. All settings are in data/api/mapping-and-navigation-settings.yaml.
- **rtabmap_slam.launch.py:** RTAB-Map starts 10 s after the rest.
- **slam.launch.py:** slam_toolbox starts 5 s after the rest. It is the only value of slam_method that works. With another value the file ends with an error before anything starts. enable_save changes nothing: the new name that it prepares for a service is never handed to slam_toolbox.
<!-- END GENERATED -->

To walk on a stored map you start `navigation.launch.py` (2-D) or `rtabmap_navigation.launch.py` (3-D). Both start Nav2, the public programs that plan a path and follow it. Again the
others are parts and views:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot,arguments where=starts_at_boot:no,package:navigation sort=name -->
| Launch file | Purpose | Can move the robot | Arguments |
|---|---|---|---|
| bringup.launch.py | Starts the navigation programs (Nav2) on a map file, inside one process. | yes | rtabmap=false; namespace=(empty); use_namespace=false; map=(the file navigation/maps/map_01.yaml); use_sim_time=false; autostart=true; params_file=(the file navigation/config/nav2_params.yaml); log_level=info; use_teb=true |
| localization.launch.py | Loads the map and starts the program that finds the robot's place on it (AMCL). | no | namespace=(empty); map (required); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false |
| navigation.launch.py | Starts the robot's parts and navigation on a stored 2-D map; you give the goal in a view or from a program. | yes | sim=false; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); use_teb=true |
| navigation_base.launch.py | Starts Nav2's planning, path following and recovery programs; use_teb chooses between two path followers. | yes | namespace=(empty); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false; use_teb=true |
| rtabmap.launch.py | Starts RTAB-Map for finding the place in a stored 3-D map. | no | use_sim_time=false; qos=2 |
| rtabmap_navigation.launch.py | Starts the robot's parts and navigation on a stored 3-D map. | yes | sim=false; map=(empty); master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| rtabmapviz.launch.py | Meant to show an RTAB-Map run in RTAB-Map's own window; it names a program that is not installed, so it cannot start. | no | does not apply |
| rviz_navigation.launch.py | Opens a view (RViz) in which you set the robot's place and goals for navigation. | yes | does not apply |
| rviz_rtabmap_navigation.launch.py | Opens a view (RViz) for navigation on a 3-D map. | yes | does not apply |

- **bringup.launch.py:** The default map file, navigation/maps/map_01.yaml, is not on the robot; the files that include this one name a map in slam/maps. Started alone the file needs use_namespace:=false, because it reads this argument before its default is set.
- **localization.launch.py:** Started alone the file needs map, params_file and use_namespace, because it reads the last two before their defaults are set.
- **navigation.launch.py:** The argument map is the name of a file in slam/maps, without its ending. Nav2 starts 10 s after the rest.
- **navigation_base.launch.py:** The programs that send velocities, /controller_server and /behavior_server, send them on /controller/cmd_vel instead of cmd_vel, straight to the walking program. Started alone the file needs use_namespace:=false, because it reads this argument before its default is set.
- **rtabmap.launch.py:** qos is the delivery setting of pictures and scans: 2 means best effort. All settings are in data/api/mapping-and-navigation-settings.yaml.
- **rtabmap_navigation.launch.py:** The argument map is handed on and never read, because the program that would load a map file is left out here.
- **rtabmapviz.launch.py:** The installed program is rtabmap_viz of the package rtabmap_viz. Concluded from the list of installed programs; not tried.
- **rviz_navigation.launch.py, rviz_rtabmap_navigation.launch.py:** A goal set in it makes the robot walk if navigation runs.
<!-- END GENERATED -->

The four files that you start yourself bring the robot's programs with them, so stop those of the normal start first. How to make, save and use a map, step by step, is on
[maker applications](maker-applications.md#mapping-and-navigation).

### Examples

The package `example` holds 40 demonstrations. Of these, 33 start the servo and walking programs themselves, so stop the robot's programs first. The walking examples begin to
walk as soon as they start. Most stop after a few seconds, but `broken_line_walk.launch.py` walks until you stop it. Two others walk by the depth picture:

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->

To choose one, read the purpose first and then whether it can move the robot:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot,arguments where=starts_at_boot:no,package:example sort=name -->
| Launch file | Purpose | Can move the robot | Arguments |
|---|---|---|---|
| apriltag_position.launch.py | Puts the arm in a pose and shows where a printed tag is in the picture. | yes | enable_display=false |
| apriltag_recognition.launch.py | Finds printed tags in the camera picture and publishes their number and place. | no | enable_display |
| apriltag_track.launch.py | Walks after the printed tag whose number is given by target_tag. | yes | enable_display=false; target_tag |
| ar.launch.py | Draws a 3-D model on a printed tag in the camera picture; model names it. | no | model |
| automatic_pick.launch.py | Finds a colored block, walks to it and picks it up; debug:=pick first stores where the block must lie in the picture. | yes | debug=false; broadcast=false; enable_display=true; place_without_color=true; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| body_circle.launch.py | Moves the body in growing circles over standing feet, then ends. | yes | does not apply |
| body_ik.launch.py | Sends the foot of leg 2 in and out three times, then ends. | yes | does not apply |
| body_wave.launch.py | Tilts the body round in a wave, then ends. | yes | does not apply |
| broken_line_walk.launch.py | Walks a zigzag line, 45 degrees to the left and to the right of straight ahead in turn, until you stop it. | yes | does not apply |
| color_detect_node.launch.py | Finds areas of chosen colors in the camera picture and publishes them. | no | enable_display; enable_roi_display; use_depth_cam |
| color_position.launch.py | Puts the arm in a pose and shows where a block of the given color is in the picture. | yes | color |
| color_recognition_node.launch.py | Moves an arm joint in answer to a red, green or blue object. | yes | does not apply |
| color_track_node.launch.py | Moves the arm after an object of a chosen color. | yes | enable_display=true; start |
| cross_bridge.launch.py | Walks along a narrow bridge, steering by the depth picture; begins to walk at once. | yes | debug=false |
| diagonally.launch.py | Walks for 5 seconds in the direction given in degrees by the argument direction, then stops. | yes | direction |
| face_track.launch.py | Moves the arm so that a face stays in the middle of the picture. | yes | does not apply |
| finger_trajectory.launch.py | Shows the path that a raised index finger draws in the camera picture. | no | does not apply |
| forward_and_rorate.launch.py | Walks ahead for 5 seconds, turns to the left for 5 seconds, then stops. | yes | does not apply |
| garbage_classification.launch.py | Recognizes printed waste cards, grips each and puts it down at the place for its kind. | yes | start=true; debug=false; broadcast=false; enable_display=false; yolo=yolov8 |
| hand_detect.launch.py | Shows the joints of hands in the camera picture. | no | does not apply |
| hand_gesture.launch.py | Plays a stored motion for each recognized hand sign. | yes | does not apply |
| height_adjustment.launch.py | Walks ahead while raising and lowering the body ten times, then takes the standard stance. | yes | does not apply |
| intelligent_pick.launch.py | Walks to a red block and picks it up, then puts it down at one of two places chosen by a printed tag. | yes | debug=false; broadcast=false; enable_display=true; place_without_color=false; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| intelligent_transport.launch.py | Navigates on a stored map, picks up a red block and carries it to one of two fixed places, chosen by the number of a printed tag. | yes | map=map_03; debug=false; broadcast=false; place_without_color=false; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| kcf.launch.py | Turns the robot after an object that you box with the mouse in the picture; it does not walk toward it. | yes | does not apply |
| left_and_right.launch.py | Walks sideways to the left for 5 seconds and to the right for 5 seconds, then stops. | yes | does not apply |
| navigation_transport.launch.py | Navigates on a stored map to an object, picks it up, carries it to a second place and puts it down. | yes | map=map_01; debug=false; broadcast=false; place_without_color=true; place_position=[0.2, 0.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| object_classification.launch.py | Sorts boxes, balls and cylinders, or colored objects, with the arm; category is shape or color. | yes | start=true; category=shape; debug=false |
| object_volume_measurement.launch.py | Measures the volume of boxes, balls and cylinders in the depth picture. | yes | start=true; category=shape; debug=false |
| oled.launch.py | Writes two lines of text on the control board's display. | yes | does not apply |
| pose_control.launch.py | Moves the two front legs after the arms of a person seen by the camera. | yes | does not apply |
| posture_adjustment.launch.py | Tilts and shifts the body over standing feet, then takes the standard stance. | yes | does not apply |
| prevent_falling.launch.py | Walks ahead by itself and turns where the depth picture shows that the floor's distance changes; begins to walk at once. | yes | debug=false |
| ripple_gait.launch.py | Walks ahead for 5 seconds with the ripple gait, then stops. | yes | does not apply |
| speed_control.launch.py | Walks ahead for 5 seconds with the step length (mm) and step time (s) given by stride and period, then stops. | yes | stride; period |
| square_walk.launch.py | Walks ahead, left, back and right for 4 seconds each without turning, then stops. | yes | does not apply |
| track_and_grab.launch.py | Follows an object of the given color with the arm, grips it and puts it aside. | yes | start=true; color=red |
| tripod_gait.launch.py | Walks ahead for 5 seconds with the tripod gait, then stops. | yes | does not apply |
| yolo_detect.launch.py | Recognizes objects in the camera picture with one of the supplied models and shows them. | no | camera_topic=/depth_cam/rgb/image_raw; model_name=yolo26n; conf=0.8; model_size=320 |
| yolo_detect_demo.launch.py | Shows what a trained YOLO model recognizes in the camera picture; for models of your own. | no | conf=0.5; model_name=yolo26n; model_size=320 |

- **body_ik.launch.py:** On the robot's copy each command to go out is followed at once by the next one to go in; only the last has time to run (read in the code; the public copy waits 2.5 s between them).
- **color_detect_node.launch.py:** The public version of the file lacks the argument use_depth_cam.
- **cross_bridge.launch.py, prevent_falling.launch.py:** debug:=true measures the distance of the floor, but the program on the robot saves it in example/example/config, while this file reads example/config; the new value is lost at the next start.
- **forward_and_rorate.launch.py:** The maker spells the name this way.
- **garbage_classification.launch.py:** The argument yolo chooses the detector: yolo11 takes the YOLO11 model; every other value, also the default yolov8, takes the YOLO26 model.
- **hand_gesture.launch.py:** Its program has the same node name, /hand_gesture, as the phone app's program that runs after a normal start.
- **intelligent_transport.launch.py, navigation_transport.launch.py:** Navigation starts later than the rest, to give the other programs time.
- **object_classification.launch.py:** debug:=true stores the distance of the floor first.
- **object_volume_measurement.launch.py:** The program saves the floor distance in object_volume_measurement_plane_distance.yaml, but this file loads the one of object_classification, so the saved value is never read. The argument category is accepted and not used.
- **oled.launch.py:** The program itself moves nothing; the file also starts the walking and servo programs.
- **yolo_detect.launch.py:** model_name must contain 11 or 26. yolo26n, best_garbage_26, best_traffic_26, best_garbage_11 and best_traffic_11 exist for model_size 320 and 640, yolov11n only for 640. The detector starts switched off: call /yolo/start to begin. The public version differs.
- **yolo_detect_demo.launch.py:** model_name is the name of a .pt file in /home/ubuntu/third_party_ros2/yolo. The public version differs.
<!-- END GENERATED -->

The seven files that cannot move the robot only work on camera pictures. They start the camera driver a second time, so stop the robot's programs for them too. The manual's section for each
example is on [maker applications](maker-applications.md#examples).

### Speech and language models

These files let you speak to the robot. The package `xf_mic_asr_offline` knows a few fixed phrases and works without the internet:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot,arguments where=starts_at_boot:no,package:xf_mic_asr_offline sort=name -->
| Launch file | Purpose | Can move the robot | Arguments |
|---|---|---|---|
| mic_init.launch.py | Starts the voice unit that the variable MIC_TYPE names: three programs for the six-microphone array, or one for the WonderEcho Pro. | no | appid; enable_setting; confidence; seconds_per_order; chinese_awake_words=xiao3 huan4 xiao3 huan4; english_awake_words=hello hi wonder; language=(value of the variable ASR_LANGUAGE) |
| startup_test.launch.py | Starts the voice unit and the program that walks on spoken commands, on top of the robot's normal programs. | yes | does not apply |
| voice_control_move.launch.py | Lets you command walking with a few fixed spoken phrases, without the internet. | yes | move |

- **mic_init.launch.py:** The argument appid is for your own application number from the speech company iFLYTEK.
- **startup_test.launch.py:** At power-on, startup_check.py starts it if a voice module is connected.
- **voice_control_move.launch.py:** The public copy of the file starts the lidar too.
<!-- END GENERATED -->

Stop the robot's programs before `voice_control_move.launch.py`, because it brings its own. Leave them running for `startup_test.launch.py`, which works on top of them.

To speak in sentences of your own, you need the package `large_models`. It holds the parts for that: hearing, a language model and a voice. None of its files moves the robot:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,arguments where=starts_at_boot:no,package:large_models sort=name -->
| Launch file | Purpose | Arguments |
|---|---|---|
| agent_process.launch.py | Starts the program that sends text and pictures to a language model. | camera_topic=/depth_cam/rgb/image_raw |
| start.launch.py | Starts the three speech and language programs together. | mode=1; camera_topic=/depth_cam/rgb/image_raw |
| tts_node.launch.py | Starts the program that speaks text. | does not apply |
| vocal_detect.launch.py | Starts the program that listens for the wake word and turns speech into text. | mode=1; enable_wakeup=true; awake_method=(value of the variable MIC_TYPE); chinese_awake_words=xiao3 huan4 xiao3 huan4; enable_setting=false |
<!-- END GENERATED -->

The package `large_models_examples` puts these parts to use, and every one of its 14 files can move the robot. Do not use five of them on this robot as delivered.
`llm_agent_progress.launch.py` and `llm_control_progress.launch.py` cannot work, because message types and a Python module that they need are not on the robot. The other three,
`automatic_transport.launch.py`, `transport_dietitianl.launch.py` and `vllm_transport_dietitianl.launch.py`, treat leg servos as an arm:

<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs form=short -->
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](maker-applications.md#examples))
<!-- END GENERATED -->

The table gives all 14, and its notes say more about the five:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,arguments where=starts_at_boot:no,package:large_models_examples sort=name -->
| Launch file | Purpose | Arguments |
|---|---|---|
| automatic_pick.launch.py | Picks up and puts down an object that was boxed in the picture, by a program or with the mouse; debug:=pick or debug:=place sets the program up for that step. | debug=false; enable_display=true; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| automatic_transport.launch.py | Written for another robot of the maker (JetRover): picks up and places objects with an arm on servos 1 to 5 and 10. | debug=false; enable_display=true; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| llm_agent_progress.launch.py | Starts the speech, language model and voice programs and a program in which the language model chooses among the robot's abilities. | function=default; mode=1; interruption=False; camera_topic=/depth_cam/rgb/image_raw; use_depth_cam=False; transport_debug=none |
| llm_color_track.launch.py | Lets you start the tracking of a colored object with a spoken sentence. | mode=1 |
| llm_control_move.launch.py | Lets you command walking with spoken sentences. | mode=1 |
| llm_control_progress.launch.py | Starts the robot's parts, or navigation with function:=navigation, and llm_agent_progress.launch.py on top. | use_depth_cam=True; camera_topic=(the color picture of the camera); map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); function=default |
| llm_visual_patrol.launch.py | Lets you start line following with a spoken sentence. | mode=1 |
| navigation_transport.launch.py | Starts navigation on a stored map together with the picking program, for vllm_navigation_transport.launch.py. | map=map_01; debug=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| transport_dietitianl.launch.py | Starts navigation together with automatic_transport.launch.py. | map=map_01; debug=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| vllm_navigation.launch.py | Walks to named places on a stored map as a spoken sentence says, and tells what the camera sees there. | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| vllm_navigation_transport.launch.py | Carries an object to a place on the map as a spoken sentence says. | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| vllm_track.launch.py | Finds the object you describe in the picture, then walks after it. | mode=1 |
| vllm_transport_dietitianl.launch.py | Has an object fetched and placed as a spoken sentence says. | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) |
| vllm_with_camera.launch.py | Answers spoken questions about what the camera sees. | mode=1; camera_topic=depth_cam/rgb/image_raw |

- **automatic_transport.launch.py:** Do not start it on this robot as delivered. On the ROSpider, servos 1 to 18 are the legs, and the program sends arm positions to servos 1 to 5 and 10 as soon as it starts. Read in the robot's copy of the program; the effect was not tried. The public version is adapted to the ROSpider.
- **llm_agent_progress.launch.py:** It cannot work as delivered: its program llm_control needs message types and a Python module that are not on the robot (read in its code; not tried). The functions smart_factory and road_network name programs that do not exist.
- **llm_control_move.launch.py:** The program walks a counted number of steps for each part of a sentence.
- **llm_control_progress.launch.py:** It cannot work as delivered, for the reason given at llm_agent_progress.launch.py. With function:=navigation it uses the navigation file; without it, the files of the walking program, the camera and the lidar.
- **transport_dietitianl.launch.py:** Do not start it on this robot as delivered: it starts automatic_transport.launch.py, which sends arm positions to leg servos. It also names a view file, transport_dietitianl.rviz, that is not on the robot.
- **vllm_transport_dietitianl.launch.py:** Do not start it on this robot as delivered: through transport_dietitianl.launch.py it starts automatic_transport.launch.py, which sends arm positions to leg servos.
<!-- END GENERATED -->

### Sensor views, keyboard and robot model

The files of the last two packages help you to look at a sensor or the model, or to drive by hand. In the package `peripherals`:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot where=starts_at_boot:no,package:peripherals sort=name -->
| Launch file | Purpose | Can move the robot |
|---|---|---|
| cspc.launch.py | Would start a driver for another lidar; that driver, sclidar_ros2, is not on the robot. | no |
| imu_view.launch.py | Shows the orientation that the motion sensor reports, in a view (RViz). | yes |
| lidar_view.launch.py | Shows the lidar's scan in a view (RViz). | no |
| teleop_key_control.launch.py | Starts keyboard control: w and s ahead and back, a and d turn left and right. | yes |
| usb_cam.launch.py | Starts the driver of a plain USB camera, under the topic names of the depth camera's color picture. | no |

- **cspc.launch.py:** No other launch file includes it.
- **imu_view.launch.py:** It moves nothing, but starts the control board driver, through which servos can be commanded.
- **teleop_key_control.launch.py:** It needs the walking program to be running. When it starts, it makes the robot take the stance DEFAULT_POSE_M.
<!-- END GENERATED -->

In the package `rospider_description`, for the drawn model of the robot:

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,purpose,moves_robot,arguments where=starts_at_boot:no,package:rospider_description sort=name -->
| Launch file | Purpose | Can move the robot | Arguments |
|---|---|---|---|
| display.launch.py | Shows the robot model in a view (RViz) with a slider for each joint. | no | frame_prefix=(empty); use_sim_time=true; namespace=(empty); use_namespace=false |
| rviz.launch.py | Opens a view (RViz) with a given settings file. | no | namespace=(empty); use_namespace=false; rviz_config=(the file rospider_description/rviz/view.rviz) |

- **display.launch.py:** It moves only the drawing. While the robot's programs run it adds a second source of joint positions to /joint_states.
<!-- END GENERATED -->

### Three single files

Three more packages hold one file each that does not run after a normal start:

- `object_tracking_node.launch.py` of `app` starts the program that walks after an object of a chosen color. With `debug:=true` (the default is `false`) it also starts the camera, the
  walking and arm programs, and a picture window in which you click the color.
- `rf2o_laser_odometry.launch.py` of `controller` starts the program that works out movement from the lidar scans. It reads four arguments that it does not
  declare, so `--show-args` does not list them: `scan` (`/scan`), `odom` (`/odom_rf2o`), `base_frame` (`base_footprint`) and `odom_frame` (`odom`).
- `kinematics_node.launch.py` of `kinematics` is a leftover and cannot start, because it names a program `search_kinematics_solutions` that its package does not have (concluded from the
  list of installed programs, not tried). The working service comes from `arm_kinematics_node.launch.py`.

## Limits and known problems

The worst fault stands above: three files for carrying objects [send arm positions to leg servos](#speech-and-language-models). Five more files cannot work as delivered, because
something they need is not on the robot. Two of them are `llm_agent_progress.launch.py` and `llm_control_progress.launch.py`. The third, `cspc.launch.py`, is for another lidar. The last two
name a missing program:

<!-- BEGIN GENERATED problems page=api/ros2-launch-files.md -->
### Two launch files name programs that are not there

- **Affects:** `kinematics_node.launch.py`, `rtabmapviz.launch.py`
- **What you see:** Each should end with the error that the program was not found.
- **Why:** The package `kinematics` has no program of its own, and the program for RTAB-Map's window is `rtabmap_viz` of the package `rtabmap_viz` in the installed version, not `rtabmapviz` of `rtabmap_ros`.
- **What to do:** The arm's position service runs from the package `arm_kinematics`, which starts with the robot. For RTAB-Map's window put the right package and program name into the launch file.
- **Known by:** inferred
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/launch/kinematics_node.launch.py; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/setup.py, console_scripts (empty); robot:/home/ubuntu/ros2_ws/src/navigation/launch/rtabmapviz.launch.py; [evidence/2026-12-29-computer-and-container/ros-executables.txt](../evidence/2026-12-29-computer-and-container/ros-executables.txt)
<!-- END GENERATED -->

## Reference

The folded lists hold the launch files once more, each for one question: what conflicts with it, what it includes, which nodes it starts, and what it reads.

### Launch files that can move the robot

Before you start one of these files, look up what must be stopped. The 15 of them that belong to the normal start conflict with the robot's own programs,
because what they start already runs. Nearly all that you start by hand start the board driver (in the table "control board driver") and the servo, arm and walking programs a second time, and some also the
camera, the lidar and the gamepad program. The exceptions are the parts and views of navigation, `llm_agent_progress.launch.py`, `startup_test.launch.py`, `teleop_key_control.launch.py`, and
`object_tracking_node.launch.py` without `debug:=true`. `imu_view.launch.py` starts only the board driver a second time.

The list gives the hazards by their ids; [hazards](../overview/hazards.md) prints each in full.

How this is known: Hiwonder's code.

<details>
<summary>What to stop first, and the hazards: the 76 launch files that can move the robot</summary>

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,package,conflicts_with,hazards where=moves_robot:yes sort=name notes=no -->
| Launch file | Package | Conflicts with | Hazards |
|---|---|---|---|
| apriltag_position.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| apriltag_track.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| automatic_pick.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| automatic_pick.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| automatic_transport.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot; automatic-transport-moves-legs |
| body_circle.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | launch-file-moves-robot |
| body_ik.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | launch-file-moves-robot |
| body_wave.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | launch-file-moves-robot |
| bringup.launch.py | bringup | The robot's own programs: what it starts already runs after a normal start. | launch-file-moves-robot; app-mode-keeps-walking; gamepad-moves-robot |
| bringup.launch.py | navigation | does not apply | velocity-command-never-ends |
| broken_line_walk.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| color_position.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| color_recognition_node.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| color_track_node.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| controller.launch.py | controller | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends |
| cross_bridge.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| diagonally.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| face_track.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| forward_and_rorate.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| garbage_classification.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| hand_gesture.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; app-mode-keeps-walking |
| hand_gesture.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| height_adjustment.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| imu_view.launch.py | peripherals | The robot's own programs: it starts the control board driver a second time. | does not apply |
| init_pose.launch.py | controller | The robot's own programs: what it starts already runs after a normal start. | launch-file-moves-robot |
| intelligent_kick_node.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; app-mode-keeps-walking |
| intelligent_pick.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| intelligent_transport.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| joystick_control.launch.py | peripherals | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; gamepad-moves-robot |
| kcf.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| left_and_right.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| lidar_node.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; app-mode-keeps-walking |
| line_following_node.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; app-mode-keeps-walking |
| llm_agent_progress.launch.py | large_models_examples | does not apply | velocity-command-never-ends |
| llm_color_track.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| llm_control_move.launch.py | large_models_examples | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | does not apply |
| llm_control_progress.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver and lidar driver a second time, without function:=navigation also line_following, with it the gamepad program. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| llm_visual_patrol.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver and lidar driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| move_controller.launch.py | controller | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends |
| navigation.launch.py | navigation | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| navigation_base.launch.py | navigation | does not apply | velocity-command-never-ends |
| navigation_transport.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| navigation_transport.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| object_classification.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| object_tracking_node.launch.py | app | With debug:=true the robot's own programs, because it then starts the camera driver, control board driver, servo, arm and walking programs a second time. | velocity-command-never-ends; app-mode-keeps-walking |
| object_volume_measurement.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| odom_publisher.launch.py | controller | The robot's own programs: what it starts already runs after a normal start. | does not apply |
| oled.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | does not apply |
| pose_control.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| posture_adjustment.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | launch-file-moves-robot |
| prevent_falling.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | velocity-command-never-ends; launch-file-moves-robot |
| ripple_gait.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| robot.launch.py | slam | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| ros_robot_controller.launch.py | ros_robot_controller | The robot's own programs: what it starts already runs after a normal start. | serial-port-reset-lines |
| rosbridge_websocket_launch.xml | rosbridge_server | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends |
| rtabmap_navigation.launch.py | navigation | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| rtabmap_slam.launch.py | slam | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| rviz_navigation.launch.py | navigation | does not apply | does not apply |
| rviz_rtabmap_navigation.launch.py | navigation | does not apply | does not apply |
| self_balancing_node.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | launch-file-moves-robot |
| servo_controller.launch.py | servo_controller | The robot's own programs: what it starts already runs after a normal start. | does not apply |
| slam.launch.py | slam | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| speed_control.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| square_walk.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| start_app.launch.py | app | The robot's own programs: what it starts already runs after a normal start. | velocity-command-never-ends; app-mode-keeps-walking |
| startup_test.launch.py | xf_mic_asr_offline | does not apply | velocity-command-never-ends |
| teleop_key_control.launch.py | peripherals | Any other program that commands walking. | velocity-command-never-ends; launch-file-moves-robot |
| track_and_grab.launch.py | example | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| transport_dietitianl.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot; automatic-transport-moves-legs |
| tripod_gait.launch.py | example | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. | zero-steps-means-forever; launch-file-moves-robot |
| vllm_navigation.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| vllm_navigation_transport.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| vllm_track.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot |
| vllm_transport_dietitianl.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. | velocity-command-never-ends; launch-file-moves-robot; gamepad-moves-robot; automatic-transport-moves-legs |
| vllm_with_camera.launch.py | large_models_examples | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. | launch-file-moves-robot |
| voice_control_move.launch.py | xf_mic_asr_offline | The robot's own programs: it starts the control board driver, servo, arm and walking programs a second time. | velocity-command-never-ends; launch-file-moves-robot |
<!-- END GENERATED -->

</details>

### What each one starts

To learn what a file brings with it, follow its includes in the first list, then look up in the second which nodes those files start. Three includes explain most of the tree:
`controller.launch.py` for everything that moves, `depth_camera.launch.py` for the camera, and `robot.launch.py` of `slam` for both of these and the lidar. What each node does is on
[nodes](ros2-nodes.md), and the packages are on [the ROS 2 workspace](../software/ros2-workspace.md).

<details>
<summary>Included launch files, settings files, path and origin: all 109 launch files</summary>

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,package,includes,config_files,path,origin,known_by sort=name notes=no -->
| Launch file | Package | Includes | Config files | Path | Origin | Known by |
|---|---|---|---|---|---|---|
| agent_process.launch.py | large_models | does not apply | does not apply | src/large_models/large_models/launch/agent_process.launch.py | custom (Hiwonder) | Hiwonder's code |
| apriltag_position.launch.py | example | controller/controller.launch.py; example/apriltag_recognition.launch.py | does not apply | src/example/example/opencv_example/apriltag_position.launch.py | custom (Hiwonder) | Hiwonder's code |
| apriltag_recognition.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/opencv_example/apriltag_recognition.launch.py | custom (Hiwonder) | Hiwonder's code |
| apriltag_track.launch.py | example | controller/controller.launch.py; example/apriltag_recognition.launch.py | does not apply | src/example/example/opencv_example/apriltag_track.launch.py | custom (Hiwonder) | Hiwonder's code |
| ar.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/opencv_example/ar.launch.py | custom (Hiwonder) | Hiwonder's code |
| arm_kinematics_node.launch.py | arm_kinematics | does not apply | does not apply | src/driver/arm_kinematics/launch/arm_kinematics_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| aurora930_launch.py | peripherals | does not apply | does not apply | src/peripherals/launch/include/aurora930_launch.py | custom (Hiwonder) | Hiwonder's code |
| automatic_pick.launch.py | example | slam/robot.launch.py | example/config/automatic_pick_roi.yaml | src/example/example/navigation_transport/automatic_pick.launch.py | custom (Hiwonder) | Hiwonder's code |
| automatic_pick.launch.py | large_models_examples | slam/robot.launch.py | large_models_examples/config/automatic_pick_roi.yaml | src/large_models_examples/large_models_examples/navigation_transport/automatic_pick.launch.py | custom (Hiwonder) | Hiwonder's code |
| automatic_transport.launch.py | large_models_examples | slam/robot.launch.py | large_models_examples/config/automatic_transport_roi.yaml | src/large_models_examples/large_models_examples/transport_dietitianl/automatic_transport.launch.py | custom (Hiwonder) | Hiwonder's code |
| body_circle.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/body_circle.launch.py | custom (Hiwonder) | Hiwonder's code |
| body_ik.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/body_ik.launch.py | custom (Hiwonder) | Hiwonder's code |
| body_wave.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/body_wave.launch.py | custom (Hiwonder) | Hiwonder's code |
| bringup.launch.py | bringup | controller/controller.launch.py; peripherals/depth_camera.launch.py; peripherals/lidar.launch.py; rosbridge_server/rosbridge_websocket_launch.xml; app/start_app.launch.py; peripherals/joystick_control.launch.py; controller/init_pose.launch.py | does not apply | src/bringup/launch/bringup.launch.py | custom (Hiwonder) | Hiwonder's code |
| bringup.launch.py | navigation | navigation/localization.launch.py (unless rtabmap is true); navigation/navigation_base.launch.py | navigation/config/nav2_params.yaml; navigation/maps/map_01.yaml | src/navigation/launch/include/bringup.launch.py | custom (Hiwonder) | Hiwonder's code |
| broken_line_walk.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/broken_line_walk.launch.py | custom (Hiwonder) | Hiwonder's code |
| color_detect_node.launch.py | example | peripherals/depth_camera.launch.py | example/config/roi.yaml | src/example/example/opencv_example/color_detect_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| color_position.launch.py | example | example/color_detect_node.launch.py; controller/controller.launch.py | does not apply | src/example/example/opencv_example/color_position.launch.py | custom (Hiwonder) | Hiwonder's code |
| color_recognition_node.launch.py | example | example/color_detect_node.launch.py; controller/controller.launch.py | does not apply | src/example/example/opencv_example/color_recognition_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| color_track_node.launch.py | example | controller/controller.launch.py; arm_kinematics/arm_kinematics_node.launch.py; example/color_detect_node.launch.py | does not apply | src/example/example/color_track/color_track_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| controller.launch.py | controller | peripherals/imu_filter.launch.py; controller/odom_publisher.launch.py; servo_controller/servo_controller.launch.py; arm_kinematics/arm_kinematics_node.launch.py; controller/move_controller.launch.py | controller/config/ekf.yaml | src/driver/controller/launch/controller.launch.py | custom (Hiwonder) | Hiwonder's code |
| cross_bridge.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | example/config/bridge_plane_distance.yaml | src/example/example/rgbd_example/cross_bridge.launch.py | custom (Hiwonder) | Hiwonder's code |
| cspc.launch.py | peripherals | does not apply | does not apply | src/peripherals/launch/include/cspc.launch.py | custom (Hiwonder) | Hiwonder's code |
| depth_camera.launch.py | peripherals | peripherals/aurora930_launch.py (if the camera type is aurora); peripherals/usb_cam.launch.py (if the camera type is any other word) | does not apply | src/peripherals/launch/depth_camera.launch.py | custom (Hiwonder) | Hiwonder's code |
| diagonally.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/diagonally.launch.py | custom (Hiwonder) | Hiwonder's code |
| display.launch.py | rospider_description | does not apply | rospider_description/rviz/view.rviz | src/simulations/rospider_description/launch/display.launch.py | custom (Hiwonder) | Hiwonder's code |
| face_track.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | does not apply | src/example/example/mediapipe_example/face_track.launch.py | custom (Hiwonder) | Hiwonder's code |
| finger_trajectory.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/mediapipe_example/finger_trajectory.launch.py | custom (Hiwonder) | Hiwonder's code |
| forward_and_rorate.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/forward_and_rorate.launch.py | custom (Hiwonder) | Hiwonder's code |
| garbage_classification.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py; controller/init_pose.launch.py | example/config/garbage_classification_roi.yaml | src/example/example/garbage_classification/garbage_classification.launch.py | custom (Hiwonder) | Hiwonder's code |
| hand_detect.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/mediapipe_example/hand_detect.launch.py | custom (Hiwonder) | Hiwonder's code |
| hand_gesture.launch.py | app | peripherals/depth_camera.launch.py (if debug is true); controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/hand_gesture.launch.py | custom (Hiwonder) | Hiwonder's code |
| hand_gesture.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | does not apply | src/example/example/mediapipe_example/hand_gesture.launch.py | custom (Hiwonder) | Hiwonder's code |
| height_adjustment.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/height_adjustment.launch.py | custom (Hiwonder) | Hiwonder's code |
| imu_filter.launch.py | peripherals | does not apply | peripherals/config/imu_calib.yaml | src/peripherals/launch/imu_filter.launch.py | custom (Hiwonder) | Hiwonder's code |
| imu_view.launch.py | peripherals | ros_robot_controller/ros_robot_controller.launch.py; rospider_description/robot_description.launch.py; peripherals/imu_filter.launch.py | peripherals/rviz/imu_view.rviz | src/peripherals/launch/imu_view.launch.py | custom (Hiwonder) | Hiwonder's code |
| init_pose.launch.py | controller | does not apply | controller/config/init_pose.yaml | src/driver/controller/launch/init_pose.launch.py | custom (Hiwonder) | Hiwonder's code |
| intelligent_kick_node.launch.py | app | peripherals/depth_camera.launch.py (if debug is true); controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/intelligent_kick_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| intelligent_pick.launch.py | example | slam/robot.launch.py | example/config/automatic_pick_roi.yaml | src/example/example/intelligent_transport/intelligent_pick.launch.py | custom (Hiwonder) | Hiwonder's code |
| intelligent_transport.launch.py | example | example/intelligent_pick.launch.py; navigation/bringup.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml; navigation/rviz/navigation_transport.rviz | src/example/example/intelligent_transport/intelligent_transport.launch.py | custom (Hiwonder) | Hiwonder's code |
| joystick_control.launch.py | peripherals | does not apply | does not apply | src/peripherals/launch/joystick_control.launch.py | custom (Hiwonder) | Hiwonder's code |
| kcf.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | does not apply | src/example/example/opencv_example/kcf.launch.py | custom (Hiwonder) | Hiwonder's code |
| kinematics_node.launch.py | kinematics | does not apply | does not apply | src/driver/kinematics/launch/kinematics_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| ld19.launch.py | peripherals | does not apply | does not apply | src/peripherals/launch/include/ld19.launch.py | custom (Hiwonder) | Hiwonder's code |
| left_and_right.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/left_and_right.launch.py | custom (Hiwonder) | Hiwonder's code |
| lidar.launch.py | peripherals | peripherals/ld19.launch.py | peripherals/config/lidar_filters_config.yaml | src/peripherals/launch/lidar.launch.py | custom (Hiwonder) | Hiwonder's code |
| lidar_node.launch.py | app | peripherals/lidar.launch.py (if debug is true); controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/lidar_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| lidar_view.launch.py | peripherals | rospider_description/robot_description.launch.py; peripherals/lidar.launch.py | peripherals/rviz/lidar_view.rviz | src/peripherals/launch/lidar_view.launch.py | custom (Hiwonder) | Hiwonder's code |
| line_following_node.launch.py | app | peripherals/lidar.launch.py (if debug is true); peripherals/depth_camera.launch.py (if debug is true); controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/line_following_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| llm_agent_progress.launch.py | large_models_examples | large_models/vocal_detect.launch.py; large_models/agent_process.launch.py; large_models/tts_node.launch.py | does not apply | src/large_models_examples/large_models_examples/function_calling/llm_agent_progress.launch.py | custom (Hiwonder) | Hiwonder's code |
| llm_color_track.launch.py | large_models_examples | app/object_tracking_node.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/llm_color_track.launch.py | custom (Hiwonder) | Hiwonder's code |
| llm_control_move.launch.py | large_models_examples | controller/controller.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/llm_control_move.launch.py | custom (Hiwonder) | Hiwonder's code |
| llm_control_progress.launch.py | large_models_examples | controller/controller.launch.py; peripherals/depth_camera.launch.py; peripherals/lidar.launch.py; navigation/navigation.launch.py; large_models_examples/llm_agent_progress.launch.py | navigation/rviz/navigation_controller.rviz | src/large_models_examples/large_models_examples/function_calling/llm_control_progress.launch.py | custom (Hiwonder) | Hiwonder's code |
| llm_visual_patrol.launch.py | large_models_examples | app/line_following_node.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/llm_visual_patrol.launch.py | custom (Hiwonder) | Hiwonder's code |
| localization.launch.py | navigation | does not apply | navigation/config/nav2_params.yaml | src/navigation/launch/include/localization.launch.py | custom (Hiwonder) | Hiwonder's code |
| mic_init.launch.py | xf_mic_asr_offline | does not apply | does not apply | src/xf_mic_asr_offline/launch/mic_init.launch.py | custom (Hiwonder) | Hiwonder's code |
| move_controller.launch.py | controller | does not apply | does not apply | src/driver/controller/launch/move_controller.launch.py | custom (Hiwonder) | Hiwonder's code |
| navigation.launch.py | navigation | slam/robot.launch.py; navigation/bringup.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml | src/navigation/launch/navigation.launch.py | custom (Hiwonder) | Hiwonder's code |
| navigation_base.launch.py | navigation | does not apply | navigation/config/nav2_controller_dwb.yaml; navigation/config/nav2_controller_teb.yaml; navigation/config/nav2_params.yaml | src/navigation/launch/include/navigation_base.launch.py | custom (Hiwonder) | Hiwonder's code |
| navigation_transport.launch.py | example | example/automatic_pick.launch.py; navigation/bringup.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml; navigation/rviz/navigation_transport.rviz | src/example/example/navigation_transport/navigation_transport.launch.py | custom (Hiwonder) | Hiwonder's code |
| navigation_transport.launch.py | large_models_examples | large_models_examples/automatic_pick.launch.py; navigation/bringup.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml | src/large_models_examples/large_models_examples/navigation_transport/navigation_transport.launch.py | custom (Hiwonder) | Hiwonder's code |
| object_classification.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py; arm_kinematics/arm_kinematics_node.launch.py | example/config/object_classification_plane_distance.yaml | src/example/example/rgbd_example/object_classification.launch.py | custom (Hiwonder) | Hiwonder's code |
| object_tracking_node.launch.py | app | peripherals/depth_camera.launch.py (if debug is true); controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/object_tracking_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| object_volume_measurement.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | example/config/object_classification_plane_distance.yaml | src/example/example/rgbd_example/object_volume_measurement.launch.py | custom (Hiwonder) | Hiwonder's code |
| odom_publisher.launch.py | controller | rospider_description/robot_description.launch.py; ros_robot_controller/ros_robot_controller.launch.py | does not apply | src/driver/controller/launch/odom_publisher.launch.py | custom (Hiwonder) | Hiwonder's code |
| oled.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/oled.launch.py | custom (Hiwonder) | Hiwonder's code |
| pose_control.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | does not apply | src/example/example/mediapipe_example/pose_control.launch.py | custom (Hiwonder) | Hiwonder's code |
| posture_adjustment.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/posture_adjustment.launch.py | custom (Hiwonder) | Hiwonder's code |
| prevent_falling.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py | example/config/plane_distance.yaml | src/example/example/rgbd_example/prevent_falling.launch.py | custom (Hiwonder) | Hiwonder's code |
| rf2o_laser_odometry.launch.py | controller | does not apply | does not apply | src/driver/controller/launch/rf2o_laser_odometry.launch.py | custom (Hiwonder) | Hiwonder's code |
| ripple_gait.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/ripple_gait.launch.py | custom (Hiwonder) | Hiwonder's code |
| robot.launch.py | slam | controller/controller.launch.py; peripherals/depth_camera.launch.py; peripherals/lidar.launch.py (unless use_depth_camera is true); peripherals/joystick_control.launch.py (if use_joy is true); controller/init_pose.launch.py; controller/rf2o_laser_odometry.launch.py | does not apply | src/slam/launch/include/robot.launch.py | custom (Hiwonder) | Hiwonder's code |
| robot_description.launch.py | rospider_description | rospider_description/rviz.launch.py (if use_rviz is true) | rospider_description/rviz/view.rviz | src/simulations/rospider_description/launch/robot_description.launch.py | custom (Hiwonder) | Hiwonder's code |
| ros_robot_controller.launch.py | ros_robot_controller | does not apply | does not apply | src/driver/ros_robot_controller/launch/ros_robot_controller.launch.py | custom (Hiwonder) | Hiwonder's code |
| rosbridge_websocket_launch.xml | rosbridge_server | does not apply | does not apply | not in the maker's workspace; installed under /opt/ros/humble/share/rosbridge_server | off the shelf | inferred |
| rtabmap.launch.py | navigation | does not apply | does not apply | src/navigation/launch/include/rtabmap.launch.py | custom (Hiwonder) | Hiwonder's code |
| rtabmap.launch.py | slam | does not apply | does not apply | src/slam/launch/include/rtabmap.launch.py | custom (Hiwonder) | Hiwonder's code |
| rtabmap_navigation.launch.py | navigation | slam/robot.launch.py; navigation/bringup.launch.py; navigation/rtabmap.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml | src/navigation/launch/rtabmap_navigation.launch.py | custom (Hiwonder) | Hiwonder's code |
| rtabmap_slam.launch.py | slam | slam/robot.launch.py; slam/rtabmap.launch.py | does not apply | src/slam/launch/rtabmap_slam.launch.py | custom (Hiwonder) | Hiwonder's code |
| rtabmapviz.launch.py | navigation | does not apply | does not apply | src/navigation/launch/rtabmapviz.launch.py | custom (Hiwonder) | Hiwonder's code |
| rviz.launch.py | rospider_description | does not apply | rospider_description/rviz/view.rviz | src/simulations/rospider_description/launch/rviz.launch.py | custom (Hiwonder) | Hiwonder's code |
| rviz_navigation.launch.py | navigation | does not apply | navigation/rviz/navigation.rviz | src/navigation/launch/rviz_navigation.launch.py | custom (Hiwonder) | Hiwonder's code |
| rviz_rtabmap.launch.py | slam | does not apply | slam/rviz/rtabmap.rviz | src/slam/launch/rviz_rtabmap.launch.py | custom (Hiwonder) | Hiwonder's code |
| rviz_rtabmap_navigation.launch.py | navigation | does not apply | navigation/rviz/rtabmap.rviz | src/navigation/launch/rviz_rtabmap_navigation.launch.py | custom (Hiwonder) | Hiwonder's code |
| rviz_slam.launch.py | slam | does not apply | slam/rviz/slam.rviz | src/slam/launch/rviz_slam.launch.py | custom (Hiwonder) | Hiwonder's code |
| self_balancing_node.launch.py | app | controller/controller.launch.py (if debug is true) | does not apply | src/app/launch/self_balancing_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| servo_controller.launch.py | servo_controller | does not apply | servo_controller/config/servo_controller.yaml | src/driver/servo_controller/launch/servo_controller.launch.py | custom (Hiwonder) | Hiwonder's code |
| slam.launch.py | slam | slam/robot.launch.py; slam/slam_base.launch.py | does not apply | src/slam/launch/slam.launch.py | custom (Hiwonder) | Hiwonder's code |
| slam_base.launch.py | slam | does not apply | slam/config/slam.yaml | src/slam/launch/include/slam_base.launch.py | custom (Hiwonder) | Hiwonder's code |
| speed_control.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/speed_control.launch.py | custom (Hiwonder) | Hiwonder's code |
| square_walk.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/square_walk.launch.py | custom (Hiwonder) | Hiwonder's code |
| start.launch.py | large_models | large_models/vocal_detect.launch.py; large_models/agent_process.launch.py; large_models/tts_node.launch.py | does not apply | src/large_models/large_models/launch/start.launch.py | custom (Hiwonder) | Hiwonder's code |
| start_app.launch.py | app | app/lidar_node.launch.py; app/line_following_node.launch.py; app/hand_gesture.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | does not apply | src/app/launch/start_app.launch.py | custom (Hiwonder) | Hiwonder's code |
| startup_test.launch.py | xf_mic_asr_offline | xf_mic_asr_offline/mic_init.launch.py | does not apply | src/xf_mic_asr_offline/launch/startup_test.launch.py | custom (Hiwonder) | Hiwonder's code |
| teleop_key_control.launch.py | peripherals | does not apply | does not apply | src/peripherals/launch/teleop_key_control.launch.py | custom (Hiwonder) | Hiwonder's code |
| track_and_grab.launch.py | example | peripherals/depth_camera.launch.py; controller/controller.launch.py; arm_kinematics/arm_kinematics_node.launch.py | does not apply | src/example/example/rgbd_example/track_and_grab.launch.py | custom (Hiwonder) | Hiwonder's code |
| transport_dietitianl.launch.py | large_models_examples | large_models_examples/automatic_transport.launch.py; navigation/bringup.launch.py | slam/maps/&lt;map>.yaml; navigation/config/nav2_params.yaml; navigation/rviz/transport_dietitianl.rviz | src/large_models_examples/large_models_examples/transport_dietitianl/transport_dietitianl.launch.py | custom (Hiwonder) | Hiwonder's code |
| tripod_gait.launch.py | example | controller/controller.launch.py | does not apply | src/example/example/body_control/tripod_gait.launch.py | custom (Hiwonder) | Hiwonder's code |
| tts_node.launch.py | large_models | does not apply | does not apply | src/large_models/large_models/launch/tts_node.launch.py | custom (Hiwonder) | Hiwonder's code |
| usb_cam.launch.py | peripherals | does not apply | peripherals/config/usb_cam_param.yaml | src/peripherals/launch/include/usb_cam.launch.py | custom (Hiwonder) | Hiwonder's code |
| vllm_navigation.launch.py | large_models_examples | navigation/navigation.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/vllm_navigation.launch.py | custom (Hiwonder) | Hiwonder's code |
| vllm_navigation_transport.launch.py | large_models_examples | large_models_examples/navigation_transport.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/navigation_transport/vllm_navigation_transport.launch.py | custom (Hiwonder) | Hiwonder's code |
| vllm_track.launch.py | large_models_examples | slam/robot.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/vllm_track.launch.py | custom (Hiwonder) | Hiwonder's code |
| vllm_transport_dietitianl.launch.py | large_models_examples | large_models_examples/transport_dietitianl.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/transport_dietitianl/vllm_transport_dietitianl.launch.py | custom (Hiwonder) | Hiwonder's code |
| vllm_with_camera.launch.py | large_models_examples | controller/controller.launch.py; peripherals/depth_camera.launch.py; large_models/start.launch.py | does not apply | src/large_models_examples/large_models_examples/vllm_with_camera.launch.py | custom (Hiwonder) | Hiwonder's code |
| vocal_detect.launch.py | large_models | does not apply | does not apply | src/large_models/large_models/launch/vocal_detect.launch.py | custom (Hiwonder) | Hiwonder's code |
| voice_control_move.launch.py | xf_mic_asr_offline | controller/controller.launch.py; xf_mic_asr_offline/mic_init.launch.py; controller/init_pose.launch.py | does not apply | src/xf_mic_asr_offline/launch/voice_control_move.launch.py | custom (Hiwonder) | Hiwonder's code |
| yolo_detect.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/yolo_detect/yolo_detect.launch.py | custom (Hiwonder) | Hiwonder's code |
| yolo_detect_demo.launch.py | example | peripherals/depth_camera.launch.py | does not apply | src/example/example/yolo_detect/yolo_detect_demo.launch.py | custom (Hiwonder) | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Nodes, each beside the launch files that start it: 117 rows</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=started_by,name,package,starts_at_boot,known_by sort=started_by notes=no -->
| Started by | Node | Package | Runs after a normal start | Known by |
|---|---|---|---|---|
| app/hand_gesture.launch.py | /hand_gesture | app | yes (measured) | Hiwonder's code |
| app/hand_gesture.launch.py | /hand_trajectory | app | yes (measured) | Hiwonder's code |
| app/intelligent_kick_node.launch.py | /intelligent_kick | app | yes (measured) | Hiwonder's code |
| app/lidar_node.launch.py | /lidar_app | app | yes (measured) | Hiwonder's code |
| app/line_following_node.launch.py; large_models_examples/llm_control_progress.launch.py | /line_following | app | yes (measured) | Hiwonder's code |
| app/object_tracking_node.launch.py | /object_tracking | app | no | Hiwonder's code |
| app/self_balancing_node.launch.py | /self_balancing | app | yes (measured) | Hiwonder's code |
| app/start_app.launch.py | /perform_actions | app | yes (measured) | Hiwonder's code |
| app/start_app.launch.py; app/lidar_node.launch.py; app/line_following_node.launch.py; app/hand_gesture.launch.py; app/intelligent_kick_node.launch.py; peripherals/joystick_control.launch.py | /controller_client | controller | yes (measured) | Hiwonder's code |
| arm_kinematics/arm_kinematics_node.launch.py | /arm_kinematics | arm_kinematics | yes (measured) | Hiwonder's code |
| bringup/bringup.launch.py | /startup | bringup | yes | Hiwonder's code |
| bringup/bringup.launch.py | /web_video_server | web_video_server | yes | measured |
| bringup/bringup.launch.py | /_web_video_server | web_video_server | yes | measured |
| controller/controller.launch.py | /oled_show | controller | yes | Hiwonder's code |
| controller/controller.launch.py | /ekf_filter_node | robot_localization | yes | measured |
| controller/controller.launch.py | /transform_listener_impl_&lt;random> | tf2_ros | yes | measured |
| controller/init_pose.launch.py | /init_pose | controller | yes (measured) | Hiwonder's code |
| controller/move_controller.launch.py | /controller | controller | yes (measured) | Hiwonder's code |
| controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | /step_controller | controller | yes (measured) | Hiwonder's code |
| controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | /joint_control | kinematics | yes (measured) | Hiwonder's code |
| controller/odom_publisher.launch.py | /odom_publisher | controller | no | Hiwonder's code |
| controller/rf2o_laser_odometry.launch.py | /rf2o_laser_odometry | rf2o_laser_odometry | no | Hiwonder's code |
| example/apriltag_position.launch.py | /apriltag_position | example | no | Hiwonder's code |
| example/apriltag_recognition.launch.py; example/intelligent_transport.launch.py | /apriltag_detect | example | no | Hiwonder's code |
| example/apriltag_track.launch.py | /object_tracking | example | no | Hiwonder's code |
| example/ar.launch.py | /ar | example | no | Hiwonder's code |
| example/automatic_pick.launch.py | /automatic_pick | example | no | Hiwonder's code |
| example/body_circle.launch.py | /body_circle | example | no | Hiwonder's code |
| example/body_ik.launch.py | /body_ik | example | no | Hiwonder's code |
| example/body_wave.launch.py | /body_wave | example | no | Hiwonder's code |
| example/broken_line_walk.launch.py | /broken_line_walk | example | no | Hiwonder's code |
| example/color_detect_node.launch.py | /color_detect | example | no | Hiwonder's code |
| example/color_position.launch.py | /color_position | example | no | Hiwonder's code |
| example/color_recognition_node.launch.py | /color_recognition | example | no | Hiwonder's code |
| example/color_track_node.launch.py | /color_track | example | no | Hiwonder's code |
| example/cross_bridge.launch.py | /cross_bridge | example | no | Hiwonder's code |
| example/diagonally.launch.py | /diagonally | example | no | Hiwonder's code |
| example/face_track.launch.py | /face_tracking | example | no | Hiwonder's code |
| example/finger_trajectory.launch.py | /finger_trajectory | example | no | Hiwonder's code |
| example/forward_and_rorate.launch.py | /forward_and_rorate | example | no | Hiwonder's code |
| example/garbage_classification.launch.py | /garbage_classification | example | no | Hiwonder's code |
| example/hand_detect.launch.py | /hand_detect | example | no | Hiwonder's code |
| example/hand_gesture.launch.py | /hand_gesture | example | no | Hiwonder's code |
| example/height_adjustment.launch.py | /height_adjustment | example | no | Hiwonder's code |
| example/intelligent_pick.launch.py | /automatic_pick | example | no | Hiwonder's code |
| example/intelligent_transport.launch.py | /navigation_transport | example | no | Hiwonder's code |
| example/kcf.launch.py | /kcf_track | example | no | Hiwonder's code |
| example/left_and_right.launch.py | /left_and_right | example | no | Hiwonder's code |
| example/navigation_transport.launch.py | /navigation_transport | example | no | Hiwonder's code |
| example/object_classification.launch.py | /object_classification | example | no | Hiwonder's code |
| example/object_volume_measurement.launch.py | /object_classification | example | no | Hiwonder's code |
| example/oled.launch.py | /oled | example | no | Hiwonder's code |
| example/pose_control.launch.py | /pose_control_node | example | no | Hiwonder's code |
| example/posture_adjustment.launch.py | /posture_adjustment | example | no | Hiwonder's code |
| example/prevent_falling.launch.py | /prevent_falling | example | no | Hiwonder's code |
| example/ripple_gait.launch.py | /ripple_gait | example | no | Hiwonder's code |
| example/speed_control.launch.py | /speed_control | example | no | Hiwonder's code |
| example/square_walk.launch.py | /square_walk | example | no | Hiwonder's code |
| example/track_and_grab.launch.py | /track_and_grab | example | no | Hiwonder's code |
| example/tripod_gait.launch.py | /tripod_gait | example | no | Hiwonder's code |
| example/yolo_detect.launch.py; example/garbage_classification.launch.py | /yolo | example | no | Hiwonder's code |
| example/yolo_detect_demo.launch.py | /yolo_detect_demo | example | no | Hiwonder's code |
| large_models/agent_process.launch.py | /agent_process | large_models | no | Hiwonder's code |
| large_models/tts_node.launch.py | /tts_node | large_models | no | Hiwonder's code |
| large_models/vocal_detect.launch.py | /vocal_detect | large_models | no | Hiwonder's code |
| large_models_examples/automatic_pick.launch.py | /automatic_pick | large_models_examples | no | Hiwonder's code |
| large_models_examples/automatic_transport.launch.py | /automatic_transport | large_models_examples | no | Hiwonder's code |
| large_models_examples/llm_agent_progress.launch.py | /llm_control_move | large_models_examples | no | Hiwonder's code |
| large_models_examples/llm_color_track.launch.py | /llm_color_track | large_models_examples | no | Hiwonder's code |
| large_models_examples/llm_control_move.launch.py | /llm_control_move | large_models_examples | no | Hiwonder's code |
| large_models_examples/llm_visual_patrol.launch.py | /llm_line_following | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_navigation.launch.py | /vllm_navigation | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_navigation.launch.py; large_models_examples/transport_dietitianl.launch.py; large_models_examples/llm_control_progress.launch.py; large_models_examples/navigation_transport.launch.py | /navigation_controller | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_navigation_transport.launch.py | /vllm_navigation | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_track.launch.py | /vllm_track | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_transport_dietitianl.launch.py | /vllm_transport_dietitianl | large_models_examples | no | Hiwonder's code |
| large_models_examples/vllm_with_camera.launch.py | /vllm_with_camera | large_models_examples | no | Hiwonder's code |
| navigation/bringup.launch.py | /nav2_container | rclcpp_components | no | Hiwonder's code |
| navigation/localization.launch.py | /map_server | nav2_map_server | no | Hiwonder's code |
| navigation/localization.launch.py | /amcl | nav2_amcl | no | Hiwonder's code |
| navigation/localization.launch.py | /lifecycle_manager_localization | nav2_lifecycle_manager | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /controller_server | nav2_controller | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /smoother_server | nav2_smoother | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /planner_server | nav2_planner | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /behavior_server | nav2_behaviors | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /bt_navigator | nav2_bt_navigator | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /waypoint_follower | nav2_waypoint_follower | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /velocity_smoother | nav2_velocity_smoother | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /lifecycle_manager_navigation | nav2_lifecycle_manager | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /local_costmap/local_costmap | nav2_costmap_2d | no | Hiwonder's code |
| navigation/navigation_base.launch.py | /global_costmap/global_costmap | nav2_costmap_2d | no | Hiwonder's code |
| peripherals/aurora930_launch.py | /aurora/aurora | deptrum-ros-driver-aurora930 | yes | measured |
| peripherals/aurora930_launch.py | /static_transform_publisher_&lt;random> | tf2_ros | yes | measured |
| peripherals/imu_filter.launch.py | /imu_calib | imu_calib | yes | measured |
| peripherals/imu_filter.launch.py | /imu_filter | imu_filter_madgwick | yes | measured |
| peripherals/imu_view.launch.py | /tf_broadcaster_imu | peripherals | no | Hiwonder's code |
| peripherals/joystick_control.launch.py | /joystick_control | peripherals | yes (measured) | Hiwonder's code |
| peripherals/ld19.launch.py | /LD19 | ldlidar_stl_ros2 | yes | measured |
| peripherals/lidar.launch.py | /scan_to_scan_filter_chain | laser_filters | yes | measured |
| peripherals/teleop_key_control.launch.py | /teleop_key_control | peripherals | no | Hiwonder's code |
| ros_robot_controller/ros_robot_controller.launch.py | /ros_robot_controller | ros_robot_controller | yes (measured) | Hiwonder's code |
| rosbridge_server/rosbridge_websocket_launch.xml | /rosbridge_websocket | rosbridge_server | yes | measured |
| rosbridge_server/rosbridge_websocket_launch.xml | /rosapi | rosapi | yes | measured |
| rosbridge_server/rosbridge_websocket_launch.xml | /rosapi_params | rosapi | yes | measured |
| rospider_description/robot_description.launch.py | /joint_state_publisher | joint_state_publisher | yes | measured |
| rospider_description/robot_description.launch.py | /robot_state_publisher | robot_state_publisher | yes | measured |
| servo_controller/servo_controller.launch.py | /controller_manager | servo_controller | yes (measured) | Hiwonder's code |
| servo_controller/servo_controller.launch.py | /servo_manager | servo_controller | yes (measured) | Hiwonder's code |
| slam/rtabmap.launch.py; navigation/rtabmap.launch.py | /rtabmap | rtabmap_slam | no | Hiwonder's code |
| slam/rtabmap.launch.py; navigation/rtabmap.launch.py | /rgbd_sync | rtabmap_sync | no | Hiwonder's code |
| slam/slam_base.launch.py | /slam_toolbox | slam_toolbox | no | Hiwonder's code |
| the script /home/ubuntu/software/slam.sh of the desktop icon SLAM | /map_save_node | slam | no | Hiwonder's code |
| xf_mic_asr_offline/mic_init.launch.py | /asr_node | xf_mic_asr_offline | no | Hiwonder's code |
| xf_mic_asr_offline/mic_init.launch.py | /asr_node | xf_mic_asr_offline | no | Hiwonder's code |
| xf_mic_asr_offline/mic_init.launch.py | /awake_node | xf_mic_asr_offline | no | Hiwonder's code |
| xf_mic_asr_offline/mic_init.launch.py | /voice_control | xf_mic_asr_offline | no | Hiwonder's code |
| xf_mic_asr_offline/voice_control_move.launch.py; xf_mic_asr_offline/startup_test.launch.py | /voice_control_move | xf_mic_asr_offline | no | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Arguments and environment variables

A launch file takes its settings from the arguments that you type and from variables of the shell. The variable that matters most is `need_compile`. Most launch files read it
and stop with an error without it, so start them from a shell that has loaded the maker's settings. `depth_camera.launch.py` also reads `DEPTH_CAMERA_TYPE`: `aurora` starts the depth camera, any
other word the USB camera. `slam.launch.py`, `navigation.launch.py` and others read `HOST` and `MASTER`, the names of the robot and of the leading robot when
[several robots](ros2-basics.md#several-robots-in-one-network) work together.

Not every argument does something. The lidar's launch file, for example, accepts `lidar_frame` and does not use it. The notes under the tables of the groups name others.

The values of the variables are on [configuration](../software/configuration.md), and those of parameters handed to a node on [parameters](ros2-parameters.md). The names that the
launch files at power-on change (remappings) are on [ROS 2 set-up](../rebuild/ros-setup.md#remappings-at-power-on).

How this is known: Hiwonder's code.

<details>
<summary>Arguments, variables and conflicts: all 109 launch files</summary>

<!-- BEGIN GENERATED table file=data/api/launch-files.yaml columns=name,package,arguments,environment,conflicts_with sort=name notes=no -->
| Launch file | Package | Arguments | Environment variables read | Conflicts with |
|---|---|---|---|---|
| agent_process.launch.py | large_models | camera_topic=/depth_cam/rgb/image_raw | does not apply | does not apply |
| apriltag_position.launch.py | example | enable_display=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| apriltag_recognition.launch.py | example | enable_display | need_compile | The robot's own programs: it starts the camera driver a second time. |
| apriltag_track.launch.py | example | enable_display=false; target_tag | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| ar.launch.py | example | model | need_compile | The robot's own programs: it starts the camera driver a second time. |
| arm_kinematics_node.launch.py | arm_kinematics | does not apply | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| aurora930_launch.py | peripherals | does not apply | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| automatic_pick.launch.py | example | debug=false; broadcast=false; enable_display=true; place_without_color=true; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| automatic_pick.launch.py | large_models_examples | debug=false; enable_display=true; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| automatic_transport.launch.py | large_models_examples | debug=false; enable_display=true; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| body_circle.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| body_ik.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| body_wave.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| bringup.launch.py | bringup | does not apply | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| bringup.launch.py | navigation | rtabmap=false; namespace=(empty); use_namespace=false; map=(the file navigation/maps/map_01.yaml); use_sim_time=false; autostart=true; params_file=(the file navigation/config/nav2_params.yaml); log_level=info; use_teb=true | need_compile | does not apply |
| broken_line_walk.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| color_detect_node.launch.py | example | enable_display; enable_roi_display; use_depth_cam | need_compile | The robot's own programs: it starts the camera driver a second time. |
| color_position.launch.py | example | color | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| color_recognition_node.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| color_track_node.launch.py | example | enable_display=true; start | MACHINE_TYPE; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| controller.launch.py | controller | namespace=(empty); use_namespace=false; use_sim_time=false; enable_odom=true; map_frame=map; odom_frame=odom; base_frame=base_footprint; imu_frame=imu_link; frame_prefix=(empty) | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| cross_bridge.launch.py | example | debug=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| cspc.launch.py | peripherals | serial_port=/dev/ttyTHS1; serial_baudrate=230400; frame_id=lidar_frame; version=4 | does not apply | The lidar driver, because both would open the same serial port. |
| depth_camera.launch.py | peripherals | depth_camera_name=depth_cam; tf_prefix=(empty); app=false | DEPTH_CAMERA_TYPE; need_compile | The robot's own programs: what it starts already runs after a normal start. |
| diagonally.launch.py | example | direction | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| display.launch.py | rospider_description | frame_prefix=(empty); use_sim_time=true; namespace=(empty); use_namespace=false | need_compile | does not apply |
| face_track.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| finger_trajectory.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the camera driver a second time. |
| forward_and_rorate.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| garbage_classification.launch.py | example | start=true; debug=false; broadcast=false; enable_display=false; yolo=yolov8 | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| hand_detect.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the camera driver a second time. |
| hand_gesture.launch.py | app | debug=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| hand_gesture.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| height_adjustment.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| imu_filter.launch.py | peripherals | does not apply | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| imu_view.launch.py | peripherals | does not apply | need_compile | The robot's own programs: it starts the control board driver a second time. |
| init_pose.launch.py | controller | namespace=(empty); use_namespace=false; action_name=(empty) | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| intelligent_kick_node.launch.py | app | debug=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| intelligent_pick.launch.py | example | debug=false; broadcast=false; enable_display=true; place_without_color=false; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| intelligent_transport.launch.py | example | map=map_03; debug=false; broadcast=false; place_without_color=false; place_position=[1.0, 1.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| joystick_control.launch.py | peripherals | init=true; slam=false; rtabmap=true; remap_cmd_vel=controller/cmd_vel | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| kcf.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| kinematics_node.launch.py | kinematics | does not apply | does not apply | does not apply |
| ld19.launch.py | peripherals | lidar_frame=lidar_frame; scan_raw=scan_raw | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| left_and_right.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| lidar.launch.py | peripherals | lidar_frame=lidar_frame; scan_raw=scan_raw; scan_topic=scan | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| lidar_node.launch.py | app | debug=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| lidar_view.launch.py | peripherals | does not apply | need_compile | The robot's own programs: it starts the lidar driver a second time. |
| line_following_node.launch.py | app | debug=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| llm_agent_progress.launch.py | large_models_examples | function=default; mode=1; interruption=False; camera_topic=/depth_cam/rgb/image_raw; use_depth_cam=False; transport_debug=none | does not apply | does not apply |
| llm_color_track.launch.py | large_models_examples | mode=1 | does not apply | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| llm_control_move.launch.py | large_models_examples | mode=1 | does not apply | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| llm_control_progress.launch.py | large_models_examples | use_depth_cam=True; camera_topic=(the color picture of the camera); map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); function=default | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver and lidar driver a second time, without function:=navigation also line_following, with it the gamepad program. |
| llm_visual_patrol.launch.py | large_models_examples | mode=1 | does not apply | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver and lidar driver a second time. |
| localization.launch.py | navigation | namespace=(empty); map (required); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false | does not apply | does not apply |
| mic_init.launch.py | xf_mic_asr_offline | appid; enable_setting; confidence; seconds_per_order; chinese_awake_words=xiao3 huan4 xiao3 huan4; english_awake_words=hello hi wonder; language=(value of the variable ASR_LANGUAGE) | ASR_LANGUAGE; MIC_TYPE | does not apply |
| move_controller.launch.py | controller | namespace=(empty); use_namespace=false | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| navigation.launch.py | navigation | sim=false; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); use_teb=true | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| navigation_base.launch.py | navigation | namespace=(empty); use_sim_time=false; params_file=(the file navigation/config/nav2_params.yaml); autostart=true; container_name=nav2_container; use_namespace=false; use_teb=true | need_compile | does not apply |
| navigation_transport.launch.py | example | map=map_01; debug=false; broadcast=false; place_without_color=true; place_position=[0.2, 0.0, 0.0, 0.0, 0.0]; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| navigation_transport.launch.py | large_models_examples | map=map_01; debug=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| object_classification.launch.py | example | start=true; category=shape; debug=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| object_tracking_node.launch.py | app | debug=false | need_compile | With debug:=true the robot's own programs, because it then starts the camera driver, control board driver, servo, arm and walking programs a second time. |
| object_volume_measurement.launch.py | example | start=true; category=shape; debug=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| odom_publisher.launch.py | controller | namespace=(empty); use_namespace=false; odom_frame=odom; base_frame=base_footprint; imu_frame=imu_link; frame_prefix=(empty) | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| oled.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| pose_control.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| posture_adjustment.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| prevent_falling.launch.py | example | debug=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| rf2o_laser_odometry.launch.py | controller | does not apply | does not apply | does not apply |
| ripple_gait.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| robot.launch.py | slam | sim=true; master_name=/; robot_name=/; depth_camera_name=depth_cam; use_joy=true; use_depth_camera=false; action_name=slam; rtabmap_name=false | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| robot_description.launch.py | rospider_description | use_gui=true; use_rviz=true; frame_prefix=(empty); use_sim_time=true; namespace=(empty); use_namespace=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| ros_robot_controller.launch.py | ros_robot_controller | imu_frame=imu_link | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| rosbridge_websocket_launch.xml | rosbridge_server | port; url_path; retry_startup_delay; fragment_timeout; delay_between_messages; max_message_size; unregister_timeout; use_compression; call_services_in_new_thread; default_call_service_timeout; send_action_goals_in_new_thread; params_timeout; bson_only_mode | does not apply | The robot's own programs: what it starts already runs after a normal start. |
| rtabmap.launch.py | navigation | use_sim_time=false; qos=2 | does not apply | does not apply |
| rtabmap.launch.py | slam | use_sim_time=false; qos=2 | does not apply | does not apply |
| rtabmap_navigation.launch.py | navigation | sim=false; map=(empty); master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| rtabmap_slam.launch.py | slam | sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST); rtabmap_name=true | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| rtabmapviz.launch.py | navigation | does not apply | does not apply | does not apply |
| rviz.launch.py | rospider_description | namespace=(empty); use_namespace=false; rviz_config=(the file rospider_description/rviz/view.rviz) | need_compile | does not apply |
| rviz_navigation.launch.py | navigation | does not apply | need_compile | does not apply |
| rviz_rtabmap.launch.py | slam | does not apply | need_compile | does not apply |
| rviz_rtabmap_navigation.launch.py | navigation | does not apply | need_compile | does not apply |
| rviz_slam.launch.py | slam | does not apply | need_compile | does not apply |
| self_balancing_node.launch.py | app | debug=false | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| servo_controller.launch.py | servo_controller | base_frame=(empty) | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| slam.launch.py | slam | enable_save=true; slam_method=slam_toolbox; sim=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| slam_base.launch.py | slam | enable_save=true; use_sim_time=false; map_frame=map; odom_frame=odom; base_frame=base_footprint; scan_topic=scan | need_compile | does not apply |
| speed_control.launch.py | example | stride; period | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| square_walk.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| start.launch.py | large_models | mode=1; camera_topic=/depth_cam/rgb/image_raw | does not apply | does not apply |
| start_app.launch.py | app | does not apply | need_compile | The robot's own programs: what it starts already runs after a normal start. |
| startup_test.launch.py | xf_mic_asr_offline | does not apply | need_compile | does not apply |
| teleop_key_control.launch.py | peripherals | does not apply | does not apply | Any other program that commands walking. |
| track_and_grab.launch.py | example | start=true; color=red | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| transport_dietitianl.launch.py | large_models_examples | map=map_01; debug=false; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| tripod_gait.launch.py | example | does not apply | need_compile | The robot's own programs: it starts the control board driver and servo, arm and walking programs a second time. |
| tts_node.launch.py | large_models | does not apply | does not apply | does not apply |
| usb_cam.launch.py | peripherals | does not apply | need_compile | does not apply |
| vllm_navigation.launch.py | large_models_examples | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| vllm_navigation_transport.launch.py | large_models_examples | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| vllm_track.launch.py | large_models_examples | mode=1 | HOST; MASTER | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| vllm_transport_dietitianl.launch.py | large_models_examples | mode=1; map=map_01; master_name=(value of the variable MASTER); robot_name=(value of the variable HOST) | HOST; MASTER; need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs, camera driver, lidar driver and gamepad program a second time. |
| vllm_with_camera.launch.py | large_models_examples | mode=1; camera_topic=depth_cam/rgb/image_raw | does not apply | The robot's own programs: it starts the control board driver, servo, arm and walking programs and camera driver a second time. |
| vocal_detect.launch.py | large_models | mode=1; enable_wakeup=true; awake_method=(value of the variable MIC_TYPE); chinese_awake_words=xiao3 huan4 xiao3 huan4; enable_setting=false | MIC_TYPE | does not apply |
| voice_control_move.launch.py | xf_mic_asr_offline | move | need_compile | The robot's own programs: it starts the control board driver, servo, arm and walking programs a second time. |
| yolo_detect.launch.py | example | camera_topic=/depth_cam/rgb/image_raw; model_name=yolo26n; conf=0.8; model_size=320 | need_compile | The robot's own programs: it starts the camera driver a second time. |
| yolo_detect_demo.launch.py | example | conf=0.5; model_name=yolo26n; model_size=320 | need_compile | The robot's own programs: it starts the camera driver a second time. |
<!-- END GENERATED -->

</details>

### The list as the robot printed it

To list the launch files of your own robot, give this command in the container. It only reads, and it was run on the examined robot:

```sh
cd /home/ubuntu/ros2_ws/src && find . \( -name "*launch*.py" -o -name "*.launch.xml" -o -name "*.launch.yaml" \) -not -path "*/.git/*" | sort
```

There it printed the paths of 108 launch files, which are kept in
[workspace-launch-files.txt](../evidence/2026-12-29-computer-and-container/workspace-launch-files.txt). The 109th on this page, `rosbridge_websocket_launch.xml`, is missing there
because it is installed outside the maker's workspace.

How this is known: measured on 2026-12-29.

**Next:** this chapter ends here. Go on with [start-up](../software/startup.md) to see how the computer comes to run these files at power-on, or go back to [maker applications](maker-applications.md) for what the programs behind them do and how to leave them.

## Open questions

None of the files that run only by hand has been started on the examined robot. So the purposes given here are what the code says, and a file may still fail or behave otherwise. It is
also not known which files the maker means for owners.

<!-- BEGIN GENERATED unknowns files=data/api/launch-files.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **What each one starts:** enter any part that is present in a file but switched off, and what switches it.
- TODO(robot-on): **Arguments and environment variables:** save what each launch file reports when asked with `ros2 launch --show-args`.
- TODO(robot-on): **Starting a launch file by hand:** enter one tested example: stop what is in the way, start the launch file, check that it worked, end it, start the robot's normal programs again.
- TODO(robot-on): **Starting a launch file by hand:** enter what is left running after a launch file is ended with Ctrl+C.
- TODO(robot-on): **Launch files by job:** except `automatic_transport.launch.py`, `transport_dietitianl.launch.py` and `vllm_transport_dietitianl.launch.py`, which must not be started as delivered, start each launch file that is not used at every start once, with the robot on a stand, feet clear, the robot's own programs stopped and a hand at the power switch, and enter whether it works on the examined robot.
- TODO(ask-maker): which launch files are meant for owners to use and which are left over from other robots of the maker.
- TODO(ask-maker): whether the launch files differ on robots sold with another computer.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>13 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>140 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/app/launch/hand_gesture.launch.py
  - src/bringup/launch/bringup.launch.py
  - src/app/launch/intelligent_kick_node.launch.py
  - src/app/launch/lidar_node.launch.py
  - src/app/launch/line_following_node.launch.py
  - src/app/launch/self_balancing_node.launch.py
  - src/app/launch/start_app.launch.py
  - src/driver/arm_kinematics/launch/arm_kinematics_node.launch.py
  - src/driver/controller/launch/controller.launch.py
  - src/driver/controller/launch/init_pose.launch.py
  - src/driver/controller/launch/move_controller.launch.py
  - src/driver/controller/launch/odom_publisher.launch.py
  - src/driver/ros_robot_controller/launch/ros_robot_controller.launch.py
  - src/driver/servo_controller/launch/servo_controller.launch.py
  - src/peripherals/launch/imu_filter.launch.py
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/joystick_control.launch.py
  - src/simulations/rospider_description/launch/robot_description.launch.py
  - src/driver/servo_controller/servo_controller/controller_manager.py the subscription to joint_controller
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
  - src/example/example/body_control/body_circle.launch.py
  - src/example/example/body_control/body_ik.launch.py
  - src/example/example/body_control/body_wave.launch.py
  - src/example/example/body_control/broken_line_walk.launch.py
  - src/example/example/body_control/diagonally.launch.py
  - src/example/example/body_control/forward_and_rorate.launch.py
  - src/example/example/body_control/height_adjustment.launch.py
  - src/example/example/body_control/left_and_right.launch.py
  - src/example/example/body_control/oled.launch.py
  - src/example/example/body_control/posture_adjustment.launch.py
  - src/example/example/body_control/ripple_gait.launch.py
  - src/example/example/body_control/speed_control.launch.py
  - src/example/example/body_control/square_walk.launch.py
  - src/example/example/body_control/tripod_gait.launch.py
  - src/example/example/color_track/color_track_node.launch.py
  - src/example/example/intelligent_transport/intelligent_pick.launch.py
  - src/example/example/intelligent_transport/intelligent_transport.launch.py
  - src/example/example/mediapipe_example/face_track.launch.py
  - src/example/example/mediapipe_example/finger_trajectory.launch.py
  - src/example/example/mediapipe_example/hand_detect.launch.py
  - src/example/example/mediapipe_example/hand_gesture.launch.py
  - src/example/example/mediapipe_example/pose_control.launch.py
  - src/example/example/navigation_transport/automatic_pick.launch.py
  - src/example/example/opencv_example/apriltag_position.launch.py
  - src/example/example/opencv_example/apriltag_recognition.launch.py
  - src/example/example/opencv_example/apriltag_track.launch.py
  - src/example/example/opencv_example/ar.launch.py
  - src/example/example/opencv_example/color_position.launch.py
  - src/example/example/opencv_example/color_recognition_node.launch.py
  - src/example/example/opencv_example/kcf.launch.py
  - src/example/example/rgbd_example/cross_bridge.launch.py
  - src/example/example/rgbd_example/object_classification.launch.py
  - src/example/example/rgbd_example/object_volume_measurement.launch.py
  - src/example/example/rgbd_example/prevent_falling.launch.py
  - src/example/example/rgbd_example/track_and_grab.launch.py
  - src/xf_mic_asr_offline/launch/mic_init.launch.py
  - src/xf_mic_asr_offline/launch/startup_test.launch.py
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints
  - src/large_models_examples/large_models_examples/function_calling/llm_agent_progress.launch.py
  - src/large_models_examples/large_models_examples/function_calling/llm_control_progress.launch.py
  - src/large_models_examples/large_models_examples/navigation_transport/automatic_pick.launch.py
  - src/large_models_examples/large_models_examples/navigation_transport/vllm_navigation_transport.launch.py
  - src/large_models_examples/large_models_examples/transport_dietitianl/automatic_transport.launch.py
  - src/large_models_examples/large_models_examples/transport_dietitianl/transport_dietitianl.launch.py
  - src/large_models_examples/large_models_examples/transport_dietitianl/vllm_transport_dietitianl.launch.py
  - src/large_models_examples/large_models_examples/vllm_track.launch.py
  - src/large_models_examples/large_models_examples/vllm_with_camera.launch.py
  - src/peripherals/launch/imu_view.launch.py
  - src/peripherals/launch/lidar_view.launch.py
  - src/peripherals/launch/teleop_key_control.launch.py
  - src/simulations/rospider_description/launch/display.launch.py
  - src/simulations/rospider_description/launch/rviz.launch.py
  - src/driver/kinematics/launch/kinematics_node.launch.py
  - src/driver/kinematics/setup.py, console_scripts (empty)
  - src/app/launch/object_tracking_node.launch.py
  - src/driver/controller/launch/rf2o_laser_odometry.launch.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/servo_controller/servo_controller/controller_manager.py, class ControllerManager
  - src/driver/servo_controller/servo_controller/servo_controller.py, class ServoManager
  - src/driver/controller/controller/move_controller.py, class MoveController
  - src/driver/controller/controller/step_controller.py, class StepController
  - src/driver/kinematics/kinematics/x_joint_control.py, class JointControl
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/controller_client.py, class ControllerClient
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode
  - src/driver/controller/controller/init_pose.py, class InitPose
  - src/bringup/launch/bringup.launch.py, action_name of init_pose_launch
  - src/large_models_examples/large_models_examples/function_calling/llm_control_progress.launch.py, function launch_setup
  - src/bringup/launch/bringup.launch.py, startup_check_node
  - src/driver/controller/controller/oled_show.py, function main
  - src/driver/controller/launch/controller.launch.py, oled_show_node
  - src/driver/controller/launch/controller.launch.py, ekf_filter_node
  - src/driver/controller/config/ekf.yaml
  - src/bringup/launch/bringup.launch.py, rosbridge_websocket_launch
  - src/bringup/launch/bringup.launch.py, web_video_server_node
  - src/driver/controller/controller/odom_publisher_node.py
  - src/peripherals/peripherals/tf_broadcaster_imu.py
  - src/slam/slam/map_save.py
  - src/example/example/body_control/include/height_adjustment.py
  - src/example/example/body_control/include/oled.py
  - src/example/example/body_control/include/posture_adjustment.py
  - src/example/example/body_control/include/square_walk.py
  - src/example/example/color_track/color_track_node.py
  - src/example/example/intelligent_transport/intelligent_pick.py
  - src/example/example/intelligent_transport/intelligent_transport.py
  - src/example/example/navigation_transport/navigation_transport.py
  - src/example/example/mediapipe_example/include/face_track.py
  - src/example/example/mediapipe_example/include/finger_trajectory.py
  - src/example/example/mediapipe_example/include/hand_detect.py
  - src/example/example/mediapipe_example/include/pose_control.py
  - src/example/example/opencv_example/include/apriltag_position.py
  - src/example/example/opencv_example/include/apriltag_recognition.py
  - src/example/example/opencv_example/include/apriltag_track.py
  - src/example/example/opencv_example/include/ar.py
  - src/example/example/opencv_example/include/color_recognition_node.py
  - src/large_models_examples/large_models_examples/navigation_controller.py
  - src/large_models_examples/large_models_examples/vllm_with_camera.py
  - src/xf_mic_asr_offline/scripts/asr_node.py
  - src/xf_mic_asr_offline/scripts/awake_node.py
  - src/slam/launch/include/robot.launch.py, rf2o_laser_odometry

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): page 57
- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) ([details](../overview/references.md#maker-manual-chapter-5))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source)): file src/demo.cpp, function main
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source)): file src/aurora900_ros2_device.cc, function InitDevice
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))
  - section "rosbridge_server/launch/rosbridge_websocket_launch.xml"
  - rosapi/src/rosapi/params.py, function init
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))
  - file src/web_video_server.cpp, function main
  - file src/web_video_server.cpp, constructor of WebVideoServer
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([details](../overview/references.md#introlab-rtabmap-ros-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source)): file src/CLaserOdometry2DNode.cpp
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source)): file src/apply_calib.cpp

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
