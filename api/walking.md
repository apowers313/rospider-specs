<!--
title: Walking
description: "How to make the robot walk, turn, stop and take a stance -- a counted walk that was run on the robot, the stop, the walking topic with every field, the velocity topic, and the measured step length."
part: api
status: draft
order: 3
group: Use the robot
-->
# Walking

The walking program (`/controller`) makes the robot walk, turn, stop, lean and take a stance. You tell it in one message what the body should do, and it works out the
positions of the 18 leg servos. The gamepad, the phone app, navigation and most of the maker's examples move the robot through it too. It sits between your program and the
servo program, which passes the positions on toward the servos. There are two ways to walk. A counted walk ends by itself after the number of steps you asked for. A walk at a
velocity goes on, even when your program is gone. So use the counted walk.

This page rests on the maker's code and on the walks of 2026-12-28, in which the examined robot took its stance, walked ahead with the tripod gait and turned on the spot. The
two stops, the walk at a velocity, the ripple gait and all body, leg and stored motion commands were only read in the code. Read first: [ROS 2 basics](ros2-basics.md), which explains topics, services and nodes.

<!-- BEGIN GENERATED hazards page=api/walking.md severity=critical form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](#walk-at-a-velocity))
- HAZARD: A walking command with 0 steps also walks without end. ([full text](#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

The drawing shows the two ways through the walking program. Most commands feed one working loop, but a command for a single foot and a stored motion go past it.

```mermaid
flowchart TB
  you(["Your program, gamepad,<br/>phone app, the maker's modes"])
  subgraph walking["Walking program /controller"]
    loop["Working loop:<br/>next place of all six feet,<br/>about 45 times a second"]
    direct["Straight through"]
  end
  servo["Servo program<br/>/controller_manager"]
  driver["Board driver<br/>/ros_robot_controller"]
  board["Control board<br/>and servos"]
  you -- "walk, velocity,<br/>stance, posture" --> loop
  you -- "one foot,<br/>stored motion" --> direct
  loop -- "18 leg positions" --> servo
  direct -- "3 leg servos,<br/>or all 24" --> servo
  servo -- "servo counts" --> driver
  driver -- "serial link" --> board
```

## How a walking command becomes steps

Follow the command "five steps ahead". Your program publishes one message on `/controller/traveling`, a [topic](ros2-basics.md) of the walking program. The message names the
gait, which is the order in which the feet lift, and also the stride, the step height, the time for a step and the number of steps. The program puts this walk down as the
waiting one and is done with the message.

Its working loop runs all the time. If no walk is under way, it takes the waiting one. About 45 times a second it works out where the six feet belong next, and from that the
positions of the 18 leg servos, in servo counts, the unit in which a servo is told where to go. It publishes them on `/servo_controller` for the servo program
(`/controller_manager`), which keeps each one within the servo's range. The board driver (`/ros_robot_controller`) hands them to the control board, and the legs move. After the fifth step the loop has nothing
more to send, and the robot stands.

This has four consequences:

- **A walk without a number of steps never runs out.** The loop finds a next position every time it asks, whether your program still lives or not. A walk at a velocity is such a walk, so only a [stop](#stop-the-robot) ends it.
- **Nobody tells you when the walk is over.** The program reports nothing back, so you [watch its output](#know-when-a-walk-has-ended) instead.
- **A new walk waits for the end of the step under way,** and it replaces an older one that is still waiting. A stance does not wait: it ends the walk at once.
- **A single foot and a stored motion do not wait either,** because they go past the loop. So stop a walk before you use them, or both pull at the same legs (inferred).

How this is known: [Hiwonder's code](../overview/references.md#maker-code) (`move_controller.py`, `step_controller.py`); the rate is
[measured](../evidence/2026-12-28-walks/README.md). The loop is described step by step on
[walking program](../rebuild/walking-program.md#the-working-loop), and what happens between several senders on
[control layers](control-layers.md#when-two-sources-command-at-once).

## Which command to use

Look for your task on the left; each row leads to the section with the message. Begin with the first row, because its topic is the only one that was used on the examined robot. The third column tells what happens if you send the command and nothing after it.

| You want to | Use | Ends by itself |
|---|---|---|
| Walk some steps, or turn on the spot | topic `/controller/traveling`: [walk a few steps](#walk-a-few-steps) | yes, if `steps` is above 0 |
| Stop, or take the standard stance | the same topic: [stop the robot](#stop-the-robot) | yes |
| Steer continuously | topic `/controller/cmd_vel`: [walk at a velocity](#walk-at-a-velocity) | **no** |
| Take a stance by its name | service `/controller/set_pose_1`: [built-in stances](#take-a-built-in-stance) | yes |
| Put the body at a height and tilt | topic `/controller/set_pose_euler`: [posture](#put-the-body-in-a-posture) | yes, after 0.4 s |
| Raise, lower or tilt the body a little | topic `/controller/pose_transform_euler`: [small changes](#change-the-posture-in-small-steps) | yes |
| Move one foot | topics `/controller/set_leg_absolute` and `/controller/set_leg_relatively`: [one foot](#move-one-foot) | yes |
| Play a stored motion | topic `/controller/run_actionset`: [stored motion](#play-a-stored-motion) | yes |

All of them move the legs, so the robot must stand on the floor with free space around it, or on a stand with the feet clear.

## Stop the robot

Know the stop before you start a walk. This message lets the robot finish its step and then stand. Give it in
[a shell in the container](ros2-basics.md#get-a-shell) (not tried on the robot):

```sh
ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: 0, time: 1.0}"
```

With `gait: -2` in place of 0 the robot breaks the step off and takes the standard stance (not tried on the robot as a stop). Decide for one of the two before you send, because a `gait` -2 that follows a `gait` 0
[has to wait for it](../rebuild/walking-program.md#threads-and-waiting) and makes the stop no faster.

The drawing shows what ends each kind of walk. A velocity of zero is not among the ways out.

```mermaid
flowchart TB
  start(["Standing"])
  start -- "steps above 0" --> counted["Counted walk"]
  start -- "steps 0, or any velocity,<br/>zero included" --> endless["Walk without end"]
  counted -- "last step done,<br/>gait 0 or gait -2" --> stands(["Standing"])
  endless -- "only gait 0 or gait -2" --> stands
```

Five more things to know about a stop:

- **If a program sends velocities, end it first,** because its next message starts the robot again.
- **A counted walk needs no stop.** It ends after its last step.
- **Always give a `time` above 0, also with a stop.** With 0 the way back to the stance is commanded in the shortest move time there is, 0.02 seconds.
- **Rely on free space, not on the stop.** The command itself needs some time to start (not measured), so on a short walk it may come too late.
- **Let a program send its stop early enough.** A stop that is published while the program shuts down may never be delivered. Publish it while ROS is still running,
  and keep the program alive until it has gone out.

How this is known: Hiwonder's code (`move_controller.py`, function `set_traveling_callback`; `servo_controller.py`, function `set_position`). That a counted walk ends
by itself is measured.

## Walk a few steps

With the stop at hand you can try a short walk. Put the robot on the floor, well away from edges and stairs, with a meter free in front of it, and stay beside it.
The robot's programs must be running, as they are after a normal start. The messages below made the examined robot take its stance, walk and turn on 2026-12-28. A Python program sent them; typed as commands, as shown here, they have not been
run yet.

1. Type the [stop command](#stop-the-robot) into a second shell, without pressing Enter, so that it is ready.
2. Take the standard stance, in 2 seconds. Wait until the robot stands, because a walk that is sent earlier begins at once and pulls the legs away:

   ```sh
   ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling "{gait: -2, time: 2.0}"
   ```

3. Walk five steps straight ahead. The robot walks for about 6 seconds and stops by itself:

   ```sh
   ros2 topic pub --once /controller/traveling kinematics_msgs/msg/Traveling \
     "{gait: 2, stride: 40.0, height: 15.0, direction: 0.0, rotation: 0.0, time: 1.0, steps: 5, relative_height: false, interrupt: true}"
   ```

4. To turn on the spot instead, send the same message with `stride: 0.0`, `rotation: 0.2` and `steps: 1`. The robot turned by about 19 degrees to the left.
   With `rotation: -0.203` it turned by about as much to the right.

Expect about 0.28 m for the five steps, because on longer walks each step came to 56 to 57 mm. The way of this short walk itself was only judged, from the lidar's
distance to a wall 6 m away, as about 0.2 m. That is too coarse to count on, so keep the meter free.

If nothing moves, check that the walking program is there: `ros2 node list` must show `/controller`. If it is missing, [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

How this is known: the messages and their results are measured; the 0.28 m are worked out from the longer walks. That a walk does not wait for the end of a stance is Hiwonder's code ([threads and waiting](../rebuild/walking-program.md#threads-and-waiting)), not tried.

<a id="controllertraveling-topic"></a>

## Choose the values of a counted walk

The walk above used one set of values. To go another way, change the fields of the same message, whose type is `kinematics_msgs/msg/Traveling`. One field can make the walk endless, so read this
first:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever -->
- HAZARD: **Zero steps means walk until told to stop.** Do not send a `Traveling` message with a gait of 1 or 2 and `steps` 0 unless your program is certain to send the stop. `steps` 0 is the maker's value for walking without end. A message that leaves `steps` out has 0 in it. Always write `steps` in the message, with the number of steps you want; a counted command ends by itself. To recover: Publish a `Traveling` message with `gait` 0 and `time` 1.0. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The drawing shows which way each value sends the robot, seen from above, and below that what stride and height mean for one foot. The foot swings ahead by one stride, but the body goes
1.5 strides in a step, because in every part of the step some feet stand on the floor and push it on ([worked out here](../rebuild/walking-program-gaits.md#how-one-counted-step-runs)).

![The robot from above with the directions and signs of a counted walk and of a walk at a velocity, and one foot from the side with stride and height](../images/walking/command-directions.svg)

The table says what each field takes. The walking program checks none of the ranges, so the limits given are yours to keep:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=type:kinematics_msgs/msg/Traveling notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| gait | does not apply | 0, 1, 2, -1, -2, 11, 12 or 13 | Which gait, or which other action. |
| stride | mm | 0 to 65 by the maker; the node does not check it | How far a foot swings through the air in one step. The body goes 1.5 times as far. |
| height | mm; percent of the body height if relative_height is true | 0 to 50 mm by the maker; the node does not check it | How high a foot is lifted in a step. |
| direction | rad | 0: ahead. pi/2: left. pi: back. 3*pi/2: right. The node does not check it. | Direction of travel; the body does not turn. |
| rotation | rad per step, but the robot turns further (measured) | positive: to the left. negative: to the right. The leg library's help text names -1 to 1. | How far the body turns in one step. |
| time | s | use values above 0; the code does not check it | Time for one step. With gait 0, -1 or -2: the time for moving to the standing pose or stance. |
| steps | count | 0: walk without end. 1 and up: that many steps. | Number of steps to take. |
| relative_height | does not apply | true or false | Whether height is a share of the body height in percent (true) or a length in mm (false). |
| interrupt | does not apply | true or false; it makes no difference | Nothing: the node accepts the value and does not use it. A new command always replaces the waiting one. |
<!-- END GENERATED -->

The field `gait` chooses more than a gait, because the same message also stops the robot:

| `gait` | What the robot does |
|---|---|
| 1 | walks with the ripple gait |
| 2 | walks with the tripod gait |
| 0 | finishes the step under way, then stands |
| -1 | takes the stance `SLAM_POSE` at once, with the body 30 mm higher than normal |
| -2 | takes the standard stance `DEFAULT_POSE` at once |
| 11, 12, 13 | does not move; stores the gait (the value minus 10), `height` and `time` for later [walks at a velocity](#walk-at-a-velocity). 13 walks like 12 |
| 3, 4 | walks with gaits that no document names. [Do not use 3](#how-the-feet-take-turns). No program of the maker's was seen to use either |

Five things are easy to get wrong:

- **Stride.** Stay within the maker's 65 mm, and within 50 mm for the height, because the maker warns that beyond them the robot may catch or trip. If a leg cannot reach a place, the program leaves that position out and goes on, so the leg jumps. Straight ahead from the standard
  stance, with a step height of 15 mm, this begins at a stride of 145 mm in the tripod gait and 193 mm in the ripple gait (inferred).
- **Direction.** It is an angle in radians, although the maker's manual gives degrees, 0 to 360. The maker's own examples convert degrees before they send the value.
- **Rotation.** With a stride of 0 it is an angle, but the robot turns almost twice as far: 0.2 rad is 11.5 degrees, and the program commands about 20.6 degrees. Together with a stride it is no angle at all, and with
  any rotation a `direction` of pi/2 does not move the robot. So [walk and turn in separate commands](#turning-while-walking-does-not-follow-the-numbers).
- **Time.** Always set it. Left at 0, a step takes only 0.12 s.
- **Height.** With `relative_height` true it is a share of the body height in percent, and the body height is 70 mm in the standard stance. The manual says that false means the share, but by the code it is true.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`, `move.py` and the compiled leg library `kinematics.so`). Measured are the direction 0, in which the lidar distance ahead shrank from 6.413 m to 6.201 m, and
both signs of the rotation on the spot. The manual's statements are in
[Hiwonder's manual, chapter 2](../overview/references.md#maker-manual-chapter-2) section 2.3.4.

### How the feet take turns

The gait decides how many feet carry the robot while the others swing. The drawing shows one step of each gait from left to right: a filled bar means that the foot is on the floor, so the ripple gait always keeps four feet
down, the counted tripod gait three or six, and gait 3 for a moment only two.

![The six legs from above, and for each gait a chart that shows in which sixths of a step each foot is on the floor or in the air](../images/walking/which-feet-are-down.svg)

In a counted walk each foot is up for a third of the step, in this order:

| `gait` | Name | Order of the feet, walking ahead | Feet on the floor |
|---|---|---|---|
| 1 | ripple | one after the other: middle left, front right, rear left, middle right, front left, rear right | 4 |
| 2 | tripod | front right, rear right and middle left together, then the other three | 3, and all 6 in between |

From a `direction` of pi on, left and right are swapped. A walk at a velocity uses other tables: there the tripod gait has each foot up for half of the step.

Take gait 2 if you want what was tried. Gait 1 keeps more feet down, but its counted walk [ends with one foot in the air](#a-counted-ripple-walk-ends-with-one-foot-in-the-air), so send a stance after it.
The leg library also holds a third gait, and the walking program does not refuse it:

<!-- BEGIN GENERATED hazards id=gait-3-can-tip -->
- HAZARD: **Gait 3 can tip the robot over.** Do not send a `Traveling` message with `gait` 3. The walking program passes the number on without a check, and in the leg library gait 3 has four of the six feet off the floor for a sixth of its cycle. Use gait 1 (ripple, four feet on the floor) or gait 2 (tripod, three feet on the floor). To recover: Publish a `Traveling` message with `gait` 0 and `time` 1.0. (Known by: inferred.)
<!-- END GENERATED -->

How this is known: Hiwonder's code, from the tables inside `kinematics.so`. The order of the tripod gait is also in the
[recorded leg commands](../evidence/2026-12-28-walks/README.md). The
[motion control course](../overview/references.md#maker-manual-chapter-2) section 2.2.1 and section 2.3.1 shows the same pairs of feet, for ripple in another order. The path of every foot, position by position, is on
[walking program: gaits](../rebuild/walking-program-gaits.md).

### How far a step really goes

The program sends the feet along these paths, but it does not know how far the robot came. So here is what the examined robot did. The walking rows are for gait 2 with a stride of 40 mm, a height of 15 mm and a time of
1.0 s; they come from six walks of 49 steps, during which the computer was also recording its sensors. The turning row comes from four single steps and three runs of 8 steps to the left.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,measured,unit where=group:motion,known_by:measured,nominal_for:n/a notes=no -->
| Item | Measured | Unit |
|---|---|---|
| Distance walked in one gait step at a stride setting of 40 | 56 to 57 | mm |
| Time taken by one gait step at a time setting of 1.0 | 1.17 to 1.20 | s |
| Walking speed at a stride setting of 40 and a time setting of 1.0 | 47 to 48 (inferred) | mm/s |
| Angle turned in one step at a rotation setting of 0.2 | 18 to 20 | degrees |
| Change of heading picked up while walking 49 steps straight ahead | from 0.9 to the left to 13.5 to the right | degrees |
| Surge of the body ahead and back while walking, peak to peak | 1.15 to 1.31 | m/s2 |
| Tilt of the body nose up and down while walking, peak to peak | 2.9 to 3.6 | degrees |
| Tilt of the body from side to side while walking, peak to peak | 1.3 to 2.0 | degrees |
<!-- END GENERATED -->

A stride of 40 mm commands 60 mm of travel, and the robot reached about 94 percent of that. A turn came almost as far as commanded, about 20.6 degrees a step. What a program must allow for is the change of heading: on a walk of
49 steps the robot can end up more than ten degrees off its heading. So measure the way for the values that you use, or correct it with the lidar.

Measure it on the floor in question too. These walks were on smooth wooden planks. With another walking program than the maker's the robot covered 85 to 92 percent of the ordered way on tiles, on a carpet only 72 to 79 and about half sideways ([the floor decides too](../hardware/specifications.md#the-floor-decides-too)). The last three rows are [the body's surge and sway](../hardware/specifications.md#how-the-body-moves-while-it-walks), which shake lidar and camera; so look when the robot stands.

The maker gives no figure for the speed. The ranges that it states for its walks and postures stand together on [specifications](../hardware/specifications.md).

How this is known: distances were measured with the lidar and angles with the IMU, the robot's motion sensor. Matching the lidar scans of the same six walks gave 6 to 14 degrees to the right every time, so part of the spread in heading belongs to the IMU.
The speed is the distance divided by the time (inferred). The surge and the two tilts are from the IMU too.

### Know when a walk has ended

No message says that the steps are done, and `/odom`, the topic for the robot's position, [does not show the distance walked](../overview/known-problems.md). Listen to the walking program's output instead: while the robot walks, the leg positions go out on
`/servo_controller`. One second without a message there means that the walk is over. This holds only while nothing else moves a servo, because commands to the arm use the same topic.

How this is known: measured; the program of 2026-12-28 found the end of every walk and turn in this way.

<a id="controllercmd_vel-topic"></a>

## Walk at a velocity

A counted walk goes one way for a number of steps. To steer all the time, as with a joystick, there is the topic `/controller/cmd_vel`. It takes a speed ahead, a speed sideways and a turning speed, and the robot walks with them until another command arrives. That is also its danger:

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends -->
- HAZARD: **A velocity command makes the robot walk without end.** Do not publish to `/controller/cmd_vel` from a program that can crash or lose its connection, and do not use a velocity of zero to stop. The robot keeps walking at the last velocity it was given; nothing on the robot stops it when commands stop arriving. A message with all velocities zero is treated like any other - it keeps the walking program running, and sent to a standing robot it starts it. Walk a counted number of steps by publishing a `kinematics_msgs/msg/Traveling` message on `/controller/traveling` with `steps` above 0; that ends by itself. To recover: End the program that sends the velocity commands, then publish a `Traveling` message with `gait` 0 and `time` 1.0; by the code the robot finishes the step it is taking and then stands; `gait` -2 takes the default stance at once. A velocity command that arrives after the stop makes it walk again. Read from the code; neither the velocity command nor this stop has been tried on the robot. By the compiled leg library a velocity of zero lifts the feet in place, so the robot should step on the spot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

Try it first on a stand with the feet clear, a hand at the power switch and the [stop](#stop-the-robot) ready in a second shell. On the floor use it only after the stop has worked there. This walks slowly ahead, without end (not tried on the robot):

```sh
ros2 topic pub --once /controller/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.03}}"
```

To end it, first end the program that sends the velocities, then [stop the robot](#stop-the-robot). Two of the maker's own programs do not do this and leave the robot stepping on the spot: the keyboard program
`teleop_key_control`, and the gamepad when its stick is let go.

The message is the standard type `geometry_msgs/msg/Twist`. The walking program reads three of its values and cuts each to a range:

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,unit,allowed,meaning where=interface:/controller/cmd_vel notes=no -->
| Field | Unit | Values | Meaning |
|---|---|---|---|
| linear.x | m/s | -0.12 to 0.12; values beyond are cut to it | Speed ahead; negative is backward. |
| linear.y | m/s | -0.10 to 0.10; values beyond are cut to it | Speed sideways; positive is to the left. |
| angular.z | rad/s | -0.6 to 0.6; values beyond are cut to it | Turning speed; positive is to the left. |
| linear.z, angular.x, angular.y | does not apply | ignored | Not read by the node. |
<!-- END GENERATED -->

**The robot should move faster than commanded:** about twice the commanded speed with the tripod gait, one and a half times with ripple (inferred). The library lets a foot on the floor travel as far as speed times `time`. But the foot is on the
floor for only a half or two thirds of that time. This was never measured, so do not work out a distance from the commanded speed. The maker's gamepad program halves the speed it wants before it sends it.

### Gait, height and time of a velocity walk

The velocity message does not say how to step. After the start the program uses the tripod gait, a step height of 20 mm and 1.0 second for a step. There are two ways to change that before you send the velocity:

- A `Traveling` message with a `gait` of 11 (ripple) or 12 (tripod), `height` and `time`. Nothing moves.
- A message on `/step_controller/cmd_param` with `pose`, `gait` (1 or 2), `height` and `period`. This also takes the named stance in 2 seconds, and
  [a wrong name ends the walking program](#a-wrong-pose-name-ends-the-walking-program).

### Examples of the maker that walk by themselves

Two of the maker's examples, `prevent_falling` and `cross_bridge`, walk by velocities as soon as they start, and they look for edges in the floor while they do:

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance -->
- HAZARD: **The examples for edges and bridges walk at once and may misjudge the edge.** Do not start `prevent_falling.launch.py` or `cross_bridge.launch.py` near a real edge before you have compared the floor distance they load with the real one. Both take a floor that differs by more than 4 cm from their stored distance for an edge, and walk by velocity commands without being asked. A calibration with `debug:=true` holds only until the program ends, because it is saved in a file that the next start does not load. If the camera's pictures stop arriving, the programs send nothing new and the last velocity goes on. Try them first on a floor without an edge, with somebody beside the robot. Copy the measured distance into the file that is loaded (see the known problem on floor calibrations), and restart the camera program if pictures get fewer. To recover: End the example with Ctrl+C, because it sends new velocities as long as it runs. If the robot still walks, publish a `Traveling` message on `/controller/traveling` with `gait` 0 and `time` 1.0. Read from the code; neither example was run on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

How this is known: Hiwonder's code (`step_controller.py`, function `cmd_vel`, and `move.py`, function `CmdVelGenerator`); nothing of this section was tried. The maker's manual also says that the robot goes on stepping when a stick of the gamepad is let go:
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 57.

<a id="other-interfaces-of-the-walking-node"></a>

## Move the body, one foot or everything

The walking program can also move the legs without walking. It can take a stance, shift or tilt the body over standing feet, move one foot, or play a stored motion. None of the commands in this section was run on the robot. So try each one first with the body on a stand, the feet clear of the ground and a hand near the power switch, and only then on the floor with free space around it. Keep your hands clear of the legs. To bring the legs back to the standard stance afterward, send `gait: -2` as in [walk a few steps](#walk-a-few-steps).

<a id="controllerset_pose_1-service"></a>

### Take a built-in stance

A stance is a set of places for the six feet together with a height of the body. You ask for one by its name, with the time for the move (not tried on the robot):

```sh
ros2 service call /controller/set_pose_1 kinematics_msgs/srv/SetPose1 "{pose: 'DEFAULT_POSE', duration: 2.0}"
```

A walk under way ends. The reply comes before the robot has moved, and the move ends by itself after `duration`; no message to the walking program ends it earlier. Check the name in your program,
because [a name that does not exist ends the walking program](#a-wrong-pose-name-ends-the-walking-program) (not tried on the robot).

In the standard stance the middle feet stand 183.5 mm to the side, and the front and rear feet 163.6 mm ahead or behind and 140.8 mm to the side. The other stances change the height, the width or both:

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,effect,body_height_mm where=kind:built-in-stance notes=no -->
| Name | Effect | Body height (mm) |
|---|---|---|
| DEFAULT_POSE | The standard stance. | 70 |
| DEFAULT_POSE_M | The standard stance with the body 25 mm higher. | 95 |
| NARROW_POSE | A narrow, low stance with the feet close to the body. | 50 |
| SLAM_POSE | The standard stance with the body 30 mm higher. | 100 |
| HOLE_POSE | A wide stance with a high body. | 100 |
| SHRINK_POSE | The highest of the built-in stances, with the feet drawn in to the sides. | 110 |
| SIDE_SHIFT_POSE | A stance with all feet far out to the sides and front and rear feet closer together. | 70 |
| RELAX_POSE | Feet at the height of the hips. | 0 |
<!-- END GENERATED -->

All but the last can be asked for. `RELAX_POSE` has no entry for its body height in the code, so a request for it fails. The place of every foot is in the [reference](#reference), and which programs use which stance is on
[stored motions](stored-motions.md#built-in-stances).

How this is known: Hiwonder's code (`src/driver/controller/controller/build_in_pose.py`, and `move_controller.py`, function `set_pose1_callback`).

<a id="controllerset_pose_euler-topic"></a>

### Put the body in a posture

Over standing feet the body can shift, rise and tilt. On `/controller/set_pose_euler` you give the whole posture, and the body goes there in 0.4 seconds. The values are absolute, which makes one mistake easy:

<!-- BEGIN GENERATED hazards id=body-height-is-absolute -->
- HAZARD: **A posture message without a height lowers the body to the floor.** Do not publish on `/controller/set_pose_euler` with `position.z` left at 0, and keep hands from under the body. The values are absolute, not changes, and the move takes 0.4 seconds. The standing height counts as 120 after the start and as 130 after the default stance was asked for, so 0 means about 12 cm lower. By calculation the leg program carries out about half of it, enough to set the body down, and then refuses the rest. The maker's PC program can send such a message too: it starts with a height of 0 in its memory and sends it with the first posture slider you move. Always send the full posture with the present height (120 or 130), and change the height in small steps. In the PC program move the height slider first. To recover: Send a `Traveling` message with `gait` -2 and `time` 1.0. If the robot was standing, the same message with `position.z` 120 works too; if it was walking, every posture, walk and `gait` 0 is refused until `gait` -2 comes. Read from the code and calculated; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

The topic counts the height on a scale of its own: the standard stance, whose body height is 70 mm, is 130 there once you have asked for it with `gait` -2. Right after the robot's start the same stance counts as 120. So take the stance first. The first message tilts the body by 0.1 rad at that height, the
second levels it again (not tried on the robot):

```sh
ros2 topic pub --once /controller/set_pose_euler kinematics_msgs/msg/Pose "{position: {x: 0.0, y: 0.0, z: 130.0}, orientation: {roll: 0.0, pitch: 0.1, yaw: 0.0}}"
```

```sh
ros2 topic pub --once /controller/set_pose_euler kinematics_msgs/msg/Pose "{position: {x: 0.0, y: 0.0, z: 130.0}}"
```

A pitch above 0 raises the front, and a roll above 0 leans the body to the left. A yaw above 0 turns it to the right, the other way than `rotation` in a walk (inferred).

The manual advises to stay within 50 mm sideways, ahead and back, 30 mm down, 90 mm up and 20 degrees of tilt, counted from normal standing. The walking program checks none of it. If a servo would have to turn more than 120 degrees from its middle, the move ends there, and only a line in the
program's log tells it. While the robot walks even that check is missing: the move runs on in the program's memory, and only `gait` -2 brings the robot back
([why](../rebuild/walking-program.md#a-posture-that-is-too-low-during-a-walk)). So stand still before you change the height by much.

How this is known: Hiwonder's code (`x_joint_control.py`, function `set_multi_joints`); the signs of the tilts are worked out from its calculation. The advice is in
[Hiwonder's manual, chapter 2](../overview/references.md#maker-manual-chapter-2) section 2.19.4, and postures in general in section 2.18.

<a id="controllerpose_transform_euler-topic"></a>

### Change the posture in small steps

The topic `/controller/pose_transform_euler` changes height and tilt by an amount instead. It is the safer of the two for small steps, because the walking program adds up what it was asked since the last `gait` -2 and refuses more than its limits: 40 mm up or
down, 0.2 rad of roll or pitch, 0.4 rad of yaw. This raises the body by 5 mm in 0.1 seconds (not tried on the robot):

```sh
ros2 topic pub --once /controller/pose_transform_euler kinematics_msgs/msg/TransformEuler "{translation: {z: 5.0}, duration: 0.1}"
```

To undo it, send the opposite amount, or `gait` -2. The topic [cannot shift the body sideways or ahead](#relative-posture-messages-cannot-shift-the-body-sideways).

How this is known: Hiwonder's code (`move_controller.py`, function `pose_transform_euler_callback`).

<a id="controllerset_leg_absolute-and-controllerset_leg_relatively-topics"></a>

### Move one foot

Two topics move the foot of a single leg. `/controller/set_leg_absolute` takes a place counted from the center of the body, and `/controller/set_leg_relatively` a distance from where the present stance has the foot. Both count in mm: x ahead, y to the left, z up. The legs count from 1, front left, counterclockwise
seen from above.

**A place that the leg cannot reach, or a leg number other than 1 to 6, ends the walking program** (not tried on the robot). The robot then stands, but answers no walking or body command until
[its programs are started again](../software/operations.md#start-the-robots-programs-again); see [known problems](#a-foot-position-out-of-reach-ends-the-walking-program). So check the leg number in your program, and
change a place in small steps from a known stance. Nothing checks whether the robot still stands safely either: try it first with the body on a stand, and on the floor lift one foot at a time.

This lifts the front left foot by 20 mm in half a second; the same message with `z: 0.0` puts it down (not tried on the robot):

```sh
ros2 topic pub --once /controller/set_leg_relatively kinematics_msgs/msg/LegPosition "{leg_id: 1, duration: 0.5, position: {z: 20.0}}"
```

Repeating the message does not lift the foot further, because the program does not remember where a single foot went. For the same reason the next walk or body command starts from the stance before it.

How this is known: Hiwonder's code (`move_controller.py`, functions `set_leg_absolute_callback` and `set_leg_relatively_callback`).

<a id="controllerrun_actionset-topic"></a>

### Play a stored motion

A stored motion moves the legs and the arm through a list of servo positions, in some motions fast. The topic `/controller/run_actionset` plays one by its name without the ending `.d6a`. The names and how long each one lasts are on [stored motions](stored-motions.md#which-motion-to-use).
One of them does not fit this robot:

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot -->
- HAZARD: **The stored motion wave_and_grip is made for another robot.** Do not play `wave_and_grip` on `/controller/run_actionset` or in the maker's programs. The file is the same, byte for byte, as in the maker's code for the SpiderPi Pro, whose servos are numbered in another way. On the ROSpider its positions go to the wrong joints of the legs and the arm, in 41 steps over 18 seconds. Use another stored motion. To recover: Support the body and keep clear of the joints, then send the name `stop`; all servos then jump to the start pose. Read from the file; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

Look up how long the motion lasts, put the robot on the floor with free space on all sides, and send the name (not tried on the robot):

```sh
ros2 topic pub --once /controller/run_actionset interfaces/msg/RunActionSet "{action_path: 'wave'}"
```

Best let it play to its end. The name `stop` ends it after the step under way, but then all servos jump:

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps -->
- HAZARD: **Stopping a stored motion makes all servos jump.** Do not send `stop` on `/controller/run_actionset` while a hand or an object is near the legs or the arm, or while the robot stands on a table. About half a second after the stop the program plays the stored motion `init_pose`, a single step of 0.2 seconds for all 24 servos, from wherever the joints are. Let a stored motion play to its end; look up its length before you start it, and start it only with free space around the robot. To recover: Keep clear until the robot stands still. Read from the code and the stored file; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

Here the program does report back: the topic `/action_complete` says false at the beginning and true at the end. While its last word was false, no further motion starts. After a stop within a step longer than half a second the word can stay false. If the
robot then ignores new motions, send `stop` once more, with the same jump, which plays the start pose and sets the word to true (not tried on the robot).

How this is known: Hiwonder's code (`move_controller.py`, function `run_actionset_callback`, and `action_group_controller.py`, function `run_action`). All steps in order, from the name to the last word, are on
[stored motion files](../rebuild/stored-motion-files.md#playing-by-topic).

## Known problems

The worst is that three kinds of mistake end the walking program: a wrong stance name, a foot place out of reach or a wrong leg number, and the setting `odom_enable`. The robot then answers no walking command until its programs are started again.

<!-- BEGIN GENERATED problems page=api/walking.md -->
### A wrong pose name ends the walking program

- **Affects:** `/controller/set_pose_1`, `/step_controller/cmd_param`
- **What you see:** By the code a request on `/controller/set_pose_1` with an unknown pose name gets no error reply but ends the program `/controller`. A valid name gets its reply before the robot has moved. A message on `/step_controller/cmd_param` with an unknown name ends `/controller` and `/perform_actions`.
- **Why:** The error branch of the service writes to a reply field `msg`, which does not exist (the field is `message`), and that raises a second error that nothing catches. The topic's program looks the name up without catching the error at all.
- **What to do:** Send only names that the page on walking lists, and do not take the reply as a sign that the pose is reached.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move_controller.py, functions set_pose1_callback and main; [maker-code](../overview/references.md#maker-code) src/driver/kinematics_msgs/srv/SetPose1.srv; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, functions set_build_in_pose and cmd_param_callback; robot:/home/ubuntu/ros2_ws/src/app/app/perform_actions.py, function main; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### A foot position out of reach ends the walking program

- **Affects:** `/controller/set_leg_absolute`, `/controller/set_leg_relatively`
- **What you see:** By the code a point that the leg cannot reach, or a leg number outside 1 to 6, ends the program `/controller`. The robot then stands but no longer answers walking or body commands.
- **Why:** The leg calculation raises an error, and nothing in these two functions catches it.
- **What to do:** Check the leg number, and change a foot position in small steps from a known stance. If it happened, support the robot and start its programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move_controller.py, functions set_leg_absolute_callback, set_leg_relatively_callback and main; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function set_leg_position; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### Relative posture messages cannot shift the body sideways

- **Affects:** `/controller/pose_transform_euler`
- **What you see:** By the code a shift ahead of 0.6 mm or more, or sideways of 0.14 mm or more, is set to zero. Only height and tilt can be changed.
- **Why:** The limits 0.60 and 0.14 look like meters, but the shifts are in millimeters. (inferred)
- **What to do:** Use `/controller/set_pose_euler`, whose shifts are not limited; read the hazard on its height first.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback

### One step carries the robot further than the stride

- **Affects:** `/controller/traveling`, `stride`
- **What you see:** With gait 2 and a stride of 40 mm the examined robot moved 56 to 57 mm for each counted step.
- **Why:** A counted step commands one and a half times the stride, 60 mm here; the rest is lost to slip. (inferred)
- **What to do:** Measure the distance for the stride you use and on the floor you use, or check it with the lidar.
- **Known by:** measured
- **Evidence:** pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), lidar scans matched against each other

### Turning while walking does not follow the numbers

- **Affects:** `/controller/traveling`, `rotation` together with `stride` or `direction`
- **What you see:** By the code a walk with a `rotation` other than 0 keeps only the part of its `direction` that points ahead or back: with pi/2 the feet rise and fall and the robot stays where it is. A turn on the spot with `direction` pi goes the other way. And with a stride, `rotation` is not an angle: 0.2 turns by about 3.5 degrees a step and 1.0 by about 17.
- **Why:** The maker's compiled leg library multiplies the way of each foot by the cosine of the direction as soon as there is a turn, and mixes the turn in as a share.
- **What to do:** Walk straight and turn on the spot in separate commands, and leave `direction` at 0 when you turn.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so, function set_step_mode at 0xA7B4

### A counted ripple walk ends with one foot in the air

- **Affects:** `/controller/traveling`, `gait` 1
- **What you see:** By the code the rear right foot (for directions from pi on the front left one) stays lifted by the step height after the last step of a walk with `gait` 1.
- **Why:** The cycle of the ripple gait begins and ends with that foot at the top of its way, and the walking program sends nothing after the last position.
- **What to do:** After a ripple walk send a `Traveling` message with `gait` 0 or -2 and a `time` above 0; it puts the foot down.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py, function MovingGenerator; [maker-code](../overview/references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so, step table at 0x48E4C

### The setting odom_enable ends the walking program

- **Affects:** `/controller`, parameter `odom_enable`
- **What you see:** By the code `/controller` ends within a moment of its start when `odom_enable` is true. The robot then answers no walking command.
- **Why:** The position begins as whole numbers, and the message field takes only floating-point numbers. The error is not caught.
- **What to do:** Leave the setting at false, as the maker does.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move_controller.py, function odometry_publish; [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, function __init__; [ros2-rosidl-python-source](../overview/references.md#ros2-rosidl-python-source) rosidl_generator_py/resource/_msg.py.em, the check of a floating-point field

### Program listings in the manual swap the gait numbers

- **Affects:** `/controller/traveling`, `gait`
- **What you see:** Comments in several listings of the manual's motion course call gait 1 tripod and gait 2 ripple. The manual's own text and the code say 1 is ripple and 2 is tripod.
- **What to do:** Use 1 for ripple and 2 for tripod.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-2](../overview/references.md#maker-manual-chapter-2) sections 2.4.4 and 2.5.4 (swapped) and 2.2, 2.3 (right); [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, RIPPLE_GAIT and TRIPOD_GAIT
<!-- END GENERATED -->

## Reference

These are the complete lists behind the sections above, to look up an exact name, type or value.

### Topics and service of the walking program

You publish on all of these topics except the last, on which you listen. All are reliable and volatile and keep one message ([what these words mean](ros2-basics.md#delivery-settings)). All but the last can move the robot.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning,ends_by_itself where=node:/controller notes=no -->
| Topic | Type | Meaning | Ends by itself |
|---|---|---|---|
| /controller/traveling | kinematics_msgs/msg/Traveling | Walk a number of gait steps, stop, or take a standard stance. | depends (Hiwonder's code) |
| /controller/cmd_vel | geometry_msgs/msg/Twist | Walk at a given velocity until another command arrives. | no |
| /controller/pose_transform_euler | kinematics_msgs/msg/TransformEuler | Shift and tilt the body by a given amount while the feet stay where they are, in a given time. | yes |
| /controller/set_pose_euler | kinematics_msgs/msg/Pose | Take a given body position and tilt over standing feet, in 0.4 s. | yes |
| /controller/set_leg_absolute | kinematics_msgs/msg/LegPosition | Move the foot of one leg to a position given from the center of the body. | yes |
| /controller/set_leg_relatively | kinematics_msgs/msg/LegPosition | Move the foot of one leg by a given distance from where the stored stance has it. | yes |
| /controller/run_actionset | interfaces/msg/RunActionSet | Run a stored motion by its name, or stop the one that runs. | yes |
| /action_complete | std_msgs/msg/Bool | False when a stored motion or dance begins, true when it has ended. | does not apply |
<!-- END GENERATED -->

The one service takes a stance:

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,reply,undo where=node:/controller -->
| Service | Type | Effect | Reply | Undo |
|---|---|---|---|---|
| /controller/set_pose_1 | kinematics_msgs/srv/SetPose1 | Takes a built-in stance, by its name, in a given time; a walk under way ends. | `result` 0. It comes at once, before the stance has been taken. | Ask for the stance DEFAULT_POSE, or publish a `Traveling` message with `gait` -2. |

- **/controller/set_pose_1:** The names that work are those with a matching entry for the body height: DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE and SIDE_SHIFT_POSE. RELAX_POSE has none and fails.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

How this is known: Hiwonder's code; names and types were also read on the examined robot, and only `/controller/traveling` was used there.

### Fields and foot places

Open the first table for the unit, the range and the remarks of a field that the sections above do not name. The second gives the exact definition of the walking message, and the third the place of each foot in the stances.

<details>
<summary>Fields of all messages of the walking program, with remarks (39 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=field,interface,part,unit,allowed,meaning,known_by where=page:api/walking.md -->
| Field | Used on | Part of | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| gait | /controller/traveling | message | does not apply | 0, 1, 2, -1, -2, 11, 12 or 13 | Which gait, or which other action. | Hiwonder's code |
| stride | /controller/traveling | message | mm | 0 to 65 by the maker; the node does not check it | How far a foot swings through the air in one step. The body goes 1.5 times as far. | Hiwonder's code |
| height | /controller/traveling | message | mm; percent of the body height if relative_height is true | 0 to 50 mm by the maker; the node does not check it | How high a foot is lifted in a step. | Hiwonder's code |
| direction | /controller/traveling | message | rad | 0: ahead. pi/2: left. pi: back. 3*pi/2: right. The node does not check it. | Direction of travel; the body does not turn. | Hiwonder's code |
| rotation | /controller/traveling | message | rad per step, but the robot turns further (measured) | positive: to the left. negative: to the right. The leg library's help text names -1 to 1. | How far the body turns in one step. | Hiwonder's code |
| time | /controller/traveling | message | s | use values above 0; the code does not check it | Time for one step. With gait 0, -1 or -2: the time for moving to the standing pose or stance. | Hiwonder's code |
| steps | /controller/traveling | message | count | 0: walk without end. 1 and up: that many steps. | Number of steps to take. | Hiwonder's code |
| relative_height | /controller/traveling | message | does not apply | true or false | Whether height is a share of the body height in percent (true) or a length in mm (false). | Hiwonder's code |
| interrupt | /controller/traveling | message | does not apply | true or false; it makes no difference | Nothing: the node accepts the value and does not use it. A new command always replaces the waiting one. | Hiwonder's code |
| linear.x | /controller/cmd_vel | message | m/s | -0.12 to 0.12; values beyond are cut to it | Speed ahead; negative is backward. | Hiwonder's code |
| linear.y | /controller/cmd_vel | message | m/s | -0.10 to 0.10; values beyond are cut to it | Speed sideways; positive is to the left. | Hiwonder's code |
| angular.z | /controller/cmd_vel | message | rad/s | -0.6 to 0.6; values beyond are cut to it | Turning speed; positive is to the left. | Hiwonder's code |
| linear.z, angular.x, angular.y | /controller/cmd_vel | message | does not apply | ignored | Not read by the node. | Hiwonder's code |
| translation.x, translation.y | /controller/pose_transform_euler | message | mm | in effect 0: a sum of 0.60 (x) or 0.14 (y) and more is refused | Shift of the body ahead (x) and to the left (y). | Hiwonder's code |
| translation.z | /controller/pose_transform_euler | message | mm | the sum of all calls since the start or the last Traveling message with gait -2 stays below 40 up or down; a part that passes it is refused | Change of the body height; positive raises the body. | Hiwonder's code |
| rotation.x, rotation.y | /controller/pose_transform_euler | message | rad | the sum of all calls since the start or the last Traveling message with gait -2 stays below 0.20 either way; a part that passes it is refused | Roll and pitch to add. | Hiwonder's code |
| rotation.z | /controller/pose_transform_euler | message | rad | the sum of all calls since the start or the last Traveling message with gait -2 stays below 0.40 either way; a part that passes it is refused | Yaw to add, over standing feet. | Hiwonder's code |
| duration | /controller/pose_transform_euler | message | s | any; the change takes at least one round of 0.02 s | Time for the change. | Hiwonder's code |
| position.x, position.y | /controller/set_pose_euler | message | mm | 0: centered over the feet; not limited by the node. The maker's PC program offers -50 to 50. | Shift of the body ahead (x) and to the left (y) from the stance. | Hiwonder's code |
| position.z | /controller/set_pose_euler | message | mm | The present height is 120 after the programs start, 130 after the stance DEFAULT_POSE, 160 after SLAM_POSE. Not limited by the node; the maker's PC program offers 90 to 210. | Body height on the scale of the built-in stances; larger is higher. | Hiwonder's code |
| orientation.roll, orientation.pitch, orientation.yaw | /controller/set_pose_euler | message | rad | 0: level; not limited by the node. The maker's PC program offers 20 degrees either way for roll and pitch and 25 for yaw, sent in radians. | Tilt and turn of the body over standing feet. | Hiwonder's code |
| leg_id | /controller/set_leg_absolute | message | does not apply | 1 to 6; by the code another number ends the node /controller | The leg: 1 front left, then counterclockwise seen from above: 2 middle left, 3 rear left, 4 rear right, 5 middle right, 6 front right. | Hiwonder's code |
| duration | /controller/set_leg_absolute | message | s | 0.02 to 30; shorter or longer times are set to these | Time for the move. | Hiwonder's code |
| position | /controller/set_leg_absolute | message | mm | x ahead, y left, z up, from the center of the body; by the code a point the leg cannot reach raises an error that ends the node /controller | Where the foot goes. In the standard stance leg 2 has its foot at x 0, y 183.5, z -70. | Hiwonder's code |
| leg_id | /controller/set_leg_relatively | message | does not apply | 1 to 6; by the code another number ends the node /controller | The leg: 1 front left, then counterclockwise seen from above: 2 middle left, 3 rear left, 4 rear right, 5 middle right, 6 front right. | Hiwonder's code |
| duration | /controller/set_leg_relatively | message | s | 0.02 to 30; shorter or longer times are set to these | Time for the move. | Hiwonder's code |
| position | /controller/set_leg_relatively | message | mm | x ahead, y left, z up; by the code a point the leg cannot reach raises an error that ends the node /controller | How far the foot goes from its place in the stored stance. | Hiwonder's code |
| action_path | /controller/run_actionset | message | does not apply | name of a stored motion without its ending; dance_1, dance_2, dance_3; stop | Which motion to run. A name without a file does nothing. | Hiwonder's code |
| interrupt | /controller/run_actionset | message | does not apply | ignored | Not read by the node. | Hiwonder's code |
| pose | /step_controller/cmd_param | message | does not apply | DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE or SIDE_SHIFT_POSE; by the code any other text ends /controller and /perform_actions | Stance to take, in 2 seconds. | Hiwonder's code |
| gait | /step_controller/cmd_param | message | does not apply | 1: ripple gait. 2: tripod gait. | Gait for later velocity commands. | Hiwonder's code |
| height | /step_controller/cmd_param | message | mm | not checked; the maker's programs use 20, object_tracking and one transport example 10 | Step height for later velocity commands. | Hiwonder's code |
| period | /step_controller/cmd_param | message | s | not checked; the maker's programs use 1.0 | Time for one step, for later velocity commands. | Hiwonder's code |
| pose | /controller/set_pose_1 | request | does not apply | DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE or SIDE_SHIFT_POSE; by the code any other name ends the node /controller | Stance to take. | Hiwonder's code |
| duration | /controller/set_pose_1 | request | s | above 0 | Time for taking the stance. | Hiwonder's code |
| interrupt | /controller/set_pose_1 | request | does not apply | ignored | Not read by the node. | Hiwonder's code |
| result | /controller/set_pose_1 | reply | does not apply | 0 | 0 once the request has been taken over; the stance follows. The value -1 meant for errors does not arrive, by the code. | Hiwonder's code |
| message | /controller/set_pose_1 | reply | does not apply | always empty | Meant for the text of an error; the node writes that to a field that does not exist. | Hiwonder's code |
| data | /action_complete | message | does not apply | true or false | False: a stored motion or dance has begun. True: it has ended. | Hiwonder's code |

- **gait:** 1: ripple gait. 2: tripod gait. 0: stop after the current step, then stand. -1 and -2: take a built-in stance (SLAM_POSE, DEFAULT_POSE), which ends a walk at once, without finishing the step. 11, 12, 13: do not walk; store the gait (the value minus 10), `height` and `time` for later velocity commands. By the code 13 walks like 12. The maker's compiled leg library also knows gaits 3 and 4, and the node passes these numbers on. Do not use 3: by the library's step table only two feet stand on the floor for one of the six parts of each step, so the robot can tip over. No program of the maker's was seen to use 3 or 4, and neither has been tried.
- **stride:** A step too long for a leg makes the leg library raise an error for the places the leg cannot reach. By the code the node leaves out these positions and goes on with the walk, so the leg jumps. Straight ahead from the standard stance, with a step height of 15 mm, this begins at 145 in the tripod gait and 193 in the ripple gait (worked out). The step lengths measured with a value of 40 are on the page about walking.
- **direction:** Ahead is measured: in the walk of 2026-12-28 with 0.0 the lidar distance ahead shrank from 6.413 m to 6.201 m. The other directions are read from the code and have not been tried. With any `rotation` other than 0 only the cosine of this value counts: then pi/2 does not move the robot at all, and pi turns it the other way. Another source says: The maker's manual (chapter 2, section 2.3.4) gives degrees, 0 to 360; the maker's own examples convert degrees to radians before they send the value.
- **rotation:** Both directions are measured: a value above 0 turned the robot to the left, one below 0 to the right. With a stride of 0 the leg library commands about 20.6 degrees for 0.2 rad (11.5 degrees), because a step pushes one and a half times and the corner feet push further than a circle needs. Together with a stride the value is not an angle: it says from -1 to 1 how much the walk is mixed with turning on the spot, and 0.2 turns by about 3.5 degrees a step (worked out, not tried). Another source says: The maker's manual (chapter 2, section 2.3.4) calls it a rate in radians per second; the code spreads it over one step whatever the step time. The help text of the maker's examples says once that positive turns left and once that it turns right.
- **time:** Always set it. Left at 0, a step takes only 0.12 s, and a stance or the stop pose is commanded with the shortest move time, 0.02 s.
- **relative_height:** The body height is taken from the present posture: how far the front left foot is below the hip axes, 70 mm in the standard stance. Another source says: The maker's manual (chapter 2, section 2.3.4) says that False means a relative height; by the code it is true.
- **linear.x:** 0 does not stop the legs; see the hazard on velocity commands. The body probably moves faster than the number says: the gamepad program halves the speed it wants before it sends it. The real speed has not been measured.
- **translation.x, translation.y:** The limits look like meters, but the function that receives the value takes millimeters.
- **rotation.x, rotation.y:** By the code roll above 0 leans the body to the left and pitch above 0 raises its front (worked out, not looked at on the robot).
- **rotation.z:** By the code yaw above 0 turns the body to the right (worked out, not looked at on the robot). In a walking command a rotation above 0 turns to the left.
- **position.z:** Always send it: 0 does not mean "as it is", it asks for a body 120 to 130 mm lower than it stands.
- **orientation.roll, orientation.pitch, orientation.yaw:** By the code roll above 0 leans the body to the left, pitch above 0 raises its front, and yaw above 0 turns it to the right (worked out from the calculation, not looked at on the robot).
- **action_path:** Another source says: The maker's manual (chapter 2, section 2.13.2) has the user of the phone program enter the file name with its ending, clap.d6a; by the code the node adds the ending .d6a itself, so the name without it is right.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Exact definition of <code>kinematics_msgs/msg/Traveling</code></summary>

Copied unchanged from the maker's `src/driver/kinematics_msgs/msg/Traveling.msg` at the version
named in [references](../overview/references.md#maker-code); (c) 2026 Hiwonder,
[MIT license](../LICENSES/MIT-Hiwonder.txt).

```
int8 gait
float32 stride
float32 height
float32 direction
float32 rotation
float32 time
uint32 steps
bool relative_height
bool interrupt
```

</details>

<details>
<summary>Foot places of the eight built-in stances</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,foot_position_mm,body_height_mm,stored_in,known_by where=kind:built-in-stance -->
| Name | Foot position x, y (mm) | Body height (mm) | Stored in | Known by |
|---|---|---|---|---|
| DEFAULT_POSE | front and rear feet: x 163.6 ahead or behind, y 140.8 to the side; middle feet: x 0, y 183.5 to the side | 70 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| DEFAULT_POSE_M | front and rear feet: x 163.6 ahead or behind, y 140.8 to the side; middle feet: x 0, y 183.5 to the side | 95 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| NARROW_POSE | front and rear feet: x 123.6 ahead or behind, y 100.8 to the side; middle feet: x 0, y 143.5 to the side | 50 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SLAM_POSE | front and rear feet: x 163.6 ahead or behind, y 140.8 to the side; middle feet: x 0, y 183.5 to the side | 100 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| HOLE_POSE | front and rear feet: x 163.6 ahead or behind, y 160.8 to the side; middle feet: x 0, y 213.5 to the side | 100 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SHRINK_POSE | front and rear feet: x 163.6 ahead or behind, y 120.8 to the side; middle feet: x 0, y 173.5 to the side | 110 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| SIDE_SHIFT_POSE | front and rear feet: x 93.6 ahead or behind, y 185.8 to the side; middle feet: x 0, y 185.8 to the side | 70 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |
| RELAX_POSE | front and rear feet: x 163.6 ahead or behind, y 160.8 to the side; middle feet: x 0, y 183.5 to the side | 0 | src/driver/controller/controller/build_in_pose.py | Hiwonder's code |

- **DEFAULT_POSE:** On the scale of /controller/set_pose_euler its height is 130. The legs of the start pose, stored as the file init, are the same within 5 counts.
- **DEFAULT_POSE_M:** On the scale of /controller/set_pose_euler its height is 155.
- **NARROW_POSE:** On the scale of /controller/set_pose_euler its height is 130. That number is the one of DEFAULT_POSE although the body is 20 mm lower. The public code uses the stance on the narrow bridge.
- **SLAM_POSE, HOLE_POSE:** On the scale of /controller/set_pose_euler its height is 160.
- **SHRINK_POSE:** On the scale of /controller/set_pose_euler its height is 180.
- **SIDE_SHIFT_POSE:** On the scale of /controller/set_pose_euler its height is 130.
- **RELAX_POSE:** It cannot be asked for: the code has no height entry for it, so a request for it fails.
<!-- END GENERATED -->

</details>

### Where the program comes from

The walking program and its message types are the maker's own. Its Python source is public ([Hiwonder's code](../overview/references.md#maker-code), folder `src/driver/controller`). The leg mathematics that it calls is a compiled library without source; see
[the maker's workspace](../software/ros2-workspace.md#compiled-libraries-without-source). How to write both again is on [walking program](../rebuild/walking-program.md).

### Settings to leave alone

The walking program reads two settings at its start, and they cannot be changed while it runs. The robot uses neither, and turning on the first one [ends the program](#the-setting-odom_enable-ends-the-walking-program):

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,shipped_value where=page:api/walking.md notes=no -->
| Parameter | Effect | Value as shipped |
|---|---|---|
| odom_enable | Meant to publish a position worked out from the commanded velocities, as a transform on the topic /middle_tf every 0.02 s. By the code true ends the walking program instead, with its first such message. Leave it at false. It also opens the topic /odom/raw, on which the code never publishes anything. | false |
| tf_prefix | Text put before the frame names odom and base_link in the transform on /middle_tf, followed by a slash. It has an effect only if odom_enable is true. | '' |
<!-- END GENERATED -->

How this is known: Hiwonder's code (`move_controller.py`, functions `__init__` and `odometry_publish`).

**Next:** [servo control](servo-control.md) to move single joints, one layer further down, or [stored motions](stored-motions.md) to pick a motion or a stance by name.

## Open questions

The largest gap is the stop: nobody has yet ended a walk early on the robot. Until that is tried on a stand, plan every walk so that it is safe without a stop. Also open is how far the robot goes with other strides, with the ripple gait and at a velocity.

<!-- BEGIN GENERATED unknowns files=data/api/message-fields.yaml where=page:api/walking.md -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Walk a few steps:** run the two messages as typed commands, on the floor, and record what the robot does.
- TODO(saved-files): **Know when a walk has ended:** add the program of 2026-12-28, which waits for the end of the motion and stops on error and on exit, under `examples/` and link it here.
- TODO(robot-on): **Stop the robot:** on a stand, start a counted walk of 20 steps, send `gait` 0, and note how long the legs still move; repeat with `gait` -2. It settles which stop is faster and whether both end the walk.
- TODO(robot-on): **Walk at a velocity, the end:** on a stand with the feet clear, send one velocity of zero and watch whether the legs step; then send `gait` 0. Repeat with `gait` -2. It settles whether zero starts a walk and which message ends it.
- TODO(robot-on): **Walk at a velocity:** only after the test on the stand above has shown that `gait` -2 ends the walk: on a clear floor with 2 m free ahead and somebody beside the robot with a hand near the power switch, walk at 0.03 m/s ahead for 10 seconds, stop with `gait` -2, and measure the way with a tape. About 0.5 m confirms that the robot moves at twice the commanded speed; about 0.3 m refutes it.
- TODO(robot-on): **How far a step really goes:** measure distance and time per step with a tape for other strides, for the ripple gait and, with the maker's gait, on tiles and on carpet. That the floor matters is known only from another walking program.
- TODO(robot-on): **How the feet take turns:** on a stand, take one ripple step and record the servo commands. It confirms the order in which the legs lift, which so far is only read in the library.
- TODO(robot-on): **How a walking command becomes steps:** count the messages on `/servo_controller` and on `/ros_robot_controller/bus_servo/set_position` during 10 steps on a stand. In the recordings of 2026-12-28 the second topic held 4 to 13 percent fewer; it settles whether commands are lost.
- TODO(robot-on): **Move the body, one foot or everything:** run each command of that section once on a stand, and enter what the robot does.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>59 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/step_controller.py, function set_step_mode
  - src/driver/kinematics/kinematics/kinematics.so, step table at 0x48E4C
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base and loop
  - src/example/example/body_control/include/square_walk.py, function move
  - src/driver/controller/controller/move.py, function MovingGenerator
  - src/driver/kinematics/kinematics/kinematics.so, function set_step_mode at 0xA7B4
  - src/driver/controller/controller/move.py, class MovingParams
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/kinematics/kinematics/kinematics.so, gait tables at 0x48E4C
  - src/driver/controller/controller/move_controller.py, function cmd_vel_callback
  - src/driver/controller/controller/build_in_pose.py DEFAULT_POSE
  - src/driver/controller/controller/move_controller.py function set_traveling_callback
  - src/driver/controller/controller/build_in_pose.py DEFAULT_POSE_M
  - src/peripherals/peripherals/joystick_control.py the class CmdParam
  - src/driver/controller/controller/build_in_pose.py NARROW_POSE
  - src/driver/controller/controller/build_in_pose.py SLAM_POSE
  - src/driver/controller/controller/build_in_pose.py HOLE_POSE
  - src/driver/controller/controller/build_in_pose.py SHRINK_POSE
  - src/driver/controller/controller/build_in_pose.py SIDE_SHIFT_POSE
  - src/driver/controller/controller/build_in_pose.py RELAX_POSE
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/controller/controller/move_controller.py, functions set_pose1_callback and main
  - src/driver/kinematics_msgs/srv/SetPose1.srv
  - src/driver/controller/controller/step_controller.py, functions set_build_in_pose and cmd_param_callback
  - src/driver/controller/controller/move_controller.py, functions set_leg_absolute_callback, set_leg_relatively_callback and main
  - src/driver/controller/controller/step_controller.py, function set_leg_position
  - src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback
  - src/driver/controller/controller/move_controller.py, translation_limits
  - src/driver/kinematics/kinematics/kinematics.so
  - src/driver/controller/controller/move_controller.py, function odometry_publish
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/step_controller.py, RIPPLE_GAIT and TRIPOD_GAIT
  - src/driver/controller/controller/move_controller.py, line 68
  - src/driver/controller/controller/move_controller.py, line 70
  - src/driver/controller/controller/move.py, function CmdVelGenerator
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer
  - src/driver/controller/controller/step_controller.py, function transform_absolutely
  - src/driver/controller/controller/move_controller.py, function set_leg_absolute_callback
  - src/driver/kinematics/kinematics/kinematics.so, texts Invalid leg index and Unreachable position
  - src/driver/controller/controller/move_controller.py, function set_leg_relatively_callback
  - src/driver/servo_controller/servo_controller/action_group_controller.py, class ActionGroupController
  - src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action
  - src/driver/controller/controller/move_controller.py, function action_complete_callback
  - src/driver/controller/controller/move_controller.py, function set_pose1_callback
  - src/driver/controller/controller/step_controller.py, function set_build_in_pose
  - src/driver/controller/controller/build_in_pose.py
  - src/driver/controller/controller/step_controller.py, function transform_pose_euler
  - src/driver/kinematics/kinematics/kinematics.so, function transform_pose at 0xA3C4
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE
  - src/driver/controller/controller/step_controller.py, function cmd_param_callback
  - src/driver/controller/controller/move_controller.py functions __init__ and odometry_publish

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): page 57
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))

  <details>
  <summary>7 places cited</summary>

  - section 2.3.4
  - section 2.2.1 and section 2.3.1
  - section 2.19.4
  - sections 2.4.4 and 2.5.4 (swapped) and 2.2, 2.3 (right)
  - section 2.16.2
  - section 2.16.1
  - page 58

  </details>

- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program))
  - resources/app.asar, rospider.ts
  - resources/app.asar, rospider.ts and the ranges of the sliders
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class MultiThreadedExecutor
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the check of a floating-point field

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
