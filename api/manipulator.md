<!--
title: Manipulator
description: "How to move the arm and its gripper from a program -- joint commands, the gripper, the calculation between a gripper position and joint values, the working area, and the stored poses."
part: api
status: draft
order: 5
group: Use the robot
-->
# Manipulator

The manipulator, the robot's arm with its gripper, grips things and aims the depth camera, which sits on it. Five joints in a row place and turn the
gripper, and a sixth servo opens and closes it. The picking examples, the dances and most modes of the phone app use it. Your program moves it by sending positions to
the same servo program that also moves the legs. A second program, the arm calculation, works out which positions bring the gripper to a wanted place. Remember one consequence: nothing checks
whether the arm will hit the body, the legs or the floor, and nothing reports whether it arrived. Both are up to you.

This page rests on the programs of the maker, Hiwonder, among them the compiled arm calculation, from which the example answers were worked out. Servo numbers and position limits were read from the examined robot.
None of the commands below has been typed on the robot.

Read first: [servo control](servo-control.md), which explains the topic that carries every arm command.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the arm from the side with its joints and the numbers of their servos. It stands straight up, which is position 500, the middle, for servos 19 to 23.
The red arrows show which way each joint turns when its position rises. On this page you need the lengths on the left, because the arm calculation uses them. Those on the
right belong to the maker's [robot model](../hardware/mechanical.md#arm-and-gripper).

![The arm from the side, straight up at angle zero, with its five joints, link lengths, camera and gripper](../images/mechanical/arm-from-the-side.svg)

## How the gripper gets to a place

The second drawing follows one request from your program to those servos. The arm calculation only answers, so nothing moves until your program has sent the positions on.

```mermaid
sequenceDiagram
  participant P as Your program
  participant K as Arm calculation<br/>/arm_kinematics
  participant S as Servo program<br/>/controller_manager
  participant A as Servos<br/>19 to 24
  S-->>K: all the time: last commanded<br/>positions, not readings
  P->>K: place and pitch
  K-->>P: five positions,<br/>or an empty list
  Note over P: list empty?<br/>then stop here
  P->>S: positions and move time,<br/>on /servo_controller
  S->>A: positions, through<br/>board driver and<br/>control board
  Note over A: move, then hold
```

Say that the gripper should come to a place 15 cm ahead and 18 cm high, and be level there. Your program sends the place and the wanted pitch to the arm calculation
(`/arm_kinematics`). The pitch is the angle at which the gripper points below the level. The arm cannot be level at this place, so the calculation tries one pitch after another and succeeds at 35 degrees
down. It turns the joint angles into five servo positions, numbers from 0 to 1000. If several solutions exist, it takes the one nearest to where the arm was last sent. Then it answers, and its part is over.

Your program now sends the five positions to the servo program (`/controller_manager`) on `/servo_controller`. That is a topic, a named channel of [ROS 2](ros2-basics.md), the software through which the
robot's programs talk to each other. The servo program limits each position to 0 to 1000 and hands them to the board driver (`/ros_robot_controller`), which passes them to the control board, the maker's
board that drives the servos. The control board tells each servo its position and the time for the move. Each servo turns there and holds.

This has three consequences:

- **You do the second half yourself.** An answer that you do not send on moves nothing.
- **Nobody tells you where the arm really is.** The servo program publishes the positions that it last commanded, and the arm calculation starts from these.
- **An answer can ask for more than a servo gives.** The calculation does not know the limits stored in the servos. In this example it asks servo 21 for position 6, but that servo stops at 50. So the
  real gripper would end about 4 cm higher than asked.

How this is known: Hiwonder's code, the numbers worked out with it; the limit of servo 21 measured. The whole path is on [control layers](control-layers.md#how-a-command-reaches-the-servos), and the
inside of the calculation on [manipulator kinematics program](../rebuild/manipulator-kinematics-program.md).

## Moving the arm joint by joint

You need no calculation if you already know the positions, for example for a fixed pose. Positions are servo counts: 1000 counts are 240 degrees, and 500 is the middle. The first joint turns the whole arm,
the next three tilt it, the fifth rolls the wrist, and servo 24 moves the gripper. The table tells which way each one goes and at which positions the servo itself stops. The joint names are the ones that ROS 2 uses.

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,rising_counts_move,limit_low,limit_high where=group:arm sort=servo_id notes=no -->
| Servo ID | Joint | Higher counts move it | Lowest position | Highest position |
|---|---|---|---|---|
| 19 | joint1 (Hiwonder's code) | left (Hiwonder's document) | 20 | 980 |
| 20 | joint2 (Hiwonder's code) | backward (Hiwonder's document) | 0 | 1000 |
| 21 | joint3 (Hiwonder's code) | backward (Hiwonder's document) | 50 | 950 |
| 22 | joint4 (Hiwonder's code) | backward (Hiwonder's document) | 80 | 980 |
| 23 | joint5 (Hiwonder's code) | left (Hiwonder's document) | 50 | 950 |
| 24 | r_joint (Hiwonder's code) | open (Hiwonder's document) | 380 | 800 |
<!-- END GENERATED -->

