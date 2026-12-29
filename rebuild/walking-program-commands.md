<!--
title: "Walking program: commands"
description: "How to write what each message to the walking program does, step by step -- walks, velocities, stances, body posture, single legs, stored motions, the Python classes, and tests with expected results."
part: rebuild
status: draft
order: 58
group: The robot programs
-->
# Walking program: commands

The commands of the walking program (`/controller`) make the robot walk, stop, take a stance, lean, move one foot or play a stored motion.
The gamepad program, the phone app, navigation and most of the maker's examples send them, so your copy must take the same messages and do the same
with them. There are eight kinds of message and one service call. You also write two Python classes, because some of the maker's programs reach the same functions
through them. Most commands only leave an order for the working loop, the part of the walking program that moves the legs. So remember that a
command is done before the legs have moved, and that few of its values are checked.

This page rests on [the maker's code](../overview/references.md#maker-code), read completely; the robot's copy and the public one are the same. Only `/controller/traveling` with
`gait` 2 and -2 was seen working on the robot. Every other command was read and not tried, so what the robot itself does with it is not known. Read first:
[walking program](walking-program.md), which describes the working loop. How to use the commands is on [walking](../api/walking.md).

> HAZARD: Try your copy without a robot first, then on a stand with the feet clear and a hand at the power switch. A fault moves 18 strong servos at once.

The drawing shows where each command goes. Most end in one of three waiting places, from which the working loop takes them; single feet and stored motions go past the loop.

```mermaid
flowchart TB
  V["cmd_vel"]
  T["traveling"]
  N["set_pose_1<br/>cmd_param"]
  E["set_pose_euler<br/>pose_transform_euler"]
  L["set_leg_absolute<br/>set_leg_relatively"]
  R["run_actionset"]
  W["waiting walk"]
  S["waiting stance"]
  P["waiting<br/>posture change"]
  loop["working loop"]
  servo["servo program"]
  V --> W
  T -->|"gait<br/>above 0"| W
  T -->|"gait<br/>0, -1, -2"| S
  N --> S
  E --> P
  W --> loop
  S --> loop
  P --> loop
  loop -->|"18 leg<br/>positions"| servo
  L --->|"3 leg<br/>positions"| servo
  R --->|"24 positions,<br/>row by row"| servo
```

The boxes from which arrows only leave are the commands, without the front part of their names. The full names are [below](#what-you-write).

## How a command becomes motion

A command arrives as a message, and the program answers it with a handler, a function that runs once for each message. For most commands the handler does not move the legs. It
puts an order into one of three waiting places: a walk, a posture change or a stance. A newer order of the same kind overwrites an older one.
The [working loop](walking-program.md#the-working-loop) runs beside the handlers, about 46 rounds a second, and takes the orders from there.

Follow a tilt. A program sends `position` (0, 0, 130) and `pitch` 0.1 to `/controller/set_pose_euler`. The handler makes a posture change with these
values and the time 0.4 s and lays it down. In its next round the loop asks the change for its first part. Only now the change looks where the body is, and for that it reads two
things that [the program remembers](walking-program.md#what-the-loop-remembers). The *neutral pose* is the six foot places in which the robot stands or around which it walks. The *written posture* is
the shift and the turns that the body is said to have. Say that (0, 0, 130) and no turn is written. Then only the pitch differs, by 0.1 rad, and the change cuts it into 20 parts.
In each round it turns the six foot places a little more, and the loop sends the new places. After 20 rounds the feet are where a body with a raised front needs them, and
0.1 is written as the present pitch.

This has three consequences:

- The handler is done long before the body has arrived. Only `gait` 0, [the stop](#the-stop-gait-0), waits for a walk to end.
- Two postures can follow each other quickly, because a new one starts from what has been reached.
- The written posture, not the legs, says where the body is. So an error in it stays until a stance writes it anew.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`, `pose_transformer.py`).

## What you write

The commands are spread over four modules of the Python package `controller`. Other programs import them, so the names are fixed. The versions and the libraries are listed under
[what you need](walking-program.md#what-you-need), and all numbers of the program together under [constants](walking-program.md#constants).

| Module | What goes into it |
|---|---|
| `controller.move_controller` | the node `/controller` (a node is a running ROS program part with a name) with the handlers of seven topics and the service |
| `controller.step_controller` | the class [`StepController`](#methods-of-stepcontroller) with the waiting places and the loop, and the handler of `/step_controller/cmd_param` |
| `controller.pose_transformer` | the [posture change](#body-posture) |
| `controller.controller_client` | the class [`ControllerClient`](#the-class-controllerclient), which sends the messages for other programs |

These are the commands with their message types. All topics keep one message, so of two that arrive while the handler is busy only the newer one is
handled. The fields of each type are on [interface definitions](interface-definitions.md#walking-and-body-kinematics_msgs), and their ranges on [walking](../api/walking.md#fields-and-foot-places).

| Command | Type | What the handler leaves behind |
|---|---|---|
| topic `/controller/traveling` | `kinematics_msgs/msg/Traveling` | [a walk](#walk-a-number-of-steps-controllertraveling), a stance or new settings |
| topic `/controller/cmd_vel` | `geometry_msgs/msg/Twist` | [a walk](#walk-at-a-velocity-controllercmd_vel) |
| service `/controller/set_pose_1` | `kinematics_msgs/srv/SetPose1` | [a stance](#take-a-stance) |
| topic `/step_controller/cmd_param` | `interfaces/msg/CmdParam` | [a stance](#take-a-stance) and new settings |
| topic `/controller/set_pose_euler` | `kinematics_msgs/msg/Pose` | [a posture change](#go-to-a-posture-controllerset_pose_euler) to given values |
| topic `/controller/pose_transform_euler` | `kinematics_msgs/msg/TransformEuler` | [a posture change](#change-the-posture-by-an-amount-controllerpose_transform_euler) by given values |
| topics `/controller/set_leg_absolute`, `/controller/set_leg_relatively` | `kinematics_msgs/msg/LegPosition` | nothing: [one leg](#move-one-leg) moves at once |
| topic `/controller/run_actionset` | `interfaces/msg/RunActionSet` | nothing for the loop: [a stored motion](#play-a-stored-motion-controllerrun_actionset) plays |

The settings are the gait, the step height and the time of a step for walks at a velocity, because `/controller/cmd_vel` itself cannot say how to step.

How this is known: Hiwonder's code; the names, types and queues are measured (`ros-graph.json`).

## Walk a number of steps: `/controller/traveling`

This message orders a counted walk, but its field `gait` can also ask for something else. So the handler looks at `gait` first:

| `gait` | What the program does |
|---|---|
| 11, 12, 13 | stores `gait` - 10, `height` and `time` as settings for velocity commands. Nothing moves. `relative_height` is not stored. 13 later walks like 12 |
| any other above 0 | makes a [counted walk](walking-program-gaits.md#a-whole-counted-walk) and lays it down as the waiting walk |
| 0 | [the stop](#the-stop-gait-0) |
| -1 | lays down the stance `SLAM_POSE` with the duration `time` |
| -2 | lays down the stance `DEFAULT_POSE` with the duration `time`, and sets the [sums of relative postures](#change-the-posture-by-an-amount-controllerpose_transform_euler) to 0 |
| below -2 | nothing |

For a counted walk the other fields go into the object `MovingParams` of the [walk's generator](walking-program-gaits.md#a-whole-counted-walk), the function that works out the foot places one by one:

| Field | Unit | Goes in as | Meaning |
|---|---|---|---|
| `stride` | mm | `stride` | how far a foot swings in one step |
| `height` | mm, or percent | `height` | how high a foot is lifted |
| `direction` | rad | `direction` | 0 ahead, pi/2 left, pi back, 3 pi/2 right |
| `rotation` | rad | `rotation` | turn in one step, above 0 to the left; the robot [turns further](walking-program-gaits.md#how-far-the-robot-goes) |
| `time` | s | `period` | time of one step |
| `steps` | count | `repeat`; 0 sets `forever` to true | number of steps, 0 for a walk without end |
| `relative_height` | -- | `relative_h` | true: `height` is a percentage of the body height |
| `interrupt` | -- | not at all | handed on and never read |

The drawing shows which way each value sends the robot, seen from above, and below that what stride and height mean for one foot: the foot swings ahead by one stride, but the body goes 1.5 strides in a step.

![The robot from above with the directions and signs of a counted walk and of a walk at a velocity, and one foot from the side with stride and height](../images/walking/command-directions.svg)

**No value is checked.** The original passes on gait 3, which can tip the robot over, and numbers that no table names; [refuse both in yours](walking-program-gaits.md#order-of-the-feet).
It also takes a message without `steps`, in which the field is 0:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

If anything in the handler raises an error, for any `gait`, the original logs a text that begins with `error1` and goes on.

How this is known: Hiwonder's code (`move_controller.py`, function `set_traveling_callback`). Walks with `gait` 2 and the stance of `gait` -2 were seen working on 2026-12-28; the other values were not tried.

### The stop: `gait` 0

The stop does not break a walk off. It lets the step under way run out and only then asks for a stance. The handler does these steps itself and is busy until the last one:

1. Drop everything that waits: walk, posture change, stance.
2. Clear the event `stopped`, a flag that the loop [sets when nothing runs](walking-program.md#when-stopped-is-set). Then wait without a time limit until the loop sets it. A counted walk first finishes its step, a
   velocity walk [the rest of its cycle and the part `finish`](walking-program.md#change-of-walks), and a posture change its last part.
3. Lay down a stance without a pose, with the duration `time`. The loop then sends the neutral pose once. The written posture stays, so a tilted robot stops tilted.

A standing robot is treated in the same way: it gets one message with its present neutral pose.

The wait has a price: until the walk has ended, the program [handles no other topic of `/controller`](walking-program.md#threads-and-waiting), so not even a `gait` -2 gets through. [Threads and waiting](walking-program.md#threads-and-waiting) also says how yours can stop without blocking.

How this is known: Hiwonder's code (`move_controller.py`, function `set_traveling_callback`; `step_controller.py`, function `stop_running`), not tried.

## Walk at a velocity: `/controller/cmd_vel`

A counted walk goes one way and ends. A program that steers all the time sends velocities instead, and each one replaces the walk before it. The handler does three things:

1. Limit the three values of the table. The other three of the message are not read. A value that is not a number (NaN) passes the limits; see [failures](walking-program.md#stop-and-failures).
2. Make a [walk at a velocity](walking-program-gaits.md#a-whole-walk-at-a-velocity) from the two speeds in mm/s, the turning speed, and the stored settings for gait, height and period.
3. Lay it down as the waiting walk.

| Value | Limited to | Above 0 |
|---|---|---|
| `linear.x` | -0.12 to 0.12 m/s | ahead |
| `linear.y` | -0.10 to 0.10 m/s | to the left |
| `angular.z` | -0.6 to 0.6 rad/s | turns to the left |

There is no test for zero, no time limit and no comparison with the last velocity. So a zero makes a walk like any other value, one that lifts the feet in place, and a program that dies leaves the robot walking:

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

A time limit in your copy would make the robot safer; what else must then change is on [walking program](walking-program.md#what-a-rebuild-should-not-copy-and-what-it-must).

The settings are taken when the velocity comes, so `gait` 11 or 12 must be sent before the velocity it is meant for. The gamepad program sends both each time.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`, function `cmd_vel`), not tried.

## Take a stance

A stance is a set of six foot places with a height that is written down for it. Unlike a walk it is taken in one move. Three ways lead to the same order, a waiting stance with its foot places, its written posture and a duration:

| Way | Stance | Duration | Also |
|---|---|---|---|
| service `/controller/set_pose_1` | `pose`, a name | `duration` | answers `result` 0 as soon as the stance is laid down; `interrupt` is not read |
| `/controller/traveling`, `gait` -1 or -2 | `SLAM_POSE` or `DEFAULT_POSE` | `time` | see [the table of `gait`](#walk-a-number-of-steps-controllertraveling) |
| topic `/step_controller/cmd_param` | `pose`, a name | always 2 s | first stores `gait`, `height` (mm) and `period` (s) for velocity commands. Here `gait` is 1 or 2, without the 10 |

The stance goes out as one message, so the servos move by themselves for the whole duration. The loop does not wait for them, and a walk that is sent too early pulls the legs away.

Only `gait` -2 clears the [sums of relative postures](#change-the-posture-by-an-amount-controllerpose_transform_euler). The service and the topic leave them, which is easily overlooked.

### Two faults to leave out

**An unknown name ends the original program.** The name must have both a pose and a written height in the [table of stances](walking-program-leg-geometry.md#the-built-in-stances). If it has not, the service tries to put the
error text into a field `msg` that does not exist, and the topic does not catch the error at all. In yours, let the service answer with `result` -1 and the text in `message`, and let the topic log the error and ignore the
whole message, also its `gait`, `height` and `period`. The original stores these three first, but ends directly afterwards, so nothing is left of them. The service also writes the word `error2`, directly followed by the error text without a space, into the log before it fails.

**The topic `cmd_param` spoils the neutral pose for a moment.** Until the loop takes the stance, at most one round later, the original keeps the *name* of the stance in the place of the neutral pose. A single leg that is
moved relatively in this moment fails and ends the program. So change the neutral pose only in the loop.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`), not tried.

## Body posture

A stance moves the feet to new places. A posture leaves them on the floor and moves the body over them. Two topics do this, one [to given values](#go-to-a-posture-controllerset_pose_euler) and one
[by given values](#change-the-posture-by-an-amount-controllerpose_transform_euler), and both use the same generator, `PoseTransformer(params)` in `controller.pose_transformer`. Its parameter object is `PoseTransformerParams`, made with named arguments only:

| Field | Default | Unit | Meaning |
|---|---|---|---|
| `translation` | (0, 0, 0) | mm | shift x, y, z |
| `rotation` | (0, 0, 0) | rad | turns roll, pitch, yaw |
| `absolutely` | false | -- | true: go to these values; false: change by them |
| `duration` | 1 | s | time for the change |

The generator works in these steps:

1. Number of parts: `n = ceil(duration / 0.02)`, at least 1.
2. At the first request it is given the neutral pose `P0` and the written posture `(t0, r0)`: shift in mm and turns in rad, three numbers each.
3. Work out the whole change of the shift, `dt`, and of the turns, `dr`. If `absolutely` is true, `dt = translation - t0` and `dr = rotation - r0`, number by number. Otherwise `dt = translation`, `dr = rotation`.
4. Part `j` of `n`, one for each round of the loop: the pose is [`transform_euler`](walking-program-leg-geometry.md#shifting-and-tilting-the-body)`(P0, dt j/n, 'xyz', dr j/n)`, always from the same `P0`, and the written
   posture is `(t0 + dt j/n, r0 + dr j/n)`.
5. The last part is marked as the last.

The loop drives it like the [generators of the walks](walking-program-gaits.md#a-whole-counted-walk). The handler calls `send(None)` once. For each part the loop calls `send((pose, posture))`, where a posture is `((x, y, z), (roll, pitch, yaw))`,
and gets the tuple `(pose, posture, last)`. Only the first pose and posture are used; what later calls hand over is ignored. After the last part the next `send` raises `StopIteration`.

If a place or an angle is refused in part `j`, the loop drops the change. Body and written posture stay at part `j - 1`.

**During a walk both go on.** The loop hands the new neutral pose to the walk, which works out its paths again. The feet are then lifted straight up along the body's own axis, not along the true vertical. The original
[does not look at the angles](walking-program.md#a-posture-that-is-too-low-during-a-walk) in this case and runs on past what the legs can do.

How this is known: Hiwonder's code (`pose_transformer.py`, `step_controller.py`), not tried.

### The way back is not exact

The steps above add up shifts and turns number by number, but turns about different axes cannot be added, and a shift is taken along axes that are already tilted. So the way back does not end quite where the way there began.
After a posture of (10, 0, 150) with roll and pitch 0.1, a second message with (0, 0, 130) and no turns leaves the feet up to 5.1 mm from their place in the stance (at most 3.8 mm in x, y or z alone), while the written posture says that the stance is reached.

A rebuild may keep the stance and work out each posture from it afresh, which removes this error. Its commands then differ from the original after the first combined posture.

How this is known: Hiwonder's code (`pose_transformer.py`); the size of the error comes from running it.

### Go to a posture: `/controller/set_pose_euler`

The first of the two topics gives the whole posture. The handler makes an absolute change with `translation` = `position` (x, y, z), `rotation` = `orientation` (roll, pitch, yaw) and always 0.4 s, that is 20 parts. The height is on the scale of the
[written heights](walking-program-leg-geometry.md#the-built-in-stances): 130 is the normal stance, 150 is 20 mm higher.

Nothing is limited, and a height that is left out counts as 0, which makes the message dangerous:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](../api/walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

From `DEFAULT_POSE` with 130 written, a [message with height 0](../api/walking.md#controllerset_pose_euler-topic) carries out 10 of the 20 parts, down to a written height of 65, and the eleventh is refused.

How this is known: Hiwonder's code; the numbers were worked out, not tried.

### Change the posture by an amount: `/controller/pose_transform_euler`

The second topic changes the posture by an amount, and unlike the first it has a guard. The program keeps six sums of what it was asked for, one for each value, all 0 at the start. For each of x, y, z and then roll, pitch, yaw of the message:

1. Add the value to its sum.
2. If the size of the sum is now at the limit or above, set the **value** to 0 and the **sum** to the limit with its sign. The value is not cut down to what is left; it is dropped whole.

| | x | y | z | roll | pitch | yaw |
|---|---|---|---|---|---|---|
| limit | 0.60 mm | 0.14 mm | 40 mm | 0.20 rad | 0.20 rad | 0.40 rad |

Then the handler makes a relative change with what is left and with `duration`. A message that was dropped completely still makes a change of nothing, which takes its time and sends the present pose again and again. An error, such as a `duration` that is infinite, is logged with its text alone, and the program goes on. The sums keep what was added.

This has three consequences:

- Once a sum stands at its limit, any value in the other direction works again at once.
- The sums do not know of `set_pose_euler`, or of stances taken in other ways than `gait` -2. After those they no longer fit the body.
- The body cannot be shifted ahead or sideways ([known problem](../api/walking.md#relative-posture-messages-cannot-shift-the-body-sideways)). The first two limits were most likely meant in meters (inferred).

How this is known: Hiwonder's code (`move_controller.py`, function `pose_transform_euler_callback`), not tried.

## Move one leg

All commands so far leave an order for the loop. `/controller/set_leg_absolute` and `/controller/set_leg_relatively` do not. Their handler moves the foot itself:

1. Absolute: the place is `position`. Relative: the place is `position` plus the place of this foot in the **neutral pose**. That is not the last place it was sent to, so sending the same message twice moves the foot only once.
2. Work out the three angles and [counts](walking-program-leg-geometry.md#angles-to-servo-positions), the numbers from 0 to 1000 in which a servo takes its position. Publish one message with these three servos and `duration`.

Before step 2 the program writes leg number and place into the log, at the level INFO and without color, for example `1: (163.6, 140.805, -50.0)`. The line comes also for a place that is then refused.

The neutral pose does not change. The next walk, posture or stance therefore puts the foot back, in the first message it sends. If a walk is running, both send positions for the same leg, and the leg is pulled to and fro.

A place out of reach, a leg number outside 1 to 6, or an angle above 120 degrees raises an error that [ends the original program](../api/walking.md#a-foot-position-out-of-reach-ends-the-walking-program). Ignore such a message in yours. (The
relative topic takes leg number 0 as leg 6 when it looks up the place, and then fails as well.)

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`, function `set_leg_position`), not tried.

## Play a stored motion: `/controller/run_actionset`

Stored motions go past the loop too. Each is a ready list of positions for all 24 servos, which a player sends row by row. All steps of the handler are on [stored motion files](stored-motion-files.md#playing-by-topic). Three things belong here:

- The handler writes each name that it receives into the log, at the level INFO and in bold green, also a name that it then ignores. After `stop` it writes `init_pose` in the same way when that motion is over.
- The positions go straight to the servos, so a walk must be stopped first.
- The neutral pose does not change. After a motion that ends in another pose than the stance, the next walk or posture starts with a jump back.

How this is known: Hiwonder's code (`move_controller.py`, function `run_actionset_callback`), not tried.

## Methods of `StepController`

Some programs do not send messages. Nineteen places in the maker's other programs make an object of this class and call its methods, so the names, the order of the
arguments and the defaults are fixed. They write `from controller.step_controller import StepController`, or call it as `step_controller.StepController()`.

Each object is a node with a loop and waiting places [of its own](walking-program.md#interfaces). `rclpy.init()`, which starts ROS in a Python program, must have been called before. A program that also wants `cmd_param` to work must hand the object to its event loop.

### Leave an order for the loop

These methods fill the same waiting places as the handlers above, and return before anything moves:

| Method | What it does |
|---|---|
| `set_build_in_pose(pose_name, duration, interrupt=True)` | lays down a stance by name. An unknown name raises an `AttributeError` |
| `set_pose(pose, transform, duration, interrupt=True)` | lays down any six places with a written posture; if one of the two is `None`, it means "the neutral pose again" |
| `set_step_mode(gait, amplitude, height, direction, rotation, duration, repeat=1, relative_height=False, rectify=True, integral=True, interrupt=True, feedback_cb=None)` | lays down the [counted walk](#walk-a-number-of-steps-controllertraveling), or stores the settings with 11 to 13. `repeat` is the number of steps; 0 walks without end |
| `cmd_vel(twist)` | lays down the velocity walk, without the limits of the topic |
| `transform_absolutely(translate, euler, duration)` | a posture change to these values, in rad |
| `transform_pose_euler(translate, axis, euler, duration, degrees=True)` | a posture change by these values, without the limits of the topic. The turns are first rewritten into the order `xyz` |

Mind two things in `set_step_mode`. The numbers 0, -1 and -2 have no special meaning here: 0 makes a walk with the [table for unknown numbers](walking-program-gaits.md#order-of-the-feet), not a stop. And the last four arguments do nothing.

### Move the legs at once

These methods publish by themselves, past the loop, so nothing keeps them apart from a walk that runs:

| Method | What it does |
|---|---|
| `set_pose_base(new_pose, duration, pseudo=False, update_pose=False)` | sends six places as one message; returns nothing |
| `set_leg_position(leg_id, position, duration, pseudo=False, update_pose=False)` | the same for one leg; returns the three angles, also with `pseudo`. It first writes the call into the log, in the form told under [move one leg](#move-one-leg) |
| `set_leg_relatively(leg_id, offset, duration)` | the same, from the neutral pose; returns nothing |
| `set_joint(joint_id, radians, duration)` | the same for one [joint number](walking-program-leg-geometry.md#angles-to-servo-positions) |

With `pseudo` nothing is sent. The method then checks only the places, not the limit of 120 degrees. Without `update_pose` the neutral pose stays; the written posture stays in every case.

### Stop, and the loop itself

`stop_running(timeout=0, callback=None)` is the method behind [`gait` 0](#the-stop-gait-0):

1. Drop what waits, and clear the event [`stopped`](walking-program.md#when-stopped-is-set), always.
2. Wait as `timeout` says: with `None` without end until nothing runs, with a number of seconds at most so long, with 0 not at all.
3. Let go of the lock that keeps other commands out, and call `callback()` if one was given. It is called in every case, also when the time ran out and the walk still goes on.

It does not send a last pose; `gait` 0 does that through the callback. The other method is `loop()`, the working loop. It ends when the attribute `loop_enable` is set to false.

### Attributes

The maker's other programs use only one, `stopped` (a `threading.Event`). The node `/controller` also reads `pose`, and for [the position](#a-position-from-the-steps) `transform`, `position` and `pose_yaw`. These attributes stand open:

- `pose`, the neutral pose: a tuple of six tuples of three numbers. It is never changed in place. Each stance and each part of a posture change puts a new tuple there, also a stance that is the same as before, and that is how [a walk notices the change](walking-program-gaits.md#a-whole-counted-walk);
- `transform`, the written posture, two tuples of three numbers;
- `lock`, a `threading.RLock`, which the thread that holds it can take again. So a program may hold it and call the methods that leave an order;
- `loop_enable`, true while the loop shall run;
- `cmd_gait`, `cmd_height` and `cmd_period`, the settings for velocities;
- `position`, a tuple of three numbers in m, and `pose_yaw`, one number in rad, the [position from the steps](#a-position-from-the-steps);
- `real_pose_yaw`, `None`: a heading in rad that would be used instead of `pose_yaw` to add up the position, but nothing sets it;
- `linear_x`, `linear_y` (m/s) and `angular_z` (rad/s), the speed of the velocity walk that runs, otherwise 0;
- `joints_state`, a dictionary from joint name, such as `coxa_joint_LF`, to angle in rad, all 0 at the start. Every message that is sent enters its angles there: a stance, a position of a walk or a posture, a single leg and a single joint. A refused place or angle and a call with `pseudo` leave it. Nothing reads the values, and those of the start are not where the legs are.

A method `set_step_mode_base` with the same arguments as `set_step_mode` makes the counted walk for every number, also 11 to 13. No other program calls it.

A method `transform_pose_quaternion(translate, quaternion, duration)` exists too, but it hands over too few arguments and always fails with a TypeError. No program calls it; leave it out.

How this is known: Hiwonder's code (`step_controller.py`, and a search of the workspace for the calls).

## The class `ControllerClient`

The second class is for programs that would rather send messages than carry a loop of their own. `controller.controller_client.ControllerClient()` is a node named `controller_client`. When it is made, it opens seven publishers, each with a
queue of 1, and then waits without a time limit until the service `controller/set_pose_1` is there. All names are relative (`controller/traveling` and so on), so a name space would go in front of them.

| Method | Sends |
|---|---|
| `traveling(gait=2, stride=30.0, height=15.0, direction=0.0, rotation=0.0, time=0.6, steps=1, interrupt=True, relative_height=False)` | `controller/traveling`. `gait` and `steps` must be whole numbers; the others are turned into floating-point numbers |
| `cmd_vel(v_x, v_y, a_z)` | `controller/cmd_vel`; whole numbers are turned into floating-point numbers |
| `pose_transform_euler(translation, euler, duration)` | `controller/pose_transform_euler`; `translation` is a sequence (x, y, z) in mm, `euler` one of (roll, pitch, yaw) in rad, `duration` a number of seconds; all must already be floating-point numbers |
| `set_pose_euler(trans, rotate)` | `controller/set_pose_euler`; two such sequences, but here whole numbers are turned into floating-point numbers |
| `set_leg_absolute(leg_id, x, y, z, duration)`, `set_leg_relatively(leg_id, x, y, z, duration)` | the topics of the same names; x, y and z are turned into floating-point numbers, `duration` must already be one |
| `set_build_in_pose(pose_name, duration)` | a call of the service with `interrupt` left at false; `duration` must already be a floating-point number. It returns nothing |
| `run_actionset(action_name, repeat, default_path=True)` | nothing; it always fails |

Three things in this class can surprise you:

- **`set_build_in_pose` can wait for ever.** It waits for the answer without handling events itself, so somebody else must run the event loop of this node. In yours give the wait an end, for example 5 s, and then write a line in the log and return. Let it handle no events itself, because an event loop that already runs for this node would clash with it. The call returns nothing in either case.
- **`run_actionset` fails with an `AttributeError`,** because it fills two fields that the message type does not have, `repeat` and `default_path`. No program calls it. In yours, let it send `action_path` alone and ignore the other two arguments.
- **A first message may be lost.** Directly after the object was made, the publishers may not have found the walking program yet. The wait for the service makes this rare but does not exclude it.

How this is known: Hiwonder's code (`controller_client.py`) and the definition of [`interfaces/msg/RunActionSet`](interface-definitions.md#app-modes-examples-and-picture-results-interfaces); the publishers are measured (`ros-graph.json`).

## A position from the steps

One part of the program is switched off on the robot, and you can leave it out. With the parameter `odom_enable` true the program is meant to tell where the robot is, from the velocities it was given.
**By the code it cannot be switched on:** the position holds whole numbers at the start, the message field takes only floating-point numbers, and the error of the first message [ends the program](../api/walking.md#the-setting-odom_enable-ends-the-walking-program).

The idea is simple, if you want it. In each round of the loop in which a velocity walk sends a pose, with `vx`, `vy` in m/s and `w` in rad/s as commanded and the heading `h` in rad:

- `x = x + 0.02 (vx cos h - vy sin h)`, `y = y + 0.02 (vx sin h + vy cos h)`, then `h = h + 0.02 w`.

Every 0.02 s it would publish the result:

| What | Value |
|---|---|
| topic | `middle_tf`, an ordinary topic, not `/tf` |
| type | `geometry_msgs/msg/TransformStamped` |
| frames | from `odom` to `base_link`, each with `tf_prefix` and a slash in front if the prefix is not empty |
| place | x and y as above in m; the third number is always 0 |
| turn | roll and pitch of the written posture with the opposite sign, and `h` as yaw, joined with the axis text `xyz` as for [postures](walking-program-leg-geometry.md#shifting-and-tilting-the-body) |

A second publisher, `odom/raw` of type `nav_msgs/msg/Odometry`, is opened and never used.

The position would also be wrong. Counted walks do not change it at all, and the speeds are those commanded, about half of what the tripod gait does. A rebuild that wants to know the way walked should use the
[real push of the gait](walking-program-gaits.md#how-far-the-robot-goes) or the lidar.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`) and the message classes of [rosidl_python](../overview/references.md#ros2-rosidl-python-source); not tried.

## Check your copy

Test your commands without the robot, as on [walking program](walking-program.md#check-your-copy): start your program alone and record `/servo_controller`. Before each line send `gait` -2 with `time` 1.0 and wait until its message has come, except
where the line says "directly after". Rows of 18 numbers are the counts for servo 1 to 18.

> HAZARD: Do not send the line with height 0 to a robot, not even on a stand. It is meant for a program without servos.

The first table tests the postures: the number of parts, the counts of the first and the last part, the limit of a sum, and a posture that the legs cannot reach.

| Send | Must come out |
|---|---|
| `/controller/set_pose_euler` `{position: {z: 130.0}, orientation: {pitch: 0.1}}` | 20 messages of 0.02 s. First: 653 346 322 677 470 529 664 335 318 681 499 500 656 343 316 683 528 471. Last: 626 373 378 621 457 542 664 335 316 683 484 515 679 320 255 744 518 481 |
| `/controller/set_pose_euler` `{position: {x: 20.0, z: 130.0}, orientation: {roll: 0.1}}` | 20 messages. Last: 698 344 256 626 427 556 684 368 247 613 459 546 640 393 280 627 507 511 |
| `/controller/pose_transform_euler` `{translation: {z: 5.0}, duration: 0.1}` | 5 messages. First: 652 347 323 676 471 528 661 338 322 677 500 500 652 347 323 676 528 471. Last: 643 356 338 661 471 528 652 347 337 662 500 500 643 356 338 661 528 471 |
| the same with `z: 50.0` | 5 messages, all with the counts of `DEFAULT_POSE`, because 50 is above the limit |
| directly after it `z: -5.0` | 5 messages that lower the body by 5 mm |
| `/controller/set_pose_euler` with height 0 | 10 messages, then a line `POSE Invalid radians 2.1283` in the log. Last: 747 252 37 962 471 528 762 237 16 983 500 500 747 252 37 962 528 471 |

The second table tests single legs, the service and values of `gait` that no walk has:

| Send | Must come out |
|---|---|
| `/controller/set_leg_relatively` `{leg_id: 1, duration: 0.5, position: {z: 20.0}}` | one message of 0.5 s with three servos: 5 at 471, 3 at 237, 1 at 695 |
| the same again, directly after it | the same message |
| `/controller/set_pose_1` with `SLAM_POSE`, 1.0 | the answer 0, then one message of 1.0 s with the [counts of the stance](walking-program-leg-geometry.md#check-your-copy) |
| `/controller/traveling` with `gait` -5 | nothing |
| `/controller/traveling` `{gait: 5, stride: 40, height: 15, time: 1.0, steps: 1}` | nothing, if yours refuses unknown numbers as advised. If yours passes them on like the original, 54 messages; the 9th: 592 332 378 682 500 546 663 307 318 743 478 457 640 359 322 677 513 486 |

Tests of the walks, the stop and the velocities are on [walking program](walking-program.md#check-your-copy).

How this is known: the results were worked out by running the calculation in simulated time; none was seen on the robot.

## What a rebuild should not copy, and what it must

The maker's programs are tuned to some oddities of the original, so your copy must keep them. Others only end the program or block it, and those you should leave out:

- **Must copy:** the written heights; the limits with "drop the whole value"; 0.4 s for a posture and 2 s for `cmd_param`; relative legs reckoned from the neutral pose; and the names and arguments of both classes.
- **Should not copy:** the errors that end the program ([unknown stance](../api/walking.md#a-wrong-pose-name-ends-the-walking-program), [leg out of reach](../api/walking.md#a-foot-position-out-of-reach-ends-the-walking-program),
  [`odom_enable`](../api/walking.md#the-setting-odom_enable-ends-the-walking-program)), the wrong reply field, the endless wait in `gait` 0, the [two limits in the wrong unit](../api/walking.md#relative-posture-messages-cannot-shift-the-body-sideways), and the two methods that always fail.
- **Should add:** a lowest and highest height for `set_pose_euler`. Our proposal, so that two corrected copies do the same: refuse the whole message with a line in the log if `position.z` is below 90 or above 210. That is the range that the maker's PC program offers. It removes the worst hazard, a height that was left out, and still serves the maker's programs (inferred). Do not cut the height to the range instead, or a message without a height would lower the body to 90. From `DEFAULT_POSE` the legs reach both ends of the range, and a step with stride 40 and height 15 works at both (worked out, not tried).

**Next:** [stored motion files](stored-motion-files.md), for what `/controller/run_actionset` plays and how the player works.

## Open questions

What each command does inside is settled by the code. No posture, single leg or stop has been seen on the robot, so compare your first tries on a stand with the tables above.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Body posture:** on a stand, record `/servo_controller` for the first three lines of the posture table under "Check your copy", after `gait` -2, and compare the counts.
- TODO(robot-on): **Walk a number of steps:** on a stand, send `gait` 0 after three of twenty steps and count the messages up to the last one, which must have the duration of the stop.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM

  </details>

- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program)): resources/app.asar, rospider.ts
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
