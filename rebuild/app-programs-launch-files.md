<!--
title: "App programs: package and launch files"
description: "How the mode programs are packed and started -- the package app, one launch file for each mode, the argument debug, the file that starts them at power-on, and tests."
part: rebuild
status: draft
order: 71
group: The robot programs
-->
# App programs: package and launch files

The ROS package `app` holds eight programs, most of them behind the modes of the phone app, and its launch files start them. A launch file is a short
Python file that starts one or more programs with their settings. Here you write the package description, one launch file for each mode, and one
that starts them at power-on. You write the programs themselves on the pages that follow:
[the frame, lidar and balancing](app-programs-lidar-line-tracking.md), [line and object](app-programs-line-and-object.md),
[ball kicking and hand signs](app-programs-kick-gestures-actions.md) and [dances](app-programs-dances.md).
Remember one word, `debug`: with it a launch file also starts the robot's basic programs, so it must not be used while those run.

This page rests on the maker's code, read completely, as it is on the examined robot. The command and the tests below were not run on it.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows what starts what. Object tracking stands apart, because nothing starts it at power-on.

```mermaid
flowchart LR
  U["normal start-up"] --> S["start_app<br/>.launch.py"]
  S --> P["perform_actions"]
  S --> L["lidar_node"] --> L1["lidar_controller"]
  S --> F["line_following_node"] --> F1["line_following"]
  S --> H["hand_gesture"] --> H1["hand_trajectory,<br/>hand_gesture"]
  S --> K["intelligent_kick_node"] --> K1["intelligent_kick"]
  S --> B["self_balancing_node"] --> B1["self_balancing"]
  Y["you, by hand"] --> O["object_tracking_node"] --> O1["object_tracking"]
```

## How the modes come to life at power-on

[Normal start-up](start-up-chain.md) runs `start_app.launch.py`, which takes no argument. It starts `perform_actions` directly. Then it includes, which means runs as a part of itself, the
launch files `lidar_node`, `line_following_node`, `hand_gesture`, `intelligent_kick_node` and `self_balancing_node`. Each of these starts its own program or programs. They make
their services and wait, so nothing moves yet.

The argument `debug` turns the same launch file into one that stands alone. With `debug:=true` it first starts the camera, lidar or walking programs that the mode needs.
`start_app.launch.py` hands its five files nothing, so each keeps its default, `debug` false.

Two things follow. A mode's file without `debug` needs the robot's programs running, and with `debug:=true` it needs them stopped.

How this is known: Hiwonder's code (`start_app.launch.py` and the files that it includes).

## The package

Before a launch file can start a program, ROS must find it, so begin with the package. The table holds what its description must say:

| Item | Value |
|---|---|
| ROS package | `app`, version 0.0.0, build type `ament_python`; source folder `/home/ubuntu/ros2_ws/src/app` |
| Programs | `lidar_controller`, `line_following`, `intelligent_kick`, `hand_trajectory`, `hand_gesture`, `self_balancing`, `perform_actions`, `object_tracking`; each runs `main` of the module `app.<same name>` |
| Folder for programs | `lib/app` of the install folder, for both the develop and the install step (`setup.cfg`) |
| Installed with it | every file of `launch/`, to `share/app/launch` |
| Needs named in `package.xml` | only the four usual test packages; name the real ones as `exec_depend` in yours |
| Description, license, maintainer | the placeholders that ROS puts into a new package, never filled in. No program reads them, so write your own |

How this is known: Hiwonder's code (`setup.py`, `setup.cfg`, `package.xml`).

## One launch file for each mode

Each launch file starts its mode and takes one argument, `debug`, which is `false` unless given. The last column shows what `debug:=true` adds, in this order. The first five rows
start at power-on, in the order of the table:

| Launch file | Program | Gets the parameter `debug` | Included first if `debug` is true |
|---|---|---|---|
| `lidar_node.launch.py` | `lidar_controller` | no | `lidar.launch.py`, `controller.launch.py` |
| `line_following_node.launch.py` | `line_following` | yes | `lidar.launch.py`, `depth_camera.launch.py`, `controller.launch.py` |
| `hand_gesture.launch.py` | `hand_trajectory`, then `hand_gesture` | the first only | `depth_camera.launch.py`, `controller.launch.py` |
| `intelligent_kick_node.launch.py` | `intelligent_kick` | yes | `depth_camera.launch.py`, `controller.launch.py` |
| `self_balancing_node.launch.py` | `self_balancing` | yes | `controller.launch.py` |
| `object_tracking_node.launch.py` | `object_tracking` | yes | `depth_camera.launch.py`, `controller.launch.py` |

