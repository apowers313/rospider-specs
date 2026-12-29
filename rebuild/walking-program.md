<!--
title: Walking program
description: "How to write the program that makes the robot walk -- its nodes, interfaces, start, working loop, joining of walks, postures and stances, failures, and tests with expected results."
part: rebuild
status: draft
order: 55
group: The robot programs
-->
# Walking program

The walking program (`/controller`) turns a command such as "walk five steps ahead" or "lean to the left" into positions for the 18 leg servos. The gamepad, the phone app, navigation and most of the maker's
examples move the robot through it, and some of them run its working part inside their own process. It stands between these programs and the [servo program](servo-program.md)
(`/controller_manager`), which passes the positions on toward the servos. You write it as two Python packages, `controller` and `kinematics`, on top of ready-made software. Remember that it never asks a servo
where it is. It believes that the legs are where it sent them, so if they stand elsewhere, the next walk begins with a jump.

Four pages describe the program. This one holds its frame: the nodes, the start, the loop at its heart, the failures and the tests. The other three build on each other, so read them in this order: the
[leg geometry](walking-program-leg-geometry.md), the [gaits](walking-program-gaits.md) and the [commands](walking-program-commands.md).

This page rests on the maker's code, read completely. The robot's copy and [the public code](../overview/references.md#maker-code) are the same; only the compiled library was read in the public copy, whose checksum is
that of the robot's file. A copy of the loop, run in simulated time, gave all 17,391 leg messages of three recorded walks exactly. They hold stances, tripod steps ahead and tripod turns. Everything else was read and not
tried, and how it behaves on the real robot is what a rebuild still cannot know.

Read first: [walking](../api/walking.md), which shows the same commands from the side of a program that uses them. If ROS is new to you, begin with [ROS 2 basics](../api/ros2-basics.md).

> HAZARD: Try a new walking program without a robot first, then on a stand with the feet clear and a hand at the power switch. A fault moves 18 strong servos at once.

The drawing shows the three nodes (named parts of a running program) that share one process, and what passes between them. Two kinds of command go past the working loop: one foot, and a stored motion.

```mermaid
flowchart TB
  A["your program, phone app,<br/>navigation, gamepad, keyboard"]
  P["keyboard program, and<br/>gamepad program at its start<br/>while a map is made"]
  subgraph one["one process"]
    C["/controller<br/>takes commands"]
    S["/step_controller<br/>working loop,<br/>about 46 rounds a second"]
    G["gait generators"]
    K["leg geometry"]
    J["/joint_control"]
  end
  M["servo program"]
  A -->|"walks, velocities,<br/>postures, stances,<br/>one foot, stored motions"| C
  P -->|"cmd_param"| S
  C -->|"one waiting command<br/>of each kind"| S
  S <-->|"next foot places"| G
  S -->|"six foot places"| K
  C -->|"one foot"| K
  K -->|"counts"| J
  J -->|"/servo_controller"| M
  C -->|"stored motion"| M
```

## How it works

Follow one command. Your program sends a message with `gait` 2, `stride` 40, `time` 1.0 and `steps` 5 on `/controller/traveling`, a topic, that is a named channel for messages. The gait is the order in which the feet
lift; 2 is the tripod gait, in which three feet lift together. The node `/controller` receives the message and makes a [generator](walking-program-gaits.md#a-whole-counted-walk) for this walk. A generator is a Python
function that is resumed each time somebody needs its next result. The node lays the generator down as the waiting walk, and with that it is done with the message.

The work happens in the working loop, which runs in a thread of its own, a line of work beside the others. It wakes about every 0.0215 s. If no walk is running, it takes the waiting one and asks it for the next *pose*, the
places of all six feet. The [leg geometry](walking-program-leg-geometry.md) turns the pose into 18 servo positions in counts, the servo's unit: 1000 counts are 240 degrees. The node `/joint_control` publishes them as one message on `/servo_controller`,
with a move time of 0.02 s.

A step of 1.0 s has 54 poses, so after 5 x 54 = 270 messages the generator has nothing more. The feet are then back in the *stance*, the pose in which the robot stands. The loop goes on turning, but it sends nothing.

This has three consequences:

- **Nobody is told when the walk is over.** A command returns before anything moves, and the program reports nothing back.
- **A new walk waits until the step under way is finished,** because the loop changes walks only there. A stance does not wait.
- **A step lasts longer than asked.** Each round takes the pause of 0.02 s plus the time of the work, so a step of 1.0 s lasts about 1.18 s.

How this is known: Hiwonder's code; the numbers of messages and the times are measured ([leg-command-timing.txt](../evidence/2026-12-28-walks/README.md)).

## What you need

To write the program you need Python, ready-made packages of ROS 2, and three things that are the maker's: the message types, the package `kinematics` and the package `servo_controller`. They are the last three rows of the table, and you write
those too. All of it runs in [the container](../software/container.md), and [the tests](#check-your-copy) need no robot.

| What | Version on the examined robot | Used for |
|---|---|---|
| Python | 3.10.12 | the program |
| `rclpy` | 3.3.13 | the Python library of ROS 2: nodes, threads |
| `numpy`, `scipy` | 1.24.4, 1.8.0 for the account `ubuntu`, under which [the start](start-up-chain.md) runs the program | foot paths, turning angles; any version does |
| `geometry_msgs`, `nav_msgs`, `std_msgs` | those of ROS 2 Humble | `Twist`, `TransformStamped`; `Odometry`; `Bool` |
| `kinematics_msgs`, `interfaces`, `servo_controller_msgs` | 0.0.0 | [message types](interface-definitions.md) |
| `kinematics` | write it: [leg geometry](walking-program-leg-geometry.md), [gaits](walking-program-gaits.md) | calculation |
| `servo_controller` | write it: [servo program](servo-program.md) | the player of [stored motions](stored-motion-files.md#the-player), the publishing helper |

How this is known: versions measured (`container-python.txt`, `container-packages.txt`); use read in the code.

## Package and modules

The program itself is the package `controller`, version 0.0.0, of the kind `ament_python`. The program to start is `move_controller`: the function `main` of the module `controller.move_controller`. Its launch file, the script that starts it, is
`move_controller.launch.py`. It gives the program no parameters, no node name and no name space; see [motion launch files](launch-tree.md#motion-launch-files).

Other programs import modules of this package, so the names of the modules and what they hold are part of the interface. Pages that describe a module in full are in the last column:

| Module | What it holds | Described on |
|---|---|---|
| `controller.move_controller` | the node `/controller` and `main` | this page, [commands](walking-program-commands.md) |
| `controller.step_controller` | the class `StepController`: node `/step_controller`, the working loop, and methods that other programs call | this page, [commands](walking-program-commands.md#methods-of-stepcontroller) |
| `controller.move` | the two generators and their parameter classes | [gaits](walking-program-gaits.md) |
| `controller.pose_transformer` | the generator for posture changes | [commands](walking-program-commands.md#body-posture) |
| `controller.build_in_pose` | the stances | [leg geometry](walking-program-leg-geometry.md#the-built-in-stances) |
| `controller.controller_client` | the class `ControllerClient`, which sends all commands | [commands](walking-program-commands.md#the-class-controllerclient) |
| `controller.init_pose` | the program that puts the robot on its feet | [stored motion files](stored-motion-files.md#the-start-pose) |
| `controller.odom_publisher_node` | an odometry program that nothing starts | [launch tree](launch-tree.md#the-odometry-program-that-is-switched-off) |
| `controller.oled_show` | the two lines on the display | [start-up chain](start-up-chain.md#another-program-writes-the-same-two-lines) |

The modules all lie in the folder `controller/`. Beside them the package holds the launch files for everything that moves, and settings. For the walking program and the start pose you need only the first two rows and `config/init_pose.yaml`:

| File | What it is |
|---|---|
| `package.xml`, `setup.py`, `setup.cfg`, `resource/controller` (empty), `controller/__init__.py` (empty) | the usual frame of a Python package; programs and installed folders are under [package files](launch-tree.md#package-files) |
| `launch/move_controller.launch.py`, `launch/init_pose.launch.py` | the [motion launch files](launch-tree.md#motion-launch-files) |
| `launch/controller.launch.py`, `launch/odom_publisher.launch.py`, `launch/rf2o_laser_odometry.launch.py` | larger parts of the [launch tree](launch-tree.md) |
| `config/init_pose.yaml` | settings of the [start pose](stored-motion-files.md#the-start-pose) |
| `config/ekf.yaml` | settings of the [position filter](launch-tree.md#the-position-filter) |
| `config/calibrate_params.yaml` | two correction factors for the [odometry program](launch-tree.md#the-odometry-program-that-is-switched-off) |

Four facts about the package stand on other pages, because they concern all of the maker's packages:

- **The programs that it installs** are four: `move_controller`, `init_pose`, `oled_show` and `odom_publisher` ([package files](launch-tree.md#package-files)). The classes of the nodes `/controller` and `/init_pose` are imported by nobody, so name them as you like.
- **The nodes `/step_controller` and `/init_pose` accept any parameter** that they are given; `/controller` announces its own ([which nodes take any parameter](ros-setup-processes.md#which-nodes-take-any-parameter)).
- **The sums that tell whether your three settings files are right** are on [settings and calibration: tests](settings-and-calibration-tests.md#files-written-by-a-person). The sum for the table of joints in `kinematics.config` [is there too](settings-and-calibration-tests.md#the-two-modules-configpy).
- **The tests of the launch files** are on [launch tree](launch-tree.md#check-your-copy).

How this is known: Hiwonder's code (`setup.py` and a search of the workspace for the imports); the files are listed in `workspace-file-sizes.txt`.

## Interfaces

Once started, the program is one process with three nodes: `controller`, `step_controller` and `joint_control`. The other programs know it only by the topics and the service of these nodes, so copy every name and type.

The tables also show how the program writes each name. `~` stands for the node's own name. A name without a slash at the front is relative, so a name space would go in front of it. All topics are reliable and
volatile and keep one message ([what these words mean](../api/ros2-basics.md#delivery-settings)).

These are the topics on which the node `/controller` takes commands. The last word of a stored motion, `/action_complete`, comes back to the program itself:

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=name,name_in_code,type where=node:/controller,role:subscribes notes=no -->
| Topic or service | Name as the program writes it | Type |
|---|---|---|
| /action_complete | /action_complete | std_msgs/msg/Bool |
| /controller/cmd_vel | ~/cmd_vel | geometry_msgs/msg/Twist |
| /controller/pose_transform_euler | ~/pose_transform_euler | kinematics_msgs/msg/TransformEuler |
| /controller/run_actionset | ~/run_actionset | interfaces/msg/RunActionSet |
| /controller/set_leg_absolute | ~/set_leg_absolute | kinematics_msgs/msg/LegPosition |
| /controller/set_leg_relatively | ~/set_leg_relatively | kinematics_msgs/msg/LegPosition |
| /controller/set_pose_euler | ~/set_pose_euler | kinematics_msgs/msg/Pose |
| /controller/traveling | ~/traveling | kinematics_msgs/msg/Traveling |
<!-- END GENERATED -->

It also serves one service, a question with an answer: `/controller/set_pose_1`, written `~/set_pose_1`, of the type `kinematics_msgs/srv/SetPose1`. It takes a stance by its name.

And these are the topics on which it sends. `/middle_tf` and `/odom/raw` exist only if the parameter `odom_enable` is true, which it is not on the robot:

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=name,name_in_code,type where=node:/controller,role:publishes notes=no -->
| Topic or service | Name as the program writes it | Type |
|---|---|---|
| /action_complete | action_complete | std_msgs/msg/Bool |
| /middle_tf | middle_tf | geometry_msgs/msg/TransformStamped |
| /odom/raw | odom/raw | nav_msgs/msg/Odometry |
| /perform_actions/actions | /perform_actions/actions | interfaces/msg/RunActionSet |
| /servo_controller | servo_controller | servo_controller_msgs/msg/ServosPosition |
<!-- END GENERATED -->

The node `/step_controller` has two ends:

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=role,name,name_in_code,type where=node:/step_controller notes=no -->
| Role | Topic or service | Name as the program writes it | Type |
|---|---|---|---|
| publishes | /servo_controller | servo_controller | servo_controller_msgs/msg/ServosPosition |
| subscribes | /step_controller/cmd_param | /step_controller/cmd_param | interfaces/msg/CmdParam |
<!-- END GENERATED -->

The node `/joint_control` has one: it publishes `servo_controller_msgs/msg/ServosPosition` on `/servo_controller`, written `servo_controller`.

So three publishers of one process lead to `/servo_controller`. The leg messages come from the one of `/joint_control`. The one of `/controller` belongs to the player that `/controller/run_actionset` uses. The one of
`/step_controller` belongs to a second player of stored motions that nothing uses.

### Parameters

The node `/controller` has two parameters, both read once at the start: `odom_enable` (false) and `tf_prefix` (empty). Both belong to [a position that is not published](walking-program-commands.md#a-position-from-the-steps).
`/step_controller` declares by itself whatever parameters are handed to it and reads none.

### Several loops at once

The class `StepController` is also used by other programs of the maker. **Each program that makes such an object has the same two nodes, `/step_controller` and `/joint_control`, and a loop of its own.** On the examined robot four processes had them at once. They share
no state, so none of them knows where another has put the legs. All of them listen to `/step_controller/cmd_param`, if their program handles events for that node, and all publish on `/servo_controller`.

How this is known: names and types measured (`ros-graph.json`), but `/middle_tf` and `/odom/raw`, which the robot does not have, are read in Hiwonder's code. So is the rest.

## Start

The order of the start can partly be seen from outside, because other programs wait for the service. Do these steps:

1. Start ROS and make the node `controller`.
2. Make the object `StepController`, that is the [state](#what-the-loop-remembers) and the node `step_controller`. The order inside is: its publisher, its player, the thread of the working loop, the node `joint_control`, and last the subscription to `cmd_param`.
   The thread is a daemon, which means that it ends with the program. You may start it last: nobody can lay down a command before the object is finished, so no difference can be seen from outside.
3. Make the publisher on `action_complete` and the player for the folder `/home/ubuntu/software/actionset_editor/ActionGroups`.
4. Declare and read the two parameters.
5. Make the subscriptions, the service and the publisher on `/perform_actions/actions` of the tables above.
6. Handle events of `controller` and `step_controller` with one pool of threads (`MultiThreadedExecutor`), as many as the processor has cores. `joint_control` is not handled, so it answers no request for its parameters.

**Nothing is sent at the start, and nobody is waited for.** The program takes it for granted that the robot stands in `DEFAULT_POSE`, the standard stance, which the [start pose program](stored-motion-files.md#the-start-pose) sees to. It
neither moves the legs there nor asks. If the legs are elsewhere, the first walk jumps from there.

**It offers no service that says "ready", and writes no line in the log at the start.** Other programs wait for `/controller/set_pose_1` instead, so offer it last.

How this is known: Hiwonder's code (`move_controller.py`, `step_controller.py`).

## What the loop remembers

From now on the program knows the robot only by the values of this table. They belong to the object `StepController`, and most of the behavior that can be seen from outside follows from them. The sections below use the names of the first column.

| State | At the start | Meaning |
|---|---|---|
| neutral pose | `DEFAULT_POSE` | six foot places in which the robot stands or around which it walks |
| written posture | shift (0, 0, 120), turns (0, 0, 0) | where the body is said to be, in mm and rad; only a book entry |
| waiting stance, waiting posture change, waiting walk | none | one place for each kind; a newer command overwrites it |
| running posture change, running walk | none | generators |
| join state `J` | `start` | `start`, `stop` or `finish`; how far the change between two walks is |
| join word `R` | `first` | `first`, `running` or `finish`; it is handed to a [velocity walk](walking-program-gaits.md#a-whole-walk-at-a-velocity) |
| next walk `X` | none | the walk that follows after the change |
| velocity settings | gait 2, height 20 mm, period 1.0 s | used by velocity commands |
| event `stopped` | not set | [set](#when-stopped-is-set) at the end of every round in which nothing runs |
| position and heading | 0, 0 | [added up](walking-program-commands.md#a-position-from-the-steps) from velocity walks |

**The written height of 120 does not fit the neutral pose.** For `DEFAULT_POSE` 130 is written as soon as that stance is asked for. Copy the 120, or a posture command right after the start moves the body by 10 mm less or more than the original.

**A waiting walk is not taken away when it starts to run.** It stays there as "the newest walk", and the loop compares the two to see whether something newer has come. Only a stance and the method `stop_running` empty the waiting place.
A walk that is over, or that ended with an error, therefore stays there too. Each later round takes it up, finds that it has nothing more, and drops it without a word. It never starts anew.

### When `stopped` is set

Programs that hold their own `StepController`, such as the [dances](app-programs-dances.md), wait for the event `stopped` to learn that a walk is over. An event is a flag of Python's threads that one thread sets and another waits for. Its life must be the same in yours:

- **Only `stop_running` clears it,** with any timeout, also 0. Laying down a walk, a posture or a stance does not. So a program that lays down a walk must clear the event itself before it waits.
- **The loop sets it in every round that ends without a running walk and a running posture change,** so again and again while the robot stands.
- **It is also set too early.** This happens in each round in which a [refused position](#when-a-position-is-refused) has dropped the walk, although the same walk goes on in the next round. A program that waits then goes on too early. In yours, do not set it in a round
  in which a position was refused and the waiting place still holds a walk.

The two kinds of order end at different times. A posture change is over in the round that sends its last part, so a change of 20 parts sets `stopped` in round 20. A counted walk is over only in the round after its last position, when it is asked once more and has nothing left.

How this is known: Hiwonder's code (`step_controller.py`), the round of the posture also by running the loop in simulated time.

## The working loop

With this state the loop does the same eight steps in every round, in this order. To "send" a pose means: work out the 18 angles and counts, and publish one message with the 18 leg joints in the order hip, upper leg, lower leg of leg 1, then
of leg 2 to 6. If one of the six places is refused, nothing is sent, and the [next section](#when-a-position-is-refused) applies.

1. **Take a waiting stance.** Send its pose with the asked duration, make it the neutral pose, and write down its posture. A stance without a pose, as after `gait` 0, sends the neutral pose again and leaves the written posture. Then drop everything
   that runs or waits: walk, posture change, stance.
2. **Go on with the posture.** If a posture change is waiting, it replaces the running one. Ask the running one for its next part, a pose and a posture. If that part is marked as the last, drop the change now, in this round.
3. **Go on with the walk.** If no walk runs and one is waiting, start it. Ask the running walk for its next pose, and hand it the pose of step 2 (or the neutral pose) and `R`. If the walk has nothing more, it is over. If it raises an error, log it and drop the walk.
4. **Change walks,** but only if the walk said that this was the last position of a part. The rules are under [change of walks](#change-of-walks).
5. **Send the posture.** If step 2 gave a new pose, make it the neutral pose and write down the posture. Send it with 0.02 s, but only if step 3 gave no pose.
6. **Send the walk.** If step 3 gave a pose, send it. The duration is 0.02 s, or 0.05 s if `R` is now `first` and the walk marked the position as slow. Then, if `J` is `stop`, make it `finish`, and for a velocity walk add up the position.
7. **Tell that nothing runs.** If no walk and no posture change is running any more, set the event `stopped`.
8. **Sleep 0.02 s.**

The pause is counted from the end of the work, so a round is longer than 0.02 s. On the examined robot, which was recording its sensors at the same time, the middle time between two messages was 21.5 ms.

How this is known: Hiwonder's code (`step_controller.py`, function `loop`), carried out in simulated time together with the generators; the 21.5 ms are measured.

### When a position is refused

A leg cannot reach every place, and steps 1, 5 and 6 can each meet a pose that the [leg geometry](walking-program-leg-geometry.md#foot-place-to-joint-angles) refuses. What the loop does then depends on the step:

- **A stance (step 1):** log an error, drop everything that runs or waits as well, and begin a new round without the pause.
- **A posture (step 5):** log it, drop the posture change, and keep the old pose. Without a walk all places and angles are checked, because the pose is sent. **During a walk only the places are checked** (errors A and B of the leg geometry, too far and too close), not the limit of 120
  degrees for an angle; what follows from that is told [below](#a-posture-that-is-too-low-during-a-walk). The position of step 3 was worked out from the refused pose, and it is still sent in step 6 if the legs can reach it. Only if it is sent does the original also write down the refused posture, although the neutral pose stays at the part before. This happens when the foot that is too far away is just in the air. The next posture then starts from a wrong value. A copy with equal messages needs this; in a corrected copy leave it out.
- **A walk (step 6):** log it and drop the walk. The waiting walk stays, so the next round takes the same walk up again at its next position. What step 4 has changed in this round stays changed, only a `J` of `stop` stays `stop`. If a newer walk is waiting, it is
  this one that begins in the next round, in the middle of the step and with the word `R` as it is.

**So a stride that is too long does not end the walk.** The positions that a leg cannot reach are left out, one round each, and the walk goes on where the leg can reach again. The legs then jump over the gap in one move of 0.02 s.

### A posture that is too low during a walk

Because step 5 does not look at the angles during a walk, a posture change runs on past what the legs can do. Take a message with height 0 on `/controller/set_pose_euler` in the middle of a counted walk. The original counts all 20 parts as done, writes
down the height 0, and holds a neutral pose with the feet 60 mm **above** the hip axes. The walk goes on without being able to send anything. Afterwards the robot refuses everything that is worked out from this pose: the next postures, walks and `gait` 0. Only a stance by name helps, such as `gait` -2.

In yours, check the angles in step 5 in every case. The body then stops at the written height 65, as it does without a walk.

How this is known: Hiwonder's code, carried out in simulated time; not tried on the robot.

## Change of walks

Step 4 of the loop decides when a newer walk may take over. It does so only at a mark that the walk itself sets, so that a step is always played to its end. The two kinds of walk need different marks, as [the charts of the gaits](walking-program-gaits.md#how-one-counted-step-runs) show: in the tripod gait a counted walk
ends its step with all six feet down, but a walk at a velocity never has more than three down.

A counted walk marks every last position of a step. A walk at a velocity consists of [three kinds of part](walking-program-gaits.md#a-whole-walk-at-a-velocity) and marks the last position of each. The word `R` tells it which one to play: `first` goes from the
place of entry to the end of the cycle, `running` is a full cycle, and `finish` goes from the start of the cycle up to the place of entry. At such a mark:

- **The running walk is a counted one.** If the newest walk is another one, or none, it takes over with the next round.
- **The running walk is a velocity walk.** Do this in order:
  1. Set `R` to `running`.
  2. If the newest walk is another one, or none, and `J` is not `finish`: set `J` to `stop` and `R` to `finish`, and remember the newest walk as `X`.
  3. If `J` is `finish`: set `R` to `first` and `J` to `start`, and make `X` the running walk (none, if `X` is none).

So a velocity walk that gets a successor first plays its cycle to the end, then the part `finish`, and only then the other walk begins, with the word `first`. The table shows this for a tripod walk ahead with a period of 1.0 s, when a new velocity comes in the 20th round of a cycle:

| Rounds | What is sent | `J` and `R` during them |
|---|---|---|
| 30 | the rest of the cycle | `start`, `running` |
| 12 | positions 0 to 11 of the old walk | `finish`, `finish` |
| 38 | the new walk, from the position nearest to the last one, to the end of its cycle | `start`, `first` |
| 50, again and again | the new walk | `start`, `running` |

A walk that comes while `finish` is played has to wait for one more change, because `X` was already chosen.

### The same velocity sent again and again

A program that repeats a velocity makes a new walk each time. No foot jumps at these changes, but the cycle does not stay the same. The new walk begins with the very position that the old one sent last, so one message is sent twice. Its place of entry `q`
is therefore one lower each time: the parts have 38, then 12 and 39, then 11 and 40 positions, and so on. After eleven changes `q` has come down to 1, and from then on each change also has one slow position of 0.05 s.

### What a stance leaves behind

A stance breaks the order of a change. It drops the walk but leaves `R` and `J` as they are, and that has two effects on the next velocity walk:

- **After `gait` -2 during a velocity walk** `R` is still `running`. So the next velocity walk begins at position 0 of the cycle and not in the middle of a swing. The feet jump sideways along the floor by half their way, 15 mm at 0.03 m/s.
- **After a stance during the part `finish`** `X` is kept as well. So the next velocity walk first plays its own part `finish`, a few positions. Then the walk that the stance had dropped comes back for its parts `first` and `finish`, which together are about one cycle, 50 positions at 1.0 s. Only then the new walk goes on.

In yours, set `R` to `first` and `J` to `start` after a stance, and empty `X` and the [stored pose](walking-program-gaits.md#a-whole-walk-at-a-velocity), the last pose of a finished velocity walk, which all velocity generators share. This changes only the first velocity walk after a stance that broke off a velocity walk, or that
came after one. No test [below](#check-your-copy) depends on it except the one that says so. Keep the original's way only if you compare with its messages one by one.

How this is known: Hiwonder's code (`step_controller.py`, function `loop`), carried out in simulated time together with the generators; the counts in the table come from that.

## Threads and waiting

The loop runs in its own thread, while commands arrive in the threads of the event pool. A lock, which only one thread can hold at a time, is held while a command is put into its waiting place. The loop does not take the lock.

ROS 2 sorts what a node receives into callback groups, which say what may run at once. All topics of `/controller` are in its default group, so it handles one message at a time. The service `set_pose_1` is in a reentrant group of its own and can run beside them. Two commands block the others:

- **`gait` 0.** Its handler clears the event `stopped` and waits without a time limit until the loop sets it, and it holds the lock all the while. Until the walk has ended, `/controller` handles no other topic, and `set_pose_1` and `cmd_param` wait for the lock. A `gait` -2 sent
  after a `gait` 0 therefore does not make the stop faster.
- **The name `stop` on `run_actionset`.** It blocks for about 0.7 s, while the start pose is played.

In yours, let the handler of `gait` 0 not wait but only leave a note. This way is our proposal and was not tried on a robot:

1. The handler drops what waits, notes the stop with its `time`, and returns.
2. The loop looks at the note at the end of each round. If nothing runs any more, it lays down a stance without a pose with this `time` and takes the note away.
3. If a stance, a walk or a velocity comes before that, take the note away and treat the new command as if there had been no stop. A stance then acts at once, and a walk begins when the step under way is finished.
4. A posture change, a single leg, a stored motion or a `gait` 11 to 13 leaves the note where it is. The posture change runs beside the walk, and the stop is done when both are over. A second `gait` 0 replaces the note.

A stop that nothing follows gives the same messages as in the original. If a walk follows, the robot ends up in that walk in both; the original only puts the stance in between. A posture that comes before the stop is done starts at once in yours, but after the stance in the original. Leave the method [`stop_running`](walking-program-commands.md#stop-and-the-loop-itself) with its wait, because other programs may call it.

Stances have two traps of their own, which concern every program that sends them:

- **A walk sent in the very moment after a stance is sometimes lost** (inferred), because the loop drops everything that waits when it takes the stance. Leave a pause of a tenth of a second between them.
- **After a stance the loop does not wait for its duration.** A walk that is sent while the robot still moves into a stance begins at once and pulls the legs away.

How this is known: Hiwonder's code and [rclpy](../overview/references.md#ros2-rclpy-source); not tried.

## Stop and failures

The program sends nothing when it ends. The servos keep their last position, also if a foot is in the air. Nothing starts the program again either, so the rows of the table that say "ends the program" are the serious ones:

| What happens | What the program does |
|---|---|
| Ctrl+C, end of the launch file | ends at once, in the middle of a step |
| the servo program is not there | goes on; the messages are lost |
| a stance with an unknown name, by service or by `cmd_param` | [ends the program](../api/walking.md#a-wrong-pose-name-ends-the-walking-program) |
| a single leg place out of reach, or a wrong leg number | [ends the program](../api/walking.md#a-foot-position-out-of-reach-ends-the-walking-program) |
| `cmd_vel` after a `time` that is infinite or not a number was stored with `gait` 11 to 13 or `cmd_param` | ends the program |
| a stance out of reach | logs `SET POSE` with the reason, as an error; nothing moves; the running walk is dropped |
| a posture out of reach | logs `POSE` with the reason, at the level INFO; the body stays where the last good part put it, except [during a walk](#a-posture-that-is-too-low-during-a-walk) |
| a walk out of reach | logs `MOVING_POSE` with the reason, at the level INFO, and [leaves the position out](#when-a-position-is-refused) |
| an error in a posture change | logs `TRANSFORM` with the reason, as an error, and drops the change |
| an error in a walk's generator | logs `GENERATE ERROR:` with the reason, as an error, and drops the walk for good |
| `traveling` with values that make no generator, such as a `time` that is not a number | logs `error1` with the reason, as an error, and goes on |
| `pose_transform_euler` with a `duration` that is infinite or not a number | logs the reason alone, without a word before it, as an error, and goes on; the values have been added to the [sums](walking-program-commands.md#change-the-posture-by-an-amount-controllerpose_transform_euler) |

Each log line is the word of the table, a space, and the text of the error, for example `MOVING_POSE Invalid radians 2.1497`. After
`GENERATE ERROR:` the kind of the error stands as well, in the form of Python's `repr`, for example `GENERATE ERROR: IndexError('list index out of range')`. For `traveling` the word is `error1`, directly followed by the text, without a space. No program reads the log, so in yours only the words that the [tests](#check-your-copy) count must be the same.

The entries that end the program are faults. In yours, answer the service with `result` -1 and a text, and ignore the command.

### Values that are not a number

A floating-point field can also hold the value NaN, "not a number". Nothing tests for it, and the limits let it through: a NaN in `cmd_vel` stays a NaN. What follows depends on the command:

| Where the NaN is | What follows |
|---|---|
| a velocity, a stride or a direction | a walk whose every position is refused, with one line `MOVING_POSE` in each round and no message |
| `set_pose_euler` | refused once if the robot stands; during a walk it spoils the neutral pose until a stance by name |
| the place of a single leg | ends the program |
| `pose_transform_euler` | stays in the [sum](walking-program-commands.md#change-the-posture-by-an-amount-controllerpose_transform_euler), and that value then has no limit any more until `gait` -2 |

An infinite velocity is cut to the limit. In yours, refuse every message with a NaN or an infinite value. Mind that a limit written the other way round, as `max(-a, min(a, v))` in Python, turns a NaN into full speed.

How this is known: Hiwonder's code; not tried.

## Constants

These numbers stand in the program itself, and the maker's programs are tuned to some of them ([which ones you must copy](#what-a-rebuild-should-not-copy-and-what-it-must)). The constants of the leg calculation and of the gaits are on their own pages.

| Constant | Value | Unit | What it does |
|---|---|---|---|
| pause of the loop | 0.02 | s | after the work of a round |
| time of one position in a step | 0.02 | s | fixes how many positions a step has |
| move time of a walk or posture position | 0.02 | s | the servo program's shortest |
| move time of a slow first position | 0.05 | s | see step 6 of [the working loop](#the-working-loop) |
| parts of a counted step | 6 | -- | see [one sixth of a counted step](walking-program-gaits.md#one-sixth-of-a-counted-step) |
| written height at the start | 120 | mm | see [what the loop remembers](#what-the-loop-remembers) |
| gait, height, period for velocities at the start | 2, 20, 1.0 | --, mm, s | until `gait` 11 to 13 or `cmd_param` changes them |
| duration of a stance asked for by `cmd_param` | 2 | s | the message has no field for it |
| duration of `/controller/set_pose_euler` | 0.4 | s | gives 20 parts |
| limits of a velocity | 0.12, 0.10, 0.6 | m/s, m/s, rad/s | ahead, sideways, turning; either sign |
| limits of the sums of relative postures | 0.60, 0.14, 40 and 0.20, 0.20, 0.40 | mm and rad | x, y, z; roll, pitch, yaw |
| wait after `stop` | 0.5 | s | before the start pose is played |
| queue of every topic | 1 | messages | only the last command waits |

How this is known: Hiwonder's code.

## Check your copy

Test without the robot: on any computer with ROS 2 Humble start your program alone and record `/servo_controller`.

> HAZARD: Do not send the lines with stride 200, height 0, `position` (40, 60, 210) or NaN to a robot. They are meant for a program without servos.

Look at the form of the messages first. Every leg message must have the unit `pulse` and the 18 servos in this order: 5, 3, 1, 11, 9, 7, 17, 15, 13, 18, 16, 14, 12, 10, 8, 6, 4, 2. Messages follow each other after about 0.0205 s or more.

Then send the lines of the table and count the messages. **Before each line, except the first two and the one that begins with "after it", send `gait` -2 with `time` 1.0 and wait for its message.** It writes the height 130; a program that has just been started has [120 written](#what-the-loop-remembers), and the line with height 0 then gives other numbers. The words `ahead` and `turn` are groups of lines in [leg-commands.csv](../evidence/2026-12-28-walks/README.md), which holds what the examined robot sent. The first line with a velocity
needs a freshly started program, because the [stored pose](walking-program-gaits.md#a-whole-walk-at-a-velocity) of the velocity walks is empty only then. A `gait: 0` ends a velocity walk only if no further velocity is sent.

| Send | Must come out |
|---|---|
| nothing, for 5 s | no message |
| `/controller/traveling` `{gait: -2, time: 2.0}` | one message, duration 2.0, counts of [`DEFAULT_POSE`](walking-program-leg-geometry.md#check-your-copy) |
| `{gait: 2, stride: 40, height: 15, time: 1.0, steps: 5}` | 270 messages of 0.02 s; each 54 are the lines `ahead` of `evidence/2026-12-28-walks/leg-commands.csv` |
| `{gait: 2, height: 15, rotation: 0.2, time: 1.0, steps: 1}` | the 54 lines `turn` of that file |
| the walk with 20 steps, and after 3 s `{gait: 0, time: 1.0}` | the messages go on to the next multiple of 54, then one of 1.0 s with the counts of `DEFAULT_POSE` |
| the same, but `gait: -2` | one message of 1.0 s with `DEFAULT_POSE` within two rounds, and nothing more |
| `gait: 0` to a standing robot | one message with the counts of the present stance |
| 5 steps, and after 10 messages 3 steps with stride 20 | 54 messages of the first walk, then 162 of the second. If the second command comes so early that the loop has not yet taken the first, only the 162 |
| `{gait: 2, stride: 200, height: 15, time: 1.0, steps: 2}` | 74 messages in 108 rounds, and 34 lines `MOVING_POSE` in the log |
| `/controller/cmd_vel` `{linear: {x: 0.03}}`, and after 100 messages `gait: 0`, time 1.0 | 138 messages (38 + 50 + 50), then 12, then one of 1.0 s |
| after it `gait: -2`, and the same velocity again | as the original: 39 positions up to the end of the first part, because the stored pose is kept. 38 if you empty it as [advised](#what-a-stance-leaves-behind) |
| the same velocity `{linear: {x: 0.03}}` from a fresh start, sent again after 45 and after 145 messages | parts of 38, 50, 12, 39, 50, 11 and 40 messages, all of 0.02 s. The last of the 12 is the same as the first of the 39, and the last of the 11 the same as the first of the 40 |
| `{gait: 2, stride: 40, height: 15, time: 1.0, steps: 1}`, and after 10 messages `/controller/set_pose_euler` with height 0 | the original: 17 messages in all, 37 lines `MOVING_POSE`, none `POSE` (18 and 36 without the stance before it, from the written height 120); then `gait: 0` gives no message but a line `SET POSE`, and `gait: -2` works. A copy that checks the angles logs one line `POSE` and still takes `gait: 0` |
| `{gait: 2, stride: 40, height: 15, time: 1.0, steps: 1}`, after 12 to 20 messages `/controller/set_pose_euler` with `position` (40, 60, 210), and after the walk the same with (0, 0, 130) | 54 messages and one line `POSE`, then 20 messages. The last of the 20 in the original, which has [written down the refused posture](#when-a-position-is-refused): 655 333 306 696 470 521 666 320 303 699 504 495 661 328 304 697 535 471. In a corrected copy: the counts of `DEFAULT_POSE` |
| `/controller/cmd_vel` `{linear: {x: 0.03}}` from a fresh start, after 45 messages `/controller/set_pose_euler` with `position` (20, 0, 130), and after 100 messages `gait: 0` | the original: 138 messages, then a part `finish` of 24, then the one of the stop. 12 instead of 24 if you [keep the place of entry](walking-program-gaits.md#two-faults-to-leave-out) |
| `/controller/cmd_vel` with a NaN | no message with leg positions; the program goes on |

If the third and fourth line come out right, the loop, the gait and the leg geometry agree with the examined robot for a tripod step ahead and a tripod turn. The other lines test the joining of walks and the failures. A copy that refuses heights below 90, as [advised](walking-program-commands.md#what-a-rebuild-should-not-copy-and-what-it-must), answers the line with height 0 with the 54 messages of the walk alone. The commands other than walks have
[tests of their own](walking-program-commands.md#check-your-copy).

How this is known: the lines with `leg-commands.csv` are measured; the others were worked out by running the loop in simulated time.

## What a rebuild should not copy, and what it must

The maker's programs are tuned to some oddities of the original, so a rebuild that is to work with them must keep these:

- the names;
- the one waiting place for each kind of command;
- the change of walks only at the end of a step, and the stance that acts at once;
- 0.02 s per position;
- the written height that begins at 120.

The rest are faults of the original. Do not copy these:

- the ways to end the program: with [a wrong stance name](../api/walking.md#a-wrong-pose-name-ends-the-walking-program), with [a foot place out of reach](../api/walking.md#a-foot-position-out-of-reach-ends-the-walking-program), and with a stored `time` that is infinite or not a number;
- the [wait of `gait` 0](#threads-and-waiting) that blocks everything else;
- the join word that [a stance leaves behind](#what-a-stance-leaves-behind);
- the [posture that runs on](#a-posture-that-is-too-low-during-a-walk) past the reach of the legs during a walk;
- the start without knowing where the legs are;
- the [velocity that never runs out](../api/walking.md#walk-at-a-velocity). A time limit on velocity commands would make the robot safer. Our proposal, so that two corrected copies do the same: when a velocity walk runs and 0.5 s have passed since the last velocity came, do what `gait` 0 does, with a `time` of 0.5 s and without blocking. The maker's keyboard program sends an unchanged speed ahead only once, so it would then stop too early; change it as well. Nobody has tried this on a robot.

You may leave out the player of `/step_controller`, the argument `interrupt`, and the settings that nothing reads.

### Which corrections change the messages

Two kinds of copy make sense. One sends exactly what the original sends, which is best for comparing. The other has the faults taken out, which is best for a robot. The table collects the corrections that the four pages advise and says when each can be seen on `/servo_controller`. Corrections with "never" belong in both kinds of copy; put the others behind one switch:

| Correction | The messages differ from the original's |
|---|---|
| a wrong stance name, a foot place out of reach or a stored `time` that is no number does not end the program | never while the original lives; it sends nothing afterwards |
| a message with a NaN or an infinite value is refused | if a walk is running, which the original then ends or spoils; for an infinite velocity, which it cuts to the limit; for a wrong duration, which it passes on |
| `stopped` is not set in a round with a refused position | never by itself; programs that wait for it go on later |
| [`gait` 0 does not block](#threads-and-waiting) | only if another command comes before the stop is done |
| `R`, `J`, `X` and the stored pose are emptied [after a stance](#what-a-stance-leaves-behind) | in the first velocity walk after it, if there was a velocity walk before |
| the angles are checked [in a posture during a walk](#a-posture-that-is-too-low-during-a-walk) | only for postures that the legs cannot reach |
| a [refused posture is not written down](#when-a-position-is-refused) during a walk | in the first posture after the refusal, and in all that follow until a stance |
| the [place of entry is kept](walking-program-gaits.md#two-faults-to-leave-out) when the neutral pose changes | in a velocity walk with a posture change |
| [gait 3 and unknown numbers are refused](walking-program-gaits.md#order-of-the-feet) | for these numbers |
| each posture is [worked out from the stance](walking-program-commands.md#the-way-back-is-not-exact) | after the first posture that joins a turn with a shift or another turn |
| a [range for the height](walking-program-commands.md#what-a-rebuild-should-not-copy-and-what-it-must), a time limit for velocities, limits in the right unit | whenever they act |

How this is known: from the sections named in the table, that is Hiwonder's code and the loop in simulated time.

**Next:** [leg geometry](walking-program-leg-geometry.md), the calculation that turns each foot place of the loop into servo positions, then the [gaits](walking-program-gaits.md), which choose the places.

## Open questions

The program can be written from these pages. What only the robot can show is how its real timing and the paths that were never recorded behave.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The working loop:** on a stand, with nothing else recorded, measure the time between messages on `/servo_controller` during a counted walk. In the recordings, made while the computer also wrote camera pictures, the middle value was 21.5 ms.
- TODO(robot-on): **Threads and waiting:** on a stand, start 20 steps with time 2.0, send `gait` 0 and then `gait` -2, and note when the robot stands. By the code the second message does nothing until the step is finished.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>15 places cited</summary>

  - src/driver/controller/controller/move_controller.py, line 78
  - src/driver/controller/controller/move_controller.py, line 70
  - src/driver/controller/controller/move_controller.py, line 56
  - src/driver/controller/controller/move_controller.py, line 72
  - src/driver/controller/controller/move_controller.py, line 62
  - src/driver/controller/controller/move_controller.py, line 64
  - src/driver/controller/controller/move_controller.py, line 58
  - src/driver/controller/controller/move_controller.py, line 68
  - src/driver/controller/controller/move_controller.py, line 42
  - src/driver/controller/controller/move_controller.py, line 50
  - src/driver/controller/controller/move_controller.py, line 51
  - src/driver/controller/controller/move_controller.py, line 76
  - src/driver/controller/controller/move_controller.py, line 43
  - src/driver/controller/controller/step_controller.py, line 57
  - src/driver/controller/controller/step_controller.py, line 77

  </details>

- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
