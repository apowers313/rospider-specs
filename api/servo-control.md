<!--
title: Servo control
description: "How to command and read servos through the maker's ROS 2 interface -- which topic to use, position commands, what is safe to ask a servo, holding force, servo settings and reported states."
part: api
status: draft
order: 4
group: Use the robot
-->
# Servo control

The servo interface moves any of the robot's 24 servos, and with it one joint of a leg, the arm or the gripper, to a position in a time that you
choose. It can also halt a servo, let it go limp and change the settings stored in it. Walking, stored motions and the gamepad all move the joints
through the same entry, so your program is one sender among several. The interface sits between [walking](walking.md), which works out whole steps for
you, and the control board, which speaks to the servos. Remember one consequence: no program tells you whether a joint arrived. The joint positions that
the robot publishes repeat the command, and asking a servo itself needs care.

This page rests on the maker's code, its published firmware file for the control board and its servo documents. Topic names and rates were read on the
examined robot, but none of the commands below was run there. Read first: [ROS 2 basics](ros2-basics.md), which explains topics, services and nodes and
[how to get a shell in the container](ros2-basics.md#get-a-shell), where the commands of this page are typed.

<!-- BEGIN GENERATED hazards page=api/servo-control.md severity=critical form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](#ask-a-servo-where-it-really-is))
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](#holding-force))
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](#holding-force))
<!-- END GENERATED -->

The drawing shows the way of a command from top to bottom, and with dotted arrows what your program can read. The joint states, which are the published
positions of all joints, leave the path before any servo is reached. Only the reply to a request comes from a servo itself.

```mermaid
flowchart TB
  you(["Your program"])
  others["Walking program, gamepad,<br/>stored motions"]
  driver["Board driver<br/>/ros_robot_controller"]
  manager["Servo program<br/>/controller_manager"]
  board["Control board"]
  servos["24 servos"]
  reply(["Reply:<br/>what a servo says"])
  states(["Joint states:<br/>what was commanded"])
  you -- "stop, holding force,<br/>settings, requests" --> driver
  you -- "/servo_controller:<br/>positions" --> manager
  others -- "positions" --> manager
  manager -- "counts" --> driver
  manager -.-> states
  driver -- "serial link" --> board
  driver -.-> reply
  board -- "servo bus" --> servos
```

## How a position command reaches a joint

Follow one command: the gripper, servo 24, to its middle in one second. Your program publishes a message on `/servo_controller`, a topic, which is
a named channel for messages. The message holds the time, the unit, and the servo's number with the position 500. Positions are counted in servo counts,
0 to 1000 over 240 degrees, so 500 is the middle.

The servo program (`/controller_manager`) receives the message. It turns angles into counts if you sent angles, leaves out servo numbers that it does not
know, and limits position and time. It notes 500 as the position of servo 24 and hands the command to the board driver (`/ros_robot_controller`). The
driver writes it to the serial link without a check of its own.

The control board sends one short packet for each servo over the servo bus, the line that all servos share. Servo 24 hears its number, turns, and holds
the new position. It sends no answer. Meanwhile the servo program publishes its notes about 46 times a second as the joint states.

This has three consequences:

- **A blocked joint seems to arrive, and at once.** The states change when the command is sent, not when the servo moves.
- **The newest command wins.** The servo program does not keep two senders apart, so stop a walk before you command a leg servo
  ([when two sources command at once](control-layers.md#when-two-sources-command-at-once)).
- **The servos of one message do not start together.** The packets go out one after the other, which takes about 24 ms for all 24.

How this is known: Hiwonder's code (`controller_manager.py`, `servo_controller.py`, `ros_robot_controller_node.py`); the rate is measured; the 24 ms are
worked out from the measured [1.00 ms for each servo](control-board-serial-protocol.md#timing). The two programs are described step by step on
[servo program](../rebuild/servo-program.md) and [board driver program](../rebuild/board-driver-program.md).

## Which interface to use

The topic `/servo_controller`, where that command entered, is enough for most programs. The others serve the cases in which you want to know or change
something in the servo itself. Two of them are not topics: a service answers a request with a reply, and an action carries out a longer job. Find your
task on the left.

| You want to | Use |
|---|---|
| Move one joint, or several together | topic [`/servo_controller`](#move-joints-to-a-position) |
| Move all leg joints through a list of points in time | action [`/leg_controller/follow_joint_trajectory`](ros2-services.md#actions) |
| Know what was commanded last | the [joint states](#read-what-was-commanded) |
| Read where a servo really is | the [control board library](python-libraries.md#control-board-library) with the robot's programs stopped, or, with care, service [`/ros_robot_controller/bus_servo/get_state`](#ask-a-servo-where-it-really-is) |
| Read the supply voltage | the [battery report](sensor-interfaces.md#battery) |
| Halt a servo's move | topic `/ros_robot_controller/bus_servo/set_state` with [`stop`](#move-joints-to-a-position) |
| Release or switch on the holding force | the same topic with `enable_torque`, whose values work the wrong way round: read [holding force](#holding-force) first |
| Change what a servo stores | the same topic: read [settings that a servo keeps](#settings-that-a-servo-keeps) first |
| Know which servo is which joint | the [servo map](../hardware/servos.md#servo-map) |

The arm has a page of its own, [manipulator](manipulator.md), with the positions that matter for each of its joints.

## Move joints to a position

The first row of that table is the command that you will use most. The robot's programs must be running. A program of yours should wait until the service
`/controller_manager/init_finish` exists, because it appears when the servo program is ready. The maker's programs do the same. End any walk before you
move a leg servo, because the walk goes on commanding it. Put the body on a stand with the feet clear as well, because a single leg that moves under a standing robot can tip it or
overload its neighbors.

The example moves the gripper to its middle in one second, so keep fingers out of it (not tried on the robot):

```sh
ros2 topic pub --once /servo_controller servo_controller_msgs/msg/ServosPosition "{duration: 1.0, position_unit: 'pulse', position: [{id: 24, position: 500.0}]}"
```

Look at the joint to see whether it worked, because the published states change even if the servo did not get there. After a normal start the gripper
already stands at 500, so choose another number to see it move. Go clearly more than 3 counts away, because another team found that to be about the
[smallest step that moves a servo](../rebuild/servo-behavior-and-adapter.md#figures-for-a-simulation). Do not expect it to stop on the exact count either: on the examined robot joints without
load came to rest [up to 5 counts away](../hardware/servos-at-work.md#how-closely-a-joint-follows-its-target) after a single move, and servo 21 in the arm
[up to 10](manipulator.md#how-closely-the-arm-reaches-a-position).

The message has one time and one unit for all servos, and a list `position` that holds one `id` and one `position` for each servo. The
servo program keeps the time between 0.02 and 30 s:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/servo_controller notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| duration | s | 0.02 to 30; shorter or longer times are set to these | Time for the move, the same for all servos of the message. |
| position_unit | does not apply | pulse, rad or deg; with any other text the message is ignored | Unit of the positions. |
| position.id | does not apply | 1 to 24; other numbers are left out | Servo number. |
| position.position | servo counts, rad or deg, as position_unit says | 0 to 1000 counts; values beyond are cut to it. As an angle, 0 is count 500 and the range about 2.09 rad (120 degrees) either way. | Where the servo goes. |
<!-- END GENERATED -->

The row to get right is `position_unit`: `pulse` means servo counts, `rad` radians and `deg` degrees. With any other text nothing moves and no error
appears. A fraction of a count is cut off, not rounded. Which way a positive angle turns [differs from joint to joint](../hardware/servos.md#which-way-a-joint-moves-and-where-it-stands).

**The range says what a servo can do, not what is safe on the robot.** Nothing compares the joint with the body, the other legs or the floor, and a joint
is driven against them if you ask for it. So approach a new position in small steps.

The move ends by itself after `duration`. To halt it earlier, ask the control board to stop the servo, which then holds where it is. This is the command
for servo 24 (not tried on the robot):

```sh
ros2 topic pub --once /ros_robot_controller/bus_servo/set_state ros_robot_controller_msgs/msg/SetBusServoState "{state: [{present_id: [1, 24], stop: [1]}]}"
```

In this message every field is a list, and a 1 in front means "use this field". So `present_id: [1, 24]` names servo 24, and `stop: [1]` stops it.

The stop goes past the servo program, so the published states do not learn of it. They go on showing the target of the move.

How this is known: the 5 and the 10 counts measured on 2026-12-30 and 2026-12-31 with [another program than the maker's](../overview/as-examined.md#readings-under-another-system); Hiwonder's code (`controller_manager.py`, function `servo_controller_callback`; `servo_controller.py`, function `set_position`;
`ros_robot_controller_node.py`). That a stopped servo holds where it is comes from the maker's
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4, command 12. The position 500 after a start is measured, as the
position commanded.

## Read what was commanded

After a command you can listen to what the servo program noted. Three topics carry it. They answer "what was this joint told last?", so use them to start
a motion from the present command, not to check that a joint arrived:

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,node,rate_hz,meaning where=page:api/servo-control.md,value_source:last-command notes=no -->
| Topic | Node | Rate (Hz) | Meaning |
|---|---|---|---|
| /controller_manager/joint_states | /controller_manager | 45.9 (measured) | The last commanded angle of each of the 24 joints, in radians. |
| /controller_manager/servo_states | /controller_manager | 45.8 (measured) | The last commanded position of each of the 24 servos, in servo counts. |
| /joint_states | /joint_state_publisher | 21.4 (measured) | The same angles as /controller_manager/joint_states, with further joints of the robot model added. |
<!-- END GENERATED -->

Take `/controller_manager/servo_states` if you work in counts, and one of the other two if you work in angles. Before the first command every servo is
reported at 500. The fields for speed, effort, goal, error and voltage exist in the messages but are never filled in.

One joint is reported wrongly: the angle of the right middle hip, servo 12, most likely has the
[wrong sign](#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign).

How this is known: Hiwonder's code (`controller_manager.py`, function `publish_joint_states`); rates and empty fields are measured.

## Ask a servo where it really is

The published states cannot tell you whether a joint arrived, but the servo can, because it measures its own position. There are two ways to ask it.

The safer way goes through the control board with the [robot's programs stopped](../software/operations.md#stop-the-robots-programs), by the calls of the
[control board library](python-libraries.md#control-board-library). In that state all 24 servos of the examined robot
[answered every kind of request](control-board-serial-protocol.md#reading-a-servo), voltage and holding force included.

While the programs run, the only way is the service `/ros_robot_controller/bus_servo/get_state`. The maker's code behind it has faults that can stop all
motion, so read this first:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver -->
- HAZARD: **Requests for servo state can end the program that drives every servo.** Do not call the service `/ros_robot_controller/pwm_servo/get_state` at all, and do not call `/ros_robot_controller/bus_servo/get_state` with `get_voltage` or `get_torque_state` set. Each of these raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. The robot's other programs run on, and nothing starts the node again. Read servos through the control board with the robot's programs stopped: support the body and the arm, stop the programs, then open the control board's port only with RTS and DTR off. If you must ask through ROS, ask `bus_servo/get_state` only for ID, position, offset, temperature and limits, one servo at a time: by the code even these can end the node (a position below 0, which a limp leg of the examined robot did report, does not fit the reply's unsigned field) or block it for good (it waits for each servo's reply without a time limit). For the supply voltage use the battery report. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again or switch the robot off and on; legs and arm then move to the start pose within one second. Read from the code; deliberately not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The request holds the servo's number and one switch for each value. The table says which switches you may set to 1:

| In the request | May you set it? |
|---|---|
| `get_position` | Only if you must, one servo at a time. A servo that stands below 0 ends the node too: the reply's field cannot hold a negative number. This can happen: a limp upper leg of the examined robot [stood at about -9](../hardware/servos.md#a-limp-joint-can-stand-outside-the-range) |
| `get_id`, `get_offset`, `get_temperature`, `get_position_limit`, `get_voltage_limit`, `get_max_temperature_limit` | Only if you must, one servo at a time |
| `get_voltage` | **Never** |
| `get_torque_state` | **Never** |

Before you ask, see to three things:

- The servos have battery power.
- The body and the arm rest on a support, because the way back from a fault moves all legs and the arm.
- Nobody has sent false on `/ros_robot_controller/enable_reception`, the topic that
  [switches reading from the control board](sensor-interfaces.md#topics-to-leave-alone) on and off. The request would then wait without end.

This request asks servo 24 for its position (not tried on the robot):

```sh
ros2 service call /ros_robot_controller/bus_servo/get_state ros_robot_controller_msgs/srv/GetBusServoState "{cmd: [{id: 24, get_position: 1}]}"
```

The reply should hold one entry in `state` with the position in counts. **`success` is always true,** so test the list instead: if the servo did not
answer, its list is empty. `cmd` can hold one entry for each of several servos, and the replies then stand in the same order. But keep to one servo in a
request, as the hazard says.

If the command never returns, the control board did not answer. The board driver is then blocked and passes on no servo commands either. If the driver has
ended, servo commands, battery, motion sensor and gamepad are gone. In both cases rest the body and the arm on a support, because the joints move at the
start, and [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

How this is known: Hiwonder's code (`ros_robot_controller_node.py`, function `get_bus_servo_state`); the answers with the programs stopped were measured on
2026-12-28. How long the service takes is not known. Asked straight over the serial port the control board
needs [2.1 ms for one servo and 53 ms for all 24](control-board-serial-protocol.md#timing); the service adds its own time to that.

## Holding force

A servo that has reached its position keeps pushing toward it. This holding force carries the robot, and without it the joint goes limp:

<!-- BEGIN GENERATED hazards id=servos-go-limp -->
- HAZARD: **Servos without power or holding force let the robot fall.** Do not switch the robot off, or tell a servo to release its holding force, while the robot stands unsupported or the arm is raised. Without power or holding force the joints go limp, so the body drops and the arm falls with the camera on it. Lower the robot onto a stand, or hold the body and the arm, first. Ending the robot's programs did not release the servos: with the programs stopped, all 24 servos still reported their holding force on (two readings on 2026-12-28). Legs in the air moved by at most 2 counts, half a degree, when they were released, and in the folded start pose of the arm the elbow sank by 4 to 7 degrees; neither says anything about a standing robot or a raised arm. (Known by: inferred.)
<!-- END GENERATED -->

**After switching on no servo holds until a program commands it.** About a minute after the power came, all 24 servos of the examined robot answered that they were released.
They held as soon as each had got one position command. So keep the body and the arm on a support until your program, or the start pose of the maker's programs, has made them hold.
Nobody has watched the first seconds, in which a joint might twitch.

A servo also lets go by itself when it is hotter than its limit, or when its supply leaves its voltage limits
([what makes a servo let go](../hardware/servos.md#what-makes-a-servo-let-go)).

You can switch the force yourself, for example to turn a joint by hand. The field is `enable_torque` on the topic
`/ros_robot_controller/bus_servo/set_state`, and **its name means the opposite of what it says**:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo -->
- HAZARD: **Asking to enable the holding force releases the servo.** Do not send `enable_torque` with the value 1 (`[1, 1]`) on `/ros_robot_controller/bus_servo/set_state`, or call `bus_servo_enable_torque(id, True)`, for a servo that carries weight. The maker's library sends command 0x0B for "enable", and on the examined robot 0x0B released every servo that got it. A leg or arm joint goes limp, and the robot or the arm drops. The value 0 (command 0x0C) makes a servo hold. In the message that is `[1, 0]`: the first number says that the field is to be used, the second is the value; `[0, 0]` does nothing. Before you rely on the message, try both values on the empty gripper, servo 24, with the robot resting on a support. To recover: Support the body and the arm, keep fingers away from the joint, then send the value 0 (`[1, 0]`) to the same servo. Two servos that had hardly moved since their release stayed where they were; whether one that was turned away jumps back to its last commanded position is not known. What 0x0B and 0x0C do was measured on 2026-12-30, with packets that another program than the maker's sent to the control board. That the ROS field and the library call send them is read from the code; neither was run. The published firmware file and the maker's protocol documents agree with the measurement. One of the maker's files says the opposite: in the program `servo_tool` the function that is to free a servo sends the value 0. Nothing in that program calls it; the same function in the program `actionset_editor`, which is called, sends 1. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The table follows both values down to the servo. As in the stop message, the first number says "use this field"; the second is the value:

| `enable_torque` | The maker's library sends | What the servo does |
|---|---|---|
| `[1, 1]` | `0x0B` | lets go |
| `[1, 0]` | `0x0C` | holds |

The last column was measured on the examined robot, with the two packets themselves. After `0x0B` each servo answered that it was released, and a leg gave way to a push by hand. After `0x0C` it answered
that it was holding. So send `[1, 0]` to hold and `[1, 1]` to release. But check it on your robot first, because nobody has yet sent the ROS message itself.

### Try it first on the gripper

Servo 24 carries no weight when the gripper is empty, so nothing drops if the message does something else than the code says. Rest the robot's belly on a support, fold the arm, and keep one
hand at the power switch. The first message should make the fingers hold against a light push (not tried on the robot):

```sh
ros2 topic pub --once /ros_robot_controller/bus_servo/set_state ros_robot_controller_msgs/msg/SetBusServoState "{state: [{present_id: [1, 24], enable_torque: [1, 0]}]}"
```

The second should make them loose (not tried on the robot):

```sh
ros2 topic pub --once /ros_robot_controller/bus_servo/set_state ros_robot_controller_msgs/msg/SetBusServoState "{state: [{present_id: [1, 24], enable_torque: [1, 1]}]}"
```

Then take your fingers out of the gripper and send the first message again, so that the servo holds as before.

### Take hold again without a jump

After a release the joint may stand far from its last target. Whether the servo jumps back there when only the force is switched on again is not known; two servos that had hardly moved stayed where they were. To avoid the
question, [read the servo's position](#ask-a-servo-where-it-really-is) and send exactly that position with a time of 1 s, because a position command alone makes a limp servo hold.
On the examined robot one such command made all 24 limp servos hold, and a little over a second later each stood within 1 count of its place. In 101 more commands of this kind, to servos that held already wherever they had been asked, the
difference was at most 2 counts, half a degree. A shorter twitch would not have been seen.
The rules that a servo follows are on [servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md#take-hold-without-a-jump).

The way fails in one case. A limp joint can lie outside the limits stored in its servo, and then it moves although it is told to stay:

<!-- BEGIN GENERATED hazards id=limp-joint-beyond-limit-moves -->
- HAZARD: **A limp joint beyond its stored limits moves even when it is ordered to the place where it lies.** Do not send a limp servo a position command, not even to the position that it has just reported, while that position is outside its stored limits and a hand, a cable or a part is in the way of the joint. The servo cuts the order to its nearer limit and turns there. On the examined robot the elbow of the arm, servo 21, lay limp at count 4, below its limit of 50. Ordered to stay at 4, it turned by about 10 degrees within a quarter of a second, in both of two trials. Read the position and the stored limits first (control board subcommands 0x05 and 0x32). If the joint lies outside, turn it back inside by hand while it is limp, or keep clear and let it move. To recover: The servo stops at its limit by itself. If the joint presses against something, support the body and the arm and release that servo (subcommand 0x0B). One servo of one robot, most likely an HX-12H, on 2026-12-31. Another program than the maker's gave the order, with a move time of at most 100 ms; a longer time probably makes the movement slower (not tried). The order was a position command (0x01) to the place where the joint lay; the bare hold command (0x0C) was not tried on a joint beyond its limits, so keep clear with that one too. (Known by: measured.)
<!-- END GENERATED -->

So compare the position with the [stored limits](../hardware/servos.md#every-servo-with-its-model-and-position-limits) before you send it. The arm is concerned most, because servos 19 and 21 to 24 have narrower limits.
The leg servos and servo 20 accept 0 to 1000, but a limp upper leg can lie a few counts below 0 ([seen on servo 3](../hardware/servos.md#a-limp-joint-can-stand-outside-the-range)). The maker's library cannot send a number below 0, so send 0
there and expect a small movement (not tried on the robot).

### A joint that stays up can still be limp

Do not judge by eye whether a servo holds. With the body on a box and the feet in the air, the 18 leg servos of the examined robot were released one after the other, and no joint moved by more than
1 count, 0.24 degrees. More than a minute later the legs that nobody had touched still stood within 2 counts. Most likely the gears resist enough to carry a leg that bears nothing (inferred). So ask the servo for its
holding state, [subcommand 0x0D](control-board-serial-protocol.md#reading-a-servo), before you rely on it or put a hand near it.

The folded arm settles a little. In its start pose, with the robot lying, it was released twelve times. The elbow, servo 21, sank by 4 to 7 degrees within about 0.2 seconds and then lay still. Servo 20 moved by 1 degree at most, and the
others hardly at all. So after a release the last targets are no longer true: read the positions again before the next movement.

Neither trial loaded a joint. A robot that stands, or an arm that is raised, still drops when its servos let go.

How this is known: measured on 2026-12-30 and 2026-12-31 on one robot, on its battery, while another system and another program than the maker's ran: the
[state after switching on, taking hold and letting go](../evidence/2026-12-30-servo-holding/README.md), the [folded arm](../evidence/2026-12-30-arm-servos-released/README.md) and the
[joint beyond its limits](../evidence/2026-12-31-servo-limits/README.md). The middle column of the table is from Hiwonder's code (`ros_robot_controller_sdk.py`, function `bus_servo_enable_torque`).
[Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware), addresses `0x080118F2` and `0x08011904`, and three more sources agree with
what was measured. The [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4, command 31, says that 0 is no force and 1 is force.
The protocol of a [sister board](../overview/references.md#maker-rrc-host-protocol) pages 14 and 15 calls `0x0B` power-off. The maker's own motion editor
on the robot calls the library with 1 where it means to free the servos. One file speaks against it: in the maker's `servo_tool` a function for freeing a
servo calls the library with 0, but nothing in that program calls the function.

## Settings that a servo keeps

The topic that switches the holding force also changes what a servo stores: its number, its limits and its zero. You need this when you replace a servo or
correct a joint that stands a little off. None of it was tried on the robot.

First [read the old values](#ask-a-servo-where-it-really-is) and write them down, because you undo a change by writing them back. Rest the body and the arm
on a support, because a new offset moves the joint at once.

Two hazards belong to these messages. The first concerns every field, the second the servo's number:

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range -->
- HAZARD: **A servo message with a value out of range can end the servo driver.** Do not publish on `/ros_robot_controller/bus_servo/set_position` or `/ros_robot_controller/bus_servo/set_state` with a servo number above 255, and on `set_state` not with an `offset` outside -128 to 127, a `max_temperature_limit` above 127 or a list that holds fewer numbers than its field needs (such as a single 1 for `position`). Nothing checks the values. One that does not fit its byte, or that is missing, raises an error that nothing catches, and the error ends the node through which all 24 servos are commanded. Move servos through `/servo_controller`. If you must use these two topics, check every number and the length of every list in your own program before you publish. To recover: Rest the body and the arm on a support, not in your hands, then start the robot's programs again; legs and arm then move to the start pose within one second. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

Each entry of the message names a servo in `present_id` and holds one list for each setting. Again a 1 in front says "use this field", and an empty list
leaves the setting alone. So `offset: [1, 5]` asks for an offset of 5 counts. The table shows what follows the 1:

| Field | What it sets | After the 1 |
|---|---|---|
| `target_id` | the servo's number | the new number |
| `position_limit` | the range of positions that the servo accepts | lowest and highest position in counts |
| `voltage_limit` | the supply outside which the servo lets go | lowest and highest voltage in mV |
| `max_temperature_limit` | the inside temperature above which it lets go | degrees Celsius, at most 127; the published firmware cuts it to 100 |
| `offset` | a correction of the servo's zero | -128 to 127 counts |

The row that differs is `offset`. A servo stores the other four settings as soon as it gets them, and keeps them without power. An offset also acts at
once, but it is lost at power-off unless a message with `save_offset` set to `[1]` follows. That lets you try an offset before you keep it.

Send a new number in a message of its own, because the driver sends the
[rest of the entry to the old number](../rebuild/board-driver-program.md#a-message-that-changes-a-servos-id-sends-its-other-settings-to-the-old-id).

The limits that each place on the robot needs are on [servos](../hardware/servos.md#limits-stored-in-each-servo), and so are the steps to
[replace a servo](../hardware/servos.md#replace-a-servo). The script that [saves the state of the robot](../software/operations.md#save-the-state-of-the-robot)
does not read the servos, so it cannot take the place of your own notes.

A servo has more settings than this message can reach. They are in the maker's
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) and in its servo manuals, such as the
[HX-35H manual](../overview/references.md#maker-hx-35h-user-manual). Which model sits at which joint is on [servos](../hardware/servos.md#models).

How this is known: Hiwonder's code for the lists; what a servo keeps from the maker's
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4, commands 13, 17, 18, 20, 22 and 24.

## Known problems

The worst of the three ends the servo program, and with it all leg and arm commands. By the code one message with a known joint name on
`/joint_controller` is enough, although the name of that topic promises joint commands.

<!-- BEGIN GENERATED problems page=api/servo-control.md -->
### Joint and servo state topics report commands, not measurements

- **Affects:** `/controller_manager/joint_states`, `/joint_states`, `/controller_manager/servo_states`
- **What you see:** The reported joint positions follow what was commanded even if a servo did not get there.
- **Why:** The maker's servo program publishes the positions it sent.
- **What to do:** Read the servos through the control board with the robot's programs stopped, or ask the service `/ros_robot_controller/bus_servo/get_state` for the position only; read the hazard on servo state requests first.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states

### A message on /joint_controller breaks the servo program

- **Affects:** `/joint_controller`
- **What you see:** By the code a message with a known joint name moves nothing and ends `/controller_manager`, the program that all walking and arm commands pass through.
- **Why:** The program calls its own function with a servo ID and a position where that function expects a time and a list. The error is not caught.
- **What to do:** Do not publish there. Use `/servo_controller`. The joint slider window that `robot_description.launch.py` can start sends to this topic too.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/controller_manager.py, functions joint_controller_callback and main; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor; [maker-code](../overview/references.md#maker-code) src/simulations/rospider_description/launch/robot_description.launch.py, remappings

### The reported angle of the right middle hip has the wrong sign

- **Affects:** `coxa_RM_joint` (servo 12) in the joint state topics and in `/tf`
- **What you see:** When the right middle hip turns, its reported angle and the drawn leg should turn the other way than the real leg.
- **Why:** The settings of the servo program give this hip the opposite direction from the other five, while the walking code gives all six the same.
- **What to do:** Reverse the sign of this joint in your own program after you have checked it on the robot.
- **Known by:** inferred
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/config/servo_controller.yaml, coxa_RM_joint; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/config.py, coxa_joint_RM; robot:/home/ubuntu/software/actionset_editor/ActionGroups/go_forward_high.d6a; [cosmo0511-rospider-measurements](../overview/references.md#cosmo0511-rospider-measurements) section 2; [maker-code](../overview/references.md#maker-code) src/simulations/rospider_description/meshes/body/base_link.STL; [evidence/2026-12-31-hip-joint-signs/ordered-and-by-lidar.csv](../evidence/2026-12-31-hip-joint-signs/ordered-and-by-lidar.csv)
<!-- END GENERATED -->

## Reference

These tables hold every exact name. Each interface is known from Hiwonder's code, except `/joint_states`, which is measured.

### Topics that move a servo

Three topics can move a joint. Use the first; the other two reach the control board without a check of the values. The topics that report states are
under [read what was commanded](#read-what-was-commanded).

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,node,meaning where=page:api/servo-control.md,moves_robot:yes -->
| Topic | Type | Node | Meaning |
|---|---|---|---|
| /servo_controller | servo_controller_msgs/msg/ServosPosition | /controller_manager | Move one or more servos to given positions in a given time. |
| /ros_robot_controller/bus_servo/set_position | ros_robot_controller_msgs/msg/ServosPosition | /ros_robot_controller | Move one or more servos, handed to the control board without a check. |
| /ros_robot_controller/bus_servo/set_state | ros_robot_controller_msgs/msg/SetBusServoState | /ros_robot_controller | Change what a servo stores or does: ID, offset, limits, holding force, stop; it can also move servos. |

- **/servo_controller:** All motion of legs and arm goes through this topic, except the three actions.
- **/ros_robot_controller/bus_servo/set_position:** Use /servo_controller instead: it limits the values, and the joint states then show the command. A move time above 65.5 s is cut to its last 16 bits of milliseconds here. A servo number above 255 raises an error that ends the node.
- **/ros_robot_controller/bus_servo/set_state:** Of the maker's programs that run, none publishes on it. By the code a list with fewer numbers than its field needs, a servo number above 255 or an offset outside -128 to 127 raises an error that ends the node, and with it all servo control.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<details>
<summary>All nine topics of this page: delivery, rate, frame, and whether a state is a reading</summary>

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,node,qos,rate_hz,frame,value_source,known_by where=page:api/servo-control.md notes=no -->
| Topic | Node | Delivery | Rate (Hz) | Frame | What the values are | Known by |
|---|---|---|---|---|---|---|
| /servo_controller | /controller_manager | reliable, volatile, last 1 | does not apply | does not apply | does not apply | Hiwonder's code |
| /joint_controller | /controller_manager | reliable, volatile, last 1 | does not apply | does not apply | does not apply | Hiwonder's code |
| /controller_manager/joint_states | /controller_manager | reliable, volatile, last 1 | 45.9 (measured) | base_footprint | last-command | Hiwonder's code |
| /controller_manager/servo_states | /controller_manager | reliable, volatile, last 1 | 45.8 (measured) | base_footprint | last-command | Hiwonder's code |
| /joint_states | /joint_state_publisher | reliable, volatile | 21.4 (measured) | none; the field is empty | last-command | measured |
| /ros_robot_controller/bus_servo/set_position | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | does not apply | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | does not apply | Hiwonder's code |
| /ros_robot_controller/pwm_servo/set_state | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | does not apply | Hiwonder's code |
| /ros_robot_controller/set_motor | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | does not apply | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>All nine topics of this page: type, direction, effect on the robot, and hazards</summary>

The hazards are ids, printed in full on [hazards](../overview/hazards.md).

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,direction,meaning,moves_robot,ends_by_itself,hazards where=page:api/servo-control.md notes=no -->
| Topic | Type | Direction | Meaning | Moves the robot | Ends by itself | Hazards |
|---|---|---|---|---|---|---|
| /servo_controller | servo_controller_msgs/msg/ServosPosition | you-send | Move one or more servos to given positions in a given time. | yes | yes | does not apply |
| /joint_controller | sensor_msgs/msg/JointState | you-send | Meant for joint angles by joint name; by the code it does not work. | no | does not apply | does not apply |
| /controller_manager/joint_states | sensor_msgs/msg/JointState | you-receive | The last commanded angle of each of the 24 joints, in radians. | no | does not apply | does not apply |
| /controller_manager/servo_states | servo_controller_msgs/msg/ServoStateList | you-receive | The last commanded position of each of the 24 servos, in servo counts. | no | does not apply | does not apply |
| /joint_states | sensor_msgs/msg/JointState | you-receive | The same angles as /controller_manager/joint_states, with further joints of the robot model added. | no | does not apply | does not apply |
| /ros_robot_controller/bus_servo/set_position | ros_robot_controller_msgs/msg/ServosPosition | you-send | Move one or more servos, handed to the control board without a check. | yes | yes | servo-message-out-of-range |
| /ros_robot_controller/bus_servo/set_state | ros_robot_controller_msgs/msg/SetBusServoState | you-send | Change what a servo stores or does: ID, offset, limits, holding force, stop; it can also move servos. | yes | yes | servos-go-limp; enable-torque-releases-servo; servo-id-write-reaches-all; servo-message-out-of-range |
| /ros_robot_controller/pwm_servo/set_state | ros_robot_controller_msgs/msg/SetPWMServoState | you-send | Move servos of another kind (pulse width) or set their offsets. | no (inferred) | does not apply | does not apply |
| /ros_robot_controller/set_motor | ros_robot_controller_msgs/msg/MotorsState | you-send | Set the speed of wheel motors. | no (inferred) | no | does not apply |
<!-- END GENERATED -->

</details>

### Services

Only the first service tells anything about a servo. The two with `init_finish` in their name are signals: your program waits until they exist and does
not call them. Never call the one for `pwm_servo`.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/servo-control.md notes=no -->
| Service | Type | Effect |
|---|---|---|
| /ros_robot_controller/bus_servo/get_state | ros_robot_controller_msgs/srv/GetBusServoState | Asks one or more servos for the values they hold, one after the other; changes nothing if it succeeds. |
| /ros_robot_controller/pwm_servo/get_state | ros_robot_controller_msgs/srv/GetPWMServoState | Meant to read servos of another kind; by the code every call raises an error. |
| /ros_robot_controller/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
| /controller_manager/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |
<!-- END GENERATED -->

<details>
<summary>What each of the four services needs, replies and does on a failure</summary>

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,precondition,reply,on_failure,moves_robot,hazards,known_by where=page:api/servo-control.md -->
| Service | Needed first | Reply | On failure | Moves the robot | Hazards | Known by |
|---|---|---|---|---|---|---|
| /ros_robot_controller/bus_servo/get_state | The servos must have battery power, and reading from the board must be on. | One entry for each entry of the request, with the values asked for as lists; a list is empty if the board reported that the servo did not answer. `success` is always true. | Asked for voltage or torque state, or on a position below 0, the node that drives the servos ends. If the control board does not answer, no reply comes and the whole node stays blocked. | no | servo-state-request-ends-driver | Hiwonder's code |
| /ros_robot_controller/pwm_servo/get_state | does not apply | none | The function accepts one argument where ROS 2 hands it two; the error is not caught and ends the node that drives all servos. | no | servo-state-request-ends-driver | Hiwonder's code |
| /ros_robot_controller/init_finish | does not apply | Always success. | not recorded | no | does not apply | Hiwonder's code |
| /controller_manager/init_finish | does not apply | Always success. | not recorded | no | does not apply | Hiwonder's code |

- **/ros_robot_controller/bus_servo/get_state:** The node runs one thing at a time, so while it is blocked it passes on no servo commands either. A single silent servo does not block it: by the maker's firmware file the board then answers with a failure, and the list stays empty.
- **/ros_robot_controller/pwm_servo/get_state:** Never call it.
- **/ros_robot_controller/init_finish, /controller_manager/init_finish:** The maker's programs wait until the service exists and do not call it.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Fields of the messages

Every field with its unit and allowed values is in the list below; the definitions are on [message types](ros2-message-types.md). For the lists of
`set_state` and `get_state` look at the column "Values": it says how many numbers each needs.

<details>
<summary>Fields of the servo messages, 43 rows, with the limits read from the examined robot</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=interface,part,field,unit,allowed,meaning,known_by where=page:api/servo-control.md -->
| Used on | Part of | Field | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| /servo_controller | message | duration | s | 0.02 to 30; shorter or longer times are set to these | Time for the move, the same for all servos of the message. | Hiwonder's code |
| /servo_controller | message | position_unit | does not apply | pulse, rad or deg; with any other text the message is ignored | Unit of the positions. | Hiwonder's code |
| /servo_controller | message | position.id | does not apply | 1 to 24; other numbers are left out | Servo number. | Hiwonder's code |
| /servo_controller | message | position.position | servo counts, rad or deg, as position_unit says | 0 to 1000 counts; values beyond are cut to it. As an angle, 0 is count 500 and the range about 2.09 rad (120 degrees) either way. | Where the servo goes. | Hiwonder's code |
| /controller_manager/servo_states | message | header | does not apply | time of publishing; the frame is the parameter base_frame of the node, base_footprint after a normal start | When the list was made. The message /controller_manager/joint_states made in the same round has the same header. | Hiwonder's code |
| /controller_manager/servo_states | message | servo_state.id | does not apply | 1 to 24 | Servo number. | Hiwonder's code |
| /controller_manager/servo_states | message | servo_state.position | servo counts | 0 to 1000 | Last commanded position, not a reading. | Hiwonder's code |
| /controller_manager/servo_states | message | servo_state.goal, servo_state.error, servo_state.voltage | does not apply | always 0 | Never filled in by the maker's program. | measured |
| /controller_manager/joint_states | message | position | rad | about -2.09 to 2.09; 0 is count 500 | Last commanded angle of the joint with the same place in name, not a reading. | Hiwonder's code |
| /controller_manager/joint_states | message | velocity, effort | does not apply | always empty | Never filled in by the maker's program. | measured |
| /ros_robot_controller/bus_servo/set_position | message | duration | s | 0 to 65.535; not checked, longer times wrap round | Time for the move. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_position | message | position.id | does not apply | 1 to 24 | Servo number; not checked. A number above 255 raises an error that ends the node. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_position | message | position.position | servo counts | 0 to 1000; not checked | Where the servo goes. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.present_id | does not apply | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. | The servo that the entry is for; an entry without it is skipped. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.target_id | does not apply | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. | New number for the servo. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.position | servo counts | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. 0 to 1000; not checked. | Where the servo goes. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.offset | servo counts | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. From -128 to 127, other values raise an error that ends the node; the maker's PC program allows -125 to 125. | Correction of the servo's zero. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.voltage, state.temperature | does not apply | ignored | Not read by the node. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.position_limit | servo counts | three numbers: 1, then the lowest and the highest position | Range that the servo accepts. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.voltage_limit | mV | three numbers: 1, then the lowest and the highest supply voltage | Supply range outside which the servo switches its motor off, so the joint goes limp. Nothing is announced. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.max_temperature_limit | degrees Celsius | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. The published firmware cuts it to 100. | Inside temperature above which the servo switches its motor off, so the joint goes limp until it has cooled. Nothing is announced. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.enable_torque | does not apply | two numbers: 1 to use the field, then 0 to hold or 1 to let go (Hiwonder's code) | Switches the holding force, but the opposite way of its name. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.save_offset | does not apply | 1 as the first number: do it. Empty or 0: do nothing. | Makes the servo keep its present offset. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | state.stop | does not apply | 1 as the first number: do it. Empty or 0: do nothing. | Stops the servo's move under way. | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | message | duration | s | 0 to 65.535; not checked | Time for the move, if any entry holds a position. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | request | cmd.id | does not apply | 1 to 24; 254 asks whichever servo is there and is of use only with a single servo | The servo to ask. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | request | cmd.get_id, cmd.get_position, cmd.get_offset, cmd.get_temperature, cmd.get_position_limit, cmd.get_voltage_limit, cmd.get_max_temperature_limit | does not apply | 0: do not ask. Any other number: ask. | Whether to read this value. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | request | cmd.get_voltage, cmd.get_torque_state | does not apply | only 0 | Never set them: the node calls functions that do not exist, and ends. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | success | does not apply | always true | Says nothing about the servos. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.present_id | does not apply | one number, or empty | The servo's number. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.position | servo counts | one number, or empty | The servo's real position. A position below 0 does not fit the field and ends the node. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.offset | servo counts | one number, or empty | Correction of the servo's zero. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.temperature | degrees Celsius | one number, or empty | Temperature of the servo. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.position_limit | servo counts | two numbers, or empty | Lowest and highest position that the servo accepts. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.voltage_limit | mV | two numbers, or empty | Lowest and highest supply voltage at which the servo keeps its motor on. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.max_temperature_limit | degrees Celsius | one number, or empty | Highest temperature without a fault. | Hiwonder's code |
| /ros_robot_controller/bus_servo/get_state | reply | state.target_id, state.save_offset, state.stop | does not apply | always empty | Never filled in. | Hiwonder's code |
| /ros_robot_controller/set_motor | message | data.id | does not apply | 1 and up | Motor number. | Hiwonder's code |
| /ros_robot_controller/set_motor | message | data.rps | turns per second | 0: stop | Speed. | Hiwonder's code |
| /leg_controller/follow_joint_trajectory | request | trajectory.joint_names | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. | Hiwonder's code |
| /leg_controller/follow_joint_trajectory | request | trajectory.points.positions | rad | cut to the range of the servo | Joint angles of the point. | Hiwonder's code |
| /leg_controller/follow_joint_trajectory | request | trajectory.points.time_from_start | s | rising, and above 0 for the first point | When the point is to be reached. | Hiwonder's code |
| /leg_controller/follow_joint_trajectory | request | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | does not apply | ignored | Not read by the program. | Hiwonder's code |

- **/servo_controller:** 1000 counts are 240 degrees. Which way a positive angle turns differs from joint to joint; the settings file of the servo program holds it. The range says what the servo can do, not what is safe on the robot.
- **/controller_manager/servo_states:** Before the first command it is the value init of the settings file, 500.
- **/ros_robot_controller/bus_servo/set_position:** Each servo also holds limits of its own: see position_limit of the topic /ros_robot_controller/bus_servo/set_state.
- **/ros_robot_controller/bus_servo/set_state:** In this message a list with fewer numbers than its field needs, such as a single 1, raises an error that ends the node; so does a servo number above 255.
- **/ros_robot_controller/bus_servo/set_state:** Two servos with one number cannot be told apart, and the robot's programs expect the numbers 1 to 24 where they are.
- **/ros_robot_controller/bus_servo/set_state:** On 2026-12-28 servos 1 to 18 and 20 of the examined robot held 0 and 1000, servo 19 held 20 and 980, 21 and 23 held 50 and 950, 22 held 80 and 980, and 24, the gripper, held 380 and 800. By the published firmware the control board cuts both numbers to 1000 and puts the smaller first.
- **/ros_robot_controller/bus_servo/set_state:** The 24 servos of the examined robot held 4500 and 14000 on 2026-12-28. By the published firmware the control board forces both numbers into the range 4500 to 14000.
- **/ros_robot_controller/bus_servo/set_state:** On 2026-12-28 servos 1 to 20 of the examined robot held 85 and servos 21 to 24 held 70.
- **/ros_robot_controller/bus_servo/set_state:** The node sends command 0x0B for 1 and 0x0C for 0. On the examined robot 0x0B released a servo and 0x0C made it hold. The message itself has not been tried: try it first on a supported, empty gripper. Another source says: The name of the field, and of the library's function bus_servo_enable_torque, say that 1 switches the holding force on. The maker's description of its sister control board (chapter 3, section 3.14.2) agrees with the firmware: 0x0B power off, 0x0C power on.
- **/ros_robot_controller/set_motor:** Without effect on this robot: by the schematic the control board has no motor circuit, and the published firmware ignores the command.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### What the programs read at their start

The servo program and the board driver have almost nothing to set. `base_frame` names the frame in the header of the states, and the three lists of joints say which joints each
trajectory action moves. The list of the arm leaves out `joint5`, so that action does not move servo 23. The seven others are never read. None can be
changed while the programs run. The pairing of servos, joints and directions
is in the [settings file of the servo program](../rebuild/servo-program.md#settings-file).

<details>
<summary>The eleven parameters of the servo program and the board driver, with their values as shipped</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,live_change,known_by where=page:api/servo-control.md -->
| Parameter | Node | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|---|
| init_finish | /ros_robot_controller | None: the program declares it and never reads it. Whether the node is ready is answered by the service /ros_robot_controller/init_finish. | false | does not apply | no | Hiwonder's code |
| base_frame | /controller_manager | The frame name written into the header of the messages on /controller_manager/joint_states and /controller_manager/servo_states. | base_footprint | does not apply | no | Hiwonder's code |
| leg_controller.joint_controllers | /controller_manager | The joints that the action /leg_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [coxa_LF_joint, femur_LF_joint, tibla_LF_joint, coxa_LM_joint, femur_LM_joint, tibla_LM_joint, coxa_LR_joint, femur_LR_joint, tibla_LR_joint, coxa_RF_joint, femur_RF_joint, tibla_RF_joint, coxa_RM_joint, femur_RM_joint, tibla_RM_joint, coxa_RR_joint, femur_RR_joint, tibla_RR_joint] | does not apply | no | Hiwonder's code |
| leg_controller.joint_trajectory_action_node.constraints.goal_time | /controller_manager | None: the program never reads it. | 0.05 | unknown (ask Hiwonder) | no | Hiwonder's code |
| leg_controller.joint_trajectory_action_node.min_velocity | /controller_manager | None: the program never reads it. | 0.1 | unknown (ask Hiwonder) | no | Hiwonder's code |
| arm_controller.joint_controllers | /controller_manager | The joints that the action /arm_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [joint1, joint2, joint3, joint4, joint4] | does not apply | no | Hiwonder's code |
| arm_controller.joint_trajectory_action_node.constraints.goal_time | /controller_manager | None: the program never reads it. | 0.05 | unknown (ask Hiwonder) | no | Hiwonder's code |
| arm_controller.joint_trajectory_action_node.min_velocity | /controller_manager | None: the program never reads it. | 0.1 | unknown (ask Hiwonder) | no | Hiwonder's code |
| gripper_controller.joint_controllers | /controller_manager | The joints that the action /gripper_controller/follow_joint_trajectory moves. A goal that does not name every one of them is accepted and then aborted; joints in the goal that are not in the list are ignored. | [r_joint] | does not apply | no | Hiwonder's code |
| gripper_controller.joint_trajectory_action_node.constraints.goal_time | /controller_manager | None: the program never reads it. | 0.05 | unknown (ask Hiwonder) | no | Hiwonder's code |
| gripper_controller.joint_trajectory_action_node.min_velocity | /controller_manager | None: the program never reads it. | 0.1 | unknown (ask Hiwonder) | no | Hiwonder's code |

- **arm_controller.joint_controllers:** The list names joint4 twice and leaves out joint5, so by the code this action does not move joint5 (servo 23).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Topics that the robot does not use

Three topics exist on the robot but move nothing. Do not publish on the first, because it most likely ends the servo program. The other two are left over from
other robots of the maker.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,node,meaning where=page:api/servo-control.md,direction:you-send,moves_robot:no -->
| Topic | Type | Node | Meaning |
|---|---|---|---|
| /joint_controller | sensor_msgs/msg/JointState | /controller_manager | Meant for joint angles by joint name; by the code it does not work. |
| /ros_robot_controller/pwm_servo/set_state | ros_robot_controller_msgs/msg/SetPWMServoState | /ros_robot_controller | Move servos of another kind (pulse width) or set their offsets. |
| /ros_robot_controller/set_motor | ros_robot_controller_msgs/msg/MotorsState | /ros_robot_controller | Set the speed of wheel motors. |

- **/joint_controller:** Do not use it: the function hands the servo program a servo number where a move time belongs and one number where a list belongs, which raises an error that nothing catches. By the code that ends /controller_manager, the program that passes on all servo positions; not tried.
- **/ros_robot_controller/pwm_servo/set_state:** A leftover of another robot of the maker, by the schematic: the control board has no socket for such servos. The published firmware has no function for this command and drops it.
- **/ros_robot_controller/set_motor:** A leftover of a wheeled robot of the maker, by the schematic: the control board has no motor circuit. The published firmware has no function for this command and drops it.
<!-- END GENERATED -->

**Next:** [manipulator](manipulator.md), to move the arm with these messages, or [servo program](../rebuild/servo-program.md), to learn what happens to a
command step by step.

## Open questions

What matters most is untested: whether the ROS message with `enable_torque` does what its packets do, and whether a servo that was turned by hand jumps back when only its force is switched on.
Nor is it known how long the service for asking a servo takes. Until somebody has tried them, treat every release and every request to a servo as able to drop the robot or stop its programs.

<details>
<summary>Values not known yet: one to read from the robot, six to ask the maker</summary>

<!-- BEGIN GENERATED unknowns files=data/api/topics.yaml,data/api/services.yaml,data/api/message-fields.yaml,data/api/parameters.yaml where=page:api/servo-control.md -->
**Read it from the robot while it is switched on** (1)

- `data/api/services.yaml` ros-robot-controller-bus-servo-get-state, typical time s: seconds for the position of one servo and of all

**Ask Hiwonder** (6)

- `data/api/parameters.yaml` controller-manager-leg-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-leg-controller-joint-trajectory-action-node-min-velocity, controller-manager-arm-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-arm-controller-joint-trajectory-action-node-min-velocity, controller-manager-gripper-controller-joint-trajectory-action-node-constraints-goal-time, controller-manager-gripper-controller-joint-trajectory-action-node-min-velocity, unit: the code never uses the value and the settings file names no unit
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Ask a servo where it really is:** add the definition of the service `/ros_robot_controller/bus_servo/get_state`, copied unchanged with its credit from the copy under `upstream/`.
- TODO(robot-on): **Ask a servo where it really is:** with the robot on a stand and never during a walk, measure the time to read the position of one servo and of all servos, one request at a time. The request can block or end the program that drives the servos; if it does, start the robot's programs again.
- TODO(robot-on): **Ask a servo where it really is:** add a tested request that asks every servo for its ID, position, offset, temperature and limits and for nothing else, with its output; link to the script named on [operations](../software/operations.md#save-the-state-of-the-robot).
- TODO(robot-on): **Holding force:** run the two messages under "Try it first on the gripper" with the robot resting on a support, and say after each whether the fingers hold or are loose. The two packets were measured with another program; this settles that the ROS message sends them.
- TODO(robot-on): **Holding force:** with the robot on a support and the gripper empty, after servo 24 was released: move it by hand, **take your fingers out,** switch only the force on, and see whether it stays or jumps back to its last target.
- TODO(robot-on): **Move joints to a position:** send the example and the stop to one arm servo on a stand, and measure the shortest useful move time, the highest useful rate and the delay to the first motion. Without ROS, straight at the serial port, the delay has been measured.
- TODO(robot-on): **Ask a servo where it really is:** as the last test of a session, with the robot supported, ask for the voltage of servo 24 and look at the list of nodes. If `/ros_robot_controller` is gone, the hazard is confirmed; start the robot's programs again.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>43 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/servo_controller/servo_controller/controller_manager.py, function servo_controller_callback
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, class JointPositionController
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states
  - src/driver/servo_controller/servo_controller/controller_manager.py, function __init__
  - src/simulations/rospider_description/launch/robot_description.launch.py, source_list and rate
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit
  - src/driver/servo_controller/servo_controller/controller_manager.py, functions joint_controller_callback and main
  - src/simulations/rospider_description/launch/robot_description.launch.py, remappings
  - src/driver/servo_controller/config/servo_controller.yaml, coxa_RM_joint
  - src/driver/kinematics/kinematics/config.py, coxa_joint_RM
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
  - src/driver/servo_controller/servo_controller/controller_manager.py, function joint_controller_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_motor_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_node_state
  - src/driver/servo_controller/servo_controller/controller_manager.py, function get_node_state
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, function pulse_to_rad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_id and bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_motor_speed
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py class RosRobotController, function __init__
  - src/driver/servo_controller/servo_controller/controller_manager.py functions __init__ and publish_joint_states
  - src/driver/controller/launch/controller.launch.py argument base_frame
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py function follow_trajectory_callback
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py class JointTrajectoryActionController: only the names in joint_controllers are used

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, servo sockets
  - sheet 1, connections of the microcontroller
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.11.3
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>9 places cited</summary>

  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x080113C0
  - address 0x08011838
  - address 0x08013D34
  - address 0x08013F08
  - address 0x08013EBC
  - address 0x0801175A, commands 0x0B and 0x0C
  - address 0x080118F2
  - address 0x08011904

  </details>

- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4
  - section 4, command 31
  - section 4, command 13
  - page 9
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol))
  - pages 14 and 15
  - pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): section 2

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
