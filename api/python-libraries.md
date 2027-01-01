<!--
title: Python libraries
description: "Which of the maker's Python libraries a program can import -- the control board library, motion calculations and helper modules -- with the calls worth using and what each returns."
part: api
status: draft
order: 10
group: Use the robot
-->
# Python libraries

The maker's Python libraries let your own program use the code that the robot itself runs on. With them you can start a walk, move a
servo, work out joint angles or talk to the control board, without writing a message or a packet yourself. The robot's own programs are
built from the same modules. Those programs also take commands through [ROS 2](ros2-basics.md), the system that carries messages between them, and for
most tasks that is the better way in. Remember that a Python call can do as much harm as a message: some calls only calculate, but
others move the robot or let its joints go limp.

This page rests on the maker's code, which was read. No example on this page was run on the robot. The compiled libraries have no
source, so their calls are described from the maker's programs that use them and from the files themselves.
Read first: [ROS 2 basics](ros2-basics.md), if node, topic and service are new words to you.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows where your program can enter. On the left it only calculates, in the middle it sends messages to programs that are
running, and on the right it takes the place of those programs.

```mermaid
flowchart TB
  you(["Your program"])
  you -- "numbers in,<br/>numbers out" --> calc["Calculation only<br/>kinematics, arm_kinematics"]
  you -- "a walk or a posture:<br/>ControllerClient" --> walk["Walking program<br/>/controller<br/>uses StepController"]
  you -- "servo positions:<br/>set_servo_position" --> servo["Servo program<br/>/controller_manager<br/>uses ServoManager"]
  walk -- "leg positions" --> servo
  servo -- "servo counts" --> driver["Board driver<br/>/ros_robot_controller<br/>uses Board"]
  driver -- "serial port" --> board["Control board<br/>and 24 servos"]
  you -- "Board, with the robot's<br/>programs stopped" --> board
```

## How a call becomes a movement

Suppose your program calls `traveling()` of the class `ControllerClient`, to walk a few steps. The call puts its arguments into a message,
publishes it on the topic `/controller/traveling`, a named channel of ROS 2, and returns at once. It does not wait for the walk.

The walking program (`/controller`) receives the message. An object of the class `StepController` does its work. With the compiled
module `kinematics.kinematics` it finds the place of each foot during the step, and the joint angles that bring the foot there. The module
`kinematics.x_joint_control` turns the angles into servo positions and publishes them on `/servo_controller`.

The servo program (`/controller_manager`) takes them from there. Its class `ServoManager` limits the positions and sends them on to the
board driver (`/ros_robot_controller`). The driver holds an object of the class `Board`, which packs the positions into bytes and writes
them to the serial port of the [control board](../hardware/control-board.md). The board commands the servos, and the legs move.

You can import each of these modules yourself, and so enter at any point of this path. This has three consequences:

- **The library decides what must be running.** `ControllerClient` waits without end if the walking program is not there. `Board` needs the
  robot's programs stopped, because two programs that read one port take bytes from each other.
- **The further down you enter, the less is checked.** `Board` sends what you give it, without the limits of the servo program.
- **Your object is a second one.** A `StepController` of your own keeps its own idea of the stance, so beside the running walking program it works
  against it.

How this is known: Hiwonder's code (`controller_client.py`, `step_controller.py`, `x_joint_control.py`, `servo_controller.py`,
`ros_robot_controller_sdk.py`).

## Libraries at a glance

Where you enter depends on what you want to do, and each task has its own import. Find your task on the left; the third column says what must be true before
the call can work.

