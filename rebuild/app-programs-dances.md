<!--
title: "App programs: dances"
description: "How to write the program that plays the three dances -- its messages, start and stop, every step, tilt, arm place and time of each dance, with tests."
part: rebuild
status: draft
order: 76
group: The robot programs
-->
# App programs: dances

The dance program (`/perform_actions`) makes the robot dance: it walks, tilts and circles, and in one of the three dances the arm moves along. You write it as one small Python program. The walking
program (`/controller`) hands it the name of a dance, and it works out every step while it runs, so there is no stored motion to copy. The dance program moves the legs itself, past the walking
program, and reports when it has finished. Remember that report: while it is missing, the walking program refuses every further dance and stored motion.

This page rests on the program as it is on the examined robot, read completely. No dance was seen on the robot, so how the dances look and how far they carry it is not known. The numbers under
[Check your copy](#check-your-copy) were worked out on a PC. Read first: [walking program](walking-program.md), whose calls every dance is made of.

- **Give the robot free floor on all sides,** because the first two dances walk.
- **Send no other walking command during a dance,** because both would move the same legs.
<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](../api/walking.md#play-a-stored-motion))
<!-- END GENERATED -->

The drawing shows who takes part in a dance. Note that two programs can send leg positions to the servo program.

```mermaid
flowchart TB
  APP["phone app"] -->|"name of a dance, or stop"| W["walking program<br/>/controller"]
  W -->|"the same name"| P["dance program<br/>/perform_actions"]
  P -->|"false at the start, true at the end"| W
  P -->|"wanted place of the gripper"| A["arm calculation<br/>/arm_kinematics"]
  A -->|"servo positions"| P
  P -->|"legs and arm"| S["servo program<br/>/controller_manager"]
  W -->|"legs, for other walks"| S
```

## How it works

Follow the first dance. The app publishes the name `dance_1` on the [topic](../api/ros2-basics.md) `/controller/run_actionset`. The walking program looks whether the last motion has ended and passes
the name on. The dance program starts a thread for the dance and publishes false on `/action_complete`, so the walking program refuses other motions from now on.

The thread moves the legs through an object of the class `StepController`, the working part of the walking program, which it has made for itself. This page calls it the program's own walking object. The
thread first sends a stance, that is, a named set of six foot places. For the arm it asks the arm calculation (`/arm_kinematics`) which servo positions bring the gripper to a place, and sends the answer
to the servo program (`/controller_manager`) itself. Then it waits a fixed time and goes on to the next part. After a walk it waits until its walking object says that the walk is over. At the end it takes the
standard stance and publishes true.

This has three consequences. A dance runs by its own clock and never measures where the robot is. The two walking objects do not know of each other, so a walking command from elsewhere moves the same
legs during a dance. And as long as the true has not come, the walking program starts no other dance or stored motion.

The three dances differ in what they need and in how they leave the robot:

| Dance | Legs | Arm | Stance at the end | Time |
|---|---|---|---|---|
| `dance_1` | walks to the sides, ahead and back; circles and tilts of the body | moves along | `DEFAULT_POSE` | about 60 s |
| `dance_2` | tilts, a turn of the body, short walks in many directions | not moved | `DEFAULT_POSE` | about 60 s |
| `dance_3` | the feet stay in place, the body tilts round | not moved | `DEFAULT_POSE_M`, 25 mm higher | about 29 s |

How this is known: Hiwonder's code, `perform_actions.py` on the robot and `move_controller.py`; the times come from the [tests on a PC](#check-your-copy).

## What you need

The program is short, because the parts below do the work. Build them first:

| Part | Used for | Where |
|---|---|---|
| `StepController`, built-in stances, `transform_euler` | legs | calls and argument orders: [methods of `StepController`](walking-program-commands.md#methods-of-stepcontroller); [stances](walking-program-leg-geometry.md#the-built-in-stances) and [`transform_euler`](walking-program-leg-geometry.md#shifting-and-tilting-the-body) |
| `ControllerClient` | nothing: it is made and never used, but its node belongs to the graph | [its class](walking-program-commands.md#the-class-controllerclient) |
| `/arm_kinematics/set_pose_target` | arm places as servo positions | [arm calculation](manipulator-kinematics-program.md) |
| `set_servo_position` | servo messages | [servo program](servo-program.md#a-helper-for-other-programs) |
| `interfaces/msg/RunActionSet` | the name of the dance | [interface definitions](interface-definitions.md) |

The program is the executable `perform_actions` of the package `app` ([package files](app-programs-launch-files.md#the-package)), and its node has the same name.
`start_app.launch.py` starts it without parameters, with its output on the screen.

How this is known: Hiwonder's code, `perform_actions.py` and `start_app.launch.py` on the robot.

## Interfaces of the dance program

With the parts in place, begin with the names, because the original programs look for them. The program has four connections of its own; the third column shows how the program writes each name:

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=role,name,name_in_code,type where=node:/perform_actions notes=no -->
| Role | Topic or service | Name as the program writes it | Type |
|---|---|---|---|
| publishes | /action_complete | action_complete | std_msgs/msg/Bool |
| publishes | /servo_controller | /servo_controller | servo_controller_msgs/msg/ServosPosition |
| subscribes | /perform_actions/actions | ~/actions | interfaces/msg/RunActionSet |
| calls | /arm_kinematics/set_pose_target | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose |
<!-- END GENERATED -->

The subscription and the calls to the arm calculation belong to the node's default callback group, in which ROS runs one handler at a time.

The dances have no `enter` request and no heartbeat, unlike the other modes of the phone app. The app sends their names to the walking program, which [passes them on](stored-motion-files.md#playing-by-topic).
Of the message only the field `action_path` is read:

| `action_path` | What the program does |
|---|---|
| `dance_1`, `dance_2`, `dance_3` | clears the stop flag. If no dance runs, starts this one in a thread; otherwise logs a warning |
| `stop` | sets the stop flag, also when no dance runs, and waits at most 1 s for the thread to end. It handles no other message during that wait |
| any other name | clears the stop flag too, and logs an error, or the warning if a dance runs |

So a `stop` without a dance does no harm. The walking program sends one with every stop of a stored motion. The flag then stays set until the next name clears it, and the next dance plays in full. A `stop`
without a dance publishes nothing on `/action_complete`.

Can a new name take back a stop before the dance has ended? Only if the dance needs more than the 1 s of that wait to end, because the next message is not handled earlier. In the original this happens when the arm service does not answer. In a copy
that [gives up on the service](#smaller-faults) no dance needs so long, so clear the flag with every name as the original does.

How this is known: names and types measured (`ros-graph.json`); the rest is the maker's code, `perform_actions.py` on the robot, not tried.

## Start, end and stop of a dance

What happens around a dance is the same for all three, except that `dance_3` ends in a simpler way.

**When the program starts,** it first makes its publisher on `/servo_controller` and its subscription, then waits without a time limit for the service `/arm_kinematics/set_pose_target`. After that come the publisher on `/action_complete`, the
`StepController`, and the `ControllerClient`, which waits in the same way for `/controller/set_pose_1`. It writes nothing to the log when it is ready. It then handles the events of its own node and of its walking object
with rclpy's multi-threaded executor. So the walking object also obeys `/step_controller/cmd_param`, and by the code [an unknown stance name there ends the program](../api/walking.md#a-wrong-pose-name-ends-the-walking-program).

**A dance** takes these steps:

1. Note that a dance runs, and publish false on `/action_complete`.
2. Play the parts of the dance. Look at the stop flag every 0.02 s in waits, between commands, and every 0.1 s in walks. Once it is set, send no further command of the dance. If an arm movement runs beside the legs, wait until its thread has ended too; it looks
   at the same flag, so this takes no longer than its present wait or service call. No arm message can therefore follow the true of step 3.
3. Do the end of the dance, also after a stop or an error.

**The common end** of `dance_1` and `dance_2` has four steps:

1. Call `stop_running()` of the walking object, without waiting.
2. Ask for the stance `DEFAULT_POSE` in 1.0 s.
3. Clear the note "a dance runs" and the stop flag.
4. Publish true at once.

A walk under way is not finished then: the walking object takes the stance [in its next round](walking-program.md#the-working-loop) and drops the walk, wherever the feet are. And because the program does not
wait for the 1.0 s of the stance, another motion can begin while the legs still move.

**The end of `dance_3`** is only steps 3 and 4, so a stopped one leaves the legs as they are.

**After a `stop` from the app** the walking program does not wait for the true. It plays its start pose 0.5 s after the stop in any case ([steps](stored-motion-files.md#playing-by-topic)).

**Failures:**

- An error inside a dance leads to the end of that dance: true is published, and the error text goes to the screen.
- An error in an arm movement that runs beside the legs ends only that movement.
- A place that the arm calculation cannot reach is no error. The answer is an empty list, and the arm message is left out.
- If the whole program is ended, a dance under way stops where it is, and nothing is sent. The legs may stay in mid-step; [yours should end better](#smaller-faults).

How this is known: Hiwonder's code, `perform_actions.py` on the robot; not tried.

## Notation for the dances

The three dances are built from a few commands. The sections below write them in short forms, which are this page's own. Lengths in leg commands are in mm, places of the arm in m, times in s.

| Form | Meaning |
|---|---|
| Pose(name, t) | `set_build_in_pose(name, t)`: take a stance in t s; does not wait |
| Walk(g, s, h, dir, t, n) | walk n steps and wait for the end, [see below](#walks) |
| Tilt(dx, dy, dz; rx, ry, rz; t) | `transform_pose_euler` with order `xyz`: shift the body in mm and turn it in degrees **by that amount** from the present posture, in t s; does not wait |
| Feet(name; dx, dy, dz; rx, ry, rz; t) | send all six feet at once by `set_pose_base`, worked out with `transform_euler` from the stance of that name, here with turns in rad; does not wait |
| Arm(x, y, z, t) | bring the gripper to a place, [see below](#arm-places) |
| Wait(t) | wait t s, or until the stop flag is set |

Pose and Tilt change what the walking object remembers as its posture, but Feet does not. The next walk therefore begins from the last Pose or Tilt, wherever Feet has put the legs.

**Waits are longer than they look.** Wait is a loop of 0.02 s sleeps until the time has passed. So Wait(0.03) lasts a little over 0.04 s, and Wait(0.05) a little over 0.06 s. Copy that, or `dance_3` ends about a
quarter sooner. The only exception is the arm's wait in [the four circles](#four-circles).

How this is known, for this section and the two below: Hiwonder's code, `perform_actions.py` on the robot, and the pages linked.

### Walks

Walk(g, s, h, dir, t, n) goes through the walking object:

1. Call `set_step_mode` with gait g, stride s in mm, height h in mm, direction dir in degrees turned into rad, rotation 0, time t in s for a step, and n steps. With n = 0 the walk goes on until it is ended.
2. Directly afterwards clear the object's event [`stopped`](walking-program.md#when-stopped-is-set), without a pause. The loop takes the new walk up in its next round, at most 0.02 s later, and from then on the
   event stays clear until the end.
3. Look at the event at once and then every 0.1 s, until it is set. If the stop flag is set meanwhile, call `stop_running()` and leave the dance.

Gait 1 is ripple, in which the feet rise one after the other, and gait 2 is tripod, in which three rise together. Direction 0 is ahead and 90 left.

**A step takes longer than its time t,** because it is cut into 6 parts of whole 0.02 s ticks ([gaits](walking-program-gaits.md)). A step of 0.5 s takes at least 0.6 s, and one of 0.4 s at least 0.48 s.

**Hand over the directions with their sign, as the tables give them.** A ripple walk begins with another foot from pi on, so 315 degrees is not the same as -45.

**A pause between two walks may be shorter in yours.** Because the program looks only every 0.1 s, the robot stands for up to 0.1 s after each walk. A copy that waits on the event itself goes on sooner: with 8 walks in the
first dance and 48 in the second, by less than 1 s and less than 5 s in all. That is allowed.

### Arm places

Arm(x, y, z, t) asks for a level gripper at a place and sends the answer:

1. Call `/arm_kinematics/set_pose_target` with the position (x, y, z) in m, pitch 0, pitch range -180 to 180, resolution 1.0 and duration 1.0. Wait for the answer without a time limit.
2. If the list `pulse` of the answer is empty, send nothing.
3. Otherwise send one servo message with the duration t: 24 to 500, 23 to 500, 22 to `pulse[3]`, 21 to `pulse[2]`, 20 to `pulse[1]`, 19 to `pulse[0]`.

The numbers in step 3 are servos and their positions in [counts](../hardware/servos.md). Servo 19 turns the arm to the side, 20 to 22 tilt it, 23 rolls the wrist, and 24 moves the gripper. "Arm(...) with 19 = v" sends v for
servo 19 instead of `pulse[0]`.

Almost all places lie around one point, straight ahead of the arm:

| Name on this page | Value | Unit | What it is |
|---|---|---|---|
| X0 | 0.16686 | m | the arm's link 3 plus gripper, 0.05186 + 0.115 |
| Z0 | 0.30 | m | height of the place |

Two arm movements come again and again. Each runs in a thread beside the legs and is meant to last T seconds. It visits 20 evenly spaced places, both ends included, sends each with the duration T/20, and follows it by Wait(T/20):

- **Sweep(y1, y2, T)** goes from side to side: Arm(X0, y, Z0, T/20), with y from y1 to y2.
- **Reach(a1, a2, T)** goes ahead and back: Arm(X0 - 0.02 + a, 0, Z0, T/20), with a from a1 to a2. Beyond about a = -0.08 no arm posture holds the gripper level, so the service answers with another pitch.

**The sweep does not follow its places near the middle.** With a level gripper at the distance X0 from the turning axis, the wrist stands over that axis. There the original arm calculation
[goes wrong](manipulator-kinematics-program.md#two-places-where-the-original-goes-wrong) for places less than about 18 mm to the side. So servo 19 stays at 500 for the places y = 0 and 7.9 mm to each side. At 15.8 mm it turns, but the
gripper points 4 degrees down: the answer for X0, 0.0158, Z0 is 522, 677, 140, 290 for servos 19 to 22. A corrected arm calculation moves servo 19 there too, and the dance then looks a little different.

How this is known: Hiwonder's code; the answers of the arm calculation were worked out from its compiled code.

## The first dance

`dance_1` moves legs and arm together. It walks 8 steps to the left, 8 to the right and 4 to the left, circles on the spot, and then walks 4 steps ahead and 4 back. The table gives its 13 parts in order. The last column says what
the program waits for before the next row:

| Part | Legs | Arm | Goes on after |
|---|---|---|---|
| 1. Start | Pose(`DEFAULT_POSE`, 1.5) | Arm(X0, 0, Z0, 1.0) | Wait(1.0) |
| 2. Step on the spot | Walk(2, 0, 15, 0, 0.5, 2) | -- | the walk |
| 3. Turn and wave, twice | [see below](#turn-and-wave) | waves | the walk |
| 4. Back | Pose(`DEFAULT_POSE`, 0.5) | servo 19 alone to 500 in 0.5 | Wait(0.5) |
| 5. Side walks: left | Walk(2, 25, 15, 90, 0.5, 8) | Sweep(0, 0.15, 4) | both |
| right | Walk(2, 25, 15, 270, 0.5, 8) | Sweep(0.15, -0.15, 4) | both |
| left | Walk(2, 25, 15, 90, 0.5, 4) | Sweep(-0.15, 0, 2) | both |
| 6. Move to the circles: arm | -- | Arm(X0 - 0.05, 0, Z0, 0.5) | Wait(1.0) |
| body | Feet(`DEFAULT_POSE`; -30, 0, 0; 0, 0, 0; 0.5) | -- | Wait(0.5) |
| 7. Four circles | [see below](#four-circles) | circles | both |
| 8. Back: arm | -- | Arm(X0 - 0.03, 0, Z0, 0.5) | Wait(1.0) |
| body | Feet(`DEFAULT_POSE`; 0, 0, 0; 0, 0, 0; 0.5) | -- | Wait(0.5) |
| 9. Ahead | Walk(1, 35, 15, 0, 0.5, 4) | Reach(0, -0.1, 2) | both |
| and back | Walk(1, 35, 15, 180, 0.5, 4) | Reach(-0.1, 0, 2) | both |
| 10. Drift: ahead | Tilt(80, 0, 0; 0, 0, 0; 1.0) | Reach(0, -0.1, 1) | the arm only |
| back | Tilt(-160, 0, 0; 0, 0, 0; 2.0) | Reach(-0.1, 0.1, 2) | the arm only |
| ahead | Tilt(80, 0, 0; 0, 0, 0; 1.0) | Reach(0.1, 0, 1) | the arm only |
| 11. Up, down and turn | [see below](#up-down-and-turn-then-ten-tilts) | waves | both |
| 12. Tilts | [see below](#up-down-and-turn-then-ten-tilts) | waves | both |
| 13. End | Pose(`DEFAULT_POSE`, 1.0) | Arm(X0, 0, Z0, 1.0) | Wait(1.0), then the common end |

In the rows that end with "both" or "the arm only" the arm has a thread of its own. Start that thread first, then the legs. In parts 1 and 13 the legs are sent first, and in part 4 the arm.

How this is known, for this section and its parts below: Hiwonder's code, `perform_actions.py` on the robot; its public copy is the same but for one blank line. Not tried.

### Turn and wave

In part 3 the body turns, and the robot steps on the spot while the arm waves. **Wave(v)** is this movement of the arm, about 1 s long: Arm(X0, 0, Z0 + 0.03, 0.5) with 19 = v; Wait(0.5); Arm(X0, 0, Z0 - 0.03, 0.5) with 19 = v; Wait(0.5).

Do these steps first with r = 15 and v = 750, then with r = -30 and v = 350:

1. Tilt(0, 0, 0; 0, 0, r; 0.5), then servo 19 alone to v in 0.5; Wait(0.5).
2. Begin Walk(2, 0, 15, 0, 0.5, 0), a walk without end, and do not wait for it.
3. Wave(v), twice.
4. End the walk with `stop_running()`. Its present step is finished; look for the end every 0.1 s.

### Four circles

In part 7 body and gripper go round together, the body 30 mm and the gripper 50 mm from the middle. Do two circles forward, then two in reverse.

A circle has 73 points at the angles w = 180, 185, ..., 175, 180 degrees; in reverse w = 180, 175, ..., 185, 180. Skip the first point: part 6 has already put body and arm there. For the other 72:

- **Legs:** Feet(`DEFAULT_POSE`; 30 cos w, 30 sin w, 0; 0, 0, 0; 0.04), then Wait(0.04).
- **Arm, in a thread of its own:** Arm(X0 + 0.05 cos w, 0.05 sin w, Z0, 0.04), then a pause of 0.04 s. This one pause is exact, because the thread looks at the clock without sleeping.

The time of the service call comes on top of the arm's pause, so the arm falls behind the legs. The next circle begins when the arm is through.

### Up, down and turn, then ten tilts

In parts 11 and 12 the feet stay in place, and each movement of the body takes 0.5 s and is followed by Wait(0.5).

**Part 11** plays these four twice: Tilt(0, 0, 30; 0, 0, -20; 0.5), Tilt(0, 0, -30; 0, 0, 20; 0.5), Tilt(0, 0, 30; 0, 0, 20; 0.5), Tilt(0, 0, -30; 0, 0, -20; 0.5). Beside it the arm does Wave(500) four times.

**Part 12** plays ten Tilt(0, 0, 0; rx, ry, 0; 0.5), with (rx, ry) in degrees: (0, 10), (-10, -10), (10, -10), (10, 10), (0, 10), (10, -10), (-10, -10), (-10, 10), (10, 10), (0, -10). The maker's names call this list a walk in a
diamond with shifts, but the program uses the numbers as turns. Copy the turns.

Beside part 12 the arm waves in a second way: Arm(X0, 0, Z0 + e, 0.5) with 19 = v, then Wait(0.5), for the nine pairs (e, v): (0.03, 500), (-0.03, 400), (-0.03, 500), (0.03, 600), (0.03, 500), (-0.03, 600), (-0.03, 500), (0.03, 400), (0, 500).

## The second dance

`dance_2` moves the legs only. After tilts and a turn of the body it walks a square, a triangle, a diamond and two circles, always with the ripple gait. It needs free floor on all sides.

1. **Start:** Pose(`DEFAULT_POSE`, 1.0); Wait(1.2).
2. **Tilts:** Tilt(0, 0, 0; rx, 0, 0; 0.8), then Wait(1.0), for rx = 15, -15, -15, 15.
3. **Body turn,** the feet in place:
   1. Pose(`DEFAULT_POSE_M`, 0.8); Wait(0.8).
   2. Feet(`DEFAULT_POSE_M`; 0, 0, -0.3; 0, 0, -0.5; 1.0); Wait(1.0). The shift is 0.3 mm, the turn 0.5 rad.
   3. Feet(`DEFAULT_POSE_M`; 0, 0, 0.3; 0, 0, 0.5; 1.0); Wait(1.0).
   4. Feet(`DEFAULT_POSE_M`; 0, 0, 0; 0, 0, 0; 1.0); Wait(1.0).
4. **Square, triangle and diamond:** parts 4 to 6 of the table below.
5. **Stand,** part 7: Pose(`DEFAULT_POSE`, 1.0); Wait(1.2).
6. **Two circles:** part 8 of the table.
7. **End,** part 9: the common end.

Every walk is a Walk(1, 35, 15, dir, t, n). The table gives one walk for each direction:

| Part | dir, in this order | t | n | After the last walk |
|---|---|---|---|---|
| 4. Square | 0, 90, 180, 270 | 0.5 | 4 each | Wait(0.5) |
| 5. Triangle | 90, -45, -135, 90 | 0.5 | 3, 6, 6, 3 | Wait(0.5) |
| 6. Diamond | 45, -45, -135, 135 | 0.5 | 4 each | nothing |
| 8. First circle | 0, 20, 40, ..., 340 | 0.4 | 1 each | Wait(0.5) |
| 8. Second circle | 0, -20, ..., -340 | 0.4 | 1 each | Wait(0.5) |

The body turn is where the original [forgets a stop](#what-a-rebuild-should-not-copy).

How this is known: Hiwonder's code, `perform_actions.py` on the robot; not tried.

## The third dance

`dance_3` keeps the feet in place and tilts the body round, in circles that first grow and then shrink. It begins with Wait(0.8) and sends no stance. Every pose is Feet(`DEFAULT_POSE_M`; 0, 0, 0; tx, ty, 0; t), where the original
names only the axes `xy`.

A pose depends on two numbers: the angle i in degrees, which says where in the circle the body is, and the size j, which has no unit. From them follow the amplitude A and the turns tx and ty, all in rad:

- `tx = A sin(i)`, `ty = A cos(i)`.
- While the circles grow, `A = 0.018 (j + 2 (i - 90)/360)`.
- While they shrink, `A = 0.018 (j - 2 (1 - (i - 90)/360))`.

The time t is 0.03 s, except 0.5 s for the very first pose. The steps are:

1. **Growing,** for j = 7, 9, 11, 13, 15, 15, 15: begin with i = 90. While i is at most 450, set i = i + 4 + 0.3 j, work out the pose from the new i, send it with t, and Wait(t).
2. **Shrinking,** for j = 20, 18, 16, 14, 12, 10, 8: begin with i = 450. While i is at least 90, set i = i - 4 - 0.3 j, work out the pose from the new i, send it with t, and Wait(t).
3. **End:** Pose(`DEFAULT_POSE_M`, 1.0); Wait(1.0). Then clear the note and the flag, and publish true.

The first step gives 339 poses and the second 318. The largest tilt is 20.6 degrees, at the first pose of the shrinking part.

Afterwards the robot stands 25 mm higher than the walking program (`/controller`) believes, because that program did not send the stance. Its [next walk or posture](walking-program-commands.md#play-a-stored-motion-controllerrun_actionset) therefore
starts with a jump back.

How this is known: Hiwonder's code, `perform_actions.py` on the robot; not tried.

## Check your copy

The tests compare what your program sends with what the original sends, so no robot is needed. Put a stand-in in the place of the servo program that only records messages; then nothing moves. It must offer the service
`/controller_manager/init_finish`, because the arm calculation waits for it, and [publish servo states](manipulator-kinematics-program.md#check-your-copy), because without them the arm calculation answers with empty lists.

### Arm places in the tests

These answers were worked out with the arm's link lengths for pitch 0. The service cuts to whole counts, so allow 1 count of difference:

| Place (x, y, z) in m | Servos 19, 20, 21, 22 | Gripper |
|---|---|---|
| X0, 0, 0.30 | 500, 704, 91, 329 | level |
| X0, 0, 0.33 | 500, 635, 229, 260 | level |
| X0, 0, 0.27 | 500, 748, 2, 365 | 2 degrees down |
| X0 - 0.12, 0, 0.30, the end of Reach(0, -0.1) | 500, 848, 270, 42 | 9 degrees up |
| X0 - 0.05, 0, 0.30 | 500, 786, 138, 199 | level |
| X0 - 0.03, 0, 0.30 | 500, 762, 108, 254 | level |
| X0, 0.15, 0.30 | 674, 553, 153, 417, or the other elbow posture 674, 207, 846, 71 | level |

In two rows the gripper is not level, because the service [searches](manipulator-kinematics-program.md#the-search-for-a-pitch) for the nearest pitch that works. In the third row a level gripper would need 124 degrees at the elbow,
and 120.2 is its limit. In the last row the service takes the posture nearer to the present one.

### Poses of the third dance

Compare the turns (tx, ty) in rad at the start, at the change from growing to shrinking, and at the end:

| Pose | i | tx, ty | Time |
|---|---|---|---|
| 1 | 96.1 | 0.12589, -0.01345 | 0.5 |
| 2 | 102.2 | 0.12435, -0.02688 | 0.03 |
| 339, the last growing one | 455.5 | 0.30514, -0.02938 | 0.03 |
| 340, the first shrinking one | 440 | 0.35355, 0.06234 | 0.03 |
| 657, the last one | 85.2 | 0.10714, 0.00900 | 0.03 |

The whole dance takes about 29 s with waits of 0.02 s steps. A copy that waits exactly 0.03 s after each pose needs only about 22 s, and is wrong.

### Counts of the first and second dance

For these two, count the calls. Replace the walking object by one that records its calls, and let a stand-in answer the arm service at once. The recording object sets `stopped` after n steps of their
[real length](#walks): 0.6 s for each step of 0.5 s, and 0.48 s for each of 0.4 s. After `stop_running` it sets `stopped` within a few tenths of a second:

| Counted | `dance_1` | `dance_2` |
|---|---|---|
| `set_step_mode` | 8 | 48 |
| `set_pose_base` | 290 | 3 |
| `transform_pose_euler` | 23 | 4 |
| `set_build_in_pose` | 4 | 4 |
| `stop_running` | 3 | 1 |
| requests to the arm service | 477 | 0 |
| messages with arm servos | 480, of which 3 hold servo 19 alone | 0 |
| time | about 57 s | about 60 s |

### The dances by topic

This test shows that the exchange with the walking program works. Keep the recording stand-in in place of the servo program.

1. Publish `dance_3` on `/perform_actions/actions`. `/action_complete` gives false at once and true at the end.
2. Publish `dance_3` again and `stop` during it. The true must come within about 0.1 s.
3. Send another `stop` now, then `dance_3` again. It plays in full.
4. Publish `dance_2` and, 7 seconds later, `stop`. In a repaired copy no walk follows and the true comes. The original [goes on with its walks](#the-second-dance-forgets-a-stop-that-comes-while-it-turns-the-body).
5. Publish `dance_1` and, 24 seconds later, while it circles, `stop`. After the true no message for the arm's servos may follow. If one does, your dance did not wait for its arm thread.

A copy that waits for its last stance, as [advised below](#smaller-faults), needs about 1 s more for `dance_1` and `dance_2` than the table says.

How this is known: worked out on 2026-12-29 from the rules above with a small program of our own, and the arm places from the link lengths and limits in the maker's `transform.py`. The counts and times come from running the maker's
`perform_actions.py` on a PC against such stand-ins. The test by topic follows from the code.

## What a rebuild should not copy

Five things in the original are faults. The first can surprise somebody who stands beside the robot, because the dance goes on after a stop.

<!-- BEGIN GENERATED problems page=rebuild/app-programs-dances.md -->
### The second dance forgets a stop that comes while it turns the body

- **Affects:** `dance_2` of `/perform_actions`
- **What you see:** By the code a `stop` that arrives during the body turn, about 5 to 9 seconds after the start, ends only that turn. All servos jump to the stored pose `init_pose`, and then the dance goes on with its walks. From then on another dance can be started beside it, and both move the legs.
- **Why:** The turn is a small dance of its own inside the second one. At its end it notes that no dance runs and clears the request to stop, although the outer dance has not looked at it yet. The pose played after the stop reports true on `/action_complete`, so `/controller` passes on the next dance as well.
- **What to do:** Send `stop` a second time on `/controller/run_actionset`, about a second after the first. In a rebuild let only the outermost dance clear the request and the note.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state (inside the container); [maker-code](../overview/references.md#maker-code) src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state
<!-- END GENERATED -->

### Smaller faults

The other four concern a neighbor that does not answer and the way a dance ends:

- **The wait for the arm service has no time limit and no pause.** If `/arm_kinematics` is gone, the dance hangs and `stop` does not help. Wait at most about 3 s, look at the stop flag meanwhile, and then
  go on without this arm message, as after an empty answer. The number is a suggestion.
- **A stopped `dance_3` leaves the body tilted.** Take the stance `DEFAULT_POSE_M` there too.
- **True comes before the last stance is reached.** Wait for its 1.0 s first, so that no motion begins while the legs still move. After a `stop` keep that wait short, because the walking program plays its start pose 0.5 s later
  whatever you publish.
- **A program that is ended leaves the legs in mid-step.** Keep ROS up [as the other programs do](app-programs-launch-files.md#end-a-program-with-a-stop). Then set the stop flag, let the dance do its own end, and wait 1.0 s for its last stance
  before you shut ROS down. That stance takes the place of the stop `gait` 0, which reaches only the walking object of `/controller` and not yours.

How this is known: Hiwonder's code, `perform_actions.py` and `move_controller.py`; not tried. The repairs are advice of this page.

## What it must copy to stay compatible

The movements are yours to change, but the walking program and the phone app rely on these points:

- The names `dance_1`, `dance_2`, `dance_3` and `stop` in `action_path` on `/perform_actions/actions`.
- False on `/action_complete` before the first motion, and true after every end, because `/controller` starts no further motion after a false.

The original has no `init_finish` service, the sign by which [many of the robot's programs](ros-setup-processes.md) say that they are ready. Leave it out in yours too.

How this is known: Hiwonder's code, `perform_actions.py` and `move_controller.py`.

**Next:** [picture helpers](maker-libraries-picture-helpers.md), the first of two pages on the modules that the maker's examples and voice programs import. The programs of the package `app` end here.

## Open questions

The sequences are complete, so a copy can be written and tested without the robot. How the dances look and how far they carry the robot was never seen; until then, keep the floor free.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The first dance:** play each dance first on a stand with the feet clear and hands off, then on a free floor away from edges with somebody ready to catch the body, and enter how long each dance takes and how far the robot ends from its start.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