In each of the six files all includes and programs stand in one `GroupAction`, with the declaration of `debug` before it. Keep the group: without it, settings of the includes [would travel on](launch-tree.md#how-arguments-travel) to the modes that start afterward.

`controller.launch.py` is in the folder `launch` of the package `controller`, the other two are in the same folder of `peripherals`. Where the files look for these packages depends on the environment variable `need_compile`:

- `True`: in the installed workspace.
- Any other value: in `/home/ubuntu/ros2_ws/src/driver/controller` and `/home/ubuntu/ros2_ws/src/peripherals`.
- Not set: the launch fails.

HAZARD: Do not give `debug:=true` to `start_app.launch.py`. It would [reach all five files](launch-tree.md#app-launch-files), and each would start the servo and walking programs once more, so that several programs command the same legs (inferred, not tried).

`start_app.launch.py` finds its own package in the same way as the packages above. No file gives a node a name, a namespace or a restart rule; output goes to the screen. Do not add a node name: it would also rename the
helper nodes in the same process.

How this is known: Hiwonder's code (the six launch files and `start_app.launch.py`).

## What counts as true

The argument `debug` is a text, and two readers must understand it: the launch file and the program.

In the launch file the includes hang on ROS's own `IfCondition`. By [its code](../overview/references.md#ros2-launch-source) topic "evaluate_condition_expression_impl.py" it takes `true` or `1` as yes and
`false` or `0` as no, in any case of letters, and ends the launch with an error for any other text.

The program gets the same text as its parameter, which ROS turns into a
Boolean, or for `1` into a whole number that counts as true. What each program then does is under [debug mode](app-programs-lidar-line-tracking.md#debug-mode).

The three programs with a parameter do not declare `debug` themselves. Their nodes are made with `allow_undeclared_parameters` and
`automatically_declare_parameters_from_overrides`, both true. So the parameter exists only if it is given at the start. Without it, for example with `ros2 run`, the
program works as with `false`.

How this is known: Hiwonder's code (the three programs), and the code of the package `launch` for `IfCondition`.

## Start object tracking by hand

Object tracking is the one mode that you must start yourself, because `start_app.launch.py` leaves it out. The robot's programs must be running. By the code nothing moves yet: the program writes `start` to its log and waits to be entered.
To end it, leave the mode with its service `exit` first and then press Ctrl+C, because ending the program alone does not stop a walk. The command was not run on the robot:

```sh
ros2 launch app object_tracking_node.launch.py     # in the container, beside the running robot programs; not tried
```

How this is known: Hiwonder's code (`object_tracking_node.launch.py`, `object_tracking.py`).

## End a program with a stop

The original programs leave the robot walking when they end, so a program that has sent a velocity must send a stop as its last act. Written the plain way, that stop may never leave. `rclpy.init()` by itself takes over the signals SIGINT (Ctrl+C)
and SIGTERM and [shuts ROS down on both](../overview/references.md#ros2-rclpy-source) section "signal_handler.cpp", in a thread of its own, and after that nothing can be sent. Do this instead:

1. Call `rclpy.init(signal_handler_options=SignalHandlerOptions.NO)`, with the name from `rclpy.signals`. ROS then stays up, and Python turns SIGINT into the error `KeyboardInterrupt`.
2. Give SIGTERM the same effect: `signal.signal(signal.SIGTERM, signal.default_int_handler)`.
3. Catch the error around the loop that spins the node. Python can raise it only when the loop wakes; the 1 s timer of `Heart` wakes it at least once a second (inferred).
4. If your last command was a velocity, send `Traveling` with `gait` 0 and `time` 1.0, as `traveling(gait=0, time=1.0)` of [`ControllerClient`](walking-program-commands.md#the-class-controllerclient) does. The walking program reads no other field of [the stop](walking-program-commands.md#the-stop-gait-0), so the helper's defaults may stand in the rest. Wait about 0.2 s so that the message can leave; this time is a suggestion.
5. Destroy the node and shut ROS down.

Let the key in the [debug window](app-programs-lidar-line-tracking.md#debug-mode) take the same way out, and any error that nothing else catches. A launch file that ends sends SIGINT first and [SIGTERM 5 s later](../overview/references.md#ros2-launch-source) section "execute_local.py", which is time enough.

If you end the walking program at the same moment, the stop reaches nobody, and none is needed, because the legs then stop anyway ([walking program](walking-program.md)).

How this is known: the original's lack of a stop is Hiwonder's code; the signals are from the source of `rclpy` and `launch`. The steps are a proposal of this page and were not tried on the robot.

## Check your copy

The first check needs only ROS 2 and the workspace. Build the package and source the workspace; then `ros2 pkg executables app` must list the eight programs of [the package](#the-package), and `share/app/launch` in the install folder must hold the seven launch files.

The others need the robot's programs running and move nothing by the code. They were not run with a copy:

1. After a normal start, `ros2 node list` must show `/lidar_app`, `/line_following` and `/self_balancing`, but not `/object_tracking`.
2. `ros2 service list` must show `/lidar_app/init_finish`, `/line_following/init_finish` and `/self_balancing/init_finish`. This service is the last that a program makes, so it proves that the start is complete.
3. After the command above, `/object_tracking/init_finish` must appear too.

How this is known: the lists of programs and files are Hiwonder's code. Of the numbered checks the first two follow from the nodes and services measured on the examined robot (`ros-graph.json`), the third from Hiwonder's code.

## What a rebuild should not copy, and what it must

Repair one weakness: `start_app.launch.py` lets a `debug:=true` pass through to its five files. In yours let it hand over `false` to rule that out.

Copy the package name, the program names, the launch file names and the default of `debug`, because the start-up chain and the maker's instructions call them by name.

How this is known: Hiwonder's code; how an argument reaches included files is on [launch tree](launch-tree.md).

**Next:** [the frame, lidar and balancing](app-programs-lidar-line-tracking.md), the first of the programs that these files start and the pattern for the others.

## Open questions

Nothing that a rebuild needs is missing here; only the start of object tracking has never been tried.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Start object tracking by hand:** with the robot on a stand and its feet clear, run the command beside the running robot programs, and enter whether `/object_tracking/init_finish` appears and nothing moves.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](../overview/references.md#ros2-launch-source))
  - topic "evaluate_condition_expression_impl.py"
  - section "execute_local.py"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): section "signal_handler.cpp"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