For the tilting joints, "backward" means from upright toward the rear. So servo 20 leans the arm to the rear above 500 and to the front below 500, where the floor is
within reach. **Do not send servo 20 above 875 while the arm is straight,** although the servo accepts 1000. By the robot model the arm is then level to the rear, and
[at about 901 it hits the top plate](../rebuild/frame-and-legs.md#move-every-joint-by-hand). With the six-microphone array on the plate stay below 840, because the arm hits the array at about 858 and the model is good only to about 12 counts. With servo 21 or 22 bent
down to the rear the arm hits earlier (worked out, not tried on the robot). Folded the other way, with servo 21 at its low end, the arm of the examined robot was
[held back at about 920 counts](../rebuild/commissioning-joints.md#how-far-a-joint-may-go), most likely by the same plate.

The message below puts the arm in the pose in which the maker's programs carry it: folded back, with the camera looking ahead and down. After a normal start the arm already stands there; then change one number a
little to see a joint move. The robot's programs must be running. Keep hands and objects out of the arm's way. Then type this in [a shell in the container](ros2-basics.md#get-a-shell), the Docker container in which
ROS 2 runs (not tried on the robot):

```sh
ros2 topic pub --once /servo_controller servo_controller_msgs/msg/ServosPosition "{duration: 2.0, position_unit: 'pulse', position: [{id: 19, position: 500.0}, {id: 20, position: 720.0}, {id: 21, position: 130.0}, {id: 22, position: 150.0}, {id: 23, position: 500.0}, {id: 24, position: 500.0}]}"
```

The arm should reach the pose in two seconds and stay there. Look at the joints to be sure, because the published states change even if a servo did not get there. The move ends by itself. To halt it earlier, send
[`stop`](servo-control.md#move-joints-to-a-position) for the servos 19 to 24.

The arm can also be folded lower, which brings its weight down. With servos 19 to 23 at 500, 896, 62, 167 and 500 the examined robot stood up, walked, turned and lay down, and the arm stayed within 3 counts of its orders. This is not a
pose of the maker's, and it leaves little room: 896 is only about 5 counts short of where the straight arm meets the plate by the robot model. So bring servo 21 to 62 first, and lean servo 20 back last, in small steps.

Nothing compares the arm with the body, the legs or the floor, so approach a new pose in small steps. The arm and a walk use different servos, so both can run at once (inferred; not tried).

How this is known: servo numbers and limits measured on 2026-12-28; joint names and the pose from Hiwonder's code; directions from the
[maker's manual, chapter 2](../overview/references.md#maker-manual-chapter-2) page 44; the parts of the arm from the [maker's manual](../overview/references.md#maker-manual) section 1.3.5.3. Models, readings and all other
data of these servos are on [servos](../hardware/servos.md#every-servo-with-its-model-and-position-limits).
The count at which the folded arm was held back and the lower pose were measured on 2026-12-31 under [another program than the maker's](../overview/as-examined.md#readings-under-another-system)
([arm turned](../evidence/2026-12-31-arm-joint-ranges/README.md), [arm while walking](../evidence/2026-12-31-folded-posture-joints/arm-while-walking.csv)); the room left over the plate was not.

### How closely the arm reaches a position

A joint that has stopped is not exactly where you sent it. With an empty gripper the arm of the examined robot went through five poses, and half a second after each move every joint read within 1.7 degrees of its
target. That is good enough to point a camera, but it adds up over three tilting joints.

Servo 21 misses most, and by more or less depending on the side from which it comes. The maker's carrying pose above asks it for 130. Sent there from a lower number it stopped 4 to 9 counts early. From a higher number it went 2 counts too far, both times it was tried.
The camera sits beyond this joint, so 9 counts tilt its view by about 2 degrees, or 4 cm at a distance of 1 m.

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:arm -->
| What was measured | Robot | Result |
|---|---|---|
| distance of servo 21, the arm's second tilt joint (joint3), from its target at rest | standing or feet in the air | sent up to 130 it stops 4 to 9 counts short (up to 2.2 degrees); sent down to 130, 2 counts too far |
| distance of all arm joints from their targets after a move, five poses, empty gripper | standing | 0 to 1.7 degrees (0 to 7 counts) |

- **distance of servo 21, the arm's second tilt joint (joint3), from its target at rest:** The largest single reading was 10 counts (2.4 degrees). Sent from 53 to 62 with the robot on a box it hardly moved, five times of five; sent down to 62 from 500 it stopped within 1 count. Whenever it was off by more than 3 counts it had been sent up, toward the straight arm. Why this joint stops so early was not looked into.
- **distance of all arm joints from their targets after a move, five poses, empty gripper:** The 1.7 degrees belong to servo 21; every other joint was within 0.7. The body's tilt changed by no more than 0.2 degrees. Read from the servos, so bending and play are not in it, and the gripper held nothing.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

So read the servos when the angle matters, instead of taking the command for it. Do not wait for the exact count, because this joint may never get there. If you need the same place every time, let servo 21 always arrive from the same side.

How this is known: measured on 2026-12-30 and 2026-12-31 on one robot, on its battery, while the computer ran another system than the maker's and another program than the maker's held the serial port
([on a box](../evidence/2026-12-30-servos-following-in-the-air/README.md), [on the floor](../evidence/2026-12-31-servos-under-weight/README.md)). The effect on the camera is calculated.

## Opening and closing the gripper

The gripper is one more servo, number 24, so you command it with the same message. A higher number opens it further. The table shows the positions that matter: the two limits of the servo and the three that the maker uses.

| Position of servo 24 | What it is |
|---|---|
| 380 | the lower limit stored in the servo; it closes no further |
| 450 | closed on the colored block of the maker's picking program |
| 500 | the arm's rest pose |
| 700 | open, before the same program grips |
| 800 | the upper limit stored in the servo; do not go this far |

**Do not open the gripper to 800, although the servo accepts it.** How its opening was worked out is on [arm parts](../rebuild/frame-arm-parts.md#how-far-you-may-open-it):

<!-- BEGIN GENERATED hazards id=gripper-opens-too-far -->
- HAZARD: **The gripper can open so far that its gears part.** Do not command servo 24 to more than 700 counts, neither in a test nor to find its end. By the robot model the last teeth of the two gear links leave each other when the links stand about 100 degrees from straight ahead. The servo's own upper limit of 800 can turn them that far, and on the examined robot nothing in the gripper stopped the servo before it, so neither protects the gripper. The right finger is then no longer driven, and the teeth can meet again in a wrong place. Stay between 450 and 700, the positions that the maker's programs use. To find the closed end go down in steps of 10 and stop when the servo no longer follows. To recover: Rest the body and the arm on a support, switch the robot off, and turn both gear links by hand to the same angle before their teeth meet again. The parting of the teeth is worked out from the robot model. On the examined robot servo 24 went to 799 counts once and to 791 twice on 2026-12-31, with empty jaws and under another program than the maker's, and followed its orders back. Whether both fingers moved together up there was not looked at. (Known by: inferred.)
<!-- END GENERATED -->

You will feel no stop at 700. With empty jaws the servo of the examined robot was ordered beyond both its limits. It closed to 380 and opened to 799, and nothing in the gripper held it back before. Later that day it followed its orders as before. But a servo reports only its own shaft,
and nobody looked whether both fingers still moved together. So this is no proof that the way to 800 is safe.

Do not grip by millimeters. By the robot model the gap between the jaws is 26 mm at 450 and 36 mm at 500, but the openings of the real gripper have not been measured
([opening of the gripper](../hardware/mechanical.md#opening-of-the-gripper)). Find the position for your object in small steps instead.

Nothing reports that something is held. What the servo does when it closes on an object is not known either. So do not let it press for long, because a stalled joint, one that is held still against its command, can
ruin the servo.

An example message for servo 24 alone is on [servo control](servo-control.md#move-joints-to-a-position).

How this is known: limits measured; the turn to both limits on 2026-12-31, robot lying, under another program than the maker's ([motor-test.csv](../evidence/2026-12-31-arm-joint-ranges/motor-test.csv)). The other three positions are from Hiwonder's code (`src/example/example/navigation_transport/automatic_pick.py`). So is the direction: in `joystick_control.py` the button
that the manual calls "gripper open" adds to the position. The gaps and the parting of the teeth are worked out from the maker's robot model.

## Coordinates and working area

To send the gripper to a place instead of moving joint by joint, you first need to know from where the place is counted. Positions are in meters: x ahead, y to the left, z up. The origin lies on the axis of
servo 19, 0.195 m below the axis of servo 20. That is about the height of the floor when the robot stands in its standard stance (inferred).

The place means a point 0.167 m from the axis of servo 22 along the gripper, close to the tips of the closed fingers (inferred). The robot model ends the arm at another point,
[37 mm short of this one](../hardware/mechanical.md#where-the-arm-ends), so do not mix the two. With a pitch of 0 the gripper is level. A positive pitch points it down, and 90 is straight down.

These are the lengths that the calculation uses, on the left of the first drawing:

| Length used in the calculation | Value (m) |
|---|---|
| origin to the axis of servo 20 | 0.195 |
| servo 20 to servo 21 | 0.08 |
| servo 21 to servo 22 | 0.08 |
| servo 22 to the point that is meant | 0.05186 + 0.115 |

By these lengths the point reaches at most 0.327 m from the axis of servo 20, with the arm stretched out, and so up to 0.522 m high (inferred). Where the arm hits the body, the legs or
the floor is not known, except for [each joint moved alone](../rebuild/frame-and-legs.md#move-every-joint-by-hand) and for the arm [leaned back with the elbow folded](#moving-the-arm-joint-by-joint). A place within reach can therefore still be one that the arm must not go to.

The services `/arm_kinematics/set_link` and `/arm_kinematics/set_joint_range` change the lengths and the joint ranges of the calculation until the program ends. They do
not limit commands on `/servo_controller`.

The camera's place on the arm, and which joints move it, are on [depth camera](../hardware/depth-camera.md#mounting-and-axes). The frames, the coordinate systems of all parts of the robot, are on
[sensor interfaces](sensor-interfaces.md#coordinate-frames), and the formulas are on [manipulator kinematics program](../rebuild/manipulator-kinematics-program.md#from-angles-to-a-place).

How this is known: lengths and origin from Hiwonder's code (`src/driver/arm_kinematics/arm_kinematics/transform.py`); the axes and the sign of the pitch from the maker's compiled calculation
(`inverse_kinematics.so`). That the origin is near the floor and the point near the fingertips is inferred from the maker's robot model.

## From a gripper position to joint values

With these coordinates you can ask for a place. The service `/arm_kinematics/set_pose_target` answers with the servo positions for it. A service is a request that gets one reply. Despite its name this one moves nothing, so
you can try it at any time while the robot's programs run.

You give the place, the wanted pitch in degrees, and a range of pitch angles in which it may search. If the wanted pitch cannot be reached, it takes the nearest one that can, in steps of 1 degree. For one pitch and no
other, give it as both ends of the range. Always send three numbers in `position` and two in `pitch_range`, because a shorter list
[ends the program](#a-request-with-too-few-numbers-ends-the-arm-calculation).

This request asks for the place of the example above, 15 cm ahead and 18 cm high, level if possible, as in the maker's own demonstration (not tried on the robot):

```sh
ros2 service call /arm_kinematics/set_pose_target arm_kinematics_msgs/srv/SetRobotPose "{position: [0.15, 0.0, 0.18], pitch: 0.0, pitch_range: [-90.0, 90.0], resolution: 1.0}"
```

By the code the reply holds these fields:

- **`pulse`** is 500, 707, 6, 265, 504: the positions of servos 19 to 23, in this order.
- **`rpy`** is 1, 35, 0: roll, pitch and yaw in degrees. The second number says which pitch was found, here 35 degrees down.
- **`success`** is always true, also when the place cannot be reached. **Then `pulse` is empty, so check `pulse` before you use it.**

The last position is 504 and not 500 because the program takes `resolution` [as a turn of the wrist](#the-arm-position-service-turns-the-wrist-by-the-value-of-resolution). Send `resolution: 0.0` to keep the wrist straight.

Before you move the arm, compare the five positions with the limits in the [table of the joints](#moving-the-arm-joint-by-joint). This answer fails the test, because it wants servo 21 at 6 and that servo stops at 50. If an answer
passes, send its positions on `/servo_controller` yourself, with a long move time at first.

Two services answer the opposite question. `/arm_kinematics/set_joint_value_target` tells where the gripper would be for five given positions. `/arm_kinematics/get_current_pose` tells where it is, worked
out from the last commanded positions and not from a reading. Neither moves the arm. The first is also the way to check an answer of `set_pose_target`, which is [wrong for a few places](#known-problems).

How the search works, and more requests with their answers, are on [manipulator kinematics program](../rebuild/manipulator-kinematics-program.md).

How this is known: [Hiwonder's code](../overview/references.md#maker-code) (`search_kinematics_solutions_node.py` and `kinematics_control.py` in `src/driver/arm_kinematics`). That the services exist after a normal
start is measured (`ros-services.txt` of 2026-12-29).

## Stored motions that move the arm

Instead of numbers you can also ask for a motion by its name. But **every motion stored on the robot holds positions for the legs too,** also those made for the arm, such as `garbage_pick` and `navigation_pick`. So
playing one brings the legs to the stance it was made in. Play it only when the robot stands, with free space around it. To move the arm alone, send its servos their positions, as above.

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

The motions are listed on [stored motions](stored-motions.md#which-motion-to-use). To play one, publish its name on
[`/controller/run_actionset`](walking.md#controllerrun_actionset-topic); how to stop it and how to tell that it has ended stand there.

One stored motion plays without you, and that is why the arm moves at power-on. The program `/init_pose` plays the motion `init` once at every start. It puts the legs in the standard stance and the arm in the pose of the
[first message above](#moving-the-arm-joint-by-joint). Its [settings](#settings-of-the-start-pose) can name another motion.

### Make a motion of your own

If none of the stored motions fits, make one with the maker's motion editor on the robot's desktop. The [motion control course](../overview/references.md#maker-manual-chapter-2) section 2.11 and section 2.12 describes it.

HAZARD: the editor's button for posing by hand makes all servos limp, so the robot drops. Support the body and the arm first.

A motion is one file with the ending `.d6a` in `/home/ubuntu/software/actionset_editor/ActionGroups`. It is an SQLite database with one table, `ActionGroup`. Each row holds a number, a time in milliseconds and 24 positions in
counts, for servos 1 to 24. The exact layout, and how a program writes such a file, are on [stored motion files](../rebuild/stored-motion-files.md).

How this is known: Hiwonder's code and the robot's own files, read; that the start plays `init` is measured (`ros-parameters.txt` of 2026-12-29). What `garbage_pick` and `navigation_pick` do is inferred from their names and positions.

## Maker's programs that use the arm

Your program is not the only one that commands the arm. The maker's programs also move it when the robot starts, when somebody enters a mode of the phone app, and when somebody presses START on the gamepad. So
leave the app and the gamepad alone while your own program uses the arm.

The programs are listed on [maker applications](maker-applications.md). The maker's [arm course](../overview/references.md#maker-manual-chapter-8) explains those that work with the camera. If you want to build on them:

- [Python libraries](python-libraries.md#arm-motion-library) has the calls that a Python program can make directly.
- [Picking a block](../rebuild/example-programs-transport-picking.md#the-arm-sequences) has the arm poses, waits and camera offsets of the picking examples.

How this is known: Hiwonder's code.

## Planned motion with collision checks

None of the ways above looks for obstacles. A planner does: MoveIt 2, a motion planning program for ROS 2, is meant to run on a second computer and not on the robot. MoveIt 2 itself is installed in the container, but the maker's set-up for
this arm, the package `robot_moveit_config`, is not on the examined robot. It is in Hiwonder's public code and in its [simulation package](../overview/references.md#maker-simulation-package).

The first step below starts programs that command the legs and the arm:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

Put the robot on a stand with its legs free and nothing within reach of the arm, and have somebody at the power switch. No message ends a plan early, so the switch is the only quick stop, and it lets the arm drop.
By the manual ([simulation course](../overview/references.md#maker-manual-chapter-10), section 10.4.9) the real arm follows the plan like this (not tried on the robot):

1. On the robot, [stop the robot's programs](../software/operations.md#stop-the-robots-programs) and start the servo and walking programs alone:
   `ros2 launch controller controller.launch.py`.
2. On the other computer, in the same network and with the same [ROS domain number](ros2-basics.md#settings-that-must-match), start
   `ros2 launch robot_moveit_config demo.launch.py` and press "Plan & Execute".

The plan reaches the arm through the action `/arm_controller/follow_joint_trajectory` (inferred). An action is a long-running request in ROS 2. This one has two limits: it [leaves out servo 23](#the-arm-trajectory-action-does-not-move-joint5), and it
refuses to be canceled (inferred), so keep the arm's surroundings free until the plan has ended. Afterwards [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

The set-up knows [four named poses](#poses-for-planned-motion-not-on-the-robot): `reset` and `init` for the arm, and `open` and `close` for the gripper. How MoveIt 2 itself works is in the [MoveIt 2 manual](../overview/references.md#moveit2-documentation).

How this is known: the missing package measured (`ros-packages.txt` of 2026-12-29); the action from Hiwonder's code; the steps from the maker's manual.

## Known problems

The worst for a program of your own is a request with a list that is too short: it ends the arm calculation, and every later request waits without end. All six were read from the code and have not been seen on the robot.

<!-- BEGIN GENERATED problems page=api/manipulator.md -->
### The arm trajectory action does not move joint5

- **Affects:** `/arm_controller/follow_joint_trajectory`
- **What you see:** By the code a trajectory for the arm moves joints 1 to 4 only; positions given for `joint5` (servo 23) are dropped without a message.
- **Why:** The settings file of the servo program lists `joint4` twice and `joint5` not at all.
- **What to do:** Move servo 23 through `/servo_controller`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/config/servo_controller.yaml, arm_controller; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback

### The arm position service replies success even without a solution

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** The service moves nothing, although its name says "set"; it only returns servo positions. `success` is always true. If the position cannot be reached, the list `pulse` is empty.
- **Why:** The program writes true into the reply in every case.
- **What to do:** Test whether `pulse` is empty, then send the positions yourself on `/servo_controller`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, functions set_pose_target and set_pose_target_srv

### The arm position service turns the wrist by the value of resolution

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code a request with `resolution` 1.0 gives 504 instead of 500 for servo 23 and an `rpy` that begins with 1.0. The step of the search stays 1 degree, whatever you send.
- **Why:** The service hands the value over as the fourth argument of the maker's calculation, which is the roll of the gripper; the step is the fifth.
- **What to do:** Send `resolution` 0.0, or set servo 23 yourself.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik

### The arm calculation is wrong when the wrist stands over the turning axis

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code, for a place about 0.167 m from the axis of servo 19 with a level gripper, the answer can hold 500 for servo 19 although the place lies to the side, or the search takes another pitch. Example: 0.16686, 0.01, 0.33 gives 500 instead of 514, so the gripper ends 1 cm beside the place.
- **Why:** If servo 22 comes within 1 mm of that axis, the calculation sets the turning angle to 0 or drops the solution.
- **What to do:** Check the answer with `/arm_kinematics/set_joint_value_target`, or ask for a place 1 cm nearer or farther.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, functions getTheta1 and getTheta2

### For a few exact places the arm calculation answers 0 for servo 20

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code, a place that needs the lower part of the arm exactly level and pointing back can get 0 for servo 20 although 875 is right. Example: 0.08686, 0, 0.275 with pitch 0. Sent to the servos, the lower part of the arm would point ahead and down instead of back.
- **Why:** The calculation takes a turn of +180 degrees for servo 20, which is outside its range, instead of the equal one of -180 degrees, and the service then limits the position -625 to 0.
- **What to do:** Before you send positions, hand them to `/arm_kinematics/set_joint_value_target` and compare the place with the one you asked for. Otherwise ask for a place 1 mm higher or lower.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function getTheta2; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target

### A request with too few numbers ends the arm calculation

- **Affects:** `/arm_kinematics/set_pose_target`, `/arm_kinematics/set_joint_value_target`, `/arm_kinematics/get_current_pose`
- **What you see:** By the code fewer than three numbers in `position`, two in `pitch_range` or five in `joint_value` end the program `/arm_kinematics`, and so does `get_current_pose` before the first servo state. The dances and the examples then wait for answers without end.
- **Why:** The error is not caught in the service, and ROS 2 passes it on to the main program.
- **What to do:** Check the length of every list before you send it. If it happened, start the robot's programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode; [maker-code](../overview/references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik; [ros2-rclpy-source](../overview/references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class SingleThreadedExecutor
<!-- END GENERATED -->

## Reference

These tables hold every exact name, for looking up: first the services and actions, then the settings of the start pose, and last the poses that the robot itself does not have.

### All interfaces of the arm

Pick a service by what you want to know; none of the eight moves the arm. `/arm_kinematics/set_pose_target` and `/arm_kinematics/get_current_pose` need the servo states of `/controller_manager`, because they start
from the last commanded positions. What each replies and how each fails is on [ROS 2 services](ros2-services.md#calling-a-service-needs-reply-and-failure).

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect where=page:api/manipulator.md -->
| Service | Type | Effect |
|---|---|---|
| /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | Calculates the servo positions that bring the gripper to a point at a given pitch. In spite of its name it moves nothing: send the result on /servo_controller. |
| /arm_kinematics/set_joint_value_target | arm_kinematics_msgs/srv/SetJointValue | Calculates where the gripper would be for given positions of the five arm servos. It moves nothing. |
| /arm_kinematics/get_current_pose | arm_kinematics_msgs/srv/GetRobotPose | Calculates where the gripper is from the last commanded arm positions, not from a reading of the servos. |
| /arm_kinematics/get_link | arm_kinematics_msgs/srv/GetLink | Reads the lengths of the arm's parts that the calculation uses. |
| /arm_kinematics/set_link | arm_kinematics_msgs/srv/SetLink | Changes the lengths of the arm's parts that the calculation uses. It moves nothing, but later results change. |
| /arm_kinematics/get_joint_range | arm_kinematics_msgs/srv/GetJointRange | Reads the smallest and largest angle of each arm joint that the calculation allows. |
| /arm_kinematics/set_joint_range | arm_kinematics_msgs/srv/SetJointRange | Changes the smallest and largest angle of each arm joint that the calculation allows. It moves nothing, and it does not limit commands on /servo_controller. |
| /arm_kinematics/init_finish | std_srvs/srv/Trigger | Does nothing; that it exists tells that the node has finished starting. |

- **/arm_kinematics/init_finish:** The maker's programs wait until the service exists and do not call it.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Two actions, one for the arm and one for the gripper, do move the robot. Each takes a list of points and is carried out by the servo program (`/controller_manager`). It reports success once the time of the last point has passed,
whether or not the joint got there, because it does not measure that. Neither can be canceled (inferred).

<!-- BEGIN GENERATED table file=data/api/actions.yaml columns=name,type,goal where=page:api/manipulator.md -->
| Action | Type | Goal |
|---|---|---|
| /arm_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | Move the arm joints 1 to 4 through a list of points: joint angles in radians, each with the time from the start. The goal must name joint1, joint2, joint3 and joint4. |
| /gripper_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | Move the gripper through a list of points: joint angles in radians, each with the time from the start. The goal must name r_joint. |

- **/arm_controller/follow_joint_trajectory:** Points at the same time as the one before are skipped without a word, a first point at time 0 too. A later point without positions sends every joint of the group to angle 0; a point with too few of them aborts the goal before anything moves. A start time in `trajectory.header.stamp` is honored: 0 means now. Angles beyond the servo's range are cut to it without a word. The maker's settings file lists joint4 twice and joint5 not at all, so this action does not turn the gripper joint 5; use /servo_controller for it.
- **/gripper_controller/follow_joint_trajectory:** Points at the same time as the one before are skipped without a word, a first point at time 0 too. A later point without positions sends every joint of the group to angle 0; a point with too few of them aborts the goal before anything moves. A start time in `trajectory.header.stamp` is honored: 0 means now. Angles beyond the servo's range are cut to it without a word.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The arm has no topic of its own; it uses [`/servo_controller`](servo-control.md#move-joints-to-a-position).

How this is known: Hiwonder's code; that an action cannot be canceled is inferred from it.

<details>
<summary>Fields of the arm's services and actions, with units and allowed values</summary>

Known by Hiwonder's code, every row.

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=interface,part,field,unit,allowed,meaning where=page:api/manipulator.md -->
| Used on | Part of | Field | Unit | Values | Meaning |
|---|---|---|---|---|---|
| /arm_kinematics/set_pose_target | request | position | m | three numbers: x, y, z | Where the gripper should be. |
| /arm_kinematics/set_pose_target | request | pitch | degrees | -180 to 180; positive points down, 90 straight down | Pitch of the gripper that is tried first. |
| /arm_kinematics/set_pose_target | request | pitch_range | degrees | two numbers, lowest and highest; the maker's programs use -180 and 180, or -90 and 90 | Range in which another pitch is looked for if the first has no solution. |
| /arm_kinematics/set_pose_target | request | resolution | degrees | 0 for a wrist that is not turned; the maker's programs send 1.0 | Meant as the step of that search, but taken as the roll of the gripper. |
| /arm_kinematics/set_pose_target | request | duration | does not apply | ignored | Not read by the node; it moves nothing. |
| /arm_kinematics/set_pose_target | reply | success | does not apply | always true | Says nothing about the result. |
| /arm_kinematics/set_pose_target | reply | pulse | servo counts | five numbers from 0 to 1000 for servos 19 to 23, or empty if there is no solution | The positions to send on /servo_controller. |
| /arm_kinematics/set_pose_target | reply | current_pulse | servo counts | five numbers, or empty | The last commanded positions of the same servos. |
| /arm_kinematics/set_pose_target | reply | rpy | degrees | three numbers, or empty | Roll, pitch and yaw that the gripper will have. |
| /arm_kinematics/set_pose_target | reply | min_variation | servo counts | 0 and up; 0 also without a solution | Sum of the moves of the five servos. |
| /arm_kinematics/set_joint_value_target | request | joint_value | servo counts | five numbers from 0 to 1000, for servos 19 to 23 | The arm positions to calculate the pose for. |
| /arm_kinematics/set_joint_value_target | reply | success | does not apply | always true | Says nothing about the result. |
| /arm_kinematics/set_joint_value_target | reply | solution | does not apply | true or false | Whether a pose was found; without one `pose` holds zeros, and 1 in `orientation.w`. |
| /arm_kinematics/set_joint_value_target | reply | pose | m; the orientation is a quaternion | x ahead, y left, z up; the gripper's own x lies along it, and a level gripper straight ahead has the orientation 0, 0, 0, 1 | Where the gripper is with the given positions. |
| /arm_kinematics/get_current_pose | reply | success | does not apply | always true | Says nothing about the result. |
| /arm_kinematics/get_current_pose | reply | solution | does not apply | true or false | Whether a pose was found; without one `pose` holds zeros, and 1 in `orientation.w`. |
| /arm_kinematics/get_current_pose | reply | pose | m; the orientation is a quaternion | x ahead, y left, z up; the gripper's own x lies along it, and a level gripper straight ahead has the orientation 0, 0, 0, 1 | Where the gripper is with the last commanded positions. |
| /arm_kinematics/get_joint_range | reply | data.joint1 to data.joint5, each .min and .max | degrees | by the maker's file at the start: joints 1, 3 and 5 from -120 to 120, joint 2 from -180 to 0, joint 4 from -200 to 20, each widened by 0.2 | Range of the joint that the calculation allows. |
| /arm_kinematics/set_joint_range | request | data.joint1 to data.joint5, each .min and .max | degrees | not checked | Range of the joint that the calculation allows. |
| /arm_kinematics/get_link | reply | data.base_link, data.link1, data.link2, data.link3, data.end_effector_link | m | five lengths | Height of the base, the three parts of the arm, and the gripper. |
| /arm_kinematics/set_link | request | data.base_link, data.link1, data.link2, data.link3, data.end_effector_link | m | not checked | Height of the base, the three parts of the arm, and the gripper. |
| /arm_controller/follow_joint_trajectory | request | trajectory.joint_names | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. |
| /arm_controller/follow_joint_trajectory | request | trajectory.points.positions | rad | cut to the range of the servo | Joint angles of the point. |
| /arm_controller/follow_joint_trajectory | request | trajectory.points.time_from_start | s | rising, and above 0 for the first point | When the point is to be reached. |
| /arm_controller/follow_joint_trajectory | request | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | does not apply | ignored | Not read by the program. |
| /gripper_controller/follow_joint_trajectory | request | trajectory.joint_names | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. |
| /gripper_controller/follow_joint_trajectory | request | trajectory.points.positions | rad | cut to the range of the servo | Joint angles of the point. |
| /gripper_controller/follow_joint_trajectory | request | trajectory.points.time_from_start | s | rising, and above 0 for the first point | When the point is to be reached. |
| /gripper_controller/follow_joint_trajectory | request | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | does not apply | ignored | Not read by the program. |

- **/arm_kinematics/set_pose_target:** By the lengths in the maker's settings the origin lies on the axis of servo 19, 0.195 m below the axis of servo 20 (base_link in transform.py). x is ahead, y to the left, z up; the formulas of the compiled library agree. Fewer than three numbers in `position` end the node.
- **/arm_kinematics/set_pose_target:** The search in `pitch_range` goes outward from the wanted pitch in steps of 1 degree, the higher value first, and takes the first pitch that works. The wanted pitch need not lie in the range: one above it is tried itself, one below it makes the search begin at the upper end (rebuild/manipulator-kinematics-program.md). Fewer than two numbers in `pitch_range` end the node.
- **/arm_kinematics/set_pose_target:** By the code the node passes `resolution` in the place of the roll angle. With 1.0 servo 23 comes out as 504 instead of 500. The step of the search is always 1 degree.
- **/arm_kinematics/set_pose_target:** Of several solutions the one nearest to the last commanded position is returned.
- **/arm_kinematics/set_pose_target:** The roll in `rpy` repeats the request field `resolution`. Pitch is the one at which the solution was found, positive down; yaw is positive to the left.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Settings of the start pose

The program `/init_pose` reads these parameters, named settings of a ROS program, once when it starts; none can be changed while it runs. As shipped `type` is `action`, so only `action.action_name` counts. The seven others that begin with `servo.` are used only
when `type` is `servo`.

<details>
<summary>The nine settings of /init_pose, with their values as shipped</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,effect,shipped_value,unit,known_by where=page:api/manipulator.md -->
| Parameter | Node | Effect | Value as shipped | Unit | Known by |
|---|---|---|---|---|---|
| type | /init_pose | Chooses what the program does once when it starts, which moves the robot: 'action' plays the stored motion named in action.action_name; 'servo' moves the arm to the six positions servo.id19 to servo.id24 and puts the legs in the stance DEFAULT_POSE. | action | does not apply | Hiwonder's code |
| action.action_name | /init_pose | The name of the stored motion that is played at the start when type is 'action'. The program looks for it in /home/ubuntu/software/actionset_editor/ActionGroups. | init | does not apply | Hiwonder's code |
| servo.duration | /init_pose | The time given to the arm to reach the six positions, used only when type is 'servo'. | 1 | s | Hiwonder's code |
| servo.id19 | /init_pose | The position to which servo 19 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 | counts | Hiwonder's code |
| servo.id20 | /init_pose | The position to which servo 20 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 650 | counts | Hiwonder's code |
| servo.id21 | /init_pose | The position to which servo 21 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 40 | counts | Hiwonder's code |
| servo.id22 | /init_pose | The position to which servo 22 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 215 | counts | Hiwonder's code |
| servo.id23 | /init_pose | The position to which servo 23 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 | counts | Hiwonder's code |
| servo.id24 | /init_pose | The position to which servo 24 is sent at the start, used only when type is 'servo'; as shipped it is not used. | 500 | counts | Hiwonder's code |

- **action.action_name:** The settings file init_pose.yaml holds the name 01; the launch file of the normal start replaces it with init.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Poses for planned motion, not on the robot

The maker's MoveIt set-up for a second computer is the only place that has poses for the arm or the gripper alone. The table gives their joint angles. `reset` is the arm straight up, as in the first drawing. The name `init` stands here
for another pose than the robot's own stored motion `init`, so do not confuse them.

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,effect where=moves:arm notes=no -->
| Name | Effect |
|---|---|
| reset | Named pose of the group arm in the MoveIt set-up, in radians: joint1 to joint5 at 0. |
| init | Named pose of the group arm in the MoveIt set-up, in radians: joint1 0, joint2 0.866, joint3 -1.5819, joint4 -1.5127, joint5 0. |
| open | Named pose of the group gripper in the MoveIt set-up, in radians: r_joint 0.5066. |
| close | Named pose of the group gripper in the MoveIt set-up, in radians: r_joint -0.6288. |
<!-- END GENERATED -->

Do not turn the angles of `open` and `close` into positions for a real gripper, because its jaws need [other counts than the model](../rebuild/servo-setup.md#the-gripper) (inferred).

How this is known: Hiwonder's public code; the set-up is not on the examined robot.

<details>
<summary>Steps, servo positions and file of the four poses</summary>

<!-- BEGIN GENERATED table file=data/api/stored-motions.yaml columns=name,kind,servo_positions,steps,stored_in,used_by,known_by where=moves:arm -->
| Name | Kind | Servo positions (ID=counts) | Steps | Stored in | Used by | Known by |
|---|---|---|---|---|---|---|
| reset | pose | not written up yet | 1 | src/simulations/robot_moveit_config/config/rospider.srdf, in the public code only | MoveIt, on another computer | Hiwonder's code |
| init | pose | not written up yet | 1 | src/simulations/robot_moveit_config/config/rospider.srdf, in the public code only | MoveIt, on another computer | Hiwonder's code |
| open | pose | not written up yet | 1 | src/simulations/robot_moveit_config/config/rospider.srdf, in the public code only | MoveIt, on another computer | Hiwonder's code |
| close | pose | not written up yet | 1 | src/simulations/robot_moveit_config/config/rospider.srdf, in the public code only | MoveIt, on another computer | Hiwonder's code |

- **reset, init, open, close:** The set-up is not on the examined robot.
<!-- END GENERATED -->

</details>

**Next:** [stored motions](stored-motions.md) for the ready-made motions of legs and arm, or [Python libraries](python-libraries.md#arm-motion-library) to calculate positions without a service call.

## Open questions

What is open is how the real arm behaves. The calculation is known, but not how closely the gripper follows it, where the arm hits the robot itself, or how much it can lift. So try each new pose slowly and with nothing in reach.

<!-- BEGIN GENERATED unknowns files=data/api/stored-motions.yaml where=moves:arm -->
**Write it up from the author's saved copies** (4)

- `data/api/stored-motions.yaml` moveit-reset, moveit-init, moveit-open, moveit-close, servo positions: only joint angles are stored; the servo positions were not worked out
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Moving the arm joint by joint:** a tested script that moves the arm from its rest pose to a second pose and back, stops on error and on exit, and is kept under `examples/`.
- TODO(robot-on): **Opening and closing the gripper:** with a soft object and fingers out of the jaws, how the gripper behaves when it closes on it: whether it stops, keeps pressing or heats up, how to tell that something is held, and how to release it. Close in steps of 10, and open again after a few seconds, because a stalled servo can be damaged.
- TODO(robot-on): **Coordinates and working area:** the area the gripper can reach, checked at a few points, and the places where the arm can hit the body, the legs or the floor. One is known: leaned back with the elbow folded it is held at about 920 counts of servo 20. Find the others by hand, with the robot switched off on a stand; do not drive the arm against them.
- TODO(robot-on): **From a gripper position to joint values:** the distance between the wanted and the reached place of the gripper at a few points (how closely each joint reaches its position has been measured), and a tested script that checks the reply before it moves the arm.
- TODO(robot-on): **From a gripper position to joint values:** the returned place against a ruler, for a few poses.
- TODO(robot-on): the load the arm can lift at full reach and close to the body: on a stand, in small steps, a soft surface under the load and hands clear; stop as soon as a joint no longer reaches its position. Do not hold a stalled joint: it can ruin the servo.
- TODO(ask-maker): the rated load of the arm and the intended rest pose for transport.
- TODO(robot-on): **Moving the arm joint by joint:** on a stand, move one arm servo while a counted walk runs, and see whether both go on undisturbed.
- TODO(robot-on): **Planned motion with collision checks:** with a second computer, the arm free and somebody beside the robot, run the two steps and see whether the real arm moves once, twice or not at all.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>39 places cited</summary>

  - src/driver/servo_controller/config/servo_controller.yaml
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro, joints and shapes of the gripper; worked out on rebuild/frame-arm-parts.md, section "How far you may open it"
  - src/example/example/navigation_transport/automatic_pick.py (servo 24 at 450, 500 and 700)
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/servo_controller/config/servo_controller.yaml, arm_controller
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, functions set_pose_target and set_pose_target_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, functions getTheta1 and getTheta2
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function getTheta2
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target_srv
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_value_target_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_current_pose_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_servo_position
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_link_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_link_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_node_state
  - src/driver/arm_kinematics/arm_kinematics/transform.py, base_link
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_position_ik
  - src/driver/arm_kinematics/arm_kinematics/transform.py, function pulse2angle
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so, function get_fk
  - src/driver/arm_kinematics/arm_kinematics/transform.py, joint1 to joint5
  - src/driver/arm_kinematics/arm_kinematics/transform.py, base_link to tool_link
  - src/driver/controller/controller/init_pose.py class InitPose
  - src/driver/controller/config/init_pose.yaml
  - src/bringup/launch/bringup.launch.py init_pose_launch
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state reset
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state init
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state open
  - src/simulations/robot_moveit_config/config/rospider.srdf group_state close

  </details>

- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.3.5.3
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - page 44
  - section 2.11 and section 2.12
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8))
- [Hiwonder's manual, chapter 10](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html) ([details](../overview/references.md#maker-manual-chapter-10)): section 10.4.9
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package)): section "robot_moveit_config"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [MoveIt 2 manual](https://moveit.picknik.ai/humble/index.html) ([details](../overview/references.md#moveit2-documentation))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
