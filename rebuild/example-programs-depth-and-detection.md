<!--
title: "Example programs: depth camera"
description: "How to write the examples that use the depth camera to walk or to grip -- what all five share, from a pixel to the arm, fall prevention, bridge crossing, follow and grab, with every constant and tests."
part: rebuild
status: draft
order: 82
group: Examples, voice and large models
-->
# Example programs: depth camera

Five demonstration programs turn the pictures of the depth camera into decisions. Two, the floor programs, look at the ground and walk. Three, the object programs, find things to grip them or to measure
their volume. Nothing else on the robot needs them, so a rebuild makes them last. They themselves need almost everything else: the camera, the servo program,
the walking program, and the arm calculation, which turns a place into positions of the arm's servos. Remember one consequence: four of the five compare what
they see with a stored distance to the ground. That number holds for one robot and one pose of the arm. If it is wrong, flat floor counts as an edge or as an object.

This page holds what all five share, and then the two floor programs and the one that grips by color. The other two are on [shape sorting and volume](example-programs-shapes-and-volume.md).
It rests on the maker's code on the examined robot, read completely. None of these programs was run on the robot, so the page tells what they do but not how well they see or grip. The results under [Check your copy](#check-your-copy) were worked out on a PC.

Read first: [the package `example`](example-programs-body-and-vision.md#the-package), to which the five belong, and the [shared libraries](maker-libraries.md), whose functions are used below. The shape programs also use the [picture helpers](maker-libraries-picture-helpers.md).

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows what each program reads at the top and what it commands at the bottom. See that only the two floor programs send walking velocities, and that only `track_and_grab` works without the
stored ground distance.

```mermaid
flowchart TB
  D["depth picture"] --> EDGE["floor programs:<br/>prevent_falling<br/>cross_bridge"]
  G["stored ground distance"] --> EDGE
  D --> OBJ["object programs:<br/>track_and_grab<br/>object_classification<br/>object_volume_measurement"]
  G -->|"not for track_and_grab"| OBJ
  C["color picture"] --> OBJ
  EDGE -->|"velocity"| W["walking program"]
  EDGE -->|"arm pose"| S["servo program"]
  OBJ -->|"arm poses"| S
  OBJ <-->|"place, servo positions"| K["arm calculation"]
```

## How a picture becomes a movement

Follow one red object through `track_and_grab`. The arm looks ahead, and the object stands at the left of the color picture. The program keeps only the pixels that lie within stored limits for red, finds the outline of the patch and takes its middle. The middle is too far to the left, so the program tells
the servo program (`/controller_manager`) to turn the arm a little. This repeats with each picture until the arm has hardly moved for 2 seconds.

Now the program needs the place of the object. It reads the distance at the middle of the patch from the depth picture. From the pixel, the distance and the values of the lens it works out a point in front of the camera. A fixed matrix leads from the camera to the gripper,
and the arm calculation (`/arm_kinematics`) leads from the gripper to the robot. The program then asks the arm calculation which servo positions bring the gripper to that point, and sends them. The gripper closes, lifts the object and puts it aside.

The other programs use parts of this path. The two shape programs find an object by its height above the ground instead of its color; one grips it, the other works out its volume.
The two floor programs need no place. They compare three small patches of the depth picture with the stored ground distance, and steer the walking program (`/controller`) by the answer.

This has three consequences. Where the ground distance is used, a wrong one spoils everything after it. A camera that is mounted differently needs another matrix. And no program checks whether the gripper holds anything.

How this is known: Hiwonder's code (`track_and_grab.py` and the other four programs).

## What you need

The programs are written in Python and belong to one ROS 2 package, `example`. A package is the unit in which ROS 2 builds and finds programs. Before you begin you need:

- in the [container](../software/container.md): OpenCV 4.12.0, NumPy 1.24.4 and `message_filters`. The original uses the name `np.int0`, which NumPy 2 no longer has;
- a desktop session, because all five programs open a window without being asked;
- the ground distances, in the three settings files named under [Launch files](#launch-files);
- the [color limits](camera-calibrations.md#color-limits) in `/home/ubuntu/software/lab_tool/lab_config.yaml`: `track_and_grab` uses them, and `object_classification` does not start without the file;
- for sorting, the [stored motions](stored-motion-files.md#picking-and-placing) `init`, `target_1`, `target_2` and `target_3`.

The original of `object_classification` also loads the voice package `xf_mic_asr_offline`, and that of `hand_gesture` loads `app`. Neither uses anything from it, so leave both out.

Each section on a program, here and on the pages about shapes, objects and people, builds on the same few calls. The table names each call and the page that defines it:

| For | Page |
|---|---|
| pictures, threads, short form of commands, the beep, the end | [what all programs share](#what-all-programs-share) |
| `PID`, `range_rgb`, matrices, `vector_2d_angle` | [shared libraries](maker-libraries.md) |
| `position_reorder`, drawing of hands | [picture helpers](maker-libraries-picture-helpers.md) |
| `ActionGroupController(publisher, folder)` with `run_action(name, lock_servos)`, and the files it plays | [stored motions](stored-motion-files.md#the-player) |
| `set_servo_position(publisher, seconds, positions)`, which sends servo positions | [servo program](servo-program.md#a-helper-for-other-programs) |
| `set_pose_target` and `set_joint_value_target`, which make the requests to `/arm_kinematics` | [arm calculation](manipulator-kinematics-program.md#helpers-for-other-programs) |
| `StepController()` with `set_build_in_pose(name, seconds)`, for stances | [walking program](walking-program-commands.md#methods-of-stepcontroller) |
| `ControllerClient()` with `traveling`, for one command to the legs | [walking program](walking-program-commands.md#the-class-controllerclient) |
| fields of the maker's types | [interface definitions](interface-definitions.md) |
| installed or source folders in launch files | [package `example`](example-programs-body-and-vision.md#launch-files) |

Each program is a command of the package. The table gives the Python module behind it and the name under which the running program (a **node**) appears in ROS.

| Command | Module, below `example.` | Node name |
|---|---|---|
| `prevent_falling` | `rgbd_example.include.prevent_falling_node` | `/prevent_falling` |
| `cross_bridge` | `rgbd_example.include.cross_bridge_node` | `/cross_bridge` |
| `track_and_grab` | `rgbd_example.include.track_and_grab` | `/track_and_grab` |
| `object_classification` | `rgbd_example.include.object_classification` | `/object_classification` |
| `object_volume_measurement` | `rgbd_example.include.object_volume_measurement` | `/object_classification`, the same name |

How the package is built, and what its `setup.py` installs where, is told [with the package](example-programs-body-and-vision.md#what-the-setup-file-installs). The original leaves the folders of these programs out, so
list them in yours if you build without `--symlink-install`.

How this is known: Hiwonder's code (`setup.py`); versions from `evidence/2026-12-29-computer-and-container/container-python.txt`.

## Launch files

You start such a program through its launch file, which also starts what the program needs and hands it its settings. Each is named after the command, with `.launch.py`. The table shows what you can set and what arrives.

| Launch file of | Arguments and defaults | Passes to the program |
|---|---|---|
| `prevent_falling` | `debug` false | `config/plane_distance.yaml`, `debug` |
| `cross_bridge` | `debug` false | `config/bridge_plane_distance.yaml`, `debug` |
| `track_and_grab` | `start` true, `color` red | `start`, `color` |
| `object_classification` | `start` true, `category` shape, `debug` false | `config/object_classification_plane_distance.yaml`, all three |
| `object_volume_measurement` | the same three | the same file, `start`, `debug`; `category` is dropped |

Each of the three settings files holds one key, `plane_distance`, under `/**` and `ros__parameters`: the distance to the ground. Mind the unit, because it differs. On the examined robot the values are 0.32 (meters) for fall prevention, 0.412 (meters) for the bridge and 227 (millimeters) for shapes.
They are measurements of one unit in one pose of the arm, so make your own. The original does that when you start it with `debug:=true`; [camera calibrations](camera-calibrations.md#distances-to-the-ground) has a way that does not make the robot walk.

All five launch files also include `peripherals/launch/depth_camera.launch.py` and then `controller/launch/controller.launch.py`, both without arguments; the program comes last. The second starts the arm calculation itself. `track_and_grab` and `object_classification`
include `arm_kinematics_node.launch.py` after it as well, so they start that node twice; leave it out in yours.

All five need the environment variable `need_compile`, which [chooses where they look for the other packages](example-programs-body-and-vision.md#launch-files). If it is missing, the launch file ends with an error.

How this is known: Hiwonder's code (the five launch files); the settings files on the examined robot.

## Interfaces

Once started, a program talks to the rest of the robot by topics, which are named streams of messages, and by services, which are calls with an answer. These are the topics:

| Topic | Type | Direction, and which programs |
|---|---|---|
| `/depth_cam/depth/image_raw` | `sensor_msgs/msg/Image` | read by all five |
| `/depth_cam/rgb/image_raw` | `sensor_msgs/msg/Image` | read by the three object programs |
| `/depth_cam/depth/camera_info` | `sensor_msgs/msg/CameraInfo` | read by the three object programs |
| `/servo_controller` | `servo_controller_msgs/msg/ServosPosition` | sent by all five |
| `/controller/cmd_vel` | `geometry_msgs/msg/Twist` | sent by the two floor programs |
| `/controller/traveling` | `kinematics_msgs/msg/Traveling` | sent once by `object_volume_measurement` |
| `/ros_robot_controller/set_buzzer` | `ros_robot_controller_msgs/msg/BuzzerState` | sent by the three object programs |

All publishers have the queue 1, reliable. The floor programs listen with the queue 1 too. The object programs listen through `message_filters`, whose subscriptions have the queue 10 unless told otherwise. None of the five publishes a result: they act, or show it in a window. If your own program needs a volume or a place, you have to add a topic.

The services switch a running example on and off or choose what it looks for. They exist only while the example runs.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,moves_robot where=page:rebuild/example-programs-depth-and-detection.md -->
| Service | Type | Effect | Moves the robot |
|---|---|---|---|
| /object_classification/start | std_srvs/srv/Trigger | Switches the sorting on; without a shape or color set before, also after stop, it only logs errors. | yes |
| /object_classification/stop | std_srvs/srv/Trigger | Switches the sorting off and forgets shapes, colors and target. A movement under way goes on to its end. | no |
| /object_classification/set_shape | interfaces/srv/SetStringList | Sorts by shape from now on and forgets the colors; the list may hold sphere, cuboid and cylinder. Also switches the sorting on. | yes |
| /object_classification/set_color | interfaces/srv/SetStringList | Sorts by color from now on and forgets the shapes; of the names only red and blue can ever match. Also switches the sorting on. | yes |
| /track_and_grab/set_color | interfaces/srv/SetString | Follows and grips objects of this color, a name from lab_config.yaml, from now on. Also switches the following on. | yes |
| /track_and_grab/start | std_srvs/srv/Trigger | Switches the following on; needs a color. | yes |
| /track_and_grab/stop | std_srvs/srv/Trigger | Switches the following off and sends the arm to the looking pose in 1 s. A grip under way goes on and fights with it; after it the arm stays still. | yes |
| /object_classification/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /track_and_grab/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /cross_bridge/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |
| /prevent_falling/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. | no |

- **/object_classification/set_shape:** The volume example has this service too; there the list changes nothing.
- **/object_classification/set_color:** Only the sorting example has it. On the examined robot red and blue are most likely exchanged; see the known problems.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Every one answers at once and always with success, so success does not tell that a shape or a color was valid. The message in the answer is the last part of the service's own name, for example `start`; only that of `init_finish` is empty.
A program that waits for an example waits for its `init_finish`. The fields of `SetStringList` (`data`: a list of texts) and `SetString` (`data`: a text) are on [interface definitions](interface-definitions.md).

How this is known: Hiwonder's code.

## What all programs share

The five are built alike. This section gives the common parts once; the sections after it give only what is special.

### Parameters and start

Parameters are accepted without declaration and taken as the launch file gives them. A program that needs a missing number fails, so start it through its launch file.

Before it moves anything, a program that uses servos waits without a limit for the service `/controller_manager/init_finish`. That tells that the servo program is ready. When its own start is over, it offers `~/init_finish`
(`std_srvs/srv/Trigger`), where `~` stands for its node name. The answer of any other service is waited for without a time limit.

### Threads

Such a wait only ends if another thread takes the answer in. ROS 2 hands messages and answers to a program through an executor, a loop that calls your functions. The table shows which one each program of this package uses for its pictures. The same holds for the examples with [objects](example-programs-object-detection.md) and [people](example-programs-hands-and-bodies.md):

| Executor | Programs |
|---|---|
| single-threaded (`rclpy.spin`) | `prevent_falling`, `cross_bridge`, `hand_detect`, `pose_control`, `yolo_node`, `yolo_detect_demo` |
| `MultiThreadedExecutor` | `track_and_grab`, `object_classification`, `object_volume_measurement`, `finger_trajectory`, `hand_gesture`, `face_track`, `garbage_classification` |

The multi-threaded ones that move something do the second half of their start in a timer that fires once, at once. The timer is in a `ReentrantCallbackGroup`, a group whose functions may run at the same time, so the start can wait for motions and answers while the executor goes on. `pose_control` starts by such a timer too, but in its single thread, so it works on no picture before its start is over.
In `garbage_classification` the services `start` and `stop` and the clients of `/yolo` are in that group too, because these services wait for `/yolo` inside themselves. In every program but `pose_control` the work on pictures runs in a thread of its own, outside the executor.

### Pictures

The function that receives a picture only puts it into a queue of two and throws the oldest away if the queue is full. A thread of the program takes one out, waiting at most 1 s, and does the work. So a slow program works on fresh pictures and drops the rest.

The programs read the raw bytes of a picture, which has the size 640 x 400. A depth picture is rows x columns of 16-bit numbers in millimeters, with 0 for no reading. A color picture is rows x columns x 3 bytes, in the order in which they come. On the examined robot
that order is blue, green, red, although these programs call it red, green, blue. That is why sorting by color takes red for blue (inferred).
The windows show the bytes unchanged, and OpenCV expects blue first, so the pictures appear in their true colors. Every color of a mark on these pages is given in the same order, blue, green, red: (255, 255, 0) is cyan.

The three object programs need color and depth of the same moment. They join `/depth_cam/rgb/image_raw`, `/depth_cam/depth/image_raw` and `/depth_cam/depth/camera_info` by time stamp: approximate synchronizer, queue 3, largest difference 0.02 s (0.03 s in `track_and_grab`).

### Commands

The later sections write arm, legs and buzzer in a short form.

The arm is written as servo: count, for example 19: 500. Such positions go to `/servo_controller` in the unit `pulse`, the servos' own [counts](../hardware/servos.md#position-units); 1000 counts are 240 degrees. Servo 19 turns the arm, 20 to 22 tilt it, 23 rolls the wrist, and 24 is the gripper, which opens with higher counts.

"Take the stance DEFAULT_POSE" means the [standard stance](../api/stored-motions.md#built-in-stances) of the legs. The program makes a [walking object](walking-program.md) of its own (node `/step_controller`) and lets it move the legs in 1 s, without waiting.

A beep is one `BuzzerState` with `freq` 1900, `on_time` 0.2, `off_time` 0.01, `repeat` 1.

### End

`q` or Esc in the window, or Ctrl+C, ends the work loop. The program then shuts ROS down and ends. **No program stops the walking**: `prevent_falling` sends nothing at its end, and `cross_bridge` sends a velocity of zero, which
[does not end a walk](../api/walking.md#controllercmd_vel-topic).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

In yours, send a `Traveling` message on `/controller/traveling` with `gait` 0 and `time` 1.0 while ROS still runs (not tried on the robot).

"While ROS still runs" needs care, because `rclpy` by itself shuts ROS down on Ctrl+C, and then no message can leave. The five originals set a handler of their own for the signal SIGINT after `rclpy.init()`.
It replaces that of `rclpy` and only tells the work loop to end; the loop then sends its last message and shuts ROS down itself. Do the same, or follow the steps under [end a program with a stop](app-programs-launch-files.md#end-a-program-with-a-stop), which also cover SIGTERM, the signal that a launch program sends later.

A grip that is under way when the program ends breaks off at its next command, so the arm stays where it is with what it holds (inferred).

How this is known: Hiwonder's code; the handler of `rclpy` from its [source](../overview/references.md#ros2-rclpy-source) section "signal_handler.cpp"; the byte order of the color picture was [measured](../hardware/depth-camera.md); the queue of 10 from the source of [message_filters](../overview/references.md#ros2-message-filters-source).

## Watching the floor

The two floor programs are the simplest use of these parts: they need a distance but no place. Both look at three small patches of the depth picture, left, middle and right, each 10 x 10 pixels.
A patch is **off** if its distance differs from the stored one by more than 0.04 m, to either side. So a step up counts like a drop.

| Patches of | Rows | Columns: left | middle | right |
|---|---|---|---|---|
| `prevent_falling` | 245 to 254 | 95 to 104 | 315 to 324 | 535 to 544 |
| `cross_bridge`, measuring | 290 to 299 | 165 to 174 | 315 to 324 | 465 to 474 |
| `cross_bridge`, walking | 290 to 299 | 85 to 94 | 315 to 324 | 545 to 554 |

The distance of a patch, in meters, is the mean of all values above 0 and below 30000, divided by 1000 and rounded to three decimals. Without a valid value it is not-a-number, which counts as 0 while walking. So a patch without a reading counts as an edge.

### How both start

There is no switch: the robot walks with the first pictures. The steps are:

1. Wait for the servo program.
2. Send the arm to 19: 500, 20: 700, 21: 85, 22: 150, 23: 500, 24: 700 in 1 s and take the stance DEFAULT_POSE. The bridge program does these two in the other order.
3. Wait 1 s and begin the work loop.

For each picture both show the window `depth_color_map`: the depth times 0.45, rounded and cut to 255 (`convertScaleAbs`), in OpenCV's colors `JET`, with a filled black dot of radius 10 on the middle of each patch in use. They log the three distances as a list, left, middle, right.
If pictures stop arriving, the programs send nothing new, and the robot walks on at the last velocity.

### Fall prevention: `prevent_falling`

The robot walks ahead and turns to the left wherever a patch is off. The program sends a `Twist` on `/controller/cmd_vel`. It remembers whether it is turning, and a time t, which at first is the time of its start. For each picture:

1. If any patch is off: send `angular.z` 0.2 rad/s and all else 0, note that it is turning, set t to now + 0.3 s. This is sent again with each such picture.
2. Otherwise, if it is turning and t has passed: note that it is not turning, send a velocity of zero, set t to now + 0.2 s.
3. Otherwise, if it is not turning and t has passed: send `linear.x` 0.05 m/s.
4. Otherwise send nothing.

So it goes on turning for 0.3 s after the last bad picture, and pauses 0.2 s before it walks ahead.

### Bridge crossing: `cross_bridge`

Here the outer patches lie on both sides of the robot's way, and the robot steers away from the side that is off. For each picture the program sends one `Twist` with `linear.x` 0.02 m/s and the `angular.z` of this table. The first row that fits counts:

| Left | Middle | Right | `angular.z`, rad/s |
|---|---|---|---|
| off | off | off | everything 0, also `linear.x` |
| off | off | any | -0.2, to the right |
| off | good | any | -0.1 |
| good | off | off | 0.2, to the left |
| good | good | off | 0.1 |
| good | any | good | 0 |

After all three were off the program does not end: with the next good picture it walks on. Hiwonder's public code has another edition with five patches, a limit of 0.06 m and a narrow stance on the bridge; it needs a second number, `plane_distance_1`.

### Measuring the ground with `debug:=true`

Started this way, the robot stands and the program counts pictures. From the 51st on, the first picture with a valid distance ends the measuring. In `prevent_falling` all three patches must be valid, and the new ground distance is their mean, not rounded again. In `cross_bridge` only the middle one counts.
The number is saved as `plane_distance`, and **the robot begins to walk with the next picture**.

The depth examples and waste sorting find the folder for such files from the place of their own program file, after following links, and not by a fixed path. So a copy of the package in another workspace writes into that workspace.
Both floor programs go up two folders, one too few, and save into `example/example/config`, which their launch files do not read ([known problem](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save)). So the next start uses the old number again. Save yours to `example/config`, three folders up.

How this is known: Hiwonder's code, `prevent_falling_node.py` and `cross_bridge_node.py`.

## From a pixel to the arm

The three object programs need more than a distance: they need the place of the object in the coordinates of the arm, x ahead, y to the left, z up. All lengths are in meters. The input is:

- (u, v), the middle of the object in pixels, with its fraction, and d, the distance there;
- fx, fy, cx, cy, the focal lengths and the center of the lens: the elements 0, 4, 2 and 5 of `k` in the camera message, counted from 0.

The way leads from the camera over the gripper to the arm:

1. The point before the camera, x to the right, y down, z ahead: `x = (u - cx) d / fx`, `y = (v - cy) d / fy`, `z = d`.
2. `track_and_grab` and `object_classification` take 0.01 off x, for the distance between the color lens and the depth lens by the maker's remark. The volume program does not.
3. The same point as the gripper sees it: `X = z - 0.101`, `Y = b - x`, `Z = 0.045 - y`, with b = 0.018 in `track_and_grab` and 0.011 in the other two. As a matrix: rows (0, 0, 1, -0.101), (-1, 0, 0, b), (0, -1, 0, 0.045), (0, 0, 0, 1).
4. The point in the coordinates of the arm: P = E (X, Y, Z, 1), where E is the 4 x 4 matrix of the gripper's place and turn.

The [arm calculation](manipulator-kinematics-program.md) gives E, as a position and a quaternion. `track_and_grab` asks with `/arm_kinematics/get_current_pose` at the moment of measuring, because its arm follows the object. It asks from the picture loop, before the grip begins, so no picture is worked on until the answer is there.
It does not look at `solution`. Without a solution the pose holds only zeros, and the original takes them for a gripper at the origin of the arm: it grips at a wrong place (inferred). In yours, start the clock anew instead. The other two always look from one pose, their looking pose, so they ask once
with `/arm_kinematics/set_joint_value_target` for the counts of that pose.

Two things in the original make the place less exact. It takes the lens values of the depth camera's message, which on the examined robot [belong to another lens](../api/sensor-interfaces.md#depth-camera) (inferred); take those of `/depth_cam/rgb/camera_info` in yours.
And b differs by 7 mm between two programs for the same camera; the maker's public code has 0.011 in both.

How this is known: Hiwonder's code, functions `depth_pixel_to_camera` and `cal_position`.

## Follow and grab: `track_and_grab`

Of the three programs that use that place, this one finds its object by color. The arm looks ahead and keeps a colored object in the picture by turning servos 19 and 22. When the arm has come to rest, it grips the object and puts it aside.

### How `track_and_grab` starts

1. Open the color limits `/home/ubuntu/software/lab_tool/lab_config.yaml`.
2. Wait for `/arm_kinematics/get_current_pose` and `/arm_kinematics/set_pose_target`. Offer the services. Wait for the servo program.
3. Send the looking pose 19: 500, 20: 720, 21: 100, 22: 120, 23: 500, 24: 700 in 1 s and wait 1 s. Take the stance DEFAULT_POSE.
4. If `start` is true, do the same as `set_color` with the parameter `color`.

Pictures count only from 3 s after the services were offered; until then the window shows them without marks. A color that the file does not hold is noticed only when the next picture is worked on: `set_color` answers success, the program logs an error for each picture, sends nothing and shows no new picture. It works again after the next `set_color` with a good name.

### Finding the color

1. Halve the picture with OpenCV's default method (linear). Smooth it with a Gaussian of 3 x 3, sigma 3.
2. Turn it into 8-bit CIELAB, a color space of lightness and two color axes, from its true red, green, blue.
3. Keep pixels within `min` and `max` of the entry `lab`, `Stereo`, color of the file, both ends included.
4. Erode, then dilate, each once with a 3 x 3 square.
5. Of all outer outlines with at least 50 pixels of area in the halved picture take the one whose smallest enclosing circle has its **middle farthest to the left**. So with two red things the left one counts, not the larger one.
6. Middle and radius times 2, with their fractions, are those in the full picture.

### Following

Two [`PID`](maker-libraries.md#controller-sdkpid) controllers turn the arm toward the object. A PID controller works out a correction from the present error, its sum and its change, with the three gains P, I and D. The input is the middle as a part x of the width and y of the height.
The counts start at 500 for servo 19 and 150 for servo 22. Each `set_color` makes both counts and both controllers new, so nothing of the old color is left in them.

`stop` sends the arm to the looking pose, but keeps the counts, the state of both controllers and the color. So the first picture with the color after `start` sends the arm back near its old place, in 0.02 s. In yours, set the counts back and clear the controllers in `stop`.

| | Servo 19, by x | Servo 22, by y |
|---|---|---|
| P, I, D | 70.5, 1.0, 1.2 | 20.5, 1.0, 1.2 |
| wanted value | 0.5 | 0.5 |
| result is added to the count, which is cut to | 0 to 1000 | 100 to 720 |
| no change, and the controller cleared, if | x is not more than 0.02 away from 0.7 | y is not more than 0.02 away from 0.7 |

After each picture with the color, send 19 and 22, cut to whole numbers, with 0.02 s. The last row of the table is a still zone, in which the arm does not move. It lies at 0.7 while the controller aims at 0.5. That looks like a slip (inferred); with 0.5 in both places the arm comes to rest in the middle.

### When it grips

The program grips when the arm has been at rest for more than 2 s. While following, a clock starts anew whenever the color is missing, or one of the two counts moved by 3 or more since the last picture with the color. The counts are compared with their fractions, before they are cut to whole numbers.
The remembered counts are 0 at the start and after `stop`, so the first picture with the color starts the clock too; `set_color` and `start` do not touch it. When it reaches more than 2 s:

1. Take a patch of the depth picture around the middle. Only for this, cut the middle to whole pixels (i, j): columns i - 5 to i + 4 and rows j - 5 to j + 4, less what lies outside. Average the values above 0 and below 10000. If there is none, start the clock anew.
2. d is that mean in meters, rounded to three decimals, plus 0.01 (public code: 0.015).
3. Work out P as [above](#from-a-pixel-to-the-arm), from the middle (u, v) with its fraction. Mark that a grip is under way, which stops the following, and run the grip in a thread of its own.

Two switches decide whether the program follows: whether following is switched on, by `start`, `stop` and `set_color`, and whether a grip is under way. The grip changes only the second. So after a `stop` during a grip the arm finishes the grip and then stays still, because the first is off.
But `stop` clears the second switch too. If `start` comes before the old grip has ended, the original follows beside it, and both move the arm. In yours, let only the grip itself clear its mark.

### The grip of `track_and_grab`

Every request for the arm goes to `/arm_kinematics/set_pose_target` with the range -180 to 180 and the step (`resolution`) 1.0. The pitch, the angle by which the gripper points down, is 80 degrees if P lies below z 0.2 m, otherwise 30. It is chosen once, from P, and holds for both requests.

| Step | Servos, or what else is done | Time, s | Wait after it, s |
|---|---|---|---|
| 1 | beep; ask for P. Without a solution go to step 5 | | |
| 2 | 19 of the answer | 1 | 1 |
| 3 | 19 to 23 of the answer | 1.5 | 1.5 |
| 4 | 24: 450, close | 0.5 | 1 |
| 5 | ask for the point 0.03 m above P. Without a solution log an error and go to step 13 | | |
| 6 | 19 to 23 of the answer | 1 | 1 |
| 7 | 19: 500, 20: 720, 21: 100, 22: 120, 23: 500, 24: 450 | 1 | 1 |
| 8 | 19: 850, 20: 635, 21: 120, 22: 200, 23: 450 | 1 | 1 |
| 9 | 19: 850, 20: 130, 21: 400, 22: 200, 23: 450 | 1.5 | 1.5 |
| 10 | the same with 23: 500, 24: 700, let go | 1.5 | 1.5 |
| 11 | 19: 850, 20: 720, 21: 100, 22: 150, 23: 500, 24: 700 | 1.5 | 1.5 |
| 12 | 19: 500 | 1 | 2 |
| 13 | after success set the counts back to 500 and 150 and clear the controllers; in every case start the clock anew and take the mark of the grip away, so that the following goes on if it is still switched on | | |

### What its window shows

The window is called `depth`. While the following is switched off, during a grip, and when the color is missing, it shows the two pictures without any marks. At the left stands the color picture with a circle of thickness 2 around the object, in the color's entry of [`range_rgb`](maker-libraries.md#colors-and-drawing) or gray (85, 85, 85). At the right stands the depth from 0 to 2000 mm in `JET`.

While following, both carry a filled white dot of radius 5 on the middle of the object, not of the picture. The right one also has the distance of the one pixel under this dot as text at (10, 380): `Dist: <n>mm`, or `TOO CLOSE !!!` below 100 mm and without a reading. The text is in `FONT_HERSHEY_PLAIN`, scale 2, white of thickness 2 on black of thickness 10.

How this is known: Hiwonder's code, `track_and_grab.py`.

## Check your copy

These tests tell whether your copy decides like the original. They need no robot: feed the functions with made-up pictures, and write down what would be published. With another edition of OpenCV the last digit can differ.
The tests of shapes and volumes are with [their programs](example-programs-shapes-and-volume.md#check-your-copy).

### Tests of the floor programs

First the distance of one patch. Rows 290 to 299 and columns 315 to 324 of a depth picture hold 400 in the upper five rows; in the lower five rows, the left five columns hold 420 and the rest 30000. Expected: 0.407. A patch of zeros gives not-a-number.

For the bridge program, with the stored distance 0.412, three distances must give these velocities:

| Left, middle, right (m) | `linear.x`, `angular.z` |
|---|---|
| 0.412, 0.412, 0.412 | 0.02, 0 |
| 0.5, 0.412, 0.412; or 0, 0.412, 0.412; or 0.5, 0.412, 0.5 | 0.02, -0.1 |
| 0.5, 0.5, 0.412 | 0.02, -0.2 |
| 0.412, 0.412, 0.5 | 0.02, 0.1 |
| 0.412, 0.5, 0.5 | 0.02, 0.2 |
| 0.412, 0.5, 0.412 | 0.02, 0 |
| 0.5, 0.5, 0.5 | 0, 0 |

For fall prevention the times count too. The stored distance is 0.32 and t is at 0 s. Give three patches of 0.32 at each time, except 0.4 on the left at 0.2 s:

| Time, s | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.55 | 0.65 | 0.8 |
|---|---|---|---|---|---|---|---|---|
| sent: `linear.x`, `angular.z` | -- | 0.05, 0 | 0, 0.2 | -- | -- | 0, 0 | -- | 0.05, 0 |

### Tests of place and following

To test the way from a pixel to the gripper, take a lens with fx = fy = 500, cx 320, cy 200, the pixel (400, 240) and d 0.31 m, with the 0.01 m and the b of `track_and_grab`. The result in gripper coordinates is 0.209, -0.0216, 0.0202.

To test the following, make the controllers at 100.0 s and show pure red discs of radius 20 on black, 640 x 400, with the limits of red set to 35, 160, 110 and 255, 255, 255. The third column is the original; the fourth is a copy whose still zone lies at 0.5, as advised above:

| Time, s | Middle of the discs | Servo 22, servo 19, still zone at 0.7 | Still zone at 0.5 |
|---|---|---|---|
| 100.1 | (160, 200) | 150.04, 520.72 | 150, 520.72 |
| 100.2 | (160, 200) | 150.07, 538.46 | 150, 538.46 |
| 100.3 | (448, 280) | unchanged, because it lies in the still zone | 145.07, 519.05 |
| 100.4 | (320, 200), and a larger one, radius 40, at (480, 100) | 150.11, 538.52: the left one counts | unchanged: the left one counts and lies in the middle |
| 100.5 | none | nothing is sent | nothing is sent |

Last, test what `stop` keeps, with the still zone at 0.7. After the picture at 100.2 s call `stop` and then `start`, and show the third disc, which lies in the still zone. The original sends 19: 538 and 22: 150. A copy that sets the counts back sends 19: 500 and 22: 150.

Then call `stop` while a grip is under way, and wait for its end. No message for servos 19 and 22 with the time 0.02 s may follow, also not with a disc in the picture, until `start` is called.

How this is known: worked out on 2026-12-29 by running the original's calculating functions on a PC with OpenCV 4.11.0 and stand-ins for ROS; the two tests of `stop` follow from the code.

## What a rebuild should not copy

A copy that passes these tests still has the original's faults, unless you followed the advice above. The first is the worst, because the robot then walks without anybody steering it:

- The robot walks on when the two floor programs end, and when pictures stop arriving. Send `gait` 0 in both cases.
- The two floor programs [mislay](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save) the ground distance they measure.
- `track_and_grab` has its still zone at 0.7, but aims at 0.5. It keeps its counts over a `stop`, lets `start` begin the following beside a grip that is still under way, and does not test whether the arm calculation found the gripper's place.
- The three object programs use the lens values of the depth message.

The faults of the other two are with [shape sorting and volume](example-programs-shapes-and-volume.md#what-a-rebuild-should-not-copy).

## What it must copy to stay compatible

Two things must stay as they are, because files and instructions outside the programs use them:

- The keys in the settings files, and meters for the two floor programs but millimeters for shapes.
- The names of the arguments of the launch files, because the maker's manual prints them.

**Next:** [shape sorting and volume](example-programs-shapes-and-volume.md) for the other two of the five programs, or [the examples that carry objects](example-programs-transport.md), which walk to a block before they grip it.

## Open questions

The programs can be written without these answers; they would show how well the original performs.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **From a pixel to the arm:** put the arm into the looking pose of the sorting example over a flat floor (the arm moves; keep clear of it), and enter the smallest and the median depth of the region beside the distance from the camera's glass to the floor, measured with a ruler.
- TODO(robot-on): **Follow and grab:** put the red 30 mm block of the kit on a light stand 0.2 to 0.4 m before the camera, keep hands away and the space around the arm clear (the arm moves and grips), start `track_and_grab.launch.py` with the robot's programs stopped, and enter the rate of `/servo_controller` while it follows, whether the arm comes to rest, and at which distances the grip succeeds.
- TODO(robot-on): **Shape sorting:** start `object_volume_measurement.launch.py` over a flat floor with the robot's programs stopped (legs and arm move once at the start), lay a block, a ball and a can under the camera, and enter which kinds and volumes the window shows beside the true ones.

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

- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): section "signal_handler.cpp"
- [message_filters](https://github.com/ros2/message_filters/tree/humble) ([details](../overview/references.md#ros2-message-filters-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
