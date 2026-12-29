<!--
title: "Example programs: the package, walking and posture"
description: "How to write the package example and its walking and posture lessons -- package, launch files, 14 programs with every value they send, tests; leads to the camera examples."
part: rebuild
status: draft
order: 80
group: Examples, voice and large models
-->
# Example programs: the package, walking and posture

The package `example` holds the maker's lessons, short programs that each show one ability of the robot. Nothing starts them
after power-on, and the robot walks without them. Here you make the package itself with its launch files (the small
files that start several programs together) and the programs that need no camera: eight walk, five move the body or a foot, and one writes on the
display. All of them stand on the walking program and the servo program, which you make first. The [camera examples](example-programs-camera-pictures.md)
follow on the next page. Remember that every program here except the one for the display moves the robot as soon as it starts.

This page rests on the maker's code on the examined robot, read completely. No example was run on the robot, so what a rebuild cannot learn here is how the robot takes the
sharpest of the movements. The numbers under [Check your copy](#check-your-copy) were worked out on a PC.

Read first: [walking](../api/walking.md) for the messages, and [leg geometry](walking-program-leg-geometry.md) for foot places and stances.

This is the first page about the programs that nothing else on the robot needs. The pages after it go from simple to combined. The next ones take the other examples in turn: color pictures, the depth camera, shapes,
trained networks, people, and at last the programs that carry a block. Then come the [programs that walk on fixed spoken orders](voice-programs.md), and then [those that ask a large language model](large-model-programs.md).

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

The drawing shows the two ways to the legs. The gait examples ask the walking program, and the posture examples go past it.

```mermaid
flowchart TB
  G["eight gait examples"] -->|"walking commands"| WP["walking program<br/>/controller"]
  P["five posture examples,<br/>each with a walking<br/>engine of its own"] -->|"leg servo positions"| SP["servo program<br/>/controller_manager"]
  WP -->|"leg servo positions"| SP
  O["oled"] -->|"two lines of text"| BD["board driver<br/>/ros_robot_controller"]
  SP -->|"servo positions"| BD
```

## How an example reaches the legs

Follow `tripod_gait`, which walks ahead for five seconds. Its launch file starts the walking program (`/controller`), the servo program (`/controller_manager`) and then the example.
The example is a node, as ROS calls a running program with a name ([ROS 2 basics](../api/ros2-basics.md) explains the words). It waits until the two others are ready. Then it sends one
message of the type `Traveling`, which asks for the tripod gait without end. A gait is [the order in which the feet take turns](../api/walking.md#how-the-feet-take-turns).
The example waits 5 s, sends the stop and ends. The walking program does all the work in between: it turns the one message into a stream of positions for the leg servos.

The posture examples want movements that a gait does not have, such as leaning round in a circle. Each makes an object of the class `StepController`, the
[engine of the walking program](walking-program.md#the-working-loop), inside itself, and this second engine sends the positions of the leg servos directly to the servo program.
The walking program knows nothing of it. Its own idea of the stance, the six places where the feet stand, stays as it was.

This has two consequences. A posture example must not run while something else makes the robot walk, because both would command the same servos. And after a posture example, take a standard
stance before the next walk, because the walking program starts from where it believes the feet are and [the first walk jumps from there](walking-program.md#start).

How this is known: Hiwonder's code (`tripod_gait.py`, `step_controller.py`), read; not tried.

## What you need

The programs need nothing beyond the workspace itself, the folder `/home/ubuntu/ros2_ws` with the maker's packages. The versions are those of the examined robot.

| What | Version in the container | Used by |
|---|---|---|
| ROS 2 Humble with its Python library `rclpy` 3.3.13 | as on [ROS set-up](ros-setup.md) | all |
| SciPy, for turning angles | 1.8.0 | the posture examples, through the walking engine |
| the maker's modules `controller` and `kinematics` | [every module and its page](maker-libraries.md#every-importable-module) | gait and posture examples |
| the types of `kinematics_msgs`, `servo_controller_msgs`, `ros_robot_controller_msgs` | [interface definitions](interface-definitions.md) | all |

How this is known: `container-python.txt` of 2026-12-29 for the versions, the imports of the programs for the rest.

## The package

The package gives each program a command name, so that `ros2 run example <command>` and the launch files find it. This section describes it for all examples, also for those of the later pages.

`example` is a ROS 2 package of the build type `ament_python` (Python code only), version 0.0.0, and its manifest names no run-time dependency. The programs lie
in folders of the Python package `example`, and those folders have no `__init__.py`. Each program is one file with a function `main` that needs no arguments.

### Commands

For most programs the file has the name of the command. Only the files of `color_detect`, `color_recognition` and `color_track` add `_node` to it:

| Commands | Module |
|---|---|
| `tripod_gait`, `ripple_gait`, `forward_and_rorate`, `left_and_right`, `diagonally`, `speed_control`, `broken_line_walk`, `square_walk`, `oled`, `body_ik`, `height_adjustment`, `posture_adjustment`, `body_wave`, `body_circle` | `example.body_control.include.<command>` |
| `apriltag_recognition`, `apriltag_position`, `apriltag_track`, `ar`, `kcf`, `color_position` | `example.opencv_example.include.<command>` |
| `color_detect`, `color_recognition` | the same folder, `color_detect_node` and `color_recognition_node` |
| `color_track` | `example.color_track.color_track_node` |

The spelling `forward_and_rorate` is the maker's; keep it. These are 23 of the 40 commands that work. The other 17 belong to the later pages, which describe their programs:

| Commands | Module | Described with |
|---|---|---|
| `prevent_falling`, `cross_bridge` | `example.rgbd_example.include.<command>_node` | [depth camera](example-programs-depth-and-detection.md#what-you-need) |
| `track_and_grab`, `object_classification`, `object_volume_measurement` | `example.rgbd_example.include.<command>` | the same |
| `yolo_node`, `yolo_detect_demo` | `example.yolo_detect.<command>` | [object detection](example-programs-object-detection.md#commands-and-launch-files) |
| `garbage_classification` | `example.garbage_classification.<command>` | the same |
| `hand_detect`, `finger_trajectory`, `hand_gesture`, `face_track`, `pose_control` | `example.mediapipe_example.include.<command>` | [hands, faces and bodies](example-programs-hands-and-bodies.md#programs-and-launch-files) |
| `automatic_pick`, `navigation_transport` | `example.navigation_transport.<command>` | [carrying objects](example-programs-transport.md#files-and-commands) |
| `intelligent_pick`, `intelligent_transport` | `example.intelligent_transport.<command>` | the same |

Six more names lead to no program, so leave them out. The setup file registers four commands whose files do not exist: `selfbalancing`,
`forward_back`, `intelligent_kick` and `narrow_slit_traversal`. The robot's build folder holds a fifth, `yolov11_node`, which even the setup file
no longer names. The sixth, `across_the_steps`, is in the public setup file only, also without a file.

How this is known: Hiwonder's code (`setup.py`, `package.xml`), read; `yolov11_node` from `ros-executables.txt` of 2026-12-29.

### What the setup file installs

The setup file (`setup.py`) tells the build what goes where:

| From the source folder | Installed into |
|---|---|
| the top folder `example` alone, as Python code | the Python packages |
| every `*.launch.py` one folder below it | `share/example/launch` |
| `config/*.yaml` | `share/example/config` |
| `resource/*.dae` | `share/example/resource` |

The only `.dae` file is `flag.dae`, the [flag of the transport programs](example-programs-transport.md#files-and-commands). The folders that hold the programs are missing from the first row. The
package works all the same, but only because the workspace is built with links to the source. A better setup file lists all folders (see [below](#what-a-rebuild-should-not-copy)).

Three things complete the frame. A file `setup.cfg` puts the commands into `lib/example` of the install folder, for both the develop and the install step, because `ros2 run` and the launch files look there.
An empty file `resource/example` goes to `share/ament_index/resource_index/packages`, and `package.xml` to `share/example`; by them ROS finds the package. The manifest names
only four packages for tests: `ament_copyright`, `ament_flake8`, `ament_pep257` and `python3-pytest`. Its description and license were never filled in and its maintainer is a placeholder name.
Nothing reads these three, so write your own; a rebuild should also name the packages it needs to run. A folder `test` holds the three style checks that ROS puts into every new Python package; leave it out.

How this is known: Hiwonder's code (`setup.py`, `setup.cfg`, `package.xml`), read.

### Settings files

The 14 programs of this page read no settings file. The folder `config` belongs to the other examples, and this table tells which files you need:

| File | Loaded by |
|---|---|
| `roi.yaml` | `color_detect_node.launch.py`; values on [camera examples](example-programs-camera-pictures.md#parameters) |
| `automatic_pick_roi.yaml` | `automatic_pick.launch.py`, `intelligent_pick.launch.py` |
| `garbage_classification_roi.yaml` | `garbage_classification.launch.py` |
| `plane_distance.yaml`, `bridge_plane_distance.yaml` | `prevent_falling.launch.py`, `cross_bridge.launch.py` |
| `object_classification_plane_distance.yaml` | `object_classification.launch.py`, `object_volume_measurement.launch.py` |
| `object_volume_measurement_plane_distance.yaml` | nothing; `object_volume_measurement` only [writes it](example-programs-shapes-and-volume.md#how-the-volume-example-starts) |
| `color_sorting_roi.yaml`, `line_follow_clean_roi.yaml` | nothing; leave them out |
| the folder `3d_model` | nothing; it is a second copy of the [models of `ar`](example-programs-camera-pictures.md#the-model-files), leave it out |

Two more files of the package are not started or read by anything. `custom_csrt.xml` holds settings that fit OpenCV's MedianFlow tracker and not, as its name says, CSRT (inferred from their names), and
[`color_detect_demo.py`](example-programs-camera-pictures.md#the-stand-alone-color-demonstration) is a demonstration that stands alone.

How this is known: Hiwonder's code (the launch files and programs of the package), read.

### Launch files

A launch file starts an example together with the programs it needs. Each program has one of its own name in its folder, and here too `color_detect`, `color_recognition` and `color_track` add `_node` to it.
All work alike:

1. Read the environment variable `need_compile`, and stop with an error if it does not exist. At `True` look for the other packages where they are installed, otherwise in `/home/ubuntu/ros2_ws/src`.
   [The robot is set to `False`](launch-tree.md#how-the-launch-files-work-together).
2. Start the parts of the table in its order, without waiting between them.
3. Start the program itself last, with output to the screen and without a node name or name space from the launch file.

| Launch file | Starts first |
|---|---|
| the 14 of `body_control` | `controller.launch.py` |
| `color_detect_node`, `apriltag_recognition`, `ar` | `depth_camera.launch.py` |
| `color_recognition_node`, `color_position` | `controller.launch.py`, `color_detect_node.launch.py` |
| `apriltag_position`, `apriltag_track` | `controller.launch.py`, `apriltag_recognition.launch.py` |
| `kcf` | `controller.launch.py`, `depth_camera.launch.py` |
| `color_track_node` | `controller.launch.py`, `arm_kinematics_node.launch.py`, `color_detect_node.launch.py` |

The row that matters is the first, because `controller.launch.py` starts the board driver and the servo, arm and walking programs. The robot's normal programs contain the same four. So
[stop the normal programs](../software/operations.md#stop-the-robots-programs) before you start any example that has this file in its row, or each of the four runs twice. When an example ends by itself, the
programs started with it go on until Ctrl+C.

`controller.launch.py` also starts the arm calculation, so `color_track` starts that one twice; one is enough. `color_track_node` also reads the variable `MACHINE_TYPE`, uses it for nothing and
starts without it; leave that out.

The arguments of the launch files are the parameters of the programs, under the same names: [those of this page](#parameters-of-the-walking-examples) and those of the
[camera examples](example-programs-camera-pictures.md#parameters). Only `enable_display`, which opens a picture window, passes from one file to another:

- `apriltag_position` and `apriltag_track` hand it on to the tag finder with the default `false`.
- `color_track_node` hands it to the color finder with the default `true`.
- `color_recognition_node` and `color_position` hand nothing on. An `enable_display:=true` on their command line still reaches the color finder, because
  [arguments are shared](launch-tree.md#how-the-launch-files-work-together).

How this is known: Hiwonder's code (the launch files of the three folders), read; not tried.

## Gait examples

With the package in place, write the eight programs that let the [walking program](walking-program.md) walk. They send their messages on its topic (a named channel) `/controller/traveling`, and
they differ only in what they send. The course is the same for all:

1. Start ROS and make a node with the name of the command.
2. Read the parameters, if there are any.
3. Make a [`ControllerClient`](walking-program-commands.md#the-class-controllerclient), the maker's helper that sends walking commands. It is a second node, `controller_client`, and its making waits without
   limit for the service `/controller/set_pose_1` of the walking program.
4. Wait without limit until the service `/controller_manager/init_finish` of the servo program exists. It is not called.
5. Send the messages of the [table below](#what-each-gait-example-sends), with the waits between them.
6. Send the stop. Destroy the client node, shut ROS down and end.

Neither node ever handles events (in ROS words, it is never spun), so neither answers a request.

The last message leaves just before the program ends, and a message sent in that moment [may never be delivered](../api/walking.md#stop-the-robot). Wait about 0.2 s after it in yours.

### What each gait example sends

All eight programs send one basic message and change a field or two of it. The basic message asks for a walk straight ahead that never ends by itself:

| Field | Value | What it means here |
|---|---|---|
| `gait` | 1 | the ripple gait, with four feet on the floor; 2 is the tripod gait, with three |
| `stride` | 40.0 mm | how far a foot swings ahead in a step |
| `height` | 15.0 mm | how high a foot is lifted |
| `direction` | 0 | straight ahead; angles count to the left |
| `rotation` | 0 | no turn |
| `time` | 1.0 s | for one step |
| `steps` | 0 | walk without end |
| `interrupt` | true | the walking program does not use it |
| `relative_height` | false | `height` is a length and not a share |

The stop is the same message with `gait` 0. This table names only what differs from the basic message. Each text in the third column is a line of its own, and the numbers in it are the values of the parameters.

| Program | What it sends | Text in the log |
|---|---|---|
| `tripod_gait` | gait 2, wait 5 s, then the stop | `forward`, `stop` |
| `ripple_gait` | gait 1, wait 5 s, then the stop | `forward`, `stop` |
| `forward_and_rorate` | gait 1, wait 5 s; the stop, wait 1 s; gait 1 with rotation 1.0, wait 5 s; then the stop | `forward`, `rorate`, `stop`; the first stop, in the middle, writes nothing |
| `left_and_right` | direction 90 degrees, wait 5 s; direction 270 degrees, wait 5 s; then the stop | `move left`, `move right`, `stop` |
| `diagonally` | direction as the parameter says, wait 5 s, then the stop | `Movement angle 45 degrees`, `stop` |
| `speed_control` | stride and time as the parameters say, wait 5 s, then the stop | `stride: 15`, `Interval time between each step 1s`, `stop` |
| `broken_line_walk` | direction 45 degrees, wait 4 s; direction -45 degrees, wait 4 s; and again without end | none |
| `square_walk` | directions 0, 90, 180, 270 degrees, wait 4 s after each, then the stop | `Moving in direction: 0` and so on, each with a degree sign directly after the number; nothing for the stop |

Three details hold for all of them:

- **Directions go out in radians,** so -45 degrees is sent as -0.785.
- **There is no stop between two directions.** The walking program changes over at the end of a step.
- **The log text follows its message and comes before the wait.** Only `square_walk` writes before it sends. Each text is a line of the level information and is green: it begins with
  the bytes ESC `[1;32m` and ends with ESC `[0m`. "Green" means this everywhere here and on the camera examples.

The turn in `forward_and_rorate` is not what it looks like. It keeps the stride of 40 mm, and with a stride `rotation` is
[a share and not an angle](walking-program-gaits.md#how-far-the-robot-goes), where 1.0 is all turn. So by the leg library's rules the robot does not walk a bend. It turns on the spot to the left, about 17 degrees
with each step. The legs can reach all foot places of that step (worked out, not tried).

### What Ctrl+C does

These walks have no end of their own, so an interrupted example has to send the stop. In the original only two of the eight do.

The stop can only leave while ROS still runs, and `rclpy` works against that. Its `rclpy.init()` installs a handler of its own for Ctrl+C (the signal SIGINT), which shuts ROS down at once.
A stop that you send afterwards, in an `except KeyboardInterrupt` or a `finally`, therefore reaches nobody. Take the signal over in one of two ways:

- **As the original does:** call `signal.signal(signal.SIGINT, <your function>)` after `rclpy.init()`. Your function replaces that of `rclpy`, so ROS still runs in it.
- **Or switch the handler of `rclpy` off:** `rclpy.init(signal_handler_options=SignalHandlerOptions.NO)`, with the class from `rclpy.signals`. Ctrl+C is then an ordinary `KeyboardInterrupt`.

`broken_line_walk` and `square_walk` go the first way. Their function writes "Received SIGINT, stopping...", in green, sends the stop, destroys
the node, shuts ROS down and asks to exit with 0. But a clean-up in the original then tries to send the stop once more, without ROS. So the program ends
with an error and another exit code (inferred). Send the stop once in yours, wait 0.2 s, and exit with 0.

The other six have no such handling, so [they send no stop when interrupted](#six-walking-examples-do-not-stop-the-robot-when-interrupted). Give it to all eight.

#### Ctrl+C in a program that handles events

The programs of this page only send and wait, so Python notices Ctrl+C at once, in `time.sleep`. Most [camera examples](example-programs-camera-pictures.md#how-ctrlc-is-taken) handle events, and there both ways have
a gap. An event loop such as `rclpy.spin()` waits outside Python until something arrives. Python runs your function, or raises `KeyboardInterrupt`, only after that wait ends. While messages come, that takes a moment; without any, the
program does not react (inferred). The handler of `rclpy` has no such gap, because it wakes the loop itself.

So in a program that handles events take the first way, let your function only note that the end is wanted, and call `spin_once(timeout_sec=0.1)` of the executor in a loop until the work has ended. Then send the last message, wait 0.2 s and shut ROS down.

How this is known: Hiwonder's code for the programs; the source of [rclpy](../overview/references.md#ros2-rclpy-source) section "src/rclpy/signal_handler.cpp" and section "rclpy/signals.py" for the handler; not tried.

### Parameters of the walking examples

Two of the programs take parameters, each of them also a launch argument of the same name. The programs declare the same values as defaults, so they hold with `ros2 run` too.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=node,name,effect,shipped_value,unit,range where=page:rebuild/example-programs-body-and-vision.md sort=node notes=no -->
| Node | Parameter | Effect | Value as shipped | Unit | Allowed values |
|---|---|---|---|---|---|
| /diagonally | direction | The direction of the walk, from straight ahead to the left. | 45 | degrees | whole numbers |
| /speed_control | period | The time of one step. | 1 | s | whole numbers above 0 |
| /speed_control | stride | The stride of the walk. | 15 | mm | whole numbers, 0 to 65 by a remark of the maker |
<!-- END GENERATED -->

All three are of the type integer, so give the original a whole number. `rclpy` refuses any other type, and that ends the program (read in the code of `rclpy`; not tried). A rebuild that declares
them with `dynamic_typing` takes whole numbers and fractions alike.

How this is known: Hiwonder's code, the eight programs and `controller_client.py`, read; not tried on the robot. The public copies of these programs differ only in blank lines.

## Posture examples

The next five programs move the body over standing feet, or move one foot, with a walking engine of their own. That engine, `StepController`, is a node `step_controller` with
its own working thread, and it publishes on `/servo_controller`. How it takes a stance and shifts the body is on [the walking program](walking-program.md).

The five programs use only the calls of this table. Times are in seconds and shifts in mm, and the pages behind the links tell what happens inside.

| Call | What it does here | Used by |
|---|---|---|
| [`set_build_in_pose(name, time)`](walking-program-commands.md#leave-an-order-for-the-loop) | takes a stance; returns at once | all but `body_ik` |
| [`transform_pose_euler(shift, axes, angles, time)`](walking-program-commands.md#leave-an-order-for-the-loop) | shifts and turns the body from where it is, angles in degrees; returns at once | `height_adjustment`, `posture_adjustment` |
| [`set_step_mode(gait, stride, height, direction, rotation, time, repeat=0)`](walking-program-commands.md#leave-an-order-for-the-loop) | walks without end; returns at once | `height_adjustment` |
| [`set_leg_position(leg, place, time)`](walking-program-commands.md#move-the-legs-at-once) | sends one leg and returns its three angles in rad | `body_ik` |
| [`set_pose_base(six places, time)`](walking-program-commands.md#move-the-legs-at-once) | sends all legs, past the working thread | `body_wave`, `body_circle` |
| [`kinematics_calculate.transform_euler(six places, shift, axes, angles, degrees=False)`](walking-program-leg-geometry.md#all-six-feet-at-once) | calculates six new places; `axes` goes to SciPy as it is, `xy` or `xyz` | `body_wave`, `body_circle` |
| [`build_in_pose.DEFAULT_POSE_M`](walking-program-leg-geometry.md#the-built-in-stances) | the six places of the higher stance | `body_wave`, `body_circle` |

> HAZARD: The posture examples move the legs of a standing robot without the limits that the walking program sets for body movements (known by: Hiwonder's code; not
> tried). Try a copy first with the body on a stand and the feet clear. To recover, publish a `Traveling` message with `gait` -2 and `time` 2.0.

The five share this course:

1. Start ROS, make a node with the name of the command, and make the `StepController`.
2. Wait until `/controller_manager/init_finish` exists.
3. Do the movements of the program, as the sections below say.
4. Write "stop" to the log, in green. An error in the movements ends them at once and is written to the log, as an error, in place of "stop". No stance is taken after it.
5. Destroy the node of the engine, shut ROS down and end.

None of the programs handles events, neither for its own node nor for `step_controller`, so they do not react to `/step_controller/cmd_param`.

Ctrl+C is handled by four of the five, all but `body_ik`, in the [first way above](#what-ctrlc-does). They write "Received SIGINT, stopping..." in green, take their stance in 1 s, wait 1 s, destroy the node, shut ROS down and exit
with 0. "Their stance" is the one each takes at its start: `DEFAULT_POSE`, the standard stance, or `DEFAULT_POSE_M`, the same with the body 25 mm higher.
The original takes the signal over only after that first stance and its wait of 1 s, and until then Ctrl+C ends it without one. Do it before the first movement in yours.

How this is known: Hiwonder's code on the examined robot (the five programs, `step_controller.py`, `build_in_pose.py`, `pose_transformer.py`), read; not tried. This holds for the five sections that follow
too. The public `body_ik` differs as its section says, the others only in blank lines.

### One foot in and out: `body_ik`

This example shows how a foot place becomes joint angles. It moves the foot of the left middle leg, leg 2. Positions are x, y, z in mm from the middle of the body, x ahead, y left, z up.

1. Do three times: move leg 2 to (0, 140, -50) in 2 s and write the three joint angles that the call returns to the log. Wait 2.5 s. Move leg 2 to (0, 250, -50) in 2 s and write its angles.
2. Write "stop" and end. No stance is taken, so the foot is left at the outer place, 20 mm above the floor (by the stance's height of -70).

A place out of reach is an error and ends the course at once. The angles stand in the log in green as Python prints a list, with all digits: `[q1, q2, q3]`. Before that line `StepController` writes one of its own
for each movement, such as `2: (0, 140, -50)`.

The original does not wait after the outer place. So the next inward command replaces the outward one at once, and only the last outward movement is seen. The public copy waits another 2.5 s there; do
the same if the lesson is to show the movement.

### Up and down while walking: `height_adjustment`

This example shows that a walk and a posture change can run together, because one engine works out both.

1. Take the stance `DEFAULT_POSE` in 1 s; wait 1 s.
2. Walk with `set_step_mode`: gait 1, stride 40 mm, height 15 mm, direction 0, rotation 0, 0.8 s for each step, and `repeat` 0, which means without end.
3. Do ten times: 20 times shift the body with `transform_pose_euler` by (0, 0, 3) mm in 0.1 s, without a turn, and wait 0.1 s; then 20 times by (0, 0, -3) mm in the same way.
4. Take `DEFAULT_POSE` in 1 s, which also ends the walk; wait 1 s; write "stop"; end.

The walk belongs to the example's own engine, so a stop sent to the walking program does not end it (inferred). On Ctrl+C the example takes its stance, and that does.

That is 60 mm up and down, 4 s for each round, 40 s in all. The true way is somewhat shorter (inferred). One shift has five parts, one for each round of the working thread. A round takes a little more than 20 ms,
so 0.1 s is not quite enough for five, and the next shift replaces the unfinished one.

### Tilt and shift: `posture_adjustment`

This example tilts the body about two axes, brings it back, and then shifts it. It first takes `DEFAULT_POSE` in 1 s and waits 1 s. Each line of the table is one call of `transform_pose_euler` and adds to the one before:

| Shift (mm) | Turn (degrees), about fixed axes in the order written | Time | Wait after it |
|---|---|---|---|
| 0, 0, 0 | x -15 | 1 s | 1 s |
| 0, 0, 0 | y 15 | 1 s | 1 s |
| 0, 0, 0 | y -15, then x 15 | 2 s | 2 s |
| 40, 0, 0 | none | 1 s | 1 s |
| 0, 40, 0 | none | 1 s | 1 s |
| -40, -40, 0 | none | 2 s | 1 s |

At the end it takes `DEFAULT_POSE` in 1 s again, waits 1 s and writes "stop". The last shift gets only half of its time, and the stance finishes the way.

The order of the axes in the third line matters. It takes the two turns back in reverse order and so exactly, and the feet stand as in `DEFAULT_POSE` again before the shifts begin.
The line uses the axis order `yxz` of SciPy with the angles (-15, 15, 0). As turns about x, y, z in that order this is 15.504, -14.478 and -3.967 degrees, and the
engine spreads these three evenly over the time.

### Leaning round in a circle: `body_wave`

This example leans the body round in a circle, faster and wider, then slower and smaller. It works out every stance itself and sends it at once, past the working thread, and so does `body_circle` below.
One step is always the same three actions:

- Turn the six feet of `DEFAULT_POSE_M` with `kinematics_calculate.transform_euler`, with shift 0, axes `xy` and the angles (r, p) in radians.
- Give the result to `set_pose_base` with the time t.
- Wait t.

The angles come from these values:

| Symbol | Unit | Meaning |
|---|---|---|
| J | none | the round's number for size and speed: a larger J leans further and goes round in larger steps |
| F, G | degrees | how far round the circle the lean points |
| A | rad | how far the body leans |
| r, p | rad | the turns about x and y |
| t | s | the time of a step: 0.03 s, except 0.5 s for the very first one |

The course goes through nine rounds, five rising and four falling:

1. Take the stance `DEFAULT_POSE_M` in 1 s and wait 1 s, then 0.8 s more.
2. **Rising.** For J = 7, 9, 11, 13, 15: start with F = 90. While F is at most 445, first add 4 + 0.3 J to F, then make a step with
   A = 0.018 (J + (F - 90) / 180), r = A sin F and p = A cos F.
3. **Falling.** For J = 15, 12, 9, 6: start with F = 445. While F is at least 90, first subtract 4 + 0.3 J from F, then make a step with G = 540 - F,
   A = 0.018 (J - 3 (1 - (F - 90) / 360)), r = A sin G and p = A cos G.
4. Take `DEFAULT_POSE_M` in 1 s, wait 1 s and write "stop".

That makes 452 steps in at least 14 s, and the greatest lean is 0.306 rad, 17.5 degrees.

### Flat circles: `body_circle`

This example moves the body in level circles that grow from 10 to 37 mm.

1. Take `DEFAULT_POSE_M` in 1 s and wait 1 s. Send the same stance with `set_pose_base` in 1 s and wait 0.8 s.
2. For each radius of 10, 13, 16 and so on to 37 mm, go through the angles 180, 175 down to 5, then 360, 355 down to 185 degrees. At each angle shift the feet of `DEFAULT_POSE_M` with
   `transform_euler` by (radius x cos, radius x sin, 0), without a turn. Send them with the time 0.02 s and wait 0.02 s.
3. Take `DEFAULT_POSE_M` in 1 s, wait 1 s and write "stop".

Seen from above the body goes round clockwise, beginning at the rear. That makes 72 stances for a circle and 720 in all, at least 14.4 s.

## The display example: `oled`

The last program moves nothing. It writes two lines on the [display](../api/using-display-and-controls.md#display) of the control board, past the walking and servo programs.

1. Make a node `oled` and a publisher on `/ros_robot_controller/set_oled` (`ros_robot_controller_msgs/msg/OLEDState`, queue 1).
2. Wait until `/controller_manager/init_finish` exists.
3. Send line `index` 1 with the text "Hello word" (so spelled) and wait 0.2 s.
4. Send line 2 with "Hello Hiwonder" and end. The original ends at once, so this line may be lost; wait 0.2 s first in yours.

Its launch file also starts the program `/oled_show`, which writes on the same two lines, and whichever comes last stays. So the greeting may be missing although your copy is right.

How this is known: Hiwonder's code, `oled.py`; not tried.

## Check your copy

None of these tests needs a robot that stands. Test every program first with a stand-in: a small program that offers the two services they wait for, `/controller/set_pose_1` and
`/controller_manager/init_finish`, and writes down every message with its time.

### What the gait examples must send

Seven numbers in a row are gait, stride, height, direction, rotation, time and steps.

| Test | Expected on `/controller/traveling` |
|---|---|
| `ripple_gait` | two messages, 5 s apart: 1, 40.0, 15.0, 0, 0, 1.0, 0, then the same with gait 0 |
| `forward_and_rorate` | four messages at 0, 5, 6 and 11 s with `gait` 1, 0, 1, 0; `rotation` 1.0 in the third only; three lines in the log |
| `left_and_right` | directions 1.5708 and 4.7124, 5 s apart, then the stop with direction 0 |
| `square_walk` | directions 0, 1.5708, 3.1416, 4.7124, 4 s apart, then the stop after 16 s |
| `diagonally` with `direction:=30` | direction 0.5236 |
| `speed_control` with `stride:=30 period:=2` | stride 30.0, time 2.0 |
| each of the eight, with Ctrl+C 2 s after its first message | the stop arrives as the last message; try this with real ROS, because a stand-in does not show the [handler of `rclpy`](#what-ctrlc-does). The original passes only with `broken_line_walk` and `square_walk` |

### What the posture examples must do

These programs send servo positions in counts, the [unit of the servos](walking-program-leg-geometry.md#angles-to-servo-positions), on `/servo_controller`. The steps before the counts can be checked too:

| Test | Expected |
|---|---|
| `body_ik` | six messages on `/servo_controller`, each for servos 11, 9, 7 in 2.0 s: 500, 197, 805 for the inner and 500, 331, 517 for the outer place; the angles in the log are 0, 1.266, -1.280 and 0, 0.704, -0.0745 rad, all within 0.001 |
| `height_adjustment` | the stance at 0 s, the walk at 1 s, 400 shifts from 1 s on, 0.1 s apart, 3 mm up twenty times, then down; the stance again at 41 s |
| `body_wave`, steps in the five rising and four falling rounds | 59, 53, 49, 45, 42; 42, 47, 53, 62 |
| `body_wave`, (r, p) of steps 1, 2, 248, 249 and 452, in rad, within 0.0001 | (0.1259, -0.0135), (0.1243, -0.0269), (0.3053, 0.0160), (0.2606, -0.0626), (0.0531, -0.0043) |
| `body_circle`, first three shifts | (-10, 0), (-9.96, 0.87), (-9.85, 1.74) mm |

### The stances, count by count

If a movement looks wrong, compare whole stances. The counts are those of servos 1 to 18 in that order; the message itself lists the servos leg by leg. A step
beside a whole number can differ by one count. In the original a turn or shift may be cut short by the next one, so the counts at its end hold for the calculation, not for a recording.

<details>
<summary>Servo counts of nine stances from three posture examples</summary>

| Stance | Counts of servos 1 to 18 |
|---|---|
| `posture_adjustment`, end of the first turn | 598 305 445 821 506 544 580 285 491 873 500 500 598 305 445 821 493 455 |
| end of the second | 497 358 582 669 435 567 586 285 474 875 420 510 681 294 271 959 462 459 |
| end of the third | 655 344 319 680 471 528 664 335 318 681 500 500 655 344 319 680 528 471, which is `DEFAULT_POSE` |
| after the shift of 40 mm ahead | 693 306 317 682 390 609 648 351 320 679 416 583 587 412 339 660 475 524 |
| after the shift of 40 mm to the left | 741 389 360 668 443 632 717 447 324 645 376 562 639 492 323 625 413 480 |
| `body_wave`, step 1 | 625 429 340 539 459 507 638 439 327 511 501 496 618 439 355 524 543 487 |
| `body_wave`, step 248 | 648 487 263 448 445 473 674 510 205 404 498 507 654 473 246 466 552 533 |
| `body_circle`, first stance | 582 417 409 590 486 513 601 398 410 589 521 478 605 394 410 589 546 453 |
| `body_circle`, radius 37, 185 degrees, the last | 534 455 417 584 516 474 585 402 409 590 575 420 621 369 414 582 604 400 |

</details>

How this is known: worked out on a PC on 2026-12-29 from the rules on this page and on [leg geometry](walking-program-leg-geometry.md), whose stances the same calculation gives exactly. On the same day a rebuild
written from this page and the maker's 14 programs were run side by side with stand-ins for ROS: messages, order and times were equal. Nothing was compared with the robot.

## What a rebuild should not copy

Two faults of the original matter. The first can leave a robot walking, so send the stop on Ctrl+C in every one of the programs. The smaller oddities, such as the missing wait in `body_ik`,
stand with the part they concern.

<!-- BEGIN GENERATED problems page=rebuild/example-programs-body-and-vision.md -->
### Six walking examples do not stop the robot when interrupted

- **Affects:** `tripod_gait`, `ripple_gait`, `forward_and_rorate`, `left_and_right`, `diagonally`, `speed_control`
- **What you see:** If one of them is started alone with `ros2 run` and interrupted, the robot walks on without end.
- **Why:** They send a walk without a number of steps and send the stop only after their waiting time; nothing sends it on Ctrl+C.
- **What to do:** Have the stop message ready (api/walking.md). Started by its launch file the walking program ends with them.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/body_control/include/tripod_gait.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/example/body_control/include/speed_control.py (inside the container); [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function set_step_mode_base

### The package example works only from its source folder

- **Affects:** the package `example`
- **What you see:** Built in the usual way, or with `need_compile` at True, its programs or launch files are not found.
- **Why:** Its setup file installs only the top folder of Python code, not the folders with the programs, and puts all launch files in one folder, while launch files that include others look for them under their source path.
- **What to do:** Build with `--symlink-install` and leave `need_compile` at False, as the robot does.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/setup.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/color_position.launch.py (inside the container)
<!-- END GENERATED -->

## What it must copy to stay compatible

Nothing else depends on these 14 programs. Keep the command names and the arguments `direction`, `period` and `stride`, because the maker's manual tells its readers to
type them; allow fractions in all three.

**Next:** [camera pictures](example-programs-camera-pictures.md), whose color finder and tag finder other examples build on.

## Open questions

The programs were read and not run. What is open is how the robot takes the sharpest of the movements. The turn in `forward_and_rorate` is the one to look at first.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Gait examples:** on a stand with the feet clear, send `gait` 1, `stride` 40, `height` 15, `time` 1.0, `rotation` 1.0, `steps` 2 and see that no two legs touch and no leg jumps. Only then send the same on the floor with a meter free on all sides, and enter by how many degrees the robot turns with each step and whether the feet slip. By the calculation it is about 17 degrees.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): section "src/rclpy/signal_handler.cpp" and section "rclpy/signals.py"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
