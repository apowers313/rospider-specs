<!--
title: Servo program
description: "How to write the program that moves all 24 servos -- its nodes, settings, start, angle conversion, limits, reported states, launch file, and tests with expected results."
part: rebuild
status: draft
order: 54
group: The robot programs
-->
# Servo program

The servo program (`/controller_manager`) takes the position that another program wants for a leg or arm joint, turns it into the unit of the servos, keeps it within limits and passes it on. Walking, stored motions, the gamepad and your own
programs all move the joints through it. Below it sits the [board driver](board-driver-program.md), which hands the positions to the control board. You write one Python package; the ROS packages under it are ready-made. Remember one
consequence: the joint states that this program publishes repeat what was commanded, because it never asks a servo where it is. A joint that is blocked looks as if it had arrived.

This page rests on the maker's code, read completely. The copy on the examined robot and [Hiwonder's code](../overview/references.md#maker-code) are the same, file for file. The expected numbers were worked out with the maker's
conversion code or with the formulas below. Nothing on this page was tried on the robot, except where a line says "measured". The sign of the right middle hip is most likely minus, not the plus in
this program's settings (inferred; [servos](../hardware/servos.md#servo-12-has-two-signs)): the counts of servo 12 during a walk of the examined robot agree with minus, but nobody has watched that joint move alone there.

Read first: [servo control](../api/servo-control.md), which shows the same interface from the side of a program that uses it. If ROS is new to you, begin with [ROS 2 basics](../api/ros2-basics.md).

> HAZARD: Test a new servo program without a robot first, then with the robot on a stand, its feet clear and a hand at the power switch. In a normal start the [start pose program](stored-motion-files.md#the-start-pose) moves legs and arm as
> soon as the servo program reports that it is ready, and a fault can move all 24 servos at once.

The drawing shows the way of a command from top to bottom. The joint states branch off before any servo is reached.

```mermaid
flowchart TB
  A["walking program, stored motions,<br/>gamepad, arm programs"]
  T["a program that sends<br/>a list of timed points"]
  subgraph P["one process"]
    C["/controller_manager<br/>angles to counts,<br/>unknown servos dropped"]
    M["/servo_manager<br/>limits, memory of<br/>24 positions"]
    S["state thread<br/>about 46 rounds a second"]
  end
  D["board driver"]
  R["programs that read<br/>joint positions"]
  A -->|"/servo_controller"| C
  T -->|"trajectory actions"| C
  C -->|"counts and a time"| M
  M -->|"/ros_robot_controller/<br/>bus_servo/set_position"| D
  M -->|"what was sent"| S
  S -->|"joint_states,<br/>servo_states"| R
```

## How it works

Follow one command. A program wants the arm to turn. It publishes a message on `/servo_controller`, a topic, which is a named channel for messages: servo 19, angle 0.5 rad, in 1 s. The servo program is one process with two nodes, the named
parts by which ROS knows a program. The first node, `/controller_manager`, receives the message. It looks up servo 19 in its list of 24 and finds the joint `joint1`.

Servos do not understand angles. They count positions from 0 to 1000 over 240 degrees, and one step of this scale is a count. Angle 0 is count 500, and at `joint1` the count rises with the angle. The node limits the angle to 2.094 rad
either way and works out 500 + 0.5 x 238.73 = 619.37.

The second node, `/servo_manager`, cuts this to 619. It keeps the count within 0 to 1000 and the time within 0.02 to 30 s, notes 619 as the position of servo 19, and publishes both for the board driver. Meanwhile a separate thread, a line of
work that runs beside the others, reads the 24 noted positions about 46 times a second. It publishes them as angles and as counts.

This has three consequences:

- **A blocked joint seems to arrive, and at once.** The note changes when the command is sent, not when the move ends.
- **The later message wins.** Two programs that command the same servo are not kept apart.
- **A fast sender loses messages.** Each input holds only one waiting message.

How this is known: Hiwonder's code; the rate was measured on 2026-12-28.

## What you need

To write this program you need Python, ready-made packages of ROS 2, and two message packages of the maker, whose definitions are on [interface definitions](interface-definitions.md). All of it runs in [the container](../software/container.md). [The tests](#check-your-copy) need no robot.

| What | Version on the examined robot | Used for |
|---|---|---|
| Python | 3.10.12 | the program |
| `rclpy` | 3.3.13 | the Python library of ROS 2: nodes, threads, action servers |
| `control_msgs` | 4.5.0 | action type `FollowJointTrajectory` |
| `sensor_msgs`, `std_msgs`, `std_srvs` | those of ROS 2 Humble | `JointState`; `Header`, `Bool`; `Trigger` |
| `servo_controller_msgs` | 0.0.0 | command and state messages |
| `ros_robot_controller_msgs` | 0.0.0 | messages to the board driver |

How this is known: the versions are measured (`container-packages.txt`, `container-python.txt`); the use is Hiwonder's code.

## Package and files

What you write is one package, `servo_controller`. Other programs import two of its modules by name, so the name of the package, the names of these modules and the installed folders are part of the interface. Give the package these properties:

| Item | Value |
|---|---|
| ROS package | `servo_controller`, version 0.0.0, build type `ament_python` |
| Program to start | `servo_controller`, which runs the function `main` of the module `servo_controller.controller_manager` |
| Folder for programs | `lib/servo_controller` of the install folder (`setup.cfg`, for both the develop and the install step) |
| Installed with it | all of `launch/` and every `.yaml` of `config/`, below `share/servo_controller` |
| Mark for ROS | an empty file `resource/servo_controller`, installed below `share/ament_index/resource_index/packages`; `package.xml` goes to `share/servo_controller` |
| Source folder in the container | `/home/ubuntu/ros2_ws/src/driver/servo_controller` |

The maker's `package.xml` names no run-time needs at all, only four test packages (`ament_copyright`, `ament_flake8`, `ament_pep257`, `python3-pytest`). In yours, name the packages under [what you need](#what-you-need) as `exec_depend`.
Naming them moves `servo_controller` in front of `servo_controller_msgs` in the [search paths](ros-setup.md#the-environment-that-results), which changes nothing for the programs.
Its description and license are unfilled placeholders, and no program reads them or the maintainer, so write your own. The source folder also has a folder `test` with the three style checks that ROS 2 puts into every new Python package (`test_copyright.py`, `test_flake8.py`, `test_pep257.py`). They test nothing of the program, so you can leave them out.

The package holds six modules. The last column tells which two you must not rename:

| Module | What it holds | Imported by other packages |
|---|---|---|
| `servo_controller.bus_servo_control` | the function [`set_servo_position`](#a-helper-for-other-programs) | yes, by most programs that move the arm |
| `servo_controller.action_group_controller` | the class [`ActionGroupController`](stored-motion-files.md#the-player), which plays stored motions | yes, by the walking program and many examples |
| `servo_controller.controller_manager` | the node `/controller_manager` | no |
| `servo_controller.servo_controller` | the node `/servo_manager` | no |
| `servo_controller.joint_position_controller` | the conversion between angle and count | no |
| `servo_controller.joint_trajectory_action_controller` | the trajectory actions | no |

No program of the maker imports the last four, so you may shape them freely. Only if a program of your own was written against the original classes, keep these calls:

| Class | Made with | Calls |
|---|---|---|
| `ServoManager` | a dictionary from servo number **as text** to joint name, in the order of the states. | `get_position()` gives a dictionary from servo number as text to an object with `name` and `position`. It is the class's own dictionary, not a copy, so later commands change the positions in it; `set_position(duration, position)` takes seconds and a list of objects with `id` and `position` in counts, and does steps 4 to 6 of [a command](#a-command-on-servo_controller) |
| `JointPositionController` | a dictionary with the keys `id`, `init`, `min`, `max`, whose entries hold their number in `.value`; the joint's name | `pos_rad_to_pulse(angle)`, `pos_pulse_to_rad(count)`; it also has `joint_name` and `servo_id` |
| `JointTrajectoryActionController` | the node, the `ServoManager`, the group's name, a list of `JointPositionController` | none for others |

`ServoManager` takes nothing but its dictionary, because the node reads the parameter `<joint name>.init` of each joint itself, as told under [Start](#start). The original has three more calls, `connect`, `send_request` and `get_servo_id`, the last of which would ask the board driver for the number of a servo. Nothing uses them, so leave them out.

How this is known: Hiwonder's code (`setup.py`, `setup.cfg`, `package.xml`, and a search of the workspace for the imports).

## Interfaces

Seen from outside, the program is a set of names that others look for, so copy them exactly. Besides topics there are services, which are requests with one reply, and actions, which are longer jobs that end with a result. The first two rows
are topics on which commands come in, and the next two carry the reported states. The last three rows face the board driver.

| Interface | Kind | Type | Node | Queue |
|---|---|---|---|---|
| `/servo_controller` | subscribes | `servo_controller_msgs/msg/ServosPosition` | `/controller_manager` | 1 |
| `/joint_controller` | subscribes | `sensor_msgs/msg/JointState` | `/controller_manager` | 1 |
| `/controller_manager/joint_states` | publishes | `sensor_msgs/msg/JointState` | `/controller_manager` | 1 |
| `/controller_manager/servo_states` | publishes | `servo_controller_msgs/msg/ServoStateList` | `/controller_manager` | 1 |
| `/controller_manager/init_finish` | offers a service | `std_srvs/srv/Trigger` | `/controller_manager` | -- |
| `/leg_controller/follow_joint_trajectory`, `/arm_controller/follow_joint_trajectory`, `/gripper_controller/follow_joint_trajectory` | offers an action | `control_msgs/action/FollowJointTrajectory` | `/controller_manager` | -- |
| `/ros_robot_controller/init_finish` | waits for a service | `std_srvs/srv/Trigger` | `/controller_manager` | -- |
| `/ros_robot_controller/bus_servo/set_position` | publishes | `ros_robot_controller_msgs/msg/ServosPosition` | `/servo_manager` | 1 |
| `/ros_robot_controller/bus_servo/get_state` | waits for a service | `ros_robot_controller_msgs/srv/GetBusServoState` | `/servo_manager` | -- |

The queue is the number of messages that may wait; older ones are dropped. All topics are reliable (a lost message is sent again) and volatile (a program that joins late does not get old messages).
The table gives the full names on the robot. In the program they are relative, so that a namespace, a prefix for all names of a robot, goes in front of all of them. Name the nodes `controller_manager` and `servo_manager`.
The code writes three names with `~`, which stands for the node's own name: `~/joint_states`, `~/servo_states` and `~/init_finish`. The others are written as in the table without the first slash, such as `servo_controller`. For
`ros_robot_controller/init_finish` the original puts the namespace in front by hand, with the same result. Everything is in the node's default callback group, the ROS setting for what may run at the same time. Only the client for
`bus_servo/get_state` is in a reentrant group, which has no effect, because it never calls. The same names stand beside those of all other programs on [ROS set-up](ros-setup.md#every-end-of-the-graph).

The service `/controller_manager/init_finish` answers `success` true and an empty `message`. The answer matters little: that the service exists is the sign that the program is ready. In the same way this program only waits until the two
services of the board driver exist and never calls them.

### Fields of the messages

Two packages use the same names `ServosPosition` and `ServoPosition` for different types, which are easily confused. The types of `servo_controller_msgs` come in from other programs and carry a unit. Those of `ros_robot_controller_msgs` go
to the board driver and hold whole counts only. The fields stand in their order:

| Type | Fields |
|---|---|
| `servo_controller_msgs/msg/ServosPosition` | `float64 duration`, `string position_unit`, `servo_controller_msgs/ServoPosition[] position` |
| `servo_controller_msgs/msg/ServoPosition` | `uint16 id`, `float32 position` |
| `servo_controller_msgs/msg/ServoStateList` | `std_msgs/Header header`, `servo_controller_msgs/ServoState[] servo_state` |
| `servo_controller_msgs/msg/ServoState` | `int32 id`, `int32 goal`, `int32 position`, `int32 error`, `int32 voltage` |
| `ros_robot_controller_msgs/msg/ServosPosition` | `float64 duration`, `ros_robot_controller_msgs/ServoPosition[] position` |
| `ros_robot_controller_msgs/msg/ServoPosition` | `uint16 id`, `uint16 position` |

How this is known: Hiwonder's code; names, types, reliability and durability were also measured (`ros-graph.json`). The queue sizes stand only in the code, because the running graph does not tell them (it shows 0 everywhere).

## Settings file

Which servo turns which joint, and in which direction, is not in the program but in `config/servo_controller.yaml`. The file stands under the name `/**`, which means "every node", because both nodes need it. All settings are read once, at
the start. For each of the 24 joints the file holds four whole numbers, for example `coxa_LF_joint.id`:

| Setting | Meaning |
|---|---|
| `id` | number of the servo that turns the joint |
| `init` | count at which the angle is 0, and the position reported before the first command; 500 for all 24 |
| `min`, `max` | the counts at the lowest and the highest angle. `min` 0 and `max` 1000: the count rises with the angle. `min` 1000 and `max` 0: it falls |

So a joint differs from another only in its servo number and its direction. The next table gives both for the legs. A plus stands for `min` 0 and `max` 1000, a minus for 1000 and 0. The left legs have the odd numbers and are minus
throughout; on the right, upper and lower legs are plus.

| Leg | Hip, `coxa_..._joint` | Upper leg, `femur_..._joint` | Lower leg, `tibla_..._joint` |
|---|---|---|---|
| left front, `LF` | 5, minus | 3, minus | 1, minus |
| left middle, `LM` | 11, minus | 9, minus | 7, minus |
| left rear, `LR` | 17, minus | 15, minus | 13, minus |
| right front, `RF` | 6, minus | 4, plus | 2, plus |
| right middle, `RM` | 12, **plus** | 10, plus | 8, plus |
| right rear, `RR` | 18, minus | 16, plus | 14, plus |

The arm joints `joint1`, `joint2`, `joint3`, `joint4`, `joint5` and the gripper `r_joint` have servos 19, 20, 21, 22, 23 and 24, all plus. Write the lower leg `tibla`, as the maker does, because the robot model uses these names too.
The order of the joints is fixed in the program, not taken from the file: the legs in the order LF, LM, LR, RF, RM, RR, in each hip, upper leg, lower leg; then `joint1` to `joint5` and `r_joint`. The states list the joints in this order.

### The right middle hip

The table has one odd entry: servo 12 is plus, while the other five hips are minus. This is most likely a mistake (inferred), because the walking program, the stored motions and the robot model all treat this hip like the others; more is on
[servos](../hardware/servos.md#servo-12-has-two-signs). Commands in counts are not touched by it, but the reported angle and the drawn leg most likely turn the
[wrong way](../api/servo-control.md#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign).
Use a minus (`min` 1000, `max` 0), so that the drawn robot moves like the real one. Copy the plus only if programs that read the original's joint states must see the same numbers: there the reported angle rises with the count.

### The groups of the trajectory actions

Three more blocks of the file name the joints that each [trajectory action](#trajectory-actions) moves:

| Block | `joint_controllers` |
|---|---|
| `leg_controller` | the 18 leg joints in the order above |
| `arm_controller` | `joint1`, `joint2`, `joint3`, `joint4`, `joint4` (the last should have been `joint5`) |
| `gripper_controller` | `r_joint` |

Because of the double entry the arm action [does not move `joint5`](../api/manipulator.md#the-arm-trajectory-action-does-not-move-joint5). Each block also holds `joint_trajectory_action_node.min_velocity` 0.1 and
`joint_trajectory_action_node.constraints.goal_time` 0.05. Nothing reads these two.

How this is known: Hiwonder's code (`servo_controller.yaml`); the running values were measured and are the same (`ros-parameters.txt`). The sign of servo 12 was compared with the walking code and the stored motion `go_forward_high`. A second
team saw the drawn leg turn the wrong way on its own ROSpider; on the examined robot nobody looked.

## Launch file

The settings reach the program through `launch/servo_controller.launch.py`, a launch file, which is the script by which ROS 2 starts programs. It starts this one program and nothing else, and `controller.launch.py` includes it in the normal
start; see [launch tree](launch-tree.md). Its steps:

1. It reads the environment variable `need_compile` and stops with an error if the variable does not exist.
2. It takes one argument, `base_frame`, with an empty text as default. The normal start hands over `base_footprint`. The program writes this name as the frame into its state messages.
3. It looks for the settings file: with `need_compile` equal to `True` in the installed package, otherwise in `/home/ubuntu/ros2_ws/src/driver/servo_controller/config/servo_controller.yaml`. In the original the first way
   [fails](#limits-and-known-problems), because a function is not imported.
4. It starts the program `servo_controller` of the package `servo_controller`, output to the screen, with the settings file and then `base_frame` as parameters. It sets no node name and no namespace, because a name given here would rename both nodes.

How this is known: Hiwonder's code (`servo_controller.launch.py`, `controller.launch.py`).

## Start

Once launched, the program prepares its two nodes and then says that it is ready. Others see only the end of this order: the service `/controller_manager/init_finish` must come last, because other programs wait for it before they send.

1. Start ROS and make the node `controller_manager`, with every setting that is handed over declared as a parameter, a value that a node keeps under a name. Both nodes also allow parameters that were never declared.
2. Read `base_frame`, then for each of the 24 joints its four numbers, and prepare its [conversion](#angles-and-counts).
3. Make the node `servo_manager` with the same settings. Note the value `init` for each servo. Make the publisher to the board driver. Then wait without a time limit until the service `/ros_robot_controller/bus_servo/get_state` exists.
4. Make the three action servers: legs, arm, gripper.
5. Make the two state publishers, then the subscriptions to `/servo_controller` and `/joint_controller`.
6. Wait without a time limit until the service `/ros_robot_controller/init_finish` exists.
7. Start the [state thread](#reported-states).
8. Offer the service `/controller_manager/init_finish`.
9. Handle events of `controller_manager` with a pool of threads, as many as the computer has processor cores (four on the Jetson Nano).

Nothing is sent to the servos in these steps. The first command comes from the [start pose program](stored-motion-files.md#the-start-pose), which waits for step 8 and then moves legs and arm.

The log shows `start` twice at a good start, first from `servo_manager` at the end of step 3, then from `controller_manager` after step 8. The word is written at level INFO in bold green: escape, `[1;32m`, the word, escape, `[0m`.

A missing number of a joint, or a missing block of an action, ends the program. A missing `base_frame` does not: the state thread then fails at its first message, and the robot moves but reports no states. The launch file always hands it
over; in yours, use an empty text if it is missing.
Step 9 leaves out the node `servo_manager`. It publishes, but it answers nothing, so a request for its parameters waits for ever. Nothing in the original depends on that, and a rebuild may handle this node too.

How this is known: Hiwonder's code (`controller_manager.py`, `servo_controller.py`); that `/servo_manager` answers no request for parameters agrees with the empty entry in the measured `ros-parameters.txt`.

## A command on `/servo_controller`

From then on almost all motion comes in on this one topic. A message holds one time, one unit, and a list of servos with a position for each. Messages are handled one at a time, in the order in which they come. For each:

1. Look at `position_unit`. If it is not exactly `pulse`, `rad` or `deg`, do nothing at all.
2. Go through `position` in its order. Drop every entry whose `id` is not one of the 24 servos.
3. With `rad` or `deg`, turn the angle into a count with the [formula below](#angles-and-counts). With `pulse`, take the number as it is.
4. Limit `duration` to 0.02 to 30 s.
5. For each entry left: cut off the fraction of the count (toward zero, no rounding), then limit it to 0 to 1000. Note it as the position of that servo.
6. Publish one message to the board driver with the limited time and all entries, in the same order.

Three details can be seen from outside, so copy them. If step 2 drops everything, or the list was empty, a message with an empty list still goes out. A servo that stands twice in the list is passed on twice. The position is noted before the
message is sent, so the next state message already shows it.

What you should not copy is the harm done by two kinds of values. A position of NaN (not a number) in any unit, or an infinite one in counts, raises an error in step 5 that ends the whole program. A `duration` of NaN passes step 4
unchanged and goes out; by the code it then ends the board driver, which turns the time into whole milliseconds. In yours, refuse a message with one of these values as a whole, with a line in the log.

Other odd values do no harm, so treat them as the original does. An infinite angle is cut to the end of the range, and an infinite `duration` to 30 or 0.02 s. The value of an unknown servo does not matter at all, because step 2 drops the
entry before anything looks at its position. So test for bad positions after step 2.

How this is known: Hiwonder's code (`controller_manager.py`, function `servo_controller_callback`; `servo_controller.py`, function `set_position`), also run with all these values on a computer with stand-ins for ROS.

## Angles and counts

Step 3 above needs a conversion, and the actions and the reported states use the same one. It takes these symbols, for one joint:

| Symbol | Meaning | Value |
|---|---|---|
| `r` | radians for one count, (240 / 360) x 2 pi / 1000 | 0.0041887902047863905 |
| `c0` | count at angle 0, the setting `init` | 500 |
| `s` | direction: -1 if `min` is above `max`, otherwise +1, also when the two are equal | plus or minus in the [table of joints](#settings-file) |
| `lo`, `hi` | lowest and highest angle in rad: `lo = s (min - c0) r`, `hi = s (max - c0) r` | -2.0943951 and 2.0943951 for all joints |

- **Angle to count:** `count = c0 + s x (limit(angle, lo, hi) x q)`, where `q = 1 / r` is worked out once, in 64 bits, and then multiplied. The result has a fraction, which step 5 of a command cuts off.
- **Count to angle:** `angle = s x (limit(count, 0, 1000) - c0) x r`, where 0 and 1000 are the smaller and the larger of `min` and `max`.
- **Degrees** are first turned into radians: `angle = d x (pi / 180)`, with the quotient worked out first, in 64 bits. That is what Python's `math.radians` does. The order shows, because the fraction is cut: `d x pi / 180` from left to right gives one count more
  at -96, -102 and -114 degrees on a plus joint, and at the same angles with a plus sign on a minus joint.

### Why a position can come out one count lower

The fraction is cut and not rounded, and that has two effects. First, falling and rising joints are not mirror images: 0.5 rad gives 619 on a plus joint and 380 on a minus joint.
Second, an angle that was read from the joint states and is sent back can fall a hair below the whole count. The angle in a command on `/servo_controller` has only 32 bits, so for 499 of the 1001 counts the servo is then sent one count
lower. The actions carry angles of 64 bits, and there it happens for count 11 alone.

To get the same counts, keep the count in 64 bits from the formula until the fraction is cut. The original does so although it carries the count in a `ServoPosition` message, because in Python a message object keeps a number in 64 bits, and
only sending it cuts `float32` fields to 32. If your program rounds the count to 32 bits on the way, as a C++ message does, only 86 counts come back one lower instead of 499.

Multiply by `q` as the original does. Dividing by `r` is the same to about 13 digits, but it can fall on the other side of a whole count: in the actions seven counts would then come out one lower instead of one. A rebuild that rounds is
better, but it differs from the original by one count in about half of all commands given as angles.

How this is known: Hiwonder's code (`joint_position_controller.py`); the numbers come from running it for all counts.

## Reported states

While commands come in, the state thread tells all listeners what was last sent. It runs from step 7 of the start and waits for nothing:

1. Take the time now. Make one header with it and with `base_frame` as frame; both messages carry the same header.
2. For each servo in the fixed order: add the joint's name and its angle to the first message; add the servo's number and count to the second. `goal`, `error` and `voltage` stay 0. `velocity` and `effort` stay empty lists.
3. Publish `/controller_manager/joint_states`, then `/controller_manager/servo_states`.
4. Sleep 0.02 s and begin again. The work adds to the sleep; 45.9 messages a second were measured.

Keep the fixed order in both messages, because the gamepad program takes the arm's counts [from the last six places](gamepad-and-keyboard-programs.md#the-state-it-keeps) of the list.

Before the first command every servo shows its `init`. The original pairs these values wrongly: servo number n gets the `init` of the n-th joint of the list, and a servo number outside 1 to 24 gets no entry, so it is neither reported nor
moved. That cannot be seen with the maker's settings, where all are 500; pair them by joint in yours.

The topic `/joint_states`, without `/controller_manager` in front, comes from another program, the ready-made `joint_state_publisher`. Its setting `source_list` holds `/controller_manager/joint_states`, so it takes these messages in. It
publishes them again, 20 times a second by its setting `rate`. See [robot description](robot-description.md).

How this is known: Hiwonder's code (`controller_manager.py`, function `publish_joint_states`); the rate was measured on 2026-12-28.

## Trajectory actions

The second way in takes a whole motion at once: a list of points, each with an angle per joint and a time from the start. The servo program then sends one command for each point when its time has come. The three actions, for legs, arm and
gripper, do the same for [their joints](#the-groups-of-the-trajectory-actions). None of the maker's programs was found to use them.

Every goal is accepted first and checked afterwards, goals run side by side, and success means only that the time is over. The page [trajectory actions](servo-program-trajectory-actions.md) gives the checks, the timing of each point, the
results and the tests.

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`).

## The topic `/joint_controller`

The third way in is broken in the original: one message can [end the program](../api/servo-control.md#a-message-on-joint_controller-breaks-the-servo-program). A message with at least one known joint name and an angle raises an error, because
the servo number is handed over where a move time belongs. Unknown names are passed over, and a message without positions does nothing.
What the maker meant is plain only in part: move each named joint to its angle, one after the other with pauses of 0.005 s. No move time stands anywhere.

Keep the subscription, since `/init_pose` holds a publisher there and the joint slider window sends to it, but let yours ignore or refuse the messages. If you want it to work, treat the message as one command in `rad` and choose a move time
of your own.

How this is known: Hiwonder's code (`controller_manager.py`, function `joint_controller_callback`).

## A helper for other programs

Most of the maker's programs that move the arm do not build the message for `/servo_controller` themselves. They import one function from this package, `set_servo_position(pub, duration, positions)` of the module
`servo_controller.bus_servo_control`. Here `pub` is a publisher of `servo_controller_msgs/msg/ServosPosition`, `duration` is in seconds, and `positions` is a list of pairs of servo number and count, such as `((19, 500), (20, 720))`.

The function publishes one message with the unit `pulse` and returns nothing. It turns the time and the counts into floating-point numbers; the servo number must be a whole number. It checks nothing itself.

> HAZARD: Do not start the maker's file `bus_servo_control.py` as a program. It then makes a node `servo_control_demo` that throws servo 1, the lower leg at the left front, from count 400 to 600 and back, one jump a second at the shortest
> move time, until Ctrl+C. Leave this demonstration out of yours.

How this is known: Hiwonder's code (`bus_servo_control.py`).

## Stop and failures

The program sends nothing when it ends, so the servos keep their last position and their holding force. Nothing starts it again: until somebody [starts the robot's programs](../software/operations.md#start-the-robots-programs-again), no
command reaches a joint through it. The table shows which events end it. The row of the board driver that ends later is easy to miss, because the reported states then look as if all were well:

| What happens | What the program does |
|---|---|
| Ctrl+C, the signal SIGINT; the launch system sends it too | ends with Python's error text for `KeyboardInterrupt` and a status other than 0, because nothing catches it (inferred); the servos hold |
| The signal SIGTERM | `rclpy` shuts ROS down, and the program ends with status 0 (inferred); the servos hold |
| The board driver is not there at the start | waits without a time limit and prints nothing |
| The board driver ends later | goes on, and goes on reporting positions that no servo receives |
| An error while handling a topic | ends the whole program with the error text and status 1, at the latest with the next event |
| An error while a goal runs | ends that goal only, as aborted |
| Ctrl+C while a goal runs | the goal's waits do not look for the end, so its thread can hold the process open for a while (inferred) |

The state thread never holds the process open, because it is a daemon thread, one that Python drops at the end. Its next message after the shutdown can add an error text (inferred). No program reads these texts or the status.
So let yours end quietly with status 0 on both signals, stop the state thread first, and keep another status for a failure.

How this is known: Hiwonder's code and [rclpy](../overview/references.md#ros2-rclpy-source), class `MultiThreadedExecutor`; not tried.

## Constants

These are the numbers that stand in the program and not in the settings file, except the pause in the broken [`/joint_controller`](#the-topic-joint_controller). The first three rows limit what a servo can be told:

| Constant | Value | Unit | What it does |
|---|---|---|---|
| shortest move time | 0.02 | s | a shorter `duration` becomes this |
| longest move time | 30 | s | a longer `duration` becomes this |
| lowest and highest position | 0 and 1000 | counts | positions are cut to these |
| range of a servo | 240 | degrees | for 1000 counts |
| pause between state messages | 0.02 | s | plus the time of the work |
| tolerance for a start time ahead | 0.01 | s | a stamp nearer than this counts as now |
| pause while waiting in an action | 0.001 | s | how often the clock is read |
| queue of every topic | 1 | messages | older ones are dropped |

How this is known: Hiwonder's code.

## Check your copy

Test without the robot, on a computer with ROS 2 Humble, your message packages, and no robot program in its network. This stand-in for the board driver offers the two services that the servo program waits for, and prints when each message
arrives and what it holds. It moves nothing. It was tried only with stand-ins for ROS, not under ROS 2:

```python
import time
import rclpy
from rclpy.node import Node
from ros_robot_controller_msgs.msg import ServosPosition
from ros_robot_controller_msgs.srv import GetBusServoState
from std_srvs.srv import Trigger

def show(msg):
    pairs = [(p.id, p.position) for p in msg.position]
    print(f"{time.time():.2f}", msg.duration, pairs, flush=True)

rclpy.init()
node = Node("ros_robot_controller")
node.create_service(GetBusServoState, "~/bus_servo/get_state", lambda request, reply: reply)
node.create_service(Trigger, "~/init_finish", lambda request, reply: reply)
node.create_subscription(ServosPosition, "~/bus_servo/set_position", show, 10)
rclpy.spin(node)
```

Compare your settings file with the original's first, by the [value sum](settings-and-calibration-tests.md#files-written-by-a-person) of `servo_controller.yaml`. Then start your program with `need_compile=True ros2 launch servo_controller servo_controller.launch.py base_frame:=base_footprint` (not tried), so that it takes the settings from your installed package; this needs the [corrected launch file](#what-a-rebuild-should-not-copy). When all tests below give the expected result, go on to the robot with the [acceptance tests](acceptance-tests.md#motion-on-the-stand).

### Commands

Send each row on `/servo_controller` and compare what the stand-in prints. The first five rows test limits and unknown servos, the next five the conversion, then one a wrong unit, and the last two odd values. If the row with -96 degrees gives 100, 75 or 174 anywhere, you turn [degrees into radians](#angles-and-counts) in another order.

| `duration` | `position_unit` | `position` (servo: value) | Must arrive: time and (servo, count) |
|---|---|---|---|
| 1.0 | `pulse` | 24: 500 | 1.0, (24, 500) |
| 0.001 | `pulse` | 24: 499.9 | 0.02, (24, 499) |
| 45 | `pulse` | 24: 1200, 23: -5 | 30.0, (24, 1000), (23, 0) |
| 1.0 | `pulse` | 30: 500, 24: 510 | 1.0, (24, 510) |
| 1.0 | `pulse` | 30: 500 | 1.0 and an empty list |
| 1.0 | `rad` | 19: 0.5, 5: 0.5, 6: 0.5, 12: 0.5 | 1.0, (19, 619), (5, 380), (6, 380), (12, 619) |
| 1.0 | `rad` | 19: 3.0, 5: 3.0 | 1.0, (19, 1000), (5, 0) |
| 1.0 | `deg` | 19: 45, 5: 45 | 1.0, (19, 687), (5, 312) |
| 1.0 | `deg` | 19: -10, 5: -10 | 1.0, (19, 458), (5, 541) |
| 1.0 | `deg` | 19: -96, 20: -102, 5: 78 | 1.0, (19, 99), (20, 74), (5, 175) |
| 1.0 | `Pulse` | 24: 500 | nothing |
| infinite | `rad` | 24: infinite, 5: infinite | 30.0, (24, 1000), (5, 0) |
| 1.0 | `pulse` | 30: NaN, 24: 5 | 1.0, (24, 5) |

If you gave servo 12 a minus, expect (12, 380) in the sixth row. One more test shows whether you cut the fraction at the right place and in the right precision. For each count from 0 to 1000, set servo 24 with `pulse`, read the angle of
`r_joint` from the joint states, and send that angle back in `rad`: 499 of the 1001 counts must arrive one lower and the others unchanged.

### States

Listen to the two state topics. They must show:

- right after the start, all 24 angles 0 and all counts 500, in the order `coxa_LF_joint` (servo 5) to `r_joint` (servo 24);
- after the stored pose `init`, as the first six angles 0.1256637, 0.7539822, -0.6702064, 0, 0.7539822 and -0.6702064 (hip, upper and lower leg of LF, then of LM);
- after the same pose, 0.921533845053006 for `joint2` and -1.5498523757709646 for `joint3`.

### Actions

The goals to send, and what must happen after each, are on the page about the [trajectory actions](servo-program-trajectory-actions.md#check-your-copy).

How this is known: the results come from running Hiwonder's code on a computer with stand-ins for ROS and with 32-bit angles in the messages. A copy written from this page and Hiwonder's program were also given the same 3000 random commands with such stand-ins, and sent the same counts and times. Nothing was measured on the robot.

## Limits and known problems

The worst fault is that one message with a wrong value can end the program and with it all control of the servos.

<!-- BEGIN GENERATED problems page=rebuild/servo-program.md -->
### An angle sent back unchanged can move a servo by one count

- **Affects:** `/servo_controller` with the units `rad` and `deg`
- **What you see:** By the code, if you read a joint angle from `/controller_manager/joint_states` and send it back in `rad`, 499 of the 1001 positions come out one count lower.
- **Why:** The servo program cuts off the fraction of a count instead of rounding, and the angle in the message has only 32 bits.
- **What to do:** Send whole counts with the unit `pulse` when a position must be kept exactly.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/joint_position_controller.py, function pos_rad_to_pulse; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller_msgs/msg/ServoPosition.msg

### A position that is not a number ends the servo program

- **Affects:** `/servo_controller`
- **What you see:** By the code a position of NaN (not a number) on `/servo_controller`, or an infinite one in counts, ends `/controller_manager`, and with it all control of legs and arm. A `duration` of NaN passes the servo program and ends the board driver `/ros_robot_controller` instead.
- **Why:** Turning such a value into a whole number raises an error that nothing catches; the limits of `duration` are two comparisons, and NaN is neither below nor above them.
- **What to do:** Test every computed position and time with a function such as `isfinite` before you publish it.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### The servo program's launch file fails when need_compile is True

- **Affects:** `servo_controller.launch.py`, and with it the normal start
- **What you see:** By the code, with `need_compile` set to `True` the launch file stops with an error, so the servo program does not start. The robot is shipped with `False`.
- **Why:** The file calls a function that it does not import.
- **What to do:** Leave `need_compile` at `False`, or import `get_package_share_directory` from `ament_index_python.packages` in the file.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/launch/servo_controller.launch.py
<!-- END GENERATED -->

## What a rebuild should not copy

You can leave these faults behind, because none of the maker's programs was found to depend on them. The tests above show what the original does, so expect another result where you follow this table.

| Fault of the original | Do this instead |
|---|---|
| `/joint_controller`, or a [value that cannot become a whole number](#a-command-on-servo_controller), ends the program | ignore the first, refuse the second with a line in the log |
| a later point of a goal without positions, a point with NaN, a goal that cannot be canceled, and `joint4` named twice | see [the faults of the trajectory actions](servo-program-trajectory-actions.md#what-a-rebuild-should-not-copy) |
| the launch file calls a function it does not import | import it |
| `init` is paired by place in the list | pair it by joint |

## What it must copy to stay compatible

Keep the rest, also where it looks odd. That is all names, with the spelling `tibla`, and the two modules that others import; the order of the joints; commanded instead of measured states; 500 as angle 0, and the limits; the silent dropping of
unknown servos; and the service `init_finish` as the last thing to appear.

**Next:** the [trajectory actions](servo-program-trajectory-actions.md) of this program, then the [walking program](walking-program.md), the largest user of `/servo_controller`. After its pages come the [stored motion files](stored-motion-files.md), whose player is the other half of this package.

## Open questions

What is open concerns how the original behaves in cases that nobody has provoked. A rebuild can be written without it. For the [right middle hip](#the-right-middle-hip) take the minus, unless you want to compare recordings with an original.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Settings file:** with the robot on a stand and `/controller_manager/joint_states` printed, command servo 12 from 500 to 550 and note whether the leg swings to the front and whether the reported angle rises, to settle the sign.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, function pos_rad_to_pulse
  - src/driver/servo_controller_msgs/msg/ServoPosition.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/servo_controller/launch/servo_controller.launch.py
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class MultiThreadedExecutor

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
