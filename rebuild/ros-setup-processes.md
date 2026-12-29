<!--
title: "ROS 2 set-up: processes and start order"
description: "Which program holds which nodes, and who waits for whom -- threads, helper nodes that never answer, the services each program waits for at the start, and what the programs log."
part: rebuild
status: draft
order: 33
group: The computer and its software base
-->
# ROS 2 set-up: processes and start order

The robot's programs start almost together and sort out their order themselves: each waits until the programs it needs are ready. Most of the maker's programs also hold more than
one *node*, a named member of the ROS 2 network. A program that you write anew has to fit into both arrangements. It must show the right nodes, answer for the right ones, and report that it is ready in
the way the others look for. Remember that a mistake here is silent. A node that nobody serves looks alive and never answers, and a program that waits for a missing partner waits for ever without a message.

This page rests on the maker's code on the examined robot, and on readings of its running programs of 2026-12-29. No program was changed or stopped to see what a failure does.

Read first: [ROS 2 set-up](ros-setup.md), for the environment, the names and the complete graph (all nodes with their connections). What a node, a topic and a service are is on [ROS 2 basics](../api/ros2-basics.md#how-a-reading-reaches-your-program).

The drawing shows who waits for whom. Each arrow leads from a program to one that waits for it, and names the services that the waiting program looks for. The large frame holds the programs that send commands to the walking program, and the arrow to the frame counts for each of them. Three programs wait for nobody: the board driver, the walking program and the hand reader.

```mermaid
flowchart TB
  B["Board driver"] -->|"get_state, init_finish"| S["Servo program"]
  S -->|init_finish| P["Start pose, display text,<br>balancing mode"]
  S -->|init_finish| K["Arm program"]
  S -->|init_finish| G
  K -->|"init_finish and<br>working services"| G
  K -->|set_pose_target| D
  W["Walking program"] -->|set_pose_1| walkers
  H["Hand reader"] -->|"start, stop,<br>enter, exit"| M
  subgraph walkers [" "]
    G["Kick mode,<br>gamepad program"]
    D["Dance program"]
    M["Hand mode"]
    L["Lidar mode,<br>line mode"]
  end
```

## How one program comes up

Follow the servo program, which moves all 24 servos. The launch file, the list of programs to start together, starts it at the same time as the others. The program first makes its main node, `/controller_manager`. Then it makes a second node in
the same process, the helper `/servo_manager`, which passes servo positions on to the board driver (`/ros_robot_controller`).

Both nodes need the board driver, so the servo program waits until two of the board driver's services exist. A service is a request with a reply, but nothing is requested here. That the name has appeared in
the network is the signal.

Now the servo program is ready, and it says so in the same way: as its last step it offers the service `/controller_manager/init_finish`. The arm program (`/arm_kinematics`), the start pose and four others have waited for this name and go on.

From then on the program serves `/controller_manager`: it takes each message or request that arrives for this node and runs the function that belongs to it, called a callback. In ROS 2 this is called to *spin* a node. It never spins the
helper `/servo_manager`, which can therefore send but not answer.

This has three consequences for a rebuilt program:

- It must offer its `init_finish` service last, because the others take the name as "ready".
- It must offer that service although nobody calls it.
- If you test it alone, something has to offer the services it waits for. The [test of the servo program](servo-program.md#check-your-copy) shows such a stand-in.

How this is known: the maker's code on the robot; the full order of these steps is on [servo program](servo-program.md#start).

## How a program serves its nodes

The servo program is no exception. After a normal start the robot's 44 nodes live in 26 processes. Thirteen of the 26 are the maker's programs, and nine of these hold helper nodes that they never spin.

There are four kinds of helper, and each does one job for the program around it:

- `/controller_client` sends commands to the walking program (`/controller`).
- `/step_controller` calculates steps and body poses, and `/joint_control` turns its leg angles into servo positions.
- `/servo_manager` hands positions to the board driver.

A helper that is not spun can send, but it hears nothing. ROS 2 gives it services to read and change its parameters, the settings of a node, but they never answer. A subscription of such a helper does nothing.

The table tells you which nodes your copy of a program must hold, which of them it must spin, and with how many threads.

| Program | What it is | Nodes it spins | Threads | Helpers it never spins |
|---|---|---|---|---|
| `ros_robot_controller` | board driver | `/ros_robot_controller` | one | none |
| `servo_controller` | servo program | `/controller_manager` | several | `/servo_manager` |
| `move_controller` | walking program | `/controller`, `/step_controller` | several | `/joint_control` |
| `search_kinematics_solutions` | arm program | `/arm_kinematics` | one | none |
| `init_pose` | start pose | `/init_pose` | one | none |
| `joystick_control` | gamepad program | `/joystick_control` | several | `/controller_client` |
| `perform_actions` | dance program | `/perform_actions`, `/step_controller` | several | `/joint_control`, `/controller_client` |
| `intelligent_kick` | kick mode | `/intelligent_kick` | several | `/step_controller`, `/joint_control`, `/controller_client` |
| `hand_gesture` | hand mode | `/hand_gesture` | several | `/controller_client` |
| `hand_trajectory` | hand reader | `/hand_trajectory` | one | none |
| `lidar_controller` | lidar mode | `/lidar_app` | one | `/controller_client` |
| `line_following` | line mode | `/line_following` | one | `/controller_client` |
| `self_balancing` | balancing mode | `/self_balancing` | one | `/step_controller`, `/joint_control` |

The rows for `/step_controller` matter most. Four nodes of this name listen on the topic `/step_controller/cmd_param`, but only those of `move_controller` and `perform_actions` act on a message, because only those are spun. So do not spin the
other two in your copy, or they would act on it as well.

Give none of these programs a node name in a launch file, and no name space of its own. ROS 2 applies such a name to every node of the process, so the helpers would lose theirs, and with them the names that others look for.

The helpers that never answer are no feature to copy. `ros2 param list /controller_client`, for example, shows nothing on the original, and your copy may answer. But if the graph is to be equal, the six nodes `/controller_client` and their publishers must be there.

How this is known: the maker's code, the start function of each program. That helpers do not answer is measured: when all parameters were read on 2026-12-29, `/controller_client`, `/joint_control` and `/servo_manager` gave nothing
([ros-parameters.txt](../evidence/2026-12-29-computer-and-container/ros-parameters.txt)). The lidar driver's node `/LD19`, which is not the maker's, gave nothing either.

### Which nodes take any parameter

A launch file or a settings file can hand a node a parameter that the program never announced. Whether the node accepts it differs, and your copy has to accept at least what the [launch files](launch-tree.md) hand over:

- **Nine names take whatever they are given at the start:** `/controller_manager`, `/servo_manager`, `/step_controller`, `/init_pose`, `/joystick_control`, `/line_following`, `/hand_trajectory`, `/intelligent_kick` and `/self_balancing`. Their nodes are made with `allow_undeclared_parameters` and `automatically_declare_parameters_from_overrides`, both true. A parameter that nobody gave reads as "no value" there, which counts as false.
- **Two announce their own, with defaults:** `/controller` has `odom_enable` (false) and `tf_prefix` (empty). `/ros_robot_controller` has `imu_frame` (`imu_link`) and `init_finish` (false).
- **The others have none** but `use_sim_time`, which ROS 2 gives every node.

In your copy it is as good to announce each parameter that a launch file hands over. The values at power-on are on [settings and calibration](settings-and-calibration.md#parameters-at-power-on).

How this is known: the maker's code, the constructor of each node.

### One thread or several

The number of threads decides whether a program can still work while it waits. A callback that asks a service of another program and waits for the answer fills one thread, and the answer needs another. Programs that do this need several threads.

"Several" is the multi-threaded executor of rclpy, the Python library of ROS 2, with its default of one thread for each processor core, so four. Even there a node runs its callbacks one at a time, except those in a "reentrant" group, which may overlap.
Which connections are in such a group is in the tables of [the graph](ros-setup.md#every-end-of-the-graph).

The board driver has one thread for all requests and commands, so it works through one thing at a time. While it waits for an answer of the control board, no servo command goes out. What to do better is on [board driver](board-driver-program.md#what-happens-on-a-failure).

How this is known: the maker's code, and the [rclpy source](../overview/references.md#ros2-rclpy-source) topic "class MultiThreadedExecutor".

### Programs that are not the maker's

The other thirteen processes are public programs, which you install and do not write. Each holds one node, with three exceptions that you will see when you compare the graph:

| Program | What it does | Second node |
|---|---|---|
| `web_video_server` | shows pictures in a web browser | `/_web_video_server` |
| `rosapi_node` | tells web clients about the graph | `/rosapi_params` |
| `ekf_node` | the position filter | `/transform_listener_impl_<random>` |

You need not make the last of these nodes. tf2, the ROS 2 library for coordinate frames, makes it by itself when a C++ program gives it no node of its own. It has no parameter services, and the end of its name is a memory address, so
the name is new at every start. That it belongs to `ekf_node` is inferred. Of the other public programs only the scan filter could make such a node, and only with a parameter that the maker does not set.

How this is known: the nodes are measured. The origin of the listener node is inferred from the [position filter's source](../overview/references.md#cra-robot-localization-source) topic "ros_filter.cpp at 3.5.3" and
[tf2's](../overview/references.md#ros2-geometry2-source) topic "transform_listener.cpp".

## Who waits for whom at the start

With the nodes in place, the programs have to find each other. The launch file cannot arrange that, because it starts them without an order. It needs about 27 s to load. Then it starts all programs within about a second, except the two of rosbridge, the bridge for
web clients. A second `ros2 launch` starts those 22 s later.

So each program waits for the services it needs, one after the other and without a time limit. The table shows what your copy of a program must wait for, and which services your copy of a partner must offer.

| Waits | For the service | Offered by |
|---|---|---|
| `/servo_manager` | `/ros_robot_controller/bus_servo/get_state` | board driver |
| `/controller_manager` | `/ros_robot_controller/init_finish` | board driver |
| `/arm_kinematics`, `/init_pose`, `/oled_show`, `/self_balancing` | `/controller_manager/init_finish` | servo program |
| `/perform_actions` | `/arm_kinematics/set_pose_target` | arm program |
| `/intelligent_kick` | `/controller_manager/init_finish`, `/arm_kinematics/init_finish`, `/arm_kinematics/set_pose_target` | servo program, arm program |
| `/joystick_control` | the same three and `/arm_kinematics/get_current_pose` | servo program, arm program |
| `/hand_gesture` | `/hand_trajectory/start`, `stop`, `enter` and `exit` | hand reader |
| every `/controller_client` | `/controller/set_pose_1` | walking program |

The helper `/servo_manager` writes the name of its service without the first slash, as `ros_robot_controller/bus_servo/get_state`. `/oled_show` writes two lines on the display and ends, so it is not among the 26 processes. A program that holds a `/controller_client` waits together with its helper, which concerns six programs.

The first two rows matter most. If the board driver never gets ready, eight programs wait for ever without a message: the servo program, the start pose, the arm program, the display text, the dance program, the kick and balancing modes, and the gamepad program.
The walking program waits for nobody, so its presence proves nothing about the servos.

How this is known: the maker's code on the robot; the order was seen working at every start, and a board driver that never gets ready was not tried. The times are from one start after power-on, read on 2026-12-29. A start on a warm computer was
[faster](../software/startup.md#the-steps-in-order).

### The service that says "ready"

Ten nodes offer a service named `init_finish` below their own name:

- `/ros_robot_controller`, `/controller_manager`, `/arm_kinematics` and `/init_pose`;
- `/joystick_control`, `/lidar_app`, `/line_following`, `/hand_gesture`, `/hand_trajectory` and `/self_balancing`.

The type is always `std_srvs/srv/Trigger`, and the reply is `success` true and an empty text. At a normal start only the first three are waited for, as the table above shows.

`/controller`, `/perform_actions` and `/intelligent_kick` have none. For the walking program, the others wait for `/controller/set_pose_1` instead, so [offer that one last](walking-program.md#start).

How this is known: the names and types are measured ([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)); the replies are from the maker's code.

## What the programs log

Because a waiting program says nothing, the log is where you see how far a start has come: a node that has written its ready line has finished waiting. No program and no check of the maker's reads a log, so a rebuild is free to write what it likes. The original does this:

- **Ready lines.** Ten nodes write the single word `start` in green when they are ready: `/ros_robot_controller`, `/servo_manager`, `/controller_manager`, `/arm_kinematics`, `/init_pose`, `/self_balancing`, `/hand_gesture`, `/hand_trajectory`, `/lidar_app` and `/line_following`. `/joystick_control` writes `joystick start`.
- **Place.** Each start writes a folder below `/home/ubuntu/.ros/log` in the container. That is ROS 2's default place, used because neither `ROS_LOG_DIR` nor `ROS_HOME` is set. The start program's own file in it is `launch.log`. Nothing ever deletes old folders, so they pile up.
- **Screen.** All programs at power-on are started with their output to the screen, except the camera node's two `static_transform_publisher` helpers. The start service throws the screen output away, so after a power-on only the files are left.
- **Level.** Every program runs at the default level INFO. In the maker's Python code about 440 places write a message of that level, 47 an error, 5 a warning and 3 a message for debugging. Only the launch file for `rf2o_laser_odometry`, which nothing starts at power-on, sets WARN.

How this is known: the maker's code and launch files, read; the folder measured; the meaning of the output setting and the place from the
[launch source](../overview/references.md#ros2-launch-source) topic "launch/logging".

## Check your copy

Three questions show whether your programs fit in: do all processes run, have the ten nodes with a ready service finished waiting, and does a spun node answer? The commands only read. Type them in [a shell of the container](../api/ros2-basics.md#get-a-shell) while the robot's programs run, four minutes or more after their start and without a voice unit, because `startup_check` and the voice programs would add to the first number. If you have to start the programs first,
mind that this moves the robot:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

| Check | Expected |
|---|---|
| `ps -eo args \| grep -c -- '--ros-args'` | 27: the 26 programs and the `grep` itself |
| `ros2 service list \| grep -c '/init_finish$'` | 10 |
| `timeout 10 ros2 param list /perform_actions` | an answer at once, because this node is spun |

If the second number is too small, list the names without `-c`. A node whose `init_finish` is missing still waits or has ended, and the table under [who waits for whom](#who-waits-for-whom-at-the-start) tells which service to look for next.
An answer to the third check also shows that the dance program has finished waiting, because it is spun only after that. The walking program and the kick mode have no `init_finish`, so the second check says nothing about them.

How this is known: the numbers are counted from the processes and the graph read on 2026-12-29; the commands were not run on a rebuilt robot.

## What to copy and what not

A rebuilt program can stand among original ones if it keeps what the others look for:

- the names of the nodes that are spun, and of all services in the waiting table;
- the ten `init_finish` services with their type, each offered as the last step of the start;
- `/step_controller` spun only in `move_controller` and `perform_actions`;
- the helpers with their shared names, if the graph is to be equal.

Three habits of the original are better left behind. It waits without a word, so let yours [say in the log what it waits for](ros-setup.md#what-a-rebuild-must-copy-and-what-not). It leaves requests to its helpers unanswered. And it never deletes its log folders.

How this is known: it follows from the sections above; no rebuilt program was tried among original ones.

**Next:** [interface definitions](interface-definitions.md), the message types on which all these programs are built. The files that start the programs are on [the launch tree](launch-tree.md), and [the board driver](board-driver-program.md) is the one for which most of them wait.

## Open questions

Neither gap keeps a rebuild from working. One node's owner is inferred, and the times are from a single start, so wait for services and not for a number of seconds.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How a program serves its nodes:** end nothing, but read `/proc/<number of ekf_node>/task/*/comm` and the graph, to confirm that the transform listener sits in the position filter.
- TODO(robot-on): **Who waits for whom at the start:** read the start times of all processes at three more starts; the 27 s and 22 s are from one.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](../overview/references.md#ros2-launch-source)): topic "launch/logging"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): topic "class MultiThreadedExecutor"
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): topic "transform_listener.cpp"
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source)): topic "ros_filter.cpp at 3.5.3"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
