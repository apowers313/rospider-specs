<!--
title: Example programs that carry objects
description: "How to write the examples that fetch and carry a block -- automatic_pick, navigation_transport, intelligent_pick and intelligent_transport: files, launch files, services, states and the walk between places."
part: rebuild
status: draft
order: 86
group: Examples, voice and large models
-->
# Example programs that carry objects

Four example programs make the robot walk to a colored block, take it with the gripper, carry it over the map and put it down. They work in
pairs. In each pair a transport program sends the robot from place to place, and a picking program finds and grips the block by the camera
picture. You write the four programs, their launch files, a settings file and a flag for the map view. They add only the decisions: walking,
the arm calculation, the camera and the navigation come from programs described on other pages. Remember that no step checks the
grip, so the robot also carries on with an empty gripper.

This page rests on the maker's code, read completely, as it is on the examined robot. None of the four programs was seen running, and the
expected numbers were worked out on a PC. The page holds the files, the interfaces and the transport programs; how the picking programs see,
walk and grip is on [picking a block](example-programs-transport-picking.md), and what a copy should do better is on [what to repair](example-programs-transport-repairs.md).

Read first: [maker's shared libraries](maker-libraries.md), and [ROS 2 basics](../api/ros2-basics.md#how-a-reading-reaches-your-program) if
the words node, topic and service are new to you.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The first pair, `automatic_pick` and `navigation_transport`, carries a red block to one fixed place. The second pair, `intelligent_pick` and
`intelligent_transport`, chooses between two places by the number on a printed tag. The drawing shows either pair at work, because both use
the same two node names. See how the two programs in the middle call each other: the transport program knows the map, the picking program knows the picture.

```mermaid
flowchart LR
  V["map view<br/>(RViz)"] -->|"goal on<br/>/nav_goal"| T["transport program<br/>/navigation_transport"]
  C["depth<br/>camera"] -->|"pictures"| P["picking program<br/>/automatic_pick"]
  G["tag finder<br/>/apriltag_detect"] -.->|"tag<br/>number"| P
  T -->|"journey"| N["navigation<br/>(Nav2)"]
  T -->|"calls pick, place"| P
  P -->|"calls place"| T
  N -->|"velocities"| W["walking program<br/>/controller"]
  P -->|"velocities,<br/>stances"| W
  P -->|"arm<br/>poses"| S["servo program<br/>/controller_manager"]
  P -->|"place of<br/>the block"| K["arm calculation<br/>/arm_kinematics"]
```

Each program has a service `place` of its own. That of the picking program puts the block down; that of the transport program takes the next goal.
The dotted arrow exists only in the second pair. There the transport program also calls a third service, `find`.

## How it works

Follow one red block through the first pair. You click a goal, a place and a direction, in the map view, which publishes it on the topic `/nav_goal`. The
transport program asks the picking program for its parameter `status` and reads `start`. So it hands the goal to the navigation, and when the
robot has arrived, it calls the service `/automatic_pick/pick`.

Now the picking program has the robot. It lowers the body, looks for the largest red patch in each picture, and walks until the patch lies at a
stored pixel. Then it turns until the edges of the block are square to it. It reads the distance from the depth picture, works out where the
block is, and asks the arm calculation (`/arm_kinematics`) for servo positions. The arm grips and lifts, and `status` becomes `pick_finish`.

Then the picking program calls `/navigation_transport/place` with the place where the block is to go. The transport program publishes this place as a goal
on `/nav_goal`, the same topic that you used, and receives it itself. It reads `status` again, navigates, and this time calls
`/automatic_pick/place`. The arm lowers and opens.

The second pair puts one round before this. After your click the robot walks to the goal and the transport program calls `/automatic_pick/find`.
The picking program answers with the place of the block, a fixed place on the maker's map, as the next goal, and only there does it pick. Once
the block is gripped, the tag in the picture [decides between the two put-down places](example-programs-transport-picking.md#places-on-the-map-and-the-tag).

This has three consequences:

- The parameter `status` alone decides what a goal on `/nav_goal` means. The same click sends the robot to the block or to the put-down place.
- The stored pixel is valid for one arm pose and one body height only.
- No step knows whether the block is really in the gripper. The robot walks on either way.

How this is known: Hiwonder's code; not tried.

## What you need

Before you write the four programs, the parts below them must exist. All four are Python nodes of the package `example`, which is made on
[walking and posture examples](example-programs-body-and-vision.md). This table names what they load and where each part comes from.

| What | Version on the examined robot | Used for |
|---|---|---|
| Python, `rclpy` | 3.10.12, 3.3.13 | the programs |
| OpenCV, NumPy, `cv_bridge` | see [container](../software/container.md) | finding the block, pictures |
| `nav2_simple_commander` | 1.1.14 | class `BasicNavigator` of [Nav2](../overview/references.md#nav2-source) section "nav2_simple_commander", which sends the robot to a goal |
| `rviz2` | that of ROS 2 Humble | the map view |
| `sdk.common`, `sdk.pid` | the maker's | settings files, colors, angles and control, [shared libraries](maker-libraries.md) |
| `controller.controller_client` | the maker's | class `ControllerClient`, which orders stances, [walking program](walking-program.md) |
| `servo_controller.bus_servo_control`, `arm_kinematics.kinematics_control` | the maker's | building the messages, [servo program](servo-program.md) and [arm calculation](manipulator-kinematics-program.md) |
| `xf_mic_asr_offline.voice_play` | the maker's | two spoken messages, [voice helpers](maker-libraries-voice-helpers.md) |

Two more programs must run beside them: the [navigation](mapping-and-navigation-setup.md), and for the second pair the
[tag finder](example-programs-camera-pictures.md#the-tag-finder-apriltag_recognition) `apriltag_recognition`.

Around the robot you need a stored map, a floor that is not red, and a block of a red that lies within the
[color limits](#the-color-limits). Neither the code nor the maker's manual gives the size of the block. By the robot model the jaws stand 26 mm apart in the grip and at most 57 mm when open ([opening of the gripper](../hardware/mechanical.md#opening-of-the-gripper)), so a first block should be between these widths (inferred). The second pair also needs a blue patch at each put-down place and a printed tag of
the family `tag36h11` with the number 1.

How this is known: Hiwonder's code; versions measured on 2026-12-29 (`container-packages.txt`).

## Files and commands

With the parts in place, you write four program files, four launch files, one settings file and one mesh. Their names are what other launch
files and the maker's manual ask for, so keep them. The Python files lie in `/home/ubuntu/ros2_ws/src/example/example/`, the settings in
`/home/ubuntu/ros2_ws/src/example/config/`.

| Command (`ros2 run example ...`) | File, with its function `main` | Node name |
|---|---|---|
| `automatic_pick` | `navigation_transport/automatic_pick.py` | `automatic_pick` |
| `navigation_transport` | `navigation_transport/navigation_transport.py` | `navigation_transport` |
| `intelligent_pick` | `intelligent_transport/intelligent_pick.py` | `automatic_pick` |
| `intelligent_transport` | `intelligent_transport/intelligent_transport.py` | `navigation_transport` |

The two picking programs share one node name, and so do the two transport programs. So only one pair can run at a time.

Each folder also holds one launch file for each program, named after it with `.launch.py`. The two folders have no `__init__.py`. Python
finds them only because the workspace is built with [pointers to the source](ros-setup.md). The commands go into the setup file of the package `example`,
which is described [with the walking examples](example-programs-body-and-vision.md#the-package). Its `setup.cfg` names `lib/example` as the folder for programs. Description and license are unfilled in the original, so write your own, and a maintainer too.

### The settings file

The file `automatic_pick_roi.yaml` holds the pixels at which the block must lie. The programs write the file as well as read it, so the keys
and their nesting are part of the format:

```yaml
/**:
  ros__parameters:
    pick_stop_pixel_coordinate: [332, 318]
    place_stop_pixel_coordinate: [352, 227]
```

Each pair is x, y in the picture of 640 x 400. The programs write the lists with one number per line ([file formats](file-formats.md)), and the
examined robot's file looks like that. The values above are the examined robot's; the maker's public file has 354, 363 to take. They belong to one robot, so
[measure your own](example-programs-transport-picking.md#storing-the-pixel-with-debug).

### The color limits

What counts as red or blue stands in a file that all color programs share, `/home/ubuntu/software/lab_tool/lab_config.yaml`
([its format](file-formats.md#color-limits)). The programs take the entry `lab`, then `Stereo`, then the color, then `min` and `max`: three
numbers each for L, a and b in OpenCV's 8-bit scale. They read the file once, when the program is loaded, so a change needs a new start. The limits of the examined robot are on
[camera calibrations](camera-calibrations.md#the-limits-in-the-file).

### The flag

A flag marks the put-down place in the map view. It is the mesh, a file with a 3-D shape, that the transport program names as
`package://example/resource/flag.dae`. Draw your own as a Collada file with z up, the origin at the foot, and 1 unit = 1 m. The original names no unit, and 1 m is what Collada then takes:

- a round post on the z axis, 2 units high and 0.05 in radius;
- a flat disk of radius 1 around its foot, 0.02 thick, its middle at z 0;
- a red three-cornered pennant, 0.01 thick, upright over the x axis: one side runs along the post from z 1.62 to 1.99, and the tip is at x 0.42, z 1.80.

The original draws post and disk with 32 sides each, but any number that looks round will do. Because of the last item the pennant points in the direction of the goal. Shown at its scale of 0.08, 0.08, 0.2 the flag is 0.4 m high on a disk 0.16 m across. The colors inside the file do not matter, because the marker does not ask for
them: the map view paints the whole flag in the marker's own color. The setup file of the package installs `resource/*.dae` into
`share/example/resource`, and without that the map view shows no flag. The maker's public file is the robot's, byte for byte.

How this is known: Hiwonder's code (`setup.py`, the config folder, the mesh); the settings and color limits measured on the examined robot.

## The launch files

Four launch files, the start lists of ROS 2, put these programs together with everything they stand on. Two start a picking program alone, and two start a whole
pair. Stop the robot's normal programs before you start one, because the launch files start those again.

<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip form=short -->
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](example-programs-transport-picking.md))
<!-- END GENERATED -->

All four read the environment variables `need_compile`, `HOST` and `MASTER`, and stop with an error if one is missing. `need_compile` chooses
between installed and source folders as in [the launch tree](launch-tree.md#how-the-launch-files-work-together).

### Start a picking program alone

`automatic_pick.launch.py` and `intelligent_pick.launch.py` are alike. They include `slam/launch/include/robot.launch.py`, which starts
[the robot's parts](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy), and hand it `master_name` and `robot_name`. Then they start their program with
the settings file `automatic_pick_roi.yaml` and the first five arguments of this table as parameters:

| Argument | Default | Meaning |
|---|---|---|
| `debug` | `false` | `pick` or `place` stores a pixel at the start |
| `broadcast` | `false` | speak two messages; `intelligent_pick` ignores it |
| `enable_display` | `true` | show the picture in a window |
| `place_without_color` | `automatic_pick.launch.py`: `true`; `intelligent_pick.launch.py`: `false` | put down at once, without looking for a color |
| `place_position` | `[1.0, 1.0, 0.0, 0.0, 0.0]` | place on the map: x, y in m, roll, pitch, yaw in degrees; `intelligent_pick` ignores it |
| `robot_name`, `master_name` | values of `HOST`, `MASTER` | name space, a prefix before all names; only `/` works, [see below](#start-a-whole-pair) |

Three things follow for someone who starts or copies these files:

- **Write a decimal point in every number of `place_position`.** `[1, 1, 0, 0, 0]` arrives as whole numbers, but the message to the transport program
  takes only floating-point numbers. So the action thread, the part of the program that moves the arm, would end with an error after the grip (inferred).
- **Start the programs by their launch files.** They have no defaults of their own. After `ros2 run`, `debug`, `broadcast` and `place_without_color` count
  as false, no window opens, and the first `pick` ends the program with an error, because the wanted pixel is missing. If only `place_position` is missing, the action thread of `automatic_pick` ends with an error after the grip. The transport programs, started that way,
  already fail at the start for want of a topic name (inferred).
- **In a copy, hand over `sim` = `false`.** Both files give the included file no value for `sim`, and its default is `true`. That has no effect in the original: the
  gamepad program does not read the limits that follow from it, and the simulated clock
  [does not reach the position filter](mapping-and-navigation-setup.md#the-robots-parts-robotlaunchpy).

The included file also moves the robot: its default pose `slam` puts the legs and arm into the [stored pose](stored-motion-files.md) of that name.

### Start a whole pair

`navigation_transport.launch.py` and `intelligent_transport.launch.py` start a transport program, its picking program, the navigation and the
map view. Their arguments are `map` and those of the table above, without `enable_display`. The two files differ in these points:

| | `navigation_transport.launch.py` | `intelligent_transport.launch.py` |
|---|---|---|
| Default of `map` | `map_01` | `map_03` |
| Default of `place_without_color` | `true` | `false` |
| Default of `place_position` | `[0.2, 0.0, 0.0, 0.0, 0.0]` | `[1.0, 1.0, 0.0, 0.0, 0.0]`, without effect |
| Extra argument to the navigation | none | `use_teb` = `true`, which is also its default |
| Extra program | none | `apriltag_recognition` with `enable_display` = false |

The second file starts the tag finder as a program and outside the name space, because the tag finder's own launch file would start the camera a second time.

Each file does four things:

1. In the name space `robot_name` it includes its picking launch file, with `enable_display` set to `false`. It takes the file from
   `example/navigation_transport` or `example/intelligent_transport` below the package folder, with `need_compile` = `True` as well.
2. In the same group, but 10.0 s later, it includes `navigation/launch/include/bringup.launch.py` with `use_sim_time` = `false`,
   `map` = `slam/maps/<map>.yaml`, `params_file` = `navigation/config/nav2_params.yaml`, `namespace` = `robot_name`, `use_namespace` = `false`
   and `autostart` = `true`.
3. Outside the name space, at once, it starts the transport program with `map_frame` = `map` and `nav_goal` = `/nav_goal`.
4. It starts `rviz2` with `navigation/rviz/navigation_transport.rviz`, as a plain process with `-d` and the path of the file.

No entry of the four files gives a node a name, and all send their output to the screen. Give no name in yours either: a name in the entry would also rename the nodes `/basic_navigator` and `/controller_client`, which live in the same processes (inferred). In a copy hand `rtabmap` = `false` to the included file of the navigation as well. The original does not, and then a value [can leak in](mapping-and-navigation-setup.md#an-argument-that-leaks) from the gamepad's file.

Two settings break this. With `need_compile` = `True` step 1 fails for a missing file, because the installed package has the picking launch file in
`launch` (inferred). In a rebuild take it from `launch` in that case. And a `robot_name` other than `/` moves the picking program to a name space
where the transport program does not find it, because the transport program calls it by full names. It then waits forever.

### The map view

The view file is Nav2's usual one, and you can make it from that if you keep these points:

- The fixed frame, the coordinate system that everything is drawn in, is `map`.
- The tool "2D Goal Pose" publishes on `/nav_goal`, and "2D Pose Estimate" on `/initialpose`.
- There are displays for `/scan` (best effort), the robot model, `/map`, `/global_costmap/costmap`, `/plan`, `/local_costmap/costmap`,
  `/local_plan`, the markers on `/path_point` and the picture `/automatic_pick/image_result`.
- The view looks straight down from 5.9 m on the point 1.4, -0.5 of the map, with the map's x axis pointing up on the screen. This only sets what you see first.

The panels, the class and color of each display and the delivery settings stand [with the other view files](mapping-and-navigation-maps-and-views.md#which-file-shows-what). The arrangement of the windows is stored too, but RViz makes its own if it is missing.

Use "2D Goal Pose" for your click. The tool "Nav2 Goal" goes straight to the navigation, so it starts no picking.

How this is known: Hiwonder's code. The public code differs in one default: its `navigation_transport.launch.py` puts the block down at 1.0, 1.0.

## Interfaces of the picking programs

Once started, a picking program is seen by the others only through its topics, its services and one parameter. `automatic_pick` and `intelligent_pick` look the
same from outside, except for the service `find` and the tag.

### Topics and services

Use this table to give your copy the exact names and types. All topics are reliable (a lost message is sent again) and hold one message.

| Kind | Name | Type | Notes |
|---|---|---|---|
| receives | `/depth_cam/rgb/image_raw` | sensor_msgs/msg/Image | turned into bgr8 |
| receives | `/depth_cam/depth/image_raw` | sensor_msgs/msg/Image | bytes read as 16-bit numbers, mm |
| receives | `/depth_cam/depth/camera_info` | sensor_msgs/msg/CameraInfo | `k` is used |
| receives | `/apriltag_detect/apriltag_info` | interfaces/msg/ApriltagsInfo | `intelligent_pick` only |
| publishes | `/servo_controller` | servo_controller_msgs/msg/ServosPosition | unit `pulse`; servos 19 to 24 |
| publishes | `/controller/cmd_vel` | geometry_msgs/msg/Twist | velocities |
| publishes | `/controller/traveling` | kinematics_msgs/msg/Traveling | through `ControllerClient` |
| publishes | `/step_controller/cmd_param` | interfaces/msg/CmdParam | stance and step of a velocity walk |
| publishes | `/automatic_pick/image_result` | sensor_msgs/msg/Image | bgr8, every picture |
| serves | `/automatic_pick/find` | std_srvs/srv/Trigger | `intelligent_pick` only; message `start_find` |
| serves | `/automatic_pick/pick` | std_srvs/srv/Trigger | message `start_pick` |
| serves | `/automatic_pick/place` | std_srvs/srv/Trigger | message `start_place` |
| serves | `/automatic_pick/init_finish` | std_srvs/srv/Trigger | `success` true, empty message; appears last |
| calls | `/controller_manager/init_finish` | std_srvs/srv/Trigger | waits until it exists |
| calls | `/arm_kinematics/get_current_pose` | arm_kinematics_msgs/srv/GetRobotPose | [never waited for](#waits-without-an-end) |
| calls | `/arm_kinematics/set_pose_target` | arm_kinematics_msgs/srv/SetRobotPose | [never waited for](#waits-without-an-end) |
| calls | `/navigation_transport/place` | interfaces/srv/SetPose2D | the next goal; waits before each call until it exists |
| calls | `/automatic_pick/set_parameters_atomically` | rcl_interfaces/srv/SetParametersAtomically | its own parameter `status`; the reply is not waited for |

The node allows undeclared parameters and takes those of its launch file. One executor thread runs all its callbacks, the functions that ROS 2 calls when a
message or request arrives. The program writes its own services, `image_result` and the call of `set_parameters_atomically` as names relative to its node, so they follow a name space, and so do all topics of `ControllerClient`, among them
`/controller/traveling`. All other names of the table are full names and stay. A second publisher on `/servo_controller`, with a relative name, is made for playing stored motions and never used. The programs also read a parameter `start`, which no launch file sets and nothing uses, so leave it out.

All services but `init_finish` are visible early in the start. But none is answered before the start is complete,
because only then the callbacks begin to run. `ControllerClient` adds the node `/controller_client` with its own publishers, and waits at the start for `/controller/set_pose_1`.

Two environment variables matter as well. Both programs need `ASR_LANGUAGE`, and `automatic_pick` also `DEPTH_CAMERA_TYPE`, or they stop with an
error. `automatic_pick` receives the two depth topics only if `DEPTH_CAMERA_TYPE` is `aurora`; with any other word it grips at a fixed place.
`intelligent_pick` ignores that variable.

### Waits without an end

The programs wait for each other, but no wait has a time limit, neither for a service nor for a reply. This has two consequences:

- If the arm calculation is not there when it is asked, the request is lost and the asking thread hangs for good.
- If `automatic_pick.launch.py` runs without a transport program, the action thread waits for `/navigation_transport/place` after the first
  grip and never ends. Then `place` is still answered, but the arm never puts the block down (inferred).

So test `place` before `pick`, or run a stand-in for that service. The limits for a copy are on [what to repair](example-programs-transport-repairs.md#time-limits).

### The parameter `status`

The parameter `status` is a text, and it is the only thing by which the transport program knows how far the picking program has come. These are its
values:

| Value | Set when |
|---|---|
| `start` | the program starts |
| `get_target` | `find` is called |
| `start_pick` | `pick` is called |
| `pick_finish` | the grip has ended, also after a failed one |
| `start_place` | `place` is called |
| `place_finish` | the block has been put down |

The node declares `status` as `start` and changes it by a call to itself. So a change is visible only after the running callback has returned. The node
logs each change, also one made from outside, as `status parameter change to` and the value. No program reads this or any other log line of the four programs, so choose your own words for all of them.

The action thread does not wait for the change either. `intelligent_pick` sends the next goal right after `pick_finish`, and the transport
program reads `status` a moment later. That works because the change was sent first (inferred). In a rebuild wait for the reply before you send the goal.

There is no value for a failed grip: the original always sets `pick_finish` and sends the goal. If your program is to notice a failure, this spec proposes a way that
needs no new value. Set `status` back to the value that it had before `pick`, and send no goal. That is `get_target` in the second pair. In the first it is `start`, or `place_finish` from the second round on. The next click then tries the pick again. What counts as a failure
is on [what to repair](example-programs-transport-repairs.md#what-counts-as-a-grip).

How this is known: Hiwonder's code. The message types are on [interface definitions](interface-definitions.md).

## The transport programs

`navigation_transport` and `intelligent_transport` stand on the other side of that contract: they turn arrivals into service calls. One callback waits for a whole journey
while others answer. So the node needs several executor threads (`MultiThreadedExecutor`), and the goal topic and all clients share one reentrant callback group, which allows callbacks to run side by side. The executor has its default number of threads. Add only your own node to it, not the node of `BasicNavigator`, because the methods of that class handle the events of their node themselves.

These are the names and types that your copy must have:

| Kind | Name | Type | Notes |
|---|---|---|---|
| receives and publishes | value of `nav_goal`, `/nav_goal` | geometry_msgs/msg/PoseStamped | reliable, one message |
| publishes | `/path_point` | visualization_msgs/msg/MarkerArray | the flag |
| offers to publish | `/goal_pose` | geometry_msgs/msg/PoseStamped | never used |
| serves | `/navigation_transport/place` | interfaces/srv/SetPose2D | the next goal |
| serves | `/navigation_transport/init_finish` | std_srvs/srv/Trigger | appears last |
| calls | `/automatic_pick/pick`, `/automatic_pick/place` | std_srvs/srv/Trigger | |
| calls | `/automatic_pick/find` | std_srvs/srv/Trigger | `intelligent_transport` only |
| calls | `/automatic_pick/get_parameters` | rcl_interfaces/srv/GetParameters | asks for `status` |
| uses | `navigate_to_pose` | nav2_msgs/action/NavigateToPose | through `BasicNavigator`, node `/basic_navigator` |

All three topics are reliable and volatile (nothing is kept for late listeners) and hold one message. So a map view that is opened late does not show a flag sent before. The original gives `/path_point` as a relative name, which follows a name space, but its launch files start the program without one.

### At the start

The program begins to handle requests only when the picking program and the navigation are there:

1. Read the parameters `map_frame` and `nav_goal`, and create a `BasicNavigator`.
2. Wait for the services of the picking program: `find` first, if it uses it, then `pick`, `place` and `get_parameters`.
3. Call `waitUntilNav2Active()` with its defaults. That call waits for `amcl`, the part of the navigation that finds the robot on the map. It
   sends the pose 0, 0, 0 in frame `map` on `/initialpose` until `/amcl_pose` arrives, and then waits for `bt_navigator`.

Because of step 3 the navigation believes that the robot stands at the map's origin. So start the robot there, or correct its pose in the view afterwards.

### On a call of `place`

The picking program calls `/navigation_transport/place` with x, y, roll, pitch, yaw when it wants the robot somewhere else. The transport program then does this:

1. Make a pose in `map_frame` with the present time, x, y, z 0 and the quaternion of the angles, the four numbers in which ROS 2 gives a direction. Turn the
   degrees into radians first (`rpy2qua`).
2. Publish one marker on `/path_point` at that pose: type `MESH_RESOURCE`, `package://example/resource/flag.dae`, action `ADD`, scale 0.08, 0.08,
   0.2. Its color is random, each part a whole number from 0 to 255, divided by 255, with alpha 1.0.
3. Publish the pose on the topic `nav_goal`. Reply `success` true, message `navigation place`. The reply does not wait for the journey.

The marker's frame is `map_frame`. Everything else in it stays at its default: time 0, empty name space, id 0, no lifetime, no colors of the mesh file.
So each new flag replaces the last one, and the time 0 makes the map view use the newest frames.

### On a goal

Every goal on `/nav_goal` comes here, yours as well as the program's own. The program reads `status` and looks in this table:

| `status` | `navigation_transport` | `intelligent_transport` |
|---|---|---|
| `start` | go, then call `pick` | go, then call `find` |
| `get_target` | nothing | go, then call `pick` |
| `pick_finish` | go, then call `place` | go, then call `place` |
| `place_finish` | go, then call `pick` | go, without watching the journey |
| any other | nothing | nothing |

To go and then call a service means:

1. Note which service follows. Hand the goal to `goToPose()`. Set the mark *journey open*.
2. Ask `isTaskComplete()` again and again; each call waits up to 0.1 s. At every fifth call, about twice a second, read `getFeedback()`. If there is any, log its field `estimated_time_remaining` in
   whole seconds, and call `cancelTask()` if its field `navigation_time` is above 600 s. That is the navigation's own clock.
3. Read `getResult()`, one of `SUCCEEDED`, `CANCELED`, `FAILED` and `UNKNOWN` of the class `TaskResult`. The last one comes if the navigation refused the very first goal; it is only logged, like a failure (inferred). If the result is success, call the noted service, wait for its reply, log it, and clear the mark.
4. If the journey was canceled or failed, only log that. No service is called, and `status` stays, so a new goal tries the same step again. The mark
   stays set.

To go without watching means only to hand the goal to `goToPose()` and return. No time left is logged, the 600 s do not count, and no service is
called.

The original breaks this table when a mark is left over from an earlier goal; [that fault](#one-mark-for-all-goals) is not to be copied.

By these rules a new goal after `place_finish` starts a second round in `navigation_transport`. The
[manual](../overview/references.md#maker-manual-chapter-8) section 8.4.3 says otherwise: that the program does one round for each start.

### Constants

These numbers stand in the transport programs themselves, so no launch file changes them:

| Constant | Value | Unit | What it does |
|---|---|---|---|
| Longest journey | 600 | s | after it the journey is canceled |
| Wait of one question to the navigation | up to 0.1 | s | sets the pace of the watching |
| Questions between two looks at the time | 5 | -- | the time left is logged, and the 600 s are checked, about twice a second |
| Scale of the flag | 0.08, 0.08, 0.2 | m for each unit of the mesh | makes the flag 0.4 m high |
| Alpha of the flag | 1.0 | -- | the flag is not transparent |

How this is known: Hiwonder's code, and [Nav2](../overview/references.md#nav2-source) section "nav2_simple_commander" for `BasicNavigator`. The public code of these two programs is the same.

## Check your copy

You can test the transport program, the launch files and the settings file without a walking robot. The picking programs have their own tests on
[picking a block](example-programs-transport-picking.md#check-your-copy).

### The transport program with stand-ins

Write two stand-ins: a node `/automatic_pick` with the services and the parameter `status`, and an action server `navigate_to_pose` that succeeds
at once. The program also [waits at its start](#at-the-start) for `amcl`, `/amcl_pose` and `bt_navigator`, so something has to answer for these too.

| Do this | Expect this |
|---|---|
| Send a goal at each value of `status` | the service that the [table of `status` values](#on-a-goal) names is called |
| Let the server fail each journey | no service is called, and the same goal again starts a new journey |
| Send a goal to `intelligent_transport` at `place_finish` | the server gets the goal, and none of the three services is called |
| Call `/navigation_transport/place` with yaw 180 | one marker with time 0 and id 0, then a goal at the same place with quaternion z 1, w 0 |

### The launch files without a start

`ros2 launch example <file> --show-args` starts nothing and lists the arguments (not tried on the robot). Compare the defaults with
[the tables above](#the-launch-files), first of all `place_without_color`. It is `false` in both files of the second pair and `true` in both of the first.

Your files must declare their arguments directly for this. The original declares them inside a function, so there the list should stay empty (inferred).

### The settings file byte for byte

Let your program write the settings file with 332, 318 and 352, 227. It then has 129 bytes and the SHA-256 of the
[examined robot's file](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt).

How this is known: worked out from the rules above; nothing was run under ROS. The size and SHA-256 of the settings file were reproduced on 2026-12-29 from this description.

## What a rebuild should not copy

The transport programs have three faults of their own, and all three come from more than one goal in play. The faults of the picking programs stand on
[picking a block](example-programs-transport-picking.md#what-a-rebuild-should-not-copy).

### One mark for all goals

The original keeps the mark *journey open* and the noted service in one place for all goals. It does steps 2 to 4 of
[going](#on-a-goal) for **every** goal that finds the mark set, whatever `status` is. This shows in two cases:

- After a failed journey the mark stays set until a later journey succeeds. If `status` has meanwhile become `place_finish` in another way, for example
  by a call of `/automatic_pick/place` by hand, a goal in `intelligent_transport` is watched after all, and ends with a call of `place`.
- A second goal during a journey also waits for its end, so both call the service.

Keep the mark and the service with the goal they belong to. Then the table of `status` values holds without exception.

### A refused goal looks like an arrival

The transport programs do not look at the answer of `goToPose()`, which is false when the navigation refuses the goal. If the navigation refuses a goal after an
earlier success, the old success is still there, and the arm acts at once, where the robot stands (inferred). Look at the answer.

### Two threads on one navigator

A second goal while a journey is under way runs the same navigator from two threads (inferred). Refuse the second goal.

### Repairs told elsewhere

[What to repair](example-programs-transport-repairs.md) settles the rest for all four programs: time limits, refused requests, a failed grip and the end of a program. Two repairs stand only where the behavior is described: those of the [launch files](#the-launch-files) and the [wait for the change of `status`](#the-parameter-status).

How this is known: Hiwonder's code.

## What it must copy to stay compatible

Four things may look odd, but the other programs rely on them:

- The node names `/automatic_pick` and `/navigation_transport`, the services, and the texts of `status`.
- The loop over `/nav_goal`: a goal from the view and one from the picking program take the same way.
- The reply before the work is done. The transport program would block for a whole grip otherwise.
- The settings file with its keys, x before y, for the picture of 640 x 400.

**Next:** [picking a block](example-programs-transport-picking.md) for the inside of the two picking programs, or [the pick-up program](large-model-programs-the-pick-up-program.md) for
their relative that a spoken order starts.

## Open questions

The two transport programs can be written from this page. How the navigation behaves with them is not known until they run.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The transport programs:** with your own map and the robot at its origin, start `navigation_transport.launch.py`, enter whether the program gets past the wait for the first `/amcl_pose`, and whether a goal after a finished round starts a second one, against the manual. Two people, a clear floor, and only after the stop has been tested.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.4.3
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source)): section "nav2_simple_commander"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
