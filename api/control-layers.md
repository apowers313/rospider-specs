<!--
title: Control layers
description: "The layers at which a program can command the robot -- which one to choose, how a command travels to the servos, and what happens when two sources command motion at once."
part: api
status: draft
order: 1
group: Use the robot
-->
# Control layers

The control layers carry a command from your program to the servos, and you can enter at three of them. At the top you ask for a walk,
and the maker's programs work out 18 leg joints for you. In the middle you name single servos. At the bottom you talk to the control
board yourself, with the maker's programs stopped. Take the highest layer that can do the job, because each step down drops checks.
The gamepad, the phone app and the maker's own modes command the same servos, and nothing decides between two
sources. Remember above all that a walk at a velocity goes on until it is told to stop, even if your program is gone.

This page rests on the maker's code and the published firmware file of the control board; which program is connected to which was read
on the examined robot. Counted walks were run there. Walks at a velocity, the early stops, and two sources at once were not tried.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## How a command reaches the servos

The drawing shows the three entries of your program, with rounded ends, and where the maker's programs join in. Every way ends at the
control board, and all but one pass the servo program.

```mermaid
flowchart TB
  others["The maker's modes,<br/>gamepad program<br/>and navigation"]
  walk(["1. Your program:<br/>a walk"])
  joints(["2. Your program:<br/>single servos"])
  bytes(["3. Your program:<br/>no ROS 2, the maker's<br/>programs stopped"])
  walk --> controller["Walking program<br/>/controller"]
  others -- "walks" --> controller
  controller -- "leg positions" --> manager["Servo program<br/>/controller_manager"]
  others -- "servo positions" --> manager
  joints --> manager
  manager -- "servo counts" --> driver["Board driver<br/>/ros_robot_controller"]
  driver -- "serial link" --> board["Control board"]
  bytes -- "serial link" --> board
  board -- "servo bus" --> servos["24 servos"]
```

Follow the command "walk five steps". Your program sends it on a topic, a named channel of [ROS 2](ros2-basics.md), to the walking
program (`/controller`). That program works out the positions of the 18 leg servos, step by step, until the fifth step is done. This
is a counted walk, and it ends by itself. A walk can also be given as a velocity, a speed and a direction, and then it has no end.

Each set of positions goes to the servo program (`/controller_manager`), where your own commands to single servos come in too. It turns
angles into servo counts, the unit in which a servo is told its position. It also leaves out servo numbers that it does not know, and
it limits the positions and the time of the move. The result goes to the board driver (`/ros_robot_controller`), which passes it on
without a check of its own, over the serial link between the computer and the control board.

The control board, where a program without ROS 2 enters, looks at the checksum of the packet and drops a wrong one without an answer.
Then it sends one packet to each servo over the [servo bus](servo-bus-protocol.md), the wire that the servos share. Each servo keeps to
the limits stored in it, and the leg moves.

This has three consequences:

- **The place where you enter decides what is checked.** A command that you send further down skips the checks of the programs above.
- **No program guards the robot as a whole.** None compares the position of one leg with another's, or looks at the balance.
- **Commands from several sources meet on the way.** What happens then depends on [where they meet](#when-two-sources-command-at-once).

How this is known: the programs and topics are measured (`evidence/2026-12-29-computer-and-container/ros-graph.json`). What each program
does is [Hiwonder's code](../overview/references.md#maker-code) (`step_controller.py`, `x_joint_control.py`, `servo_controller.py`,
`ros_robot_controller_node.py`). What the control board does is
[Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware) (addresses `0x0801152C` and `0x0801175E`).

## Which interface to use

Most programs need only the first two layers of that path: a counted walk for the legs, and a position command for the arm or a single
joint. Find your task on the left; the last column leads to the page with the exact message. A service, named in some rows, is a request
to a program that answers with a reply. A stance is a set of places for the six feet, and a stored motion is one that the robot
already holds under a name.

| You want to | Use | Read on |
|---|---|---|
| Walk some steps, turn, or take a stance | topic `/controller/traveling` | [walking](walking.md#walk-a-few-steps) |
| Steer continuously | topic `/controller/cmd_vel`, only from a program that is certain to stop the robot | [walking](walking.md#controllercmd_vel-topic) |
| Shift, raise or tilt the body | topic `/controller/set_pose_euler` | [walking](walking.md#controllerset_pose_euler-topic) |
| Play a stored motion | topic `/controller/run_actionset` | [walking](walking.md#controllerrun_actionset-topic) |
| Move one or several joints, those of the arm included | topic `/servo_controller` | [servo control](servo-control.md#move-joints-to-a-position) |
| Find the joint values for a gripper position | service `/arm_kinematics/set_pose_target` | [manipulator](manipulator.md#from-a-gripper-position-to-joint-values) |
| Read a sensor | the sensor's topic | [sensor interfaces](sensor-interfaces.md) |
| Read where a servo really is | the control board, with the robot's programs stopped | [servo control](servo-control.md#ask-a-servo-where-it-really-is) |
| Show a text, beep, read a button or the gamepad | topics of `/ros_robot_controller` | [display and controls](using-display-and-controls.md) |
| Use one of the maker's ready-made programs | the program's own services | [maker applications](maker-applications.md) |
| Command the robot from a program without ROS 2 | the bridge for web clients | [network services](network-services.md#bridge-for-web-clients) |

The row to choose with care is "Steer continuously". A counted walk ends by itself also when your program crashes, but a velocity does
not.

## What each layer does and checks

If your task fits more than one row, compare the layers behind them. The table sets them side by side, the highest on the
left; the row "It checks" shows what you give up when you go down.

| | 1. ROS 2: whole body | 2. ROS 2: single servos | 3. Without ROS 2: the control board |
|---|---|---|---|
| You send | a walk, a posture, a stored motion | positions of servos in counts or angles | calls of the maker's Python library, or bytes |
| It works out | all 18 leg positions, about 45 times a second | nothing | nothing |
| It checks | reach: a position with a foot out of reach, or with a servo more than 120 degrees from its middle, is not sent | the range 0 to 1000, known servo numbers, a time of 0.02 to 30 s | only that a position is not above 1000 |
| Only here | walking | single joints, arm and gripper | real servo voltage and holding state, long and double button presses |
| Must run | the robot's programs | the robot's programs | none: they must be stopped |
| Read on | [walking](walking.md), [manipulator](manipulator.md) | [servo control](servo-control.md) | [Python libraries](python-libraries.md), [control board serial protocol](control-board-serial-protocol.md) |

No layer checks balance, floor, obstacles or legs that hit each other. The two lower ones also do not check what a joint can bear.

Even in the first layer the check of the reach does not keep you safe, because what follows from it differs (not tried on the robot):

- **A stance out of reach** is refused as a whole, and nothing moves.
- **A walk with too long a stride** goes on. The walking program leaves out only the positions that a leg cannot reach, so
  [the leg jumps](../rebuild/walking-program.md#when-a-position-is-refused) over the gap.
- **A posture**, that is a height and tilt of the body, stops at the last position that the legs can reach. During a walk
  [the check of the 120 degrees is missing](walking.md#controllerset_pose_euler-topic). After a posture too far in a walk, only the standard
  stance (`gait` -2 on `/controller/traveling`) brings the robot back.
- **A single foot out of reach**, on `/controller/set_leg_absolute` or `/controller/set_leg_relatively`,
  [ends the walking program](walking.md#a-foot-position-out-of-reach-ends-the-walking-program).

Above the three layers stand programs that use the first two for you: the [maker's applications](maker-applications.md), and anything
that comes in over the [network](network-services.md). Below them is the servo bus, on which no program of the robot can send
directly, because the control board passes on 19 kinds of command and nothing else. So a servo's light, its alarms and its motor mode
can be reached only with a separate [debugging board](../overview/references.md#maker-servo-debug-board-manual), on the unplugged servo.

Each layer also adds time. In the third layer, a position command sent straight to the serial port moved the empty gripper after about 50 ms. Other joints, ordered to move more slowly, showed their first
movement after about 110 ms on average ([figures](../hardware/servos-at-work.md#how-closely-a-joint-follows-its-target)). What the two ROS 2 layers add has not been measured.

How this is known: Hiwonder's code (`step_controller.py`, `x_joint_control.py`, `controller_manager.py`, `servo_controller.py`,
`ros_robot_controller_sdk.py`); for the control board, Hiwonder's firmware file. How often the leg positions go out is
[measured](../evidence/2026-12-28-walks/README.md). The two delays were [measured](../evidence/2026-12-30-servos-following-in-the-air/README.md) on 2026-12-30 with
[another program than the maker's](../overview/as-examined.md#readings-under-another-system). What follows from a refused position was found by carrying the code out in simulated
time.

## When two sources command at once

Whatever layer you choose, another program may command the same legs. By the maker's code nothing decides between them: there is no
priority, no lock and no owner.

The place where two commands meet tells what happens. The walking program carries out one walk at a time: a new walk replaces the waiting
one, and a stance ends the walk. Only a change of the body's posture is added to it. At the servo program both commands get through, and
the servos follow whichever position came last. Look up your pair here; `gait` is the field of the walking message that chooses the
order of the feet, and with some values a stop or a stance:

| First and second source | Where they meet | What happens |
|---|---|---|
| Two walking commands, counted or velocity: from you, the gamepad, an app, navigation | walking program | It keeps one waiting command. A newer one replaces it and takes over when the step under way is finished |
| A walk and a stance (`gait` -1 or -2, `/controller/set_pose_1`) | walking program | The stance wins: the walk ends at once |
| A walk and a posture (`/controller/set_pose_euler`) | walking program | Both: the robot walks on in the new posture |
| A walk and a stored motion | servo program | Both send positions for the same legs in turn, and the servos are pulled to and fro |
| A walk and a mode with its own walking program (`self_balancing`, the dances) | servo program | The servos are pulled to and fro, because those modes calculate legs of their own |
| A walk and a single leg servo from you | servo program | The servos are pulled to and fro |
| An arm motion and a single arm servo | servo program | The newer position counts |
| A program of yours that writes to the serial port beside the board driver | the port `/dev/rrc` | Whole packets can pass, and the maker's button program does this. A second program that **reads** takes bytes from the first; do not do it |

**Stop the robot's programs, or at least the walk, before you command a leg servo,** because otherwise both send to the same servos.

How this is known: Hiwonder's code (`step_controller.py`, function `loop`; `controller_manager.py`, function
`servo_controller_callback`). What happens at the servo program and at the port is inferred from it.

## Everything that can command motion

To know whether a second source is there, you must know them all. Several of the maker's programs are connected to the motion
topics from the moment the robot has started, even if nobody uses them: the gamepad program, the modes behind the phone app, and the
dances. The table shows what can start a motion without a program of yours, and on which way. A node in it is a running program, or
part of one, under the name that ROS 2 knows:

| Source | Comes in through | Then uses |
|---|---|---|
| Gamepad | control board, topic `/ros_robot_controller/joy`, node `/joystick_control` | `/controller/cmd_vel`, `/controller/traveling`, `/controller/pose_transform_euler`, `/servo_controller` |
| Phone app and PC program | the [bridge](network-services.md#bridge-for-web-clients) | [the topics of each screen](maker-applications.md#phone-app-modes) |
| Spoken orders | the voice programs, which start by themselves at every start of the robot if the maker's voice device is plugged in ([hazard](using-display-and-controls.md#spoken-orders)) | `/controller/cmd_vel`, `/controller/traveling`, `/servo_controller` |
| Buttons K1 and K2 | control board, topic `/ros_robot_controller/button` | nothing in the computer: no program of the maker listens. Holding `K2` [made the legs move](../software/control-board-firmware.md#what-the-board-does-by-itself) on the examined robot |
| The start of the robot | node `/init_pose` | plays a stored pose once: legs and arm move by themselves |

The gamepad is easy to forget, because it is live whenever the robot's programs run
([hazard](using-display-and-controls.md#gamepad)). Switch it off while a program of yours commands the robot.

**By the published firmware file the control board commands no servo by itself:** not at power-on, not at a low battery, not when the
gamepad is used, and not when the computer falls silent. In that last case the servos keep their last position. The examined robot
showed one exception: after button `K2` had been held, [its legs moved](../software/control-board-firmware.md#what-the-board-does-by-itself)
although no program had ordered it. So stopping the robot's programs does not rule out every motion while the servos have power.

The longer lists of topics and nodes that can move the robot are under [reference](#reference). Services and
actions are on [services and actions](ros2-services.md#services-that-can-move-the-robot).

How this is known: Hiwonder's code; for the control board, Hiwonder's firmware file. That the servos keep their position when the
programs end was also measured on 2026-12-28. The motion after `K2` was [measured](../evidence/2026-12-30-button-k2/README.md) once, on
2026-12-30; that the board itself ordered it is inferred.

## Taking control and giving it back

With so many sources, you may want to be the only one. No request gives one program sole control, so look at who is there and stop
what you do not need. While the robot's programs run, give this command in [a shell in the container](ros2-basics.md#get-a-shell). It
only reads, and lists every sender of velocities that is connected. No run of it on the examined robot is recorded:

```sh
ros2 topic info -v /controller/cmd_vel
```

Expect several publishers, that is senders, even on a robot that stands still: on 2026-12-29 there were ten, all of the maker's
programs. Being in the list does not mean that a program is sending. To see whether velocities arrive at this moment, listen
with `ros2 topic echo /controller/cmd_vel` and end it with Ctrl+C. Counted walks come on `/controller/traveling`, so look there in the
same way.

What you must stop depends on the layer that you want to command:

| To command | Stop |
|---|---|
| walks and postures | the program that also walks: leave the app's mode, switch the gamepad off |
| single leg servos | the walk: `gait` 0 on `/controller/traveling` |
| the control board directly | [all of the robot's programs](../software/operations.md#stop-the-robots-programs), and `button_scan.service` on the computer |

In the first two cases you lose nothing else. In the third all topics are gone meanwhile, and so are the two buttons of the expansion
board. That case also has a rule for opening the port:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

**Handing back moves the robot.** When its programs start again, they play the stored pose `init`: every leg moves to the standing pose
and the arm to its rest pose within one second, from wherever they are. So bring the robot near that pose or rest it on a support
before you [start the programs again](../software/operations.md#start-the-robots-programs-again). If you only moved single leg servos,
`gait` -2 brings the legs back in the time that you give (not tried on the robot).

How this is known: the ten publishers are measured (`evidence/2026-12-29-computer-and-container/ros-graph.json`). The start pose is Hiwonder's code (`bringup.launch.py`) and the robot's own motion
file, which was read.

## Stopping, layer by layer

Taking control includes being able to stop. **No single call stops everything,** and nothing on the robot is an emergency stop. The last
resort is the power switch, and then the robot drops. The switch is large and easy to reach on the examined robot, while button `K1` sits [out of reach inside the chassis](../hardware/display-and-controls.md#buttons-and-switches) (both reported by its owner):

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

So know the stop of your own command before you send it. The last column tells what the robot does if your program ends or loses its
connection first:

| What moves the robot | How to stop it | If your program is gone |
|---|---|---|
| A counted walk | It ends by itself; to end it early see [stop the robot](walking.md#stop-the-robot) | the walk is finished, then the robot stands |
| A velocity, or a walk with 0 steps | End the sender, then [stop the robot](walking.md#stop-the-robot). A velocity of zero does not stop it | **the robot walks on** |
| A mode of the maker's programs | The mode's own service that leaves it; see [maker applications](maker-applications.md#start-and-leave-a-mode) | **it walks on**, unless you use the mode's `heartbeat`, a call repeated every 2 seconds that tells it you are still there |
| A stored motion | `/controller/run_actionset` with the name `stop`; legs and arm then jump to the start pose within 0.2 s | it is played to its end |
| A position command to servos | [`stop` for each servo](servo-control.md#move-joints-to-a-position), or a new position | the move is finished |
| A call or bytes to the control board | `bus_servo_stop([id, ...])` | the move is finished |

Only the second and third rows can leave the robot walking without end when you are gone. In every case the servos hold their position
once the motion has ended, and none goes limp.

How this is known: Hiwonder's code and Hiwonder's firmware file. That a counted walk ends by itself was seen on the robot; nothing else in
the table was tried.

## Reference

The first table takes the path of a command apart. Use it to find the place where a command got lost or was changed: each row gives the
topic or link between two programs, and what is done on arrival.

| From | To | Carried by | What is done on arrival |
|---|---|---|---|
| your program | `/controller` | `/controller/traveling`, `/controller/cmd_vel` | Works out the positions of the 18 leg servos, step by step |
| `/controller`, or your program | `/controller_manager` | `/servo_controller` | Converts angles to servo counts, leaves out servo IDs it does not know, limits positions to 0 to 1000 and the move time to 0.02 to 30 s |
| `/controller_manager` | `/ros_robot_controller` | `/ros_robot_controller/bus_servo/set_position` | Passes the positions on without a check of its own |
| `/ros_robot_controller` | control board | [serial link](control-board-serial-protocol.md) | Drops a packet with a wrong checksum, without an answer; lowers a position above 1000 to 1000 |
| control board | servos | [servo bus](servo-bus-protocol.md) | One packet for each servo, one after the other: about 24 ms for all 24. Each servo keeps to the limits stored in it |

The 24 ms come from the measured [1.00 ms for each servo](control-board-serial-protocol.md#timing). The sources of the other cells are under
[how a command reaches the servos](#how-a-command-reaches-the-servos).

The two folded lists name the topics and nodes recorded so far that can set a joint in motion. In the first, "other publishers" are the robot's own nodes that can
send on the same topic, and the hazards are ids, printed in full on [hazards](../overview/hazards.md).

<details>
<summary>Topics that can move the robot when a message arrives: 16 rows, with notes on each</summary>

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,node,other_publishers,ends_by_itself,hazards,page,known_by where=moves_robot:yes sort=name -->
| Topic | Node | Other publishers | Ends by itself | Hazards | Page | Known by |
|---|---|---|---|---|---|---|
| /controller/cmd_vel | /controller | /controller_client; /hand_gesture; /intelligent_kick; /lidar_app; /line_following (measured) | no | velocity-command-never-ends | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/pose_transform_euler | /controller | /controller_client (measured) | yes | does not apply | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/run_actionset | /controller | /controller_client (measured) | yes | stored-motion-stop-jumps; stored-motion-of-another-robot | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/set_leg_absolute | /controller | /controller_client (measured) | yes | does not apply | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/set_leg_relatively | /controller | /controller_client (measured) | yes | does not apply | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/set_pose_euler | /controller | /controller_client (measured) | yes | body-height-is-absolute | [api/walking.md](walking.md) | Hiwonder's code |
| /controller/traveling | /controller | /controller_client | depends (Hiwonder's code) | zero-steps-means-forever; gait-3-can-tip | [api/walking.md](walking.md) | measured |
| /goal_pose | /bt_navigator | does not apply | depends | velocity-command-never-ends | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Hiwonder's code |
| /hand_trajectory/gesture | /hand_trajectory | does not apply | yes | does not apply | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /hand_trajectory/points | /hand_trajectory | does not apply | yes | velocity-command-never-ends | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /perform_actions/actions | /perform_actions | /controller (measured) | yes | does not apply | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_position | /ros_robot_controller | /servo_manager (measured) | yes | servo-message-out-of-range | [api/servo-control.md](servo-control.md) | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | /ros_robot_controller | does not apply | yes | servos-go-limp; enable-torque-releases-servo; servo-id-write-reaches-all; servo-message-out-of-range | [api/servo-control.md](servo-control.md) | Hiwonder's code |
| /ros_robot_controller/joy | /ros_robot_controller | does not apply | no | velocity-command-never-ends; gamepad-moves-robot | [api/using-display-and-controls.md](using-display-and-controls.md) | Hiwonder's code |
| /servo_controller | /controller_manager | /controller; /hand_gesture; /init_pose; /intelligent_kick; /joint_control; /joystick_control; /lidar_app; /line_following; /perform_actions; /self_balancing; /step_controller (measured) | yes | does not apply | [api/servo-control.md](servo-control.md) | Hiwonder's code |
| /step_controller/cmd_param | /step_controller | /joystick_control (measured) | yes | does not apply | [api/walking.md](walking.md) | Hiwonder's code |

- **/controller/cmd_vel:** A velocity of zero is a command like any other and does not stop the legs: by the code the feet go on being lifted in place, and a zero sent to a standing robot starts this. The maker's manual says the same of the gamepad, whose sticks send zero when they are let go: the robot goes on stepping in place. To stop, publish a `Traveling` message with `gait` 0 (ends the step, then stands) or -2 (standard stance at once). Unless changed through /step_controller/cmd_param or a `Traveling` message with `gait` 11 to 13, velocity walking uses the tripod gait, a step height of 20 mm and 1.0 s for a step.
- **/controller/pose_transform_euler:** The node adds up what it was asked and leaves out any part that would pass a limit: 40 mm up or down, 0.2 rad of roll or pitch, 0.4 rad of yaw. The limits for shifts ahead and to the side are 0.60 and 0.14 in the same millimeters, so in effect such shifts are refused. A `Traveling` message with `gait` -2 sets the sums back to zero. After a refusal the node counts the body as being at the limit although it did not move there, so later changes the other way can go past the limit on that side.
- **/controller/run_actionset:** Any name but stop is ignored while another stored motion runs. The name stop ends that motion after its present step and 0.5 s later sends all servos to the stored pose init_pose in 0.2 s, a fast jump of legs and arm; it does so also when nothing was running. If the present step lasts longer than that half second, by the code init_pose is left out and /action_complete stays false, so later motions are ignored until stop is sent once more. dance_1 and dance_2 also walk. The names dance_1, dance_2 and dance_3 are handed to /perform_actions; any other name is a file with the ending .d6a in the maker's folder ActionGroups.
- **/controller/set_leg_absolute:** The node does not remember the new foot position: the next walk or body command starts from the stance before it. Nothing checks whether the robot still stands safely. By the code a leg number outside 1 to 6, or a point the leg cannot reach, raises an error that nothing catches and that ends /controller: the robot then stands but no longer answers walking or body commands. Not tried.
- **/controller/set_leg_relatively:** The distance counts from the stance that the node remembers, not from where an earlier single leg command left the foot, so repeating the message does not move the foot further. By the code a leg number outside 1 to 6, or a point the leg cannot reach, raises an error that nothing catches and that ends /controller: the robot then stands but no longer answers walking or body commands. Not tried.
- **/controller/set_pose_euler:** The values are absolute and are not limited by the node.
- **/controller/traveling:** The message was used for every walk and turn of 2026-12-28.
- **/goal_pose:** At the goal Nav2 sends a velocity of zero, which by the maker's code leaves the legs stepping on the spot. Send a Traveling message with gait 0 afterwards.
- **/hand_trajectory/gesture:** Messages come only after the services enter and start of /hand_trajectory were called. Once the mode hand_gesture has been entered, and also after it was left again, the eleventh message in a row with the same word starts a stored motion (sooner if the mode was entered more than once): leaving the mode does not end its listening. The public version of the code says yes where the robot says two.
- **/hand_trajectory/points:** Messages come only after the services enter and start of /hand_trajectory were called. While the mode hand_gesture is entered and set running, a path of 5 points or more sent here makes the robot walk in its direction for a time that grows with the number of points, 1 s for 3 points. By the code a second path that arrives during such a walk ends the timer but not the walk: the robot walks on until it is told to stop.
- **/perform_actions/actions:** /controller sends it; publish on /controller/run_actionset instead, which ignores a new motion while another one runs.
- **/ros_robot_controller/bus_servo/set_position:** Use /servo_controller instead: it limits the values, and the joint states then show the command. A move time above 65.5 s is cut to its last 16 bits of milliseconds here. A servo number above 255 raises an error that ends the node.
- **/ros_robot_controller/bus_servo/set_state:** Of the maker's programs that run, none publishes on it. By the code a list with fewer numbers than its field needs, a servo number above 255 or an offset outside -128 to 127 raises an error that ends the node, and with it all servo control.
- **/ros_robot_controller/joy:** Published all the time, about 21 times a second, with all values 0 while no gamepad was in use; the receiver was plugged in. The board sends about 20 reports a second to the computer, and by its code the node passes on all of them, because its rounds of 22 to 28 ms are shorter than the time between two reports. Reading it is harmless; a message that you publish on it is taken for the gamepad by /joystick_control and can make the robot walk. The board passes the gamepad's state on and does not act on it itself.
- **/servo_controller:** All motion of legs and arm goes through this topic, except the three actions.
- **/step_controller/cmd_param:** A walk under way ends when the stance is taken. All four nodes of this name listen; by the code only those inside /controller and /perform_actions act on it, because the other two programs never let theirs run. By the code an unknown stance name raises an error that nothing catches and ends /controller and /perform_actions; not tried.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Nodes that can move the robot, those started by hand included: about 70 rows</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,starts_at_boot,started_by,purpose,known_by where=moves_robot:yes sort=name -->
| Node | Runs after a normal start | Started by | Purpose | Known by |
|---|---|---|---|---|
| /apriltag_position | no | example/apriltag_position.launch.py | Puts the arm in a pose and shows where a printed tag is. | Hiwonder's code |
| /automatic_pick | no | example/intelligent_pick.launch.py | Walks to a red block, picks it up and puts it down on a blue patch; a tag number chooses the place. | Hiwonder's code |
| /automatic_pick | no | example/automatic_pick.launch.py | Finds an object, walks to it, picks it up and puts it down again. | Hiwonder's code |
| /automatic_pick | no | large_models_examples/automatic_pick.launch.py | Picks up and places an object that a language model has pointed out. | Hiwonder's code |
| /automatic_transport | no | large_models_examples/automatic_transport.launch.py | Walks to an object that a language model has pointed out, picks it up and places it. | Hiwonder's code |
| /behavior_server | no | navigation/navigation_base.launch.py | Turns on the spot, walks back or waits when the robot is stuck; sends velocities to the walking program. | Hiwonder's code |
| /body_circle | no | example/body_circle.launch.py | Moves the body in a circle over standing feet. | Hiwonder's code |
| /body_ik | no | example/body_ik.launch.py | Sends the foot of leg 2 in and out three times, then ends. | Hiwonder's code |
| /body_wave | no | example/body_wave.launch.py | Tilts the body round in a wave. | Hiwonder's code |
| /broken_line_walk | no | example/broken_line_walk.launch.py | Walks a zigzag line without end, until the program is stopped with Ctrl-C. | Hiwonder's code |
| /bt_navigator | no | navigation/navigation_base.launch.py | Takes a goal and runs planner, follower and recovery in the order of a behavior tree until it is reached or given up. | Hiwonder's code |
| /color_position | no | example/color_position.launch.py | Puts the arm in a pose and shows where a colored block is. | Hiwonder's code |
| /color_recognition | no | example/color_recognition_node.launch.py | Moves an arm joint back and forth in answer to a recognized color. | Hiwonder's code |
| /color_track | no | example/color_track_node.launch.py | Moves the arm so that an object of a chosen color stays in the middle of the picture. | Hiwonder's code |
| /controller | yes (measured) | controller/move_controller.launch.py | Turns walking, velocity, body pose, single leg and stored motion commands into positions of the 18 leg servos. | Hiwonder's code |
| /controller_client | yes (measured) | app/start_app.launch.py; app/lidar_node.launch.py; app/line_following_node.launch.py; app/hand_gesture.launch.py; app/intelligent_kick_node.launch.py; peripherals/joystick_control.launch.py | Helper inside the maker's applications that sends commands to /controller. | Hiwonder's code |
| /controller_manager | yes (measured) | servo_controller/servo_controller.launch.py | Receives joint and servo positions, converts angles to servo counts, limits them and hands them to /servo_manager; publishes the commanded positions as joint states and offers the three trajectory actions. | Hiwonder's code |
| /controller_server | no | navigation/navigation_base.launch.py | Follows the planned path: sends velocities to the walking program. Holds the local map. | Hiwonder's code |
| /cross_bridge | no | example/cross_bridge.launch.py | Walks along a narrow bridge, steering by the depth picture. | Hiwonder's code |
| /diagonally | no | example/diagonally.launch.py | Walks in a direction given as a parameter, 45 degrees unless changed. | Hiwonder's code |
| /face_tracking | no | example/face_track.launch.py | Moves the arm so that a face stays in the middle of the picture. | Hiwonder's code |
| /forward_and_rorate | no | example/forward_and_rorate.launch.py | Walks ahead, then turns, then stops. | Hiwonder's code |
| /garbage_classification | no | example/garbage_classification.launch.py | Recognizes waste items with a trained model, picks each up and puts it at the place for its kind. | Hiwonder's code |
| /hand_gesture | yes (measured) | app/hand_gesture.launch.py | Phone app mode in which hand signs start stored motions and a hand movement makes the robot walk that way. | Hiwonder's code |
| /hand_gesture | no | example/hand_gesture.launch.py | Runs a stored motion for each recognized hand sign. | Hiwonder's code |
| /hand_trajectory | yes (measured) | app/hand_gesture.launch.py | Recognizes hand signs and follows a hand in the camera pictures, for /hand_gesture. | Hiwonder's code |
| /height_adjustment | no | example/height_adjustment.launch.py | Walks while raising and lowering the body. | Hiwonder's code |
| /init_pose | yes (measured) | controller/init_pose.launch.py | Moves the robot into its start pose with the stored motion named init, once, then only answers that it is ready. | Hiwonder's code |
| /intelligent_kick | yes (measured) | app/intelligent_kick_node.launch.py | Phone app mode in which the robot looks for a ball of a chosen color, walks to it and kicks it. | Hiwonder's code |
| /joint_control | yes (measured) | controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | Helper of each /step_controller that converts leg angles to servo counts and publishes them. | Hiwonder's code |
| /joystick_control | yes (measured) | peripherals/joystick_control.launch.py | Turns the sticks and buttons of the gamepad into walking, body pose and arm commands. | Hiwonder's code |
| /kcf_track | no | example/kcf.launch.py | Turns the robot after an object that the user marks in the picture; it never walks ahead. | Hiwonder's code |
| /left_and_right | no | example/left_and_right.launch.py | Walks sideways to the left, then to the right. | Hiwonder's code |
| /lidar_app | yes (measured) | app/lidar_node.launch.py | Phone app modes that use the lidar: avoid obstacles, follow the nearest thing, or turn toward it (guard). | Hiwonder's code |
| /line_following | yes (measured) | app/line_following_node.launch.py; large_models_examples/llm_control_progress.launch.py | Phone app mode in which the robot walks along a line of a chosen color seen by the camera. | Hiwonder's code |
| /llm_color_track | no | large_models_examples/llm_color_track.launch.py | Starts color tracking from a spoken command. | Hiwonder's code |
| /llm_control_move | no | large_models_examples/llm_agent_progress.launch.py | Lets a language model choose among the robot's abilities: walking, navigation, line following, picking up. | Hiwonder's code |
| /llm_control_move | no | large_models_examples/llm_control_move.launch.py | Walks as a language model understood a spoken command. | Hiwonder's code |
| /llm_line_following | no | large_models_examples/llm_visual_patrol.launch.py | Starts line following from a spoken command. | Hiwonder's code |
| /navigation_controller | no | large_models_examples/vllm_navigation.launch.py; large_models_examples/transport_dietitianl.launch.py; large_models_examples/llm_control_progress.launch.py; large_models_examples/navigation_transport.launch.py | Sends the robot to a place on the map and says when it has arrived. | Hiwonder's code |
| /navigation_transport | no | example/intelligent_transport.launch.py | Sends the robot to a place on the map and has the object picked up or placed there. | Hiwonder's code |
| /navigation_transport | no | example/navigation_transport.launch.py | Sends the robot to a place on the map and has the object picked up or placed there. | Hiwonder's code |
| /object_classification | no | example/object_classification.launch.py | Sorts objects by shape and color with the arm. | Hiwonder's code |
| /object_classification | no | example/object_volume_measurement.launch.py | Puts the arm in a pose and measures the volume of objects in the depth picture. | Hiwonder's code |
| /object_tracking | no | app/object_tracking_node.launch.py | Walks after an object of a chosen color. | Hiwonder's code |
| /object_tracking | no | example/apriltag_track.launch.py | Walks after a printed tag. | Hiwonder's code |
| /perform_actions | yes (measured) | app/start_app.launch.py | Runs the three dances (dance_1, dance_2, dance_3) on request. | Hiwonder's code |
| /pose_control_node | no | example/pose_control.launch.py | Moves the front legs after the arms of a person seen by the camera. | Hiwonder's code |
| /posture_adjustment | no | example/posture_adjustment.launch.py | Tilts and shifts the body over standing feet. | Hiwonder's code |
| /prevent_falling | no | example/prevent_falling.launch.py | Walks ahead and turns where the depth picture shows that the floor ends. | Hiwonder's code |
| /ripple_gait | no | example/ripple_gait.launch.py | Walks ahead with the ripple gait, then stops. | Hiwonder's code |
| /ros_robot_controller | yes (measured) | ros_robot_controller/ros_robot_controller.launch.py | Talks to the control board: passes servo, buzzer, light and display commands on, and publishes what the board reports (battery, motion sensor, buttons, gamepad). | Hiwonder's code |
| /rosbridge_websocket | yes | rosbridge_server/rosbridge_websocket_launch.xml | Bridge that lets web pages and programs without ROS 2 use topics and services. | measured |
| /self_balancing | yes (measured) | app/self_balancing_node.launch.py | Phone app mode that tilts the body against the tilt measured by the motion sensor. | Hiwonder's code |
| /servo_manager | yes (measured) | servo_controller/servo_controller.launch.py | Limits each position to 0 to 1000 and each move time to 0.02 to 30 s, remembers what was sent, and passes it to /ros_robot_controller. | Hiwonder's code |
| /speed_control | no | example/speed_control.launch.py | Walks ahead with the step length and step time given as parameters. | Hiwonder's code |
| /square_walk | no | example/square_walk.launch.py | Walks along a square without turning. | Hiwonder's code |
| /startup | yes | bringup/bringup.launch.py | Waits 100 seconds, beeps once, writes two lines on the display and ends; if a voice device is plugged in, it also starts the voice control for walking. | Hiwonder's code |
| /step_controller | yes (measured) | controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | Worker inside other programs that calculates each step and body pose and sends the leg servo positions; the one inside /controller does the walking. | Hiwonder's code |
| /teleop_key_control | no | peripherals/teleop_key_control.launch.py | Walks the robot from the keyboard: w and s forward and back, a and d turn. | Hiwonder's code |
| /track_and_grab | no | example/track_and_grab.launch.py | Takes an object of a chosen color out of the air in front of the robot and puts it aside. | Hiwonder's code |
| /tripod_gait | no | example/tripod_gait.launch.py | Walks ahead with the tripod gait, then stops. | Hiwonder's code |
| /vllm_navigation | no | large_models_examples/vllm_navigation.launch.py | Walks to places on the map that a language model picked from a spoken command. | Hiwonder's code |
| /vllm_navigation | no | large_models_examples/vllm_navigation_transport.launch.py | Fetches and carries objects as a language model understood a spoken command. | Hiwonder's code |
| /vllm_track | no | large_models_examples/vllm_track.launch.py | Walks after an object that a language model found in the picture. | Hiwonder's code |
| /vllm_transport_dietitianl | no | large_models_examples/vllm_transport_dietitianl.launch.py | Has an object fetched and placed as a language model understood a spoken command. | Hiwonder's code |
| /vllm_with_camera | no | large_models_examples/vllm_with_camera.launch.py | Puts the arm in a pose and lets a language model describe what the camera sees. | Hiwonder's code |
| /voice_control_move | no | xf_mic_asr_offline/voice_control_move.launch.py; xf_mic_asr_offline/startup_test.launch.py | Walks and moves as spoken words say. | Hiwonder's code |
| /waypoint_follower | no | navigation/navigation_base.launch.py | Sends the robot to several goals one after another. | Hiwonder's code |

- **/automatic_pick:** Three programs of the maker use this node name.
- **/body_ik:** On the robot's copy each command to go out is followed at once by the next one to go in; only the last has time to run (read in the code; the public copy waits 2.5 s between them).
- **/controller_client:** One each inside the programs perform_actions, lidar_controller, line_following, hand_gesture, intelligent_kick and joystick_control; the field above names one of them. The program object_tracking holds one too when it is started.
- **/controller_manager:** Runs in the same process as /servo_manager.
- **/forward_and_rorate, /vllm_transport_dietitianl:** The maker spells the name this way.
- **/hand_gesture:** Not the phone app program of the same name, which runs after a normal start.
- **/intelligent_kick:** It listens to the camera and publishes its result picture from the start, before anybody enters the mode (measured).
- **/joint_control:** One for each /step_controller, inside the same four programs: move_controller, perform_actions, intelligent_kick and self_balancing. The field for the program names only the first; the code is in the package kinematics.
- **/joystick_control:** It starts in the body mode, in which sticks and buttons walk the robot and tilt the body; SELECT held and then START switches to the arm mode, in which the buttons move the arm and the sticks still walk. After a stick is let go the robot goes on stepping in place until START is pressed. Read from the code and the maker's manual; not tried.
- **/line_following:** llm_control_progress.launch.py starts it unless its argument function is navigation.
- **/llm_control_move:** The program llm_control_move uses the same node name.
- **/llm_control_move:** The program llm_control uses the same node name.
- **/navigation_transport:** Two programs of the maker use this node name.
- **/object_classification:** The example object_volume_measurement uses the same node name.
- **/object_classification:** The example object_classification uses the same node name.
- **/object_tracking:** The example apriltag_track uses the same node name.
- **/object_tracking:** The program object_tracking of the package app uses the same node name.
- **/rosbridge_websocket:** It moves nothing by itself; the robot moves when a program that uses the bridge sends a motion command.
- **/servo_manager:** Runs in the same process as /controller_manager; it is a client of the service that reads servos, but by the code nothing makes it ask. The program never handles requests to this node, so asking it for a parameter gets no answer.
- **/startup:** It had ended when the nodes were read on 2026-12-29. The public version of the file waits 50 seconds.
- **/step_controller:** One each inside the programs move_controller, perform_actions, intelligent_kick and self_balancing; the field for the program names only the first. Each keeps its own idea of the stance, so one does not know what another has commanded.
- **/teleop_key_control:** Started without its launch file the node is named /teleop_control.
- **/vllm_navigation:** The program vllm_navigation_transport uses the same node name.
- **/vllm_navigation:** The program vllm_navigation uses the same node name.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [ROS 2 basics](ros2-basics.md) for the shell in which you type the commands of the first two layers, or, if you know ROS 2,
[walking](walking.md) for the counted walk and the stop command.

## Open questions

How long a command takes to start a motion is known only for the serial port, and how long a stop takes for no layer. Also, no two sources have been watched at once. Until
that is tested, rely on counted walks and free space, not on a stop that arrives in time.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **What each layer does and checks:** for both ROS 2 layers, measure the time from sending a command to the first motion. For the serial port it has been measured.
- TODO(robot-on): **When two sources command at once:** test on a stand, with the legs clear of the ground, the arm free and a hand at the power switch, each pair that the code does not settle. Use a counted walk of a few steps as the first source, and stop at once if legs touch each other. Leave out a stored motion during a walk, because both pull at all legs.
- TODO(robot-on): **Stopping, layer by layer:** measure for each layer the time from the stop command to standstill.
- TODO(robot-on): **Taking control and giving it back:** on a stand, start the robot's programs with the legs in another pose, and see how fast the robot moves to its start pose.
- TODO(robot-on): **Everything that can command motion:** on a stand, end the node `/controller` during a counted walk, and see where the legs stay.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>53 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/controller/controller/move_controller.py, line 68
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, line 70
  - src/driver/controller/controller/move_controller.py, function cmd_vel_callback
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/move.py, function CmdVelGenerator
  - src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/step_controller.py, function transform_absolutely
  - src/driver/controller/controller/move_controller.py, function set_leg_absolute_callback
  - src/driver/controller/controller/step_controller.py, function set_leg_position
  - src/driver/kinematics/kinematics/kinematics.so, texts Invalid leg index and Unreachable position
  - src/driver/controller/controller/move_controller.py, function set_leg_relatively_callback
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/servo_controller/servo_controller/action_group_controller.py, class ActionGroupController
  - src/driver/controller/controller/step_controller.py, function cmd_param_callback
  - src/driver/servo_controller/servo_controller/controller_manager.py, function servo_controller_callback
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad
  - src/navigation/launch/include/navigation_base.launch.py
  - src/driver/servo_controller/servo_controller/controller_manager.py, class ControllerManager
  - src/driver/servo_controller/servo_controller/servo_controller.py, class ServoManager
  - src/driver/controller/controller/move_controller.py, class MoveController
  - src/driver/controller/controller/step_controller.py, class StepController
  - src/driver/kinematics/kinematics/x_joint_control.py, class JointControl
  - src/driver/controller/controller/controller_client.py, class ControllerClient
  - src/driver/controller/controller/init_pose.py, class InitPose
  - src/bringup/launch/bringup.launch.py, action_name of init_pose_launch
  - src/large_models_examples/large_models_examples/function_calling/llm_control_progress.launch.py, function launch_setup
  - src/bringup/launch/bringup.launch.py, startup_check_node
  - src/bringup/launch/bringup.launch.py, rosbridge_websocket_launch
  - src/example/example/body_control/include/height_adjustment.py
  - src/example/example/body_control/include/posture_adjustment.py
  - src/example/example/body_control/include/square_walk.py
  - src/example/example/color_track/color_track_node.py
  - src/example/example/intelligent_transport/intelligent_pick.py
  - src/example/example/intelligent_transport/intelligent_transport.py
  - src/example/example/navigation_transport/navigation_transport.py
  - src/example/example/mediapipe_example/include/face_track.py
  - src/example/example/mediapipe_example/include/pose_control.py
  - src/example/example/opencv_example/include/apriltag_position.py
  - src/example/example/opencv_example/include/apriltag_track.py
  - src/example/example/opencv_example/include/color_recognition_node.py
  - src/large_models_examples/large_models_examples/navigation_controller.py
  - src/large_models_examples/large_models_examples/vllm_with_camera.py

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): page 57
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
- [Servo debugging board manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf) ([details](../overview/references.md#maker-servo-debug-board-manual))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