| You want to | Import | What must run | Moves the robot |
|---|---|---|---|
| [Walk](#classes-that-move-the-legs), take a stance, shift or tilt the body | `ControllerClient` from `controller.controller_client` | the walking program | yes |
| Move the arm, the gripper or a single [servo](#servo-positions) | `set_servo_position` from `servo_controller.bus_servo_control` | the servo program | yes |
| Play a [stored motion](#stored-motion-player) | `ActionGroupController` from `servo_controller.action_group_controller` | the servo program | yes |
| Work out joint angles or foot positions of the [legs](#leg-motion-library) | `kinematics.kinematics` | nothing | no |
| Work out joint angles of the [arm](#arm-motion-library) | `get_ik` from `arm_kinematics.inverse_kinematics`, and `arm_kinematics.transform` | nothing, but `transform` needs the ROS 2 settings loaded | no |
| Read a servo's true position, voltage or holding state | `Board` from the [control board library](#control-board-library) | nothing: the robot's programs must be stopped | reading does not, other calls do |
| Work with pictures, settings files, speech or a PID controller | the [helper modules](#helper-modules) | nothing, but some need the ROS 2 settings loaded | no |

For anything that moves, start with the first two rows. They leave the servo program between you and the servos, so a wrong position is
limited to the range of 0 to 1000 counts. A count is the unit of a servo position; 1000 counts are 240 degrees. That is what a servo can
do, not what is safe: nothing compares a joint with the body or the floor. The complete list
of modules is under [every module](#every-module-you-can-import).

How this is known: Hiwonder's code.

## Using them in your own program

Whichever you choose, the import works only in the right place. The libraries are packages of the [maker's ROS 2 workspace](../software/ros2-workspace.md),
the folder with the maker's programs, in the robot's Docker container. So start your
program from [a shell in the container](ros2-basics.md#get-a-shell), not on the computer's own system. Python there has version 3.10. One
library is an exception: the control board library is a single file that needs only [pySerial](../overview/references.md#pyserial-documentation), so it also works outside
the container.

Test the imports before you move anything. These lines only calculate, and nothing is sent to the robot (not tried on the robot):

```python
from ros_robot_controller.ros_robot_controller_sdk import checksum_crc8
print(hex(checksum_crc8(bytes([0x0A, 0x02, 0x01, 0x00]))))          # 0x90

from kinematics import kinematics
print(kinematics.set_leg_position(2, (0.0, 140.0, -50.0)))          # about 0.0, 1.266, -1.280

import arm_kinematics.transform as transform
print(transform.pulse2angle([500, 500, 500, 500, 500]))             # 0.0, -1.571, 0.0, -1.571, 0.0
```

You should see the numbers behind the `#` signs. If an import fails, check first that you are in such a shell, because only `zsh` in the container loads the
maker's workspace.

Check the units before your first command, because the libraries do not agree on them. The leg library takes millimeters and the arm library
takes meters. Joint angles are in radians in both, but the pitch of the gripper is in degrees. Two functions named `qua2rpy` turn
an orientation into roll, pitch and yaw. The one in `arm_kinematics.transform` gives **degrees**, as does `rot2rpy` beside it, and the one in `sdk.common`
gives radians. The walking topics take radians.

The calculations for legs and arm are compiled files without source: `kinematics.so`, `forward_kinematics.so` and `inverse_kinematics.so`. You can call them, but you
cannot repair them. They are built for the robot's own type of processor, so they do not run on an ordinary PC (inferred). The maker's staff answered in [a thread of its forum](../overview/references.md#maker-forum-topic-542) that neither the
source nor versions for other computers will be given out. The files are described under
[compiled libraries](../software/ros2-workspace.md#compiled-libraries-without-source); their formulas are linked from the sections below.

How this is known: the Python version is measured. The first expected result is worked out with the maker's table, the second is printed in the
[motion control course](../overview/references.md#maker-manual-chapter-2) section 2.17.2, the third follows from the maker's code. On the robot the
files are the same as the public ones (measured for the compiled files, `workspace-file-hashes.txt`).

## Leg motion library

With the imports working, begin with the legs. Their library holds two things that are easily confused: classes that make the robot
walk, and functions that only work out where feet and joints would be.

### Classes that move the legs

Use `ControllerClient` to walk. It sends the commands of the page [walking](walking.md) to the walking program. Call `rclpy.init()` first; `rclpy` is
the Python library of ROS 2. It must come first because the object is a *node*, a part of a program that has a name of its own in ROS 2.

Then `traveling(steps=2)` walks two steps (not tried on the robot). The arguments that you leave out keep the values shown under [leg motion calls](#leg-motion-calls). Give the
robot the same [free space](walking.md#walk-a-few-steps) as for a walk by command, and keep your program alive until the message
[has gone out](walking.md#stop-the-robot). Two commands do not end by themselves:

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

So always give `traveling()` a number of steps above 0, and call `cmd_vel()` only in a program that is certain to stop the robot.
From this class the stop is `traveling(gait=0, time=1.0)` (not tried on the robot). What it does, and when it can come too late, is on
[walking](walking.md#stop-the-robot).

The class also changes the posture of the body. Its method `set_pose_euler()` takes the full height, not a change of it, so never leave the height at 0:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

Two of the methods do not do what they promise:

- `run_actionset()` always fails with an error, by the code. Publish on [`/controller/run_actionset`](walking.md#controllerrun_actionset-topic) yourself.
- `set_build_in_pose()` waits for an answer without letting ROS deliver it. It blocks for ever unless another thread *spins* the object, that is, lets ROS
  handle its messages. A wrong pose name [ends the walking program](walking.md#a-wrong-pose-name-ends-the-walking-program).

`StepController` is the walking program itself as a class, and some of the maker's programs make an object of it. Do not use it beside the running
walking program, because the two would work against each other. It does not read where the legs are but assumes that the robot stands in `DEFAULT_POSE`, the
standard stance. As the maker's code does, wait for the service `/controller_manager/init_finish` before you make one, because that service
appears when the servo program is ready.

### Functions that only calculate

To plan a step without taking it, call the compiled file `kinematics.so`, which sends nothing. Foot positions are in millimeters from the center of the body: x ahead, y to the left, z up. Legs are
1 to 6: left front, left middle, left rear, right rear, right middle, right front. These three calls do most of the work:

| Call | Gives |
|---|---|
| `kinematics.set_leg_position(leg, (x, y, z))` | the three joint angles of that leg in radians: hip, upper leg, lower leg. Despite the name nothing moves |
| `kinematics.transform_pose(leg, (x, y, z), (dx, dy, dz), quaternion)` | the new foot position when the body is shifted and turned |
| `kinematics.set_step_mode(parts, step, pose, gait, stride, height, direction, rotation)` | the foot positions for one sixth of a walking cycle |

Two traps lie in the names and numbers. `StepController` has methods called `set_leg_position` and `set_step_mode` too, and those do move the robot.
And the numbers of the gaits, the patterns in which the feet are lifted, are not the same everywhere. In walking commands and in `set_step_mode`, 1 is ripple and
2 is tripod. In `kinematics.cmd_vel_new_point()` it is the other way round.

The formulas and tested examples are on [walking program: leg geometry](../rebuild/walking-program-leg-geometry.md) and
[gaits](../rebuild/walking-program-gaits.md), the link lengths on [mechanical](../hardware/mechanical.md#legs). The library numbers the 18 leg joints in its own
way, which is not that of the servo IDs; [servos](../hardware/servos.md) has both. All calls are under [leg motion calls](#leg-motion-calls).

How this is known: Hiwonder's code (`controller_client.py`, `step_controller.py`, `move.py` and `kinematics_calculate.py`).

## Servo positions

The arm and the gripper need no walking program, and neither does a single joint. For them use the function `set_servo_position(pub, duration, positions)` of
`servo_controller.bus_servo_control`. It publishes servo positions for the servo program and is the usual way of the maker's programs to move the arm.
Servos 1 to 18 are the legs, 19 to 24 the arm with its gripper.

You give it three things:

- `pub` is a publisher, the object with which a node sends on one topic. Make it for the topic `/servo_controller` with the type
  `servo_controller_msgs/msg/ServosPosition`.
- `duration` is the time for the move in seconds. The servo program keeps it between 0.02 and 30.
- `positions` holds one pair for each servo: its ID and its position in counts.

So `set_servo_position(pub, 1.0, ((24, 500),))` moves the gripper to its middle in one second (not tried on the robot). Keep fingers out of it. The function
returns nothing, and it does not tell whether the servo arrived. How to wait for the servo program, approach a new position and stop a move is on
[servo control](servo-control.md#move-joints-to-a-position).

How this is known: Hiwonder's code (`bus_servo_control.py`, `servo_controller.py`).

## Stored motion player

A whole series of such positions can be kept in a file, whose name then ends in `.d6a`. The class `ActionGroupController` of the module
`servo_controller.action_group_controller` plays such a file by publishing its positions on `/servo_controller`. The files are listed on
[stored motions](stored-motions.md). Every stored motion commands the legs and the arm, so give the robot free space before you play one.

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

To make a player you give the class a publisher, as for `set_servo_position()`, and the folder of the files. It has three methods:

- `run_action(name)` plays the motion and returns when it has ended.
- `start_action_thread(name)` plays it too, but returns at once.
- `stop_action_group()` ends the motion that this object plays, after the step under way.

A name without a file does nothing but print a line, so a misspelled name raises no error. If you only want to start a motion, publish its name on
[`/controller/run_actionset`](walking.md#controllerrun_actionset-topic); that is the easier way. Play it with this class if you may have to break it off, because the stop
of that topic is a jump:

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

How this is known: Hiwonder's code (`action_group_controller.py`). All calls are under [stored motion calls](#stored-motion-calls).

## Arm motion library

To send the gripper to a place that no stored motion reaches, you must first know the joint angles for it. The arm library answers two questions: which angles bring the
gripper to a place, and where the gripper is for given angles. It moves nothing. The services on
[manipulator](manipulator.md#from-a-gripper-position-to-joint-values) answer the same questions through ROS, and
the formulas are on [manipulator kinematics program](../rebuild/manipulator-kinematics-program.md).

This example goes from a gripper position to servo counts and back. No program of the robot needs to run for it (not tried on the robot):

```python
from arm_kinematics.inverse_kinematics import get_ik
from arm_kinematics.forward_kinematics import ForwardKinematics
import arm_kinematics.transform as transform

solutions = get_ik([0.2, 0.0, 0.22], 0, [-180, 180])     # x, y, z in m; pitch and its range in degrees
if solutions:                                            # an empty list means out of reach
    angles, rpy = solutions[0]                           # rpy in degrees: the pitch that was found
    print(transform.angle2pulse(angles, True)[0])        # counts for servos 19 to 23: 500, 626, 4, 427, 500
print(ForwardKinematics(debug=False).get_fk(transform.pulse2angle([500, 720, 130, 150, 500])))
```

To move the arm there, you would send the counts with [`set_servo_position()`](#servo-positions). Compare them first with the
[limits stored in the servos](manipulator.md#moving-the-arm-joint-by-joint), because the calculation does not know those limits. This very answer fails the
test: it wants servo 21 at 4, but that servo stops at 50. `angle2pulse()` does not even limit its results to 0 to 1000.

The module `transform.py` stands between counts and angles. The table shows how it reads each servo of the arm. At its middle, 500 counts, a servo
stands at 0 or at -90 degrees.

| Servo | Angle at 0 counts | At 500 | At 1000 |
|---|---|---|---|
| 19, 23 | -120 degrees | 0 | 120 |
| 20, 22 | 30 degrees | -90 | -210 |
| 21 | 120 degrees | 0 | -120 |

So more counts turn servos 19 and 23 to larger angles and the other three to smaller ones. All calls are under [arm motion calls](#arm-motion-calls).

How this is known: Hiwonder's code (`kinematics_demo.py`, `search_kinematics_solutions_node.py`, `transform.py`). The limit of servo 21 is measured (2026-12-28).

## Control board library

The libraries so far leave the robot's programs in charge. The control board library takes their place, because it talks to the board over the
[serial port](control-board-serial-protocol.md) without ROS. Use it for what the ROS interfaces cannot do safely. Above all, that is to read a
servo's voltage or its torque state, which tells whether it holds its position. The ROS request for these two [ends the board driver](servo-control.md#ask-a-servo-where-it-really-is).

The class `Board` opens the port as soon as you create it. Before that, support the body and the arm and
[stop the robot's programs](../software/operations.md#stop-the-robots-programs), because the board driver (`/ros_robot_controller`) uses the same library and holds
the port. The service `button_scan.service` on the computer holds it too, and you
[stop it separately](../software/operations.md#free-the-control-boards-port-as-well).

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The library opens the port in the right way, with the lines RTS and DTR off. These lines open it and switch receiving on
(not tried on the robot):

```python
from ros_robot_controller.ros_robot_controller_sdk import Board
board = Board()              # opens /dev/rrc
board.enable_reception()     # needed before any reading
```

Now you can ask. `board.bus_servo_read_position(1)`, for example, returns `[500]` if servo 1 stands at its middle. The table groups the other calls by what they drive;
the last column says what each group does that you may not expect:

| What | Calls of `Board` | Good to know |
|---|---|---|
| Move and stop servos | `bus_servo_set_position(seconds, [[id, counts], ...])`, `bus_servo_stop([id, ...])` | No check but the board's own: a position above 1000 becomes 1000 |
| Read a servo | `bus_servo_read_position(id)`, and the same with `id`, `offset`, `vin`, `temp`, `angle_limit`, `vin_limit`, `temp_limit`, `torque_state` in place of `position` | Returns a list, or `None` if the servo did not answer. **It has no time limit** |
| Holding force | `bus_servo_enable_torque(id, enable)` | **1 lets go, 0 holds**: see [holding force](servo-control.md#holding-force) |
| Change what a servo stores | `bus_servo_set_id`, `bus_servo_set_offset`, `bus_servo_save_offset`, `bus_servo_set_angle_limit`, `bus_servo_set_vin_limit`, `bus_servo_set_temp_limit` | An offset is lost at power-off unless it is saved |
| Display, buzzer, light | `set_oled_text`, `set_buzzer`, `set_led` | [With examples](using-display-and-controls.md) |
| Reports of the board | `get_battery()`, `get_imu()`, `get_button()`, `get_gamepad()` | Return the oldest waiting report, or `None`. `get_imu()` gives acceleration in g and turning rate in degrees per second, not the units of the topic |

The rows on holding force and on stored settings need care before you call anything in them:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

**Never call `pwm_servo_read_position` or `pwm_servo_read_offset`.** They ask for hobby servos, which this robot does not have. By the published firmware file
the board never answers. Then the call never returns, and every later servo read waits behind it. The examined board did answer such
requests, so it probably runs another version (inferred), but the robot has no such servo either way.

Four more calls have nothing to act on: `set_motor_speed`, `pwm_servo_set_position`, `pwm_servo_set_offset` and `get_sbus`. The published firmware file
ignores the commands, and the board has no circuit for these parts.

To finish, call `bus_servo_stop` first if a servo is moving, because the end of your program stops none. The library has no call that closes the port, so
call `board.enable_reception(False)`, wait 0.1 s and then call `board.port.close()`. If the port closes while the library is still reading, the reading thread raises an error. Do this
only at the end of your program. Then [start the robot's programs again](../software/operations.md#start-the-robots-programs-again), and `button_scan.service` too if you stopped it.

How the library works inside, with the result of each call for given bytes, is on [board driver library](../rebuild/board-driver-library.md). All calls are
under [control board calls](#control-board-calls).

How this is known: Hiwonder's code (`ros_robot_controller_sdk.py`); what the board does with a command by
[Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware); the answers of 2026-12-28 are measured.

## Helper modules

Around the motion libraries lie small tools that the maker's programs share, for example to find something in a camera picture and turn its place into a
command. They move nothing themselves:

- **`sdk`** holds a PID controller (`pid`), which turns the distance from a wanted value into a correction. It also has a counter for pictures per second (`fps`), and `common`, with functions for pictures, geometry, rotations and
  settings files.
- **`sdk.button` and `sdk.led`** read the two buttons and switch the light of the [expansion board](../hardware/expansion-board.md#buttons-and-lights), a small board on the computer's pins.
  They cannot be imported in the container (inferred), which lacks the package `Jetson.GPIO`: see [buttons](using-display-and-controls.md#buttons).
- **`speech`** waits for a wake word, listens and speaks, and asks language and picture models of outside companies. What you give to such a model is sent to the
  service whose address you name.
- **`app.common`** has a heartbeat, which calls a function of yours when the user's program no longer reports, and a color picker for pictures.

How every helper works inside, with formulas, constants and tests, is on [the shared libraries](../rebuild/maker-libraries.md),
[picture helpers](../rebuild/maker-libraries-picture-helpers.md) and [voice helpers](../rebuild/maker-libraries-voice-helpers.md). All calls are
under [helper calls](#helper-calls).

How this is known: Hiwonder's code; what the container lacks is measured (`container-python.txt`).

## Limits and known problems

The worst fault of these libraries is a servo read that never returns. Three of the faults concern the control board library, one the helpers, and the last is
a trap for those who copy the maker's code. Causes are on the page behind each link.

- **A servo read has [no time limit](control-board-serial-protocol.md#reading-a-servo-has-no-time-limit).** If one reply is lost, that read and all later
  ones hang. Do the reads in a separate process that you can end.
- **Reception [ends for good](control-board-serial-protocol.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds)** if the board is silent
  for 5 seconds. Make a new `Board` then.
- **The first reading [can be old](control-board-serial-protocol.md#the-control-board-library-hands-out-old-reports-and-drops-new-ones)**, because the library keeps
  one unread report of each kind and drops newer ones. Read often, or throw the first value away.
- **Some functions of `sdk.common` [do not do what they promise](../rebuild/maker-libraries.md#some-shared-helper-functions-do-not-do-what-they-promise).** `loginfo` always
  fails, and `plot_one_box` fails unless you give it a color.
- **The maker's own ROS node asks for two calls that do not exist**, `bus_servo_read_voltage` and `bus_servo_read_torque`. The right names are
  `bus_servo_read_vin` and `bus_servo_read_torque_state`.

How this is known: Hiwonder's code; none of these faults was provoked on the robot.

## Reference

The tables below are complete and meant to be searched. The first lists the modules; the others list the calls worth using, one table for each library above.
The call `set_servo_position()` stands with the helpers. The arguments of each call, with their units and limits, its import line and its hazards are on the
[Python call reference](python-call-reference.md), one entry for each call. All of it is known by Hiwonder's code, except where a cell names another source.

### Every module you can import

Every module of the maker's workspace that a program can import is in this table. "Needs ROS" says whether the ROS 2 settings must be loaded. Which page
specifies the inside of each module is on [the shared libraries](../rebuild/maker-libraries.md#every-importable-module).

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=name,purpose,needs_ros,moves_robot where=kind:library notes=no -->
| Name | Purpose | Needs ROS | Moves the robot |
|---|---|---|---|
| ros_robot_controller.ros_robot_controller_sdk | Talks to the control board over its serial link: servos, buzzer, light, display, battery, buttons, motion sensor and gamepad. | no | yes |
| controller.controller_client | Sends walking, body and stored motion commands to the running walking program; the easiest way in from Python. | yes | yes |
| controller.step_controller | The walking program itself as a class: works out steps and body poses and sends the leg servo positions. | yes | yes |
| controller.build_in_pose | The built-in stances as foot positions in mm, with their body heights. | no | no |
| kinematics.kinematics | Compiled leg calculation: joint angles from a foot position, foot positions after a movement of the body, and the foot positions of each part of a step. | no | no |
| kinematics.kinematics_calculate | Moves all six feet as one when the body is shifted or tilted. | no | no |
| kinematics.x_joint_control | Turns leg joint angles into servo positions and publishes them. | yes | yes |
| arm_kinematics.forward_kinematics | Compiled calculation of the gripper's place from the arm's joint angles. | no | no |
| arm_kinematics.inverse_kinematics | Compiled calculation of the arm's joint angles from a place and pitch of the gripper. | no | no |
| arm_kinematics.transform | Turns arm servo positions into joint angles and back, and rotations from one form into another; holds the arm's lengths and joint ranges. | yes | no |
| arm_kinematics.kinematics_control | Builds the requests for the two calculating services of /arm_kinematics. | yes | no |
| servo_controller.action_group_controller | Plays the maker's stored motions, files ending in .d6a, through the servo topic. | yes | yes |
| servo_controller.bus_servo_control | One function that publishes servo positions on the servo topic. | yes | yes |
| sdk.common | Small tools for pictures, geometry, rotations and settings files. | yes | no |
| sdk.pid | A PID controller; the file's opening comment calls it the Ivmech PID Controller. | no | no |
| sdk.fps | Measures the picture rate and writes it into a picture. | no | no |
| sdk.led | Switches the light on the expansion board. | no | no |
| sdk.button | Reads the two buttons on the expansion board. | no | no |
| app.common | The heartbeat of the phone app's modes, and picking a color from a picture. | yes | no |
| speech.speech | Compiled access to language, picture and speech models of outside companies, and to the sound device. | no | no |
| speech.awake | Waits for the wake word of the six-microphone array or the WonderEcho Pro. | no | no |
| controller.move | The generators that hand the walking program the foot positions of a walk, one after the other. | no | no |
| controller.pose_transformer | The generator that hands the walking program the steps of a change of the body's position and tilt. | no | no |
| kinematics.config | The table that joins joint numbers, servo IDs and directions of turning, as constants. | no | no |
| servo_controller.servo_controller | The class ServoManager, with which the servo program limits and sends servo positions. | yes | yes |
| servo_controller.joint_position_controller | The class JointPositionController, which stands for one joint of the servo program. | yes | yes |
| servo_controller.joint_trajectory_action_controller | The class behind the trajectory action of the servo program. | yes | yes |
| xf_mic_asr_offline.voice_play | Plays one of the spoken answers by its name, in Chinese or English. | no | no |
| example.rgbd_example.include.position_change_detect | Keeps the numbers of alike objects the same from one picture to the next. | no | no |
| example.mediapipe_example.include.mediapipe_visual | Draws the results of MediaPipe (faces, hands, body) into a picture. | no | no |
| example.opencv_example.include.obj_loader | Reads a three-dimensional model from a Wavefront OBJ file. | no | no |
| app.model.palm_detection, app.model.hand_landmark, app.model.utils | Finds hands and the 21 points of each hand with two ONNX models; no program of the maker imports it. | no | no |
| large_models.config | The settings of the language model programs as names to import: services, models, and paths of the spoken answers. | no | no |
| large_models_examples.track_anything | The class ObjectTracker: follows a marked object in pictures and works out walking speeds that keep it in place. | no | no |
| large_models_examples.tracker | The object follower NanoTrack for NVIDIA's TensorRT. | no | no |
<!-- END GENERATED -->

Not every row is worth an import. The modules `servo_controller`, `joint_position_controller` and `joint_trajectory_action_controller` hold the
classes of which the servo program is made, so use `set_servo_position()` to move a servo. No program of the maker imports the hand finder in `app.model`, and
`large_models_examples.tracker` cannot be imported in the container, which lacks two packages that it needs.

<details>
<summary>Import line of each module, what it takes hold of, and remarks (35 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=name,import_line,opens,known_by where=kind:library -->
| Name | Import | Takes hold of | Known by |
|---|---|---|---|
| ros_robot_controller.ros_robot_controller_sdk | from ros_robot_controller.ros_robot_controller_sdk import Board | /dev/rrc | Hiwonder's code |
| controller.controller_client | from controller.controller_client import ControllerClient | nothing | Hiwonder's code |
| controller.step_controller | from controller.step_controller import StepController | nothing | Hiwonder's code |
| controller.build_in_pose | from controller import build_in_pose | nothing | Hiwonder's code |
| kinematics.kinematics | from kinematics import kinematics | nothing | Hiwonder's code |
| kinematics.kinematics_calculate | from kinematics import kinematics_calculate | nothing | Hiwonder's code |
| kinematics.x_joint_control | from kinematics.x_joint_control import JointControl | nothing | Hiwonder's code |
| arm_kinematics.forward_kinematics | from arm_kinematics.forward_kinematics import ForwardKinematics | nothing | Hiwonder's code |
| arm_kinematics.inverse_kinematics | from arm_kinematics.inverse_kinematics import get_ik, set_link, get_link, set_joint_range, get_joint_range | nothing | Hiwonder's code |
| arm_kinematics.transform | from arm_kinematics import transform | nothing | Hiwonder's code |
| arm_kinematics.kinematics_control | from arm_kinematics.kinematics_control import set_pose_target, set_joint_value_target | nothing | Hiwonder's code |
| servo_controller.action_group_controller | from servo_controller.action_group_controller import ActionGroupController | nothing | Hiwonder's code |
| servo_controller.bus_servo_control | from servo_controller.bus_servo_control import set_servo_position | nothing | Hiwonder's code |
| sdk.common | from sdk import common | nothing | Hiwonder's code |
| sdk.pid | from sdk.pid import PID | nothing | Hiwonder's code |
| sdk.fps | from sdk import fps | nothing | Hiwonder's code |
| sdk.led | from sdk import led | GPIO 24 of the computer | Hiwonder's code |
| sdk.button | from sdk import button | GPIO 25 and 4 of the computer | Hiwonder's code |
| app.common | from app.common import Heart, ColorPicker | nothing | Hiwonder's code |
| speech.speech | from speech import speech | the microphone or loudspeaker, while it listens or speaks | Hiwonder's code |
| speech.awake | from speech import awake | the serial port of the voice unit | Hiwonder's code |
| controller.move | from controller.move import MovingGenerator, MovingParams, CmdVelGenerator, CmdVelParams | nothing | Hiwonder's code |
| controller.pose_transformer | from controller.pose_transformer import PoseTransformer, PoseTransformerParams | nothing | Hiwonder's code |
| kinematics.config | from kinematics import config | nothing | Hiwonder's code |
| servo_controller.servo_controller | from servo_controller.servo_controller import ServoManager | nothing | Hiwonder's code |
| servo_controller.joint_position_controller | from servo_controller.joint_position_controller import JointPositionController | nothing | Hiwonder's code |
| servo_controller.joint_trajectory_action_controller | from servo_controller.joint_trajectory_action_controller import JointTrajectoryActionController | nothing | Hiwonder's code |
| xf_mic_asr_offline.voice_play | from xf_mic_asr_offline import voice_play | the loudspeaker, while it plays | Hiwonder's code |
| example.rgbd_example.include.position_change_detect | from example.rgbd_example.include.position_change_detect import position_reorder | nothing | Hiwonder's code |
| example.mediapipe_example.include.mediapipe_visual | from example.mediapipe_example.include.mediapipe_visual import draw_hand_landmarks_on_image | nothing | Hiwonder's code |
| example.opencv_example.include.obj_loader | from example.opencv_example.include.obj_loader import OBJ | nothing | Hiwonder's code |
| app.model.palm_detection, app.model.hand_landmark, app.model.utils | from app.model.palm_detection import PalmDetection | nothing | Hiwonder's code |
| large_models.config | from large_models.config import * | nothing | Hiwonder's code |
| large_models_examples.track_anything | from large_models_examples.track_anything import ObjectTracker | nothing | Hiwonder's code |
| large_models_examples.tracker | from large_models_examples.tracker import Tracker | nothing | Hiwonder's code |

- **ros_robot_controller.ros_robot_controller_sdk:** It is one file that needs only pySerial, so it also works outside ROS and outside the container. The maker's desktop programs carry copies of it.
- **controller.step_controller:** Each object keeps its own idea of the stance and starts its own thread. A second one beside the running /controller works against it.
- **controller.build_in_pose:** Constants only, such as `build_in_pose.DEFAULT_POSE`: six (x, y, z) places, leg 1 to 6.
- **kinematics.kinematics:** Lengths in mm from the center of the body, x ahead, y left, z up. Legs: 1 left front, 2 left middle, 3 left rear, 4 right rear, 5 right middle, 6 right front.
- **kinematics.x_joint_control:** Its joint numbers 1 to 18 are not the servo IDs; the table SERVOS in kinematics/config.py joins the two.
- **arm_kinematics.transform:** It imports ROS message types, so the container's ROS set-up must be loaded; no program need run.
- **sdk.common:** Its function loginfo cannot work as written. plot_one_box fails unless a color is given, because it uses a module that it does not import.
- **sdk.pid:** Compared on 2026-12-29: apart from comments, blank lines and a small test at its end it is PID.py of the public project ivPID as of 2016-04-30, commit d1e77ea. The project's newer editions differ in clear() and update().
- **sdk.led:** It needs Jetson.GPIO, which is on the computer but not in the container, so the import should fail in the container (inferred). Importing it already lights the light (inferred). The maker's network program uses the same light.
- **sdk.button:** It needs Jetson.GPIO, as sdk.led does. The maker's program button_scan.py acts on the same buttons: one ends the network choice made in the phone app, the other shuts the computer down.
- **speech.speech:** Installed as the Python package speech 1.1. It sends text, pictures or sound to the service whose address you give; see the page on accounts and security. An older copy in the maker's public code of the MentorPi lists what it needs: opencv-python, pyserial, wave, torch, webrtcvad, numpy, sounddevice, openai and librosa.
- **speech.awake:** It comes as plain text on the robot. An older copy is in the maker's public code of another robot, the MentorPi.
- **controller.pose_transformer:** The package kinematics holds a second copy, equal byte for byte, that no program imports.
- **xf_mic_asr_offline.voice_play:** The public copy differs from it only in a comment.
- **app.model.palm_detection, app.model.hand_landmark, app.model.utils:** Taken from the public project of PINTO0309. The maker changed the import lines and model paths, added a trial run at the start, and brought in two faults when more than one hand is seen.
- **large_models.config:** It needs the environment variable ASR_LANGUAGE and the package dashscope. The public copy also has names for models that run on the robot itself.
- **large_models_examples.track_anything:** It only calculates; the program that uses it publishes the speeds. The class in the public code differs: its calls take a separate tracker and a depth picture.
- **large_models_examples.tracker:** It cannot be imported in the container, which lacks tensorrt and pycuda.
<!-- END GENERATED -->

</details>

<details>
<summary>Origin, public source and compiled file of each module (35 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=name,source_public,closed_library,origin,known_by where=kind:library notes=no -->
| Name | Source public | Compiled file | Origin | Known by |
|---|---|---|---|---|
| ros_robot_controller.ros_robot_controller_sdk | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| controller.controller_client | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| controller.step_controller | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| controller.build_in_pose | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| kinematics.kinematics | no | kinematics.so | custom (Hiwonder) | Hiwonder's code |
| kinematics.kinematics_calculate | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| kinematics.x_joint_control | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| arm_kinematics.forward_kinematics | no | forward_kinematics.so | custom (Hiwonder) | Hiwonder's code |
| arm_kinematics.inverse_kinematics | no | inverse_kinematics.so | custom (Hiwonder) | Hiwonder's code |
| arm_kinematics.transform | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| arm_kinematics.kinematics_control | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_controller.action_group_controller | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_controller.bus_servo_control | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| sdk.common | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| sdk.pid | yes | does not apply | off the shelf, modified | Hiwonder's code |
| sdk.fps | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| sdk.led | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| sdk.button | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| app.common | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| speech.speech | no | speech.so | custom (Hiwonder) | Hiwonder's code |
| speech.awake | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| controller.move | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| controller.pose_transformer | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| kinematics.config | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_controller.servo_controller | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_controller.joint_position_controller | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| servo_controller.joint_trajectory_action_controller | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| xf_mic_asr_offline.voice_play | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| example.rgbd_example.include.position_change_detect | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| example.mediapipe_example.include.mediapipe_visual | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| example.opencv_example.include.obj_loader | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| app.model.palm_detection, app.model.hand_landmark, app.model.utils | yes | does not apply | off the shelf, modified | Hiwonder's code |
| large_models.config | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| large_models_examples.track_anything | yes | does not apply | custom (Hiwonder) | Hiwonder's code |
| large_models_examples.tracker | yes | does not apply | off the shelf, modified | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Leg motion calls

These calls belong to the [leg motion library](#leg-motion-library). The first eight rows are `ControllerClient` and its methods, the next eight `StepController`
and its methods. Calls that begin with `kinematics` only calculate. The last row is a method of `JointControl`.

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=call,purpose,returns,ros_alternative,moves_robot where=kind:callable,group:leg-motion -->
| Call | Purpose | Returns | ROS interface for the same | Moves the robot |
|---|---|---|---|---|
| `ControllerClient()` | Makes a ROS node named /controller_client and waits until the walking program runs. | the object; waits without end if /controller is not running | does not apply | no |
| `traveling(gait=2, stride=30.0, height=15.0, direction=0.0, rotation=0.0, time=0.6, steps=1, interrupt=True, relative_height=False)` | Walks a number of steps, or takes a stance. | nothing; it returns at once and does not wait for the walk | /controller/traveling | yes |
| `cmd_vel(v_x, v_y, a_z)` | Walks at a velocity until another command arrives. | nothing | /controller/cmd_vel | yes |
| `set_build_in_pose(pose_name, duration)` | Asks for a built-in stance by its name. | nothing; the answer of the service is dropped | /controller/set_pose_1 | yes |
| `run_actionset(action_name, repeat, default_path=True)` | Meant to play a stored motion or a dance. By the code it always fails. | an AttributeError | /controller/run_actionset | no |
| `pose_transform_euler(translation, euler, duration)` | Changes the height and tilt of the body by an amount, over standing feet. | nothing | /controller/pose_transform_euler | yes |
| `set_pose_euler(trans, rotate)` | Takes a body position and tilt over standing feet, in 0.4 s. | nothing | /controller/set_pose_euler | yes |
| `set_leg_absolute(leg_id, x, y, z, duration)` | Moves the foot of one leg to a place; set_leg_relatively, with the same arguments, moves it by a distance. | nothing | /controller/set_leg_absolute and /controller/set_leg_relatively | yes |
| `StepController()` | Makes a ROS node named /step_controller and starts its working thread. | the object | none | no |
| `set_build_in_pose(pose_name, duration, interrupt=True)` | Takes a built-in stance. | nothing; an unknown name raises an error | /controller/set_pose_1 | yes |
| `set_step_mode(gait, amplitude, height, direction, rotation, duration, repeat=1, relative_height=False)` | Walks; the same values as ControllerClient.traveling. Gaits 11 and 12 only set the gait for later velocity commands. | nothing; the event `stopped` is set when nothing runs any more | /controller/traveling | yes |
| `stop_running(timeout=0, callback=None)` | Lets the robot finish its step and stops, then calls callback. | nothing | none | yes |
| `transform_pose_euler(translate, axis, euler, duration, degrees=True)` | Shifts and tilts the body by an amount over standing feet; without the limits of the topic. | nothing | /controller/pose_transform_euler | yes |
| `transform_absolutely(translate, euler, duration)` | Takes a body position and tilt over standing feet. | nothing | /controller/set_pose_euler | yes |
| `set_pose_base(new_pose, duration, pseudo=False, update_pose=False)` | Moves all six feet to given places at once. | nothing; an error if a foot cannot reach its place | none | yes |
| `set_leg_position(leg_id, position, duration, pseudo=False, update_pose=False)` | Moves the foot of one leg to a place. | the three joint angles in rad: hip, upper leg, lower leg | /controller/set_leg_absolute | yes |
| `kinematics.set_leg_position(leg, p)` | Works out the joint angles that bring a foot to a place. It moves nothing. | three angles in rad: hip, upper leg, lower leg; an error if the place cannot be reached | none | no |
| `kinematics.transform_pose(leg, current_pos, translate, quaternions)` | Works out where a foot is after the body has been shifted and turned. | the new (x, y, z) in mm | none | no |
| `kinematics.set_step_mode(subdivision, step, leg_positions, gait, amplitude, height, direction, rotation)` | Works out the foot positions of one sixth of a step. | one list of 6 x subdivision places [x, y, z] in mm: first all places of leg 1, then those of leg 2, and so on | none | no |
| `kinematics.cmd_vel_basic_data(velocity_x, velocity_y, angular_z, period)` | First of three calls that work out walking at a velocity; the others are cmd_vel_aep_pep and cmd_vel_new_point. | a list of four numbers that cmd_vel_aep_pep takes: two offsets in mm, a sine and a cosine | none | no |
| `kinematics.cmd_vel_aep_pep(cur_pose, aep_offset_x, aep_offset_y, frac_theta_2_sin, frac_theta_2_cos)` | Second call for walking at a velocity: works out the front end and the rear end of the way of each foot. | a list of two lists of six places [x, y, z] in mm: front ends, then rear ends | none | no |
| `kinematics.cmd_vel_new_point(gait, height, phase, aep, pep)` | Third call for walking at a velocity: works out where all six feet are at one moment of the cycle. | a list of six places [x, y, z] in mm | none | no |
| `kinematics_calculate.transform_euler(pose, translate, axis, euler, degrees=True)` | Works out where all six feet are after the body has been shifted and turned, the turn given as angles. | six (x, y, z) in mm | none | no |
| `kinematics_calculate.transform_quat(pose, translate, quaternion)` | Works out where all six feet are after the body has been shifted and turned, the turn given as a quaternion. | six (x, y, z) in mm | none | no |
| `set_multi_joints(duration, data, joints_state=None)` | Moves several leg joints to angles. | the new dictionary; an error for an unknown joint or an angle beyond 120 degrees either way | /servo_controller | yes |

- **`ControllerClient()`:** Call rclpy.init() first.
- **`traveling(gait=2, stride=30.0, height=15.0, direction=0.0, rotation=0.0, time=0.6, steps=1, interrupt=True, relative_height=False)`:** The fields are described on the page on walking.
- **`set_build_in_pose(pose_name, duration)`:** It waits for the answer without running ROS itself, so it blocks for ever unless the object is spun in another thread. A wrong name ends the walking program (read in the code).
- **`run_actionset(action_name, repeat, default_path=True)`:** It fills the fields repeat and default_path, which the message type interfaces/msg/RunActionSet does not have, so nothing is sent. Publish on /controller/run_actionset yourself. No program of the maker's calls it.
- **`StepController()`:** It assumes that the robot stands in DEFAULT_POSE; it does not read where the legs are. As the maker's code does, wait for the service /controller_manager/init_finish first.
- **`set_step_mode(gait, amplitude, height, direction, rotation, duration, repeat=1, relative_height=False)`:** Further arguments of the function (rectify, integral, interrupt, feedback_cb) have no effect.
- **`stop_running(timeout=0, callback=None)`:** It is the only call that clears the event `stopped`. After set_step_mode clear the event yourself, then wait for it.
- **`kinematics.set_leg_position(leg, p)`:** In spite of its name it only calculates.
- **`kinematics.cmd_vel_new_point(gait, height, phase, aep, pep)`:** Here 1 is tripod and 2 is ripple, the other way round than in walking commands and in set_step_mode.
- **`set_multi_joints(duration, data, joints_state=None)`:** Make the object with JointControl(); it is a ROS node named /joint_control. set_joint does the same for one joint.
<!-- END GENERATED -->

Each of these calls has an entry of its own in the [call reference](python-call-reference.md#leg-motion-calls): every argument on a line with its unit and limits, the import line, the hazards, and the file it was read from.

### Stored motion calls

The first row makes the object of the [stored motion player](#stored-motion-player), and the other three are its methods. The two that play a
motion return nothing, so your program does not learn from them that a file was missing.

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=call,purpose,returns,ros_alternative,moves_robot where=kind:callable,group:stored-motion-player -->
| Call | Purpose | Returns | ROS interface for the same | Moves the robot |
|---|---|---|---|---|
| `ActionGroupController(pub, action_path, status_pub=None)` | Makes a player. | the object | does not apply | no |
| `run_action(actNum, lock_servos='')` | Plays a stored motion and waits until it has ended. | nothing, also when the file does not exist or another motion runs in the same object; it only prints a line | /controller/run_actionset | yes |
| `start_action_thread(actNum, lock_servos='')` | Plays a stored motion and returns at once. | nothing; the end is told only through status_pub | /controller/run_actionset | yes |
| `stop_action_group()` | Ends the motion that this object plays, before its next stored position. | nothing | /controller/run_actionset | no |

- **`run_action(actNum, lock_servos='')`:** Every stored motion commands the legs and the arm.
- **`stop_action_group()`:** The step under way is finished first. After a stop no message that the motion has ended is sent.
<!-- END GENERATED -->

Each of these calls has an entry of its own in the [call reference](python-call-reference.md#stored-motion-calls): every argument on a line with its unit and limits, the import line, the hazards, and the file it was read from.

### Arm motion calls

None of the calls of the [arm motion library](#arm-motion-library) moves the robot. The last two only build a request for a service, which you then send yourself.

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=call,purpose,returns,ros_alternative where=kind:callable,group:arm-motion -->
| Call | Purpose | Returns | ROS interface for the same |
|---|---|---|---|
| `ForwardKinematics(debug=False)` | Makes the calculator for the gripper's place. | the object | does not apply |
| `get_fk(angle)` | Works out the gripper's place from five joint angles. | [[x, y, z] in m, orientation as a quaternion message]; False if an angle is out of range | /arm_kinematics/set_joint_value_target |
| `get_ik(position, pitch, pitch_range, roll=0, resolution=1)` | Works out all arm positions that bring the gripper to a place with a pitch. | a list with one or two entries, each [list of positions, each five joint angles in rad, [roll, pitch, yaw] in degrees]; an empty list if there is none | /arm_kinematics/set_pose_target |
| `get_position_ik(x, y, z, roll, pitch, yaw)` | Works out the arm position for a place and a full orientation of the gripper. | a list of solutions for angle2pulse; an empty list if there is none | none |
| `set_link(base_link, link1, link2, link3, tool_link)` | Reads or changes the arm's lengths used in the calculation; get_link() reads them. | get_link gives the five lengths in m | /arm_kinematics/get_link and /arm_kinematics/set_link |
| `set_joint_range(joint1, joint2, joint3, joint4, joint5, 'deg')` | Reads or changes the joint ranges used in the calculation; get_joint_range('deg') reads them. | get_joint_range gives five pairs | /arm_kinematics/get_joint_range and /arm_kinematics/set_joint_range |
| `transform.pulse2angle(pulse)` | Turns the positions of servos 19 to 23 into the joint angles of the calculation. | five angles in rad | none |
| `transform.angle2pulse(angle, convert_int=False)` | Turns joint angles of the calculation into positions of servos 19 to 23. | a list with five positions in counts for each solution; it does not limit them to 0 to 1000 | none |
| `transform.qua2rpy(qua)` | Turns a quaternion into roll, pitch and yaw. | (roll, pitch, yaw) in degrees | none |
| `set_pose_target(position, pitch, pitch_range=[-180.0, 180.0], resolution=1.0, duration=1.0)` | Builds the request for the service /arm_kinematics/set_pose_target. It neither calls the service nor moves the arm. | a request of the type arm_kinematics_msgs/srv/SetRobotPose | /arm_kinematics/set_pose_target |
| `set_joint_value_target(joint_value)` | Builds the request for the service /arm_kinematics/set_joint_value_target. It moves nothing. | a request of the type arm_kinematics_msgs/srv/SetJointValue | /arm_kinematics/set_joint_value_target |

- **`get_ik(position, pitch, pitch_range, roll=0, resolution=1)`:** position and pitch_range must be lists. The maker's service hands its resolution over as the fourth value, which is the roll. The service picks the solution nearest to the present position; this function gives them all.
- **`get_position_ik(x, y, z, roll, pitch, yaw)`:** Only the maker's demonstration uses it. It does not check that the yaw fits the place: with one that does not, a solution can be wrong.
- **`set_link(base_link, link1, link2, link3, tool_link)`:** ForwardKinematics has functions of the same names with lengths of its own; change both.
- **`set_joint_range(joint1, joint2, joint3, joint4, joint5, 'deg')`:** ForwardKinematics has functions of the same names with ranges of its own; change both.
- **`transform.pulse2angle(pulse)`:** 1000 counts are 240 degrees. At 500 counts: joint1 0, joint2 -90, joint3 0, joint4 -90, joint5 0 degrees. More counts turn joints 1 and 5 to larger angles, joints 2, 3 and 4 to smaller ones.
- **`transform.qua2rpy(qua)`:** sdk.common has a function of the same name that gives rad.
<!-- END GENERATED -->

Each of these calls has an entry of its own in the [call reference](python-call-reference.md#arm-motion-calls): every argument on a line with its unit and limits, the import line, the hazards, and the file it was read from.

### Control board calls

The first row makes the object of the [control board library](#control-board-library); all others are methods of it. A call that sets something returns
nothing and reports no error, so a program does not learn from it whether the board obeyed.

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=call,purpose,returns,ros_alternative,moves_robot where=kind:callable,group:control-board -->
| Call | Purpose | Returns | ROS interface for the same | Moves the robot |
|---|---|---|---|---|
| `Board(device="/dev/rrc", baudrate=1000000, timeout=5)` | Opens the serial link, with the lines RTS and DTR off, and starts the receiving thread. | the object; an error of pySerial if the port cannot be opened | does not apply | no |
| `enable_reception(enable=True)` | Switches receiving on or off. It is off at first, and every read needs it on. | nothing | /ros_robot_controller/enable_reception | no |
| `get_battery()` | Reads the supply voltage from the last report. | mV as a whole number; None if no report has come | /ros_robot_controller/battery | no |
| `get_button()` | Reads the last event of the buttons K1 and K2 of the board. | (button, state), button 1 or 2, state 1 pressed and 0 clicked; None if there is none | /ros_robot_controller/button | no |
| `get_imu()` | Reads the oldest waiting sample of the motion sensor. | (ax, ay, az, gx, gy, gz): accelerations in g, turning rates in degrees per second; None if there is none | /ros_robot_controller/imu_raw | no |
| `get_gamepad()` | Reads the state of the gamepad. | (axes, buttons): 8 numbers from -1 to 1 (lx, ly, rx, ry, r2, l2, hat_x, hat_y) and 16 of 0 or 1; None if there is none | /ros_robot_controller/joy | no |
| `get_sbus()` | Reads a radio receiver for model aircraft; the board has no socket for one. | 16 numbers, 2 x (raw - 192) / 1600 - 1, which is -1 to 1 for raw values from 192 to 1792; on a lost signal 0.5, and 0 for places 4 to 7 counted from 0; None if there is none | /ros_robot_controller/sbus | no |
| `set_led(on_time, off_time, repeat=1, led_id=1)` | Blinks, lights or darkens the light LED1 of the board. | nothing; no error is reported | /ros_robot_controller/set_led | no |
| `set_buzzer(freq, on_time, off_time, repeat=1)` | Sounds the buzzer. | nothing; no error is reported | /ros_robot_controller/set_buzzer | no |
| `set_oled_text(line, text)` | Writes a line of the small display. | nothing; no error is reported | /ros_robot_controller/set_oled | no |
| `set_motor_speed(speeds)` | Sets the speed of wheel motors; the ROSpider has none. | nothing; no error is reported | /ros_robot_controller/set_motor | no |
| `pwm_servo_set_position(duration, positions)` | Moves hobby servos; the board has no socket for them. | nothing; no error is reported | /ros_robot_controller/pwm_servo/set_state | no |
| `pwm_servo_set_offset(servo_id, offset)` | Shifts the pulse width of a hobby servo; the board has no socket for one. | nothing; no error is reported | /ros_robot_controller/pwm_servo/set_state, field offset | no |
| `pwm_servo_read_position(servo_id)` | Asks the board for the pulse width of a hobby servo; the board has no socket for one. | the pulse width in microseconds as a bare number, not in a list; waits for ever if the board does not answer | none that works; a request to /ros_robot_controller/pwm_servo/get_state ends the driver | no |
| `pwm_servo_read_offset(servo_id)` | Asks the board for the offset of a hobby servo; the board has no socket for one. | the offset as a bare number, not in a list; waits for ever if the board does not answer | none that works; a request to /ros_robot_controller/pwm_servo/get_state ends the driver | no |
| `bus_servo_set_position(duration, positions)` | Moves one or more servos to positions within a time. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_position; better /servo_controller, which limits the values | yes |
| `bus_servo_stop(servo_id)` | Stops servos where they are; they keep holding. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field stop | no |
| `bus_servo_enable_torque(servo_id, enable)` | Releases a servo or makes it hold. The name is the wrong way round: True releases, False holds. (Hiwonder's code) | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field enable_torque | yes |
| `bus_servo_set_id(servo_id_now, servo_id_new)` | Gives a servo another ID, which it keeps without power. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, fields present_id and target_id | no |
| `bus_servo_set_offset(servo_id, offset)` | Shifts the zero point of a servo for trying; the servo turns by the difference at once. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field offset | yes |
| `bus_servo_save_offset(servo_id)` | Stores the offset in the servo, so that it is kept without power. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field save_offset | no |
| `bus_servo_set_angle_limit(servo_id, limit)` | Sets the range of positions within which a servo moves. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field position_limit | yes |
| `bus_servo_set_vin_limit(servo_id, limit)` | Sets the supply voltages between which a servo works; outside them it lets go. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field voltage_limit | yes |
| `bus_servo_set_temp_limit(servo_id, limit)` | Sets the inside temperature at which a servo lets go. | nothing; no error is reported | /ros_robot_controller/bus_servo/set_state, field max_temperature_limit | yes |
| `bus_servo_read_id(servo_id=254)` | Reads the ID of a servo; with 254, of the only servo connected. | the ID, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_id | no |
| `bus_servo_read_position(servo_id)` | Reads where a servo is. | the position in counts; it can be below 0 or above 1000, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_position | no |
| `bus_servo_read_offset(servo_id)` | Reads the stored offset of a servo. | the offset in counts, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_offset | no |
| `bus_servo_read_vin(servo_id)` | Reads the supply voltage that a servo measures. | mV, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | none that is safe; the ROS request for it ends the driver | no |
| `bus_servo_read_temp(servo_id)` | Reads the inside temperature of a servo. | degrees C, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_temperature | no |
| `bus_servo_read_temp_limit(servo_id)` | Reads the temperature at which a servo lets go. | degrees C, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_max_temperature_limit | no |
| `bus_servo_read_angle_limit(servo_id)` | Reads the position limits stored in a servo. | [lowest, highest] in counts; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_position_limit | no |
| `bus_servo_read_vin_limit(servo_id)` | Reads the voltage limits stored in a servo. | [lowest, highest] in mV; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | /ros_robot_controller/bus_servo/get_state, field get_voltage_limit | no |
| `bus_servo_read_torque_state(servo_id)` | Reads whether a servo holds its position. | 1 holding, 0 released, in a list of one; None if the board reports that the servo is silent; waits for ever if the board does not answer or receiving is off | none that is safe; the ROS request for it ends the driver | no |

- **`Board(device="/dev/rrc", baudrate=1000000, timeout=5)`:** Stop the robot's programs first; their driver holds the same port. There is no function to close it: call `board.port.close()` after `enable_reception(False)`.
- **`enable_reception(enable=True)`:** By the code the receiving thread ends for good when nothing arrives for 5 s while receiving is on.
- **`get_battery()`:** The comment in the code calls the unit mAh.
- **`get_button()`:** The comment in the code gives the two states the other way round. Other events, such as a long press, give None.
- **`get_imu()`:** The units follow from the driver, which multiplies by 9.80665 and turns degrees into radians. The values are raw, with an offset at rest.
- **`set_led(on_time, off_time, repeat=1, led_id=1)`:** The published firmware file reads the times from other bytes than the library writes, so what the light does has to be tried.
- **`bus_servo_set_position(duration, positions)`:** It checks nothing. Positions must be whole numbers; one below 0 or above 65535 raises an error, one from 1001 to 65535 is sent on as it is. The whole range of 1000 counts is 240 degrees.
- **`bus_servo_stop(servo_id)`:** Not tried on the robot.
- **`bus_servo_enable_torque(servo_id, enable)`:** On the examined robot the packet for True released a servo and the packet for False made it hold. They were sent by another program; the call itself was not tried.
<!-- END GENERATED -->

Each of these calls has an entry of its own in the [call reference](python-call-reference.md#control-board-calls): every argument on a line with its unit and limits, the import line, the hazards, and the file it was read from.

### Helper calls

The first row, [`set_servo_position()`](#servo-positions), is the only one here that moves the robot, and the only one with a ROS interface for the
same job, the topic `/servo_controller`. All others belong to the [helper modules](#helper-modules).

<!-- BEGIN GENERATED table file=data/api/python-libraries.yaml columns=call,purpose,returns where=kind:callable,group:helpers -->
| Call | Purpose | Returns |
|---|---|---|
| `set_servo_position(pub, duration, positions)` | Moves servos to positions within a time, through the servo program. | nothing |
| `common.get_yaml_data(yaml_file)` | Reads a settings file; common.save_yaml_data(data, yaml_file) writes one. | the content; None for an empty file; an error if the file is missing |
| `common.val_map(x, in_min, in_max, out_min, out_max)` | Turns a number from one range into another; common.set_range(x, x_min, x_max) cuts it to a range. | the new number |
| `common.qua2rpy(qua)` | Turns a quaternion into roll, pitch and yaw; common.rpy2qua(roll, pitch, yaw) turns them back. | (roll, pitch, yaw) in rad |
| `common.xyz_quat_to_mat(xyz, quat)` | Makes a 4 x 4 matrix from a place and a rotation; xyz_euler_to_mat and xyz_rot_to_mat do so from angles or a rotation matrix, mat_to_xyz_euler goes back. | a 4 x 4 array |
| `common.get_area_max_contour(contours, threshold=50)` | Picks the largest area from a list that OpenCV found. | (outline, area) of the largest; the outline is None if its area is not above the threshold, but the area is that of the largest all the same; (None, 0) for an empty list |
| `PID(P=0.2, I=0.0, D=0.0)` | A PID controller: set SetPoint, call update(measured value), read output. | the object |
| `fps.FPS()` | Measures the picture rate: call update() once for each picture; show_fps(picture) writes the rate into it. | the object; update() gives pictures per second |
| `Heart(node, srv_name, timeout, callback)` | Offers a heartbeat service: after the first true, callback is called if no further true comes within the time. | the object |
| `awake.CircleMic(port, awake_word, mic_type, enable_setting) or awake.WonderEchoPro(port)` | Opens a voice unit: call start(), then wakeup() again and again; exit() closes it. | the object; when the wake word was heard, wakeup() of WonderEchoPro gives True and that of CircleMic the direction of the voice in degrees; otherwise both give False (0 degrees looks the same as False in a plain test) |
| `speech.OpenAIAPI(api_key, base_url)` | Talks to a language or picture model with OpenAI's kind of interface: llm(text, prompt, model=), vllm(text, picture, prompt=, model=), llm_multi_turn(messages, model=). data_process(box, width, height) turns the corners that a Chinese picture model gives, on a scale of 0 to 999, into pixels of the picture: whole number of x * width / 999 and of y * height / 999, in both public builds of the package. All calls with their defaults are on the rebuild page speech-package.md. | the object; its functions give the answer as text; llm_origin(params) and vllm_origin(params), which take the request as a dictionary of the service's own fields, give the answer object of the openai package |
| `speech.RealTimeOpenAIASR(log=None)` | Listens and turns speech into text with asr(); the first uses OpenAI, the second Alibaba Cloud. | the object; asr(model=, save_path=) gives the text, or False if it heard none (so in the public builds; test it with if); the first class also has update_session(model=, language=, threshold=, prefix_padding_ms=, silence_duration_ms=) |
| `speech.RealTimeOpenAITTS(log=None)` | Speaks a text with tts(text, model=, voice=); the first uses OpenAI, the second Alibaba Cloud. | the object; the first class also has save_audio(text, model=, voice=, speed=, instructions=, audio_format=, save_path=), which writes a file |
| `speech.play_audio(file, block=True)` | Plays a sound file; speech.set_volume(percent) sets the volume. | nothing (so in the public builds) |
| `common.range_rgb[name]` | Five drawing colors by name: red, blue, green, black and white. | (blue, green, red), 0 to 255; an unknown name raises KeyError |
| `common.distance(point_1, point_2)` | Works out the distance between two points in a plane. | the distance, in the unit of the points |
| `common.box_center(box)` | Works out the middle of a box. | (x, y), not rounded |
| `common.point_remapped(point, now, new, data_type=float)` | Moves a point from a picture of one size to a picture of another size. | (x, y) of the type asked for |
| `common.vector_2d_angle(v1, v2)` | Works out the angle from one vector to another in a plane. | degrees, -180 to 180, positive from the x axis toward the y axis; nan if a vector has no length |
| `common.bgr8_to_jpeg(value, quality=75)` | Packs a picture as JPEG. | the JPEG file as bytes, in the quality that OpenCV uses by default |
| `common.warp_affine(image, points, scale=1.0)` | Turns a picture so that the line between two points becomes level. | the turned picture, of the same size |
| `common.mp_face_location(results, img)` | Turns the faces that MediaPipe found into boxes and points in pixels; common.show_faces draws them. | (boxes, keypoints), two lists with one entry per face; two empty lists if there is none |
| `common.plot_one_box(x, img, color=None, label=None, line_thickness=None)` | Draws a box with a label into a picture; common.colors(i, bgr=False) gives one of 20 colors by a number. | nothing; NameError if no color is given |
| `common.empty_func(img=None)` | loginfo was meant to print a green line but raises TypeError when called; empty_func returns its argument. | the argument |
| `led.on()` | Switches the light of the expansion board on; led.off() switches it off, led.set(level) puts the pin at a level. | nothing |
| `button.get_button_status(key)` | Reads one of the two buttons of the expansion board. | 0 while pressed, 1 otherwise; None for another name |
| `ColorPicker(point, repeat)` | Averages the color at one place over several pictures: make the object, then call it with each picture until it gives a result. | the object; object(image, result_image) gives (None or ((l, a, b), (r, g, b)), result_image) |
| `voice_play.play(voice, volume=80, language='Chinese')` | Sets the volume and plays a spoken answer; voice_play.get_path(f, language) gives only its path. | nothing; an error is printed and not raised |
| `position_reorder(current_points, last_points, distance=10)` | Gives the objects of a new picture the names they had in the last one. | the list with new names; an empty list if no object kept its place |
| `ObjectTracker(use_mouse=False, automatic=False, log=None)` | Follows a marked object and works out two walking speeds. | the object; track(image) gives (speed ahead in m/s, turning rate in rad/s, picture); get_target(image) gives (picture, box or None), the box as (x, y, width, height) in whole pixels |

- **`set_servo_position(pub, duration, positions)`:** The usual way of the maker's programs to move the arm. Servos 1 to 18 are the legs, 19 to 24 the arm.
- **`common.qua2rpy(qua)`:** arm_kinematics.transform has a function of the same name that gives degrees.
- **`common.xyz_quat_to_mat(xyz, quat)`:** The order of the quaternion differs from that of qua2rpy.
- **`PID(P=0.2, I=0.0, D=0.0)`:** clear() also sets SetPoint back to 0, so set it again before the next update().
- **`Heart(node, srv_name, timeout, callback)`:** The time is checked once a second, so callback comes 5 to 6 s after the last true if timeout is 5. It is called once. A false switches the watch off. The reply is always success true with the message start.
- **`speech.OpenAIAPI(api_key, base_url)`:** It sends what you give it to that service. Arguments as the maker's code uses them; the file itself has no source. The picture is an array as OpenCV gives it. The prompt may be left out.
- **`speech.RealTimeOpenAIASR(log=None)`:** Arguments as the maker's code uses them. For the first class the demonstration sets threshold 0.2, prefix_padding_ms 300 and silence_duration_ms 800; for asr() of the second it also names semantic_punctuation_enabled and max_sentence_silence (1500).
- **`speech.RealTimeOpenAITTS(log=None)`:** Arguments as the maker's code uses them. tts() of the first class also takes speed and instructions, that of the second save_path, play and block.
- **`speech.play_audio(file, block=True)`:** The sound goes to the sound system's default device; only set_volume looks for a sound card by name. Without a USB sound card set_volume raises CalledProcessError (so in a public build), so catch it.
- **`common.range_rgb[name]`:** In spite of its name the order of the numbers is that of OpenCV, blue first.
- **`common.warp_affine(image, points, scale=1.0)`:** It takes width and height for each other, so a picture that is not square is turned about a point beside its middle.
<!-- END GENERATED -->

Each of these calls has an entry of its own in the [call reference](python-call-reference.md#helper-calls): every argument on a line with its unit and limits, the import line, the hazards, and the file it was read from.

**Next:** [control board serial protocol](control-board-serial-protocol.md) for the bytes that `Board` sends, or [walking](walking.md) for the commands that `ControllerClient` sends, field by field, and how to stop them.

## Open questions

No example on this page has been run on the robot, so treat the expected results as calculated until you have seen them yourself. The method inside
the compiled motion files cannot be found out; only what goes in and what comes out can be recorded.

<!-- BEGIN GENERATED unknowns files=data/api/python-libraries.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Control board library:** a tested program that reads the battery and the position, voltage and torque state of one servo through this library with the robot's programs stopped, kept under `examples/`, with its output.
- TODO(ask-maker): the source or a description of the compiled motion libraries, and the terms under which they may be used.
- TODO(not-findable): the exact method inside the compiled motion libraries; only their inputs and results can be recorded.
- TODO(robot-on): **Using them in your own program:** run the test lines in the container and enter what they print. It confirms the imports; nothing moves.
- TODO(robot-on): **Arm motion library:** run the example in the container and enter what it prints. Nothing moves.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>17 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>130 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py class Board
  - src/driver/controller/controller/controller_client.py
  - src/driver/controller/controller/step_controller.py
  - src/driver/controller/controller/build_in_pose.py
  - src/driver/kinematics/kinematics/kinematics_calculate.py
  - src/driver/kinematics/kinematics/kinematics.so the help texts in the file
  - src/driver/kinematics/kinematics/x_joint_control.py
  - src/driver/arm_kinematics/arm_kinematics/kinematics_demo.py
  - src/driver/arm_kinematics/arm_kinematics/transform.py
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py
  - src/driver/servo_controller/servo_controller/action_group_controller.py
  - src/driver/servo_controller/servo_controller/bus_servo_control.py
  - src/driver/sdk/sdk/common.py
  - src/driver/sdk/sdk/pid.py
  - src/driver/sdk/sdk/fps.py
  - src/driver/sdk/sdk/led.py
  - src/driver/sdk/sdk/button.py
  - src/app/app/common.py
  - src/driver/controller/controller/move.py
  - src/driver/controller/controller/pose_transformer.py
  - src/driver/kinematics/kinematics/pose_transformer.py
  - src/driver/kinematics/kinematics/config.py
  - src/driver/servo_controller/servo_controller/servo_controller.py
  - src/driver/servo_controller/servo_controller/joint_position_controller.py
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py
  - src/example/example/rgbd_example/include/position_change_detect.py
  - src/example/example/mediapipe_example/include/mediapipe_visual.py
  - src/example/example/opencv_example/include/obj_loader.py
  - src/app/app/model
  - src/driver/controller/controller/controller_client.py class ControllerClient
  - src/driver/controller/controller/controller_client.py function traveling
  - src/driver/controller/controller/controller_client.py function cmd_vel
  - src/driver/controller/controller/controller_client.py function set_build_in_pose
  - src/driver/controller/controller/controller_client.py function run_actionset
  - src/driver/controller/controller/move_controller.py function run_actionset_callback
  - src/driver/controller/controller/controller_client.py function pose_transform_euler
  - src/driver/controller/controller/controller_client.py function set_pose_euler
  - src/driver/controller/controller/controller_client.py function set_leg_absolute
  - src/driver/controller/controller/step_controller.py class StepController
  - src/driver/controller/controller/step_controller.py function set_build_in_pose
  - src/driver/controller/controller/step_controller.py function set_step_mode
  - src/driver/controller/controller/step_controller.py function stop_running
  - src/driver/controller/controller/step_controller.py function transform_pose_euler
  - src/driver/controller/controller/step_controller.py function transform_absolutely
  - src/driver/controller/controller/step_controller.py function set_pose_base
  - src/driver/controller/controller/step_controller.py function set_leg_position
  - src/driver/kinematics/kinematics/x_joint_control.py function set_multi_joints
  - src/driver/controller/controller/move.py function MovingGenerator
  - src/driver/controller/controller/move.py function CmdVelGenerator
  - src/driver/kinematics/kinematics/kinematics.so function at 0xB270
  - src/driver/kinematics/kinematics/kinematics.so function at 0xB734 and tables at 0x48ED0
  - src/driver/kinematics/kinematics/kinematics_calculate.py function transform_euler
  - src/driver/kinematics/kinematics/kinematics_calculate.py function transform_quat
  - src/driver/servo_controller/servo_controller/action_group_controller.py class ActionGroupController
  - src/driver/servo_controller/servo_controller/action_group_controller.py function run_action
  - src/driver/servo_controller/servo_controller/action_group_controller.py function start_action_thread
  - src/driver/servo_controller/servo_controller/action_group_controller.py function stop_action_group
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so, function get_fk
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_position_ik
  - src/driver/arm_kinematics/arm_kinematics/transform.py function pulse2angle
  - src/driver/arm_kinematics/arm_kinematics/transform.py function angle2pulse
  - src/driver/arm_kinematics/arm_kinematics/transform.py function qua2rpy
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py function set_joint_value_target
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function enable_reception
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_gamepad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_oled_text
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function set_motor_speed
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function pwm_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_position and pwm_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py functions pwm_servo_read_offset and pwm_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_stop
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_save_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_torque_state
  - src/driver/servo_controller/servo_controller/controller_manager.py
  - src/driver/sdk/sdk/common.py function get_yaml_data
  - src/driver/sdk/sdk/common.py function val_map
  - src/driver/sdk/sdk/common.py function qua2rpy
  - src/driver/sdk/sdk/common.py function xyz_quat_to_mat
  - src/driver/sdk/sdk/common.py function get_area_max_contour
  - src/driver/sdk/sdk/pid.py class PID
  - src/driver/sdk/sdk/fps.py class FPS
  - src/app/app/common.py class Heart
  - src/driver/sdk/sdk/common.py range_rgb
  - src/driver/sdk/sdk/common.py function distance
  - src/driver/sdk/sdk/common.py function box_center
  - src/driver/sdk/sdk/common.py function point_remapped
  - src/driver/sdk/sdk/common.py function vector_2d_angle
  - src/driver/sdk/sdk/common.py function bgr8_to_jpeg
  - src/driver/sdk/sdk/common.py function warp_affine
  - src/driver/sdk/sdk/common.py functions mp_face_location and show_faces
  - src/driver/sdk/sdk/common.py functions plot_one_box and Colors
  - src/driver/sdk/sdk/common.py functions loginfo and empty_func
  - src/app/app/common.py class ColorPicker
  - src/example/example/rgbd_example/include/position_change_detect.py function position_reorder

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1, serial download circuit and buttons
  - sheet 2, servo sockets
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.17.2
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x0801149E, the loads of the three times
  - address 0x080114B0
  - address 0x080118F2
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program)): resources/app.asar, rospider.ts
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 31
  - section 4, command 13
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source))
  - section "large_models/large_models/speech_pkg/requirements.txt"
  - section "large_models/large_models/speech_pkg/speech/jetson_orin", function data_process
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](../overview/references.md#maker-forum-topic-542))
- [kernel notes on pins in sysfs](https://www.kernel.org/doc/Documentation/gpio/sysfs.txt) ([details](../overview/references.md#linux-kernel-gpio-sysfs))
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the fixed list of fields of a message class
- [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([details](../overview/references.md#pyserial-documentation))
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([details](../overview/references.md#pinto0309-hand-gesture-source)): section "model"
- [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([details](../overview/references.md#siamtrackers-nanotrack-source)): section "NanoTrack/nanotrack/tracker"
- [ivPID](https://github.com/ivmech/ivPID) ([details](../overview/references.md#ivmech-ivpid-source)): section "PID.py"
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([details](../overview/references.md#maker-microros-source))
  - section "large_models/speech_pkg/speech/jetson_orin", function data_process
  - section "large_models/speech_pkg/speech/jetson_orin", functions play_audio and set_volume

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
