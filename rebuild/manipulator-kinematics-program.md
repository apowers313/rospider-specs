<!--
title: Manipulator kinematics program
description: "How to write the program that calculates arm positions -- its services, the arm's geometry, both directions of the calculation as formulas, the search for a pitch, counts and angles, and failures."
part: rebuild
status: draft
order: 61
group: The robot programs
-->
# Manipulator kinematics program

The manipulator kinematics program (`/arm_kinematics`), which other pages call the arm calculation, turns a wanted place of the gripper into positions for the servos 19 to 23, and servo positions back into the place of the gripper. It moves nothing: it only answers. The dances and every example that aims the arm ask it, and then send the result to the [servo program](servo-program.md) (`/controller_manager`) themselves. What you make is one Python package: the program that answers, and the calculation that the maker supplies only as two compiled files. Remember one consequence: the gripper often ends at another angle than the one asked for, because the program searches for the nearest angle at which the place can be reached. Only the reply field `rpy` tells which one it took.

This page rests on the maker's Python files, read completely, and on the machine code of the two compiled files, which was evaluated instruction by instruction in a simulator. The formulas below agree with that code to a billionth of a meter or radian. The copy on the examined robot and [Hiwonder's code](../overview/references.md#maker-code) are the same. Nothing was tried on the robot, so how well the calculation describes the real arm is not known. Read first: [manipulator](../api/manipulator.md), which shows how to use the services.

The drawing shows who asks and who answers. The result goes back to the asker, who sends it on. The program knows where the arm was last sent, but only from the servo program.

```mermaid
flowchart TB
  A["dances, examples,<br/>your program"]
  K["arm calculation<br/>/arm_kinematics"]
  S["servo program<br/>/controller_manager"]
  A -->|"1: place and pitch"| K
  K -->|"2: five positions, or none"| A
  A -->|"3: positions, on<br/>/servo_controller"| S
  S -->|"last commanded positions, on<br/>/controller_manager/servo_states"| K
```

## How a place becomes five servo positions

Follow one request. A program asks for the place 0.15 m ahead and 0.18 m high. The gripper shall be level, and every pitch from -90 to 90 degrees is permitted. The **pitch** is the angle at which the gripper points below the level, so 0 is level and 90 is straight down. The second drawing shows the steps that follow.

```mermaid
flowchart TB
  A["request: place, pitch, range"] --> B["direction of the turntable<br/>from x and y"]
  B --> C["take the next pitch,<br/>the wanted one first"]
  C --> D["step back by the gripper's length:<br/>place of the wrist"]
  D --> E{"can the arm reach<br/>this wrist?"}
  E -->|"no"| C
  E -->|"yes"| F["turn the angles into counts"]
  F --> G["keep the solution nearest<br/>to the last commanded counts"]
  G --> H["reply: five counts,<br/>and the pitch in rpy"]
  C -->|"range used up"| I["reply: empty lists"]
```

The program hands the numbers of the request unchanged to the calculation, as Python lists. The calculation works out the direction of the turntable, servo 19, from x and y: here 0 degrees. Then it tries pitch after pitch: 0, 1, -1, 2, -2 and so on. For each one it steps back from the wanted place by the length of the gripper, which gives the place of the wrist, the axis of servo 22. It asks whether the two equal parts of the arm can reach that wrist within the ranges of the joints. The first pitch that works is 35 degrees, pointing down.

The program turns the angles into **counts**, the position numbers of the servos (1000 counts are 240 degrees, 500 is the middle). Here they are 500, 707, 6, 265 and 504. One pitch can have several solutions, so the program compares each with the last commanded counts and returns the nearest.

This has three consequences:

- **The answer can depend on where the arm was last sent,** namely if a pitch has more than one solution.
- **A wanted pitch is a wish, not a demand,** unless both ends of the range are set to it.
- **The answer can ask for more than a servo gives.** The calculation does not know the [limits stored in the servos](../hardware/servos.md#limits-stored-in-each-servo). Servo 21 stops at 50, so in this example the real gripper would end about 4 cm higher than asked.

How this is known: Hiwonder's code, the numbers worked out with it, not tried; the limit of servo 21 measured.

## What you need

You need to write the calculation only if the maker's compiled files do not suit you. They are in [the public code](rebuild-overview.md#the-makers-code-may-be-used-as-it-is) and run on a 64-bit ARM processor with Python 3.10 alone. Either way the program runs in [the container](../software/container.md), the Docker container that holds ROS 2, and uses these parts:

| What | Version on the examined robot | Used for |
|---|---|---|
| Python | 3.10.12 | the program |
| `rclpy` | 3.3.13 | node and services |
| `numpy` | 1.24.4 | matrices, eigenvectors |
| `geometry_msgs`, `std_srvs` | 4.2.3 | `Pose`, `Quaternion`; `Trigger` |
| `arm_kinematics_msgs`, `servo_controller_msgs` | 0.0.0 | the maker's types, on [interface definitions](interface-definitions.md#the-arm-calculation-arm_kinematics_msgs) |

You need no compiler for your copy. The maker's two files were made with Cython 3.0.9, but one request tries at most 361 pitches with two short calculations each. So plain Python is fast enough as a rule (inferred): a copy in Python needed 2 milliseconds on a PC to try all 361. Measure it on the computer if one of your programs asks ten times a second.

How this is known: versions measured (`container-python.txt`, `container-packages.txt`); Cython's version from the text inside the compiled files.

## Package and files

With these parts in place, make the package. Other packages import its modules by name, so the names are part of the interface. The first table lists what the package holds as a whole:

| Item | Value |
|---|---|
| ROS package | `arm_kinematics`, version 0.0.0, build type `ament_python` |
| Program to start | `search_kinematics_solutions`, which runs `main` of the module `arm_kinematics.search_kinematics_solutions_node` |
| Folder for programs | `lib/arm_kinematics` of the install folder. In `setup.cfg` the key `script_dir` of the section `develop` and the key `install_scripts` of the section `install` both have the value `$base/lib/arm_kinematics` |
| Installed below `share/arm_kinematics` | all of `launch/`, and `package.xml` |
| Installed in `share/ament_index/resource_index/packages` | the empty marker file `resource/arm_kinematics` |
| Launch file, which starts the program | `arm_kinematics_node.launch.py`: starts this program alone, output to the screen, no arguments, no node name, namespace or parameters |
| Source folder in the container | `/home/ubuntu/ros2_ws/src/driver/arm_kinematics` |

The second lists its modules. The two that end in `_kinematics` are the maker's compiled files, `forward_kinematics.so` and `inverse_kinematics.so`:

| Module | What it holds | Used by |
|---|---|---|
| `search_kinematics_solutions_node` | the node, that is, the running program with its services | the launch file |
| `transform` | lengths, joint ranges, [conversions](#counts-and-angles) | the node, both calculations, examples |
| `forward_kinematics` | class `ForwardKinematics`: from angles to a place | the node |
| `inverse_kinematics` | functions for the way back | the node |
| `kinematics_control` | two [helpers that fill requests](#helpers-for-other-programs) | nearly all programs that move the arm |
| `kinematics_demo` | a demonstration, see below | nobody |

You can leave out `kinematics_demo`. It defines no function and moves nothing. Loading the file prints the lengths and ranges, the place and direction for five counts of 500, and as counts the results of the two calls `get_ik([0.2, 0.0, 0.22], 0, [-180, 180])` and `get_position_ik(0.2, 0, 0.2, 0, 0, 0)`, which are also among [the tests](manipulator-kinematics-program-tests.md#direct-calls-of-the-functions). It then shows how to set other lengths and ranges and prints them. So a program that imports it calculates with a wrong arm afterwards: the base 0.185 m high, and every joint limited to -90 to 0 degrees.

The maker's `setup.py` installs only Python files. So its two `.so` files are found only if the workspace, the folder in which ROS 2 packages are built, is built with [links to the source folder](ros-setup.md) (`--symlink-install`). In a plain build the node would stop at its first import (inferred). A rebuild in Python has no such trouble.

Write your own `package.xml`. The maker's names only test packages, so name what you use as `exec_depend` in yours: `rclpy`, `python3-numpy`, `geometry_msgs`, `std_srvs`, `arm_kinematics_msgs`, `servo_controller_msgs`, and `launch` and `launch_ros` for the launch file. The folder `test` of the original holds only ROS 2's three standard style checks, so you can leave it out. No program reads its maintainer, description or license. In the original the last two are unfilled lines of the template.

How this is known: Hiwonder's code (`setup.py`, `setup.cfg`, `package.xml`, launch file, and a search of the workspace for the imports).

## Interfaces

To the other programs the package is one node with eight services; a service is a request that gets one reply ([ROS 2 basics](../api/ros2-basics.md)). The main one is `/arm_kinematics/set_pose_target`, the request of the example above.

| Interface | Kind | Type |
|---|---|---|
| `/controller_manager/servo_states` | subscribes, queue 1 | `servo_controller_msgs/msg/ServoStateList` |
| `/controller_manager/init_finish` | waits for this service, never calls it | `std_srvs/srv/Trigger` |
| `/arm_kinematics/set_pose_target` | service | `arm_kinematics_msgs/srv/SetRobotPose` |
| `/arm_kinematics/set_joint_value_target` | service | `arm_kinematics_msgs/srv/SetJointValue` |
| `/arm_kinematics/get_current_pose` | service | `arm_kinematics_msgs/srv/GetRobotPose` |
| `/arm_kinematics/set_link`, `/arm_kinematics/get_link` | services | `arm_kinematics_msgs/srv/SetLink`, `GetLink` |
| `/arm_kinematics/set_joint_range`, `/arm_kinematics/get_joint_range` | services | `arm_kinematics_msgs/srv/SetJointRange`, `GetJointRange` |
| `/arm_kinematics/init_finish` | service | `std_srvs/srv/Trigger` |

Call the node `arm_kinematics`, because it makes the names of its services relative to its own (`~/`). It has no parameters, publishes nothing, and answers one request at a time. All ends use the usual delivery settings of ROS 2 (topic reliable and volatile). Fields, types and order of the maker's types are on [interface definitions](interface-definitions.md#the-arm-calculation-arm_kinematics_msgs).

How this is known: Hiwonder's code; the names were also measured (`ros-graph.json`).

## What the node does

Behind these interfaces the node remembers three things: the last five arm positions, the five lengths of the arm, and the five joint ranges. The original keeps lengths and ranges twice, once in each calculation. A rebuild needs them only once. The sections below follow the node from its start through each kind of request to its end.

### At the start

The order matters at the end: other programs take the existence of `/arm_kinematics/init_finish` as "ready", so this service comes last.

1. Load lengths and ranges from `transform`.
2. Start the node; the list of arm positions is empty.
3. Subscribe to the servo states.
4. Wait without a time limit, and without a message, until `/controller_manager/init_finish` exists.
5. Offer the seven working services, then `/arm_kinematics/init_finish`. The original's order is `set_link`, `get_link`, `set_joint_range`, `get_joint_range`, `set_pose_target`, `get_current_pose`, `set_joint_value_target`.
6. Write `start` to the log, in green, and serve until the program is ended. Green means level INFO, with ESC `[1;32m` before the text and ESC `[0m` after it.

### On each servo state message

The servo states tell the node where the arm was last sent. They hold commanded positions, not readings. Keep the field `position` of every entry whose `id` is 19 to 23, in the order in which they stand in the message, and replace the old list. The servo program sends them in the order joint1 to joint5, which are servos 19 to 23.

### On a request for servo positions

This is `/arm_kinematics/set_pose_target`, the request that was followed above. The calculation gives all solutions, and the node chooses one:

1. Call the [search](#the-search-for-a-pitch) with the position, the pitch and the range. The field `resolution` goes in as the **roll** of the gripper in degrees, that is, its turn about its own axis. It is not the step of the search, which is always 1 degree: see [below](#the-field-resolution-turns-the-wrist). `duration` is not read. Turn `position` and `pitch_range` into Python lists first, because `rclpy` delivers them as `array.array`, which the maker's `get_ik` refuses with an error.
2. If there is no solution, or no servo state has arrived yet, answer `success` true, three empty lists, and `min_variation` 0.
3. Otherwise turn each solution into five [whole counts](#counts-and-angles). For each, add up the five distances between its counts and the last arm positions, all with the same weight. Keep the one with the smallest sum; of equal ones the first.
4. Limit each count of the chosen solution to 0 to 1000. The sum of step 3 stays that of the counts before this step. With the original ranges the limit changes only the count -625 of the [second weak place](#one-part-of-the-arm-level).
5. Answer `success` true and these four fields: `pulse` (the five counts), `current_pulse` (the last arm positions), `rpy` (roll, pitch, yaw in degrees at which the solution was found) and `min_variation` (the sum of step 3).

### On a request for the place

Two services ask the opposite question: where is the gripper? For `/arm_kinematics/set_joint_value_target`, turn the first five numbers of `joint_value` into angles and calculate the [place](#from-angles-to-a-place). Answer `success` true, `solution` true and `pose`. If an angle lies outside its range, answer `success` true, `solution` false and an untouched `Pose`, that is, all zeros but `orientation.w` 1.

For `/arm_kinematics/get_current_pose`, do the same with the last arm positions.

### On a request about lengths and ranges

The other services read and change the numbers of the calculation. A change lasts until the program ends.

| Service | What to do | Answer |
|---|---|---|
| `/arm_kinematics/set_link` | take the five lengths (m) as they are, without a check | `success` true, `message` `set_link` |
| `/arm_kinematics/set_joint_range` | take the five pairs (degrees) as they are, without a check | `success` true, `message` `set_joint_range` |
| `/arm_kinematics/get_link` | nothing | `success` true and the present lengths; in `Link` the field `link3` holds 0.05186 and `end_effector_link` 0.115 |
| `/arm_kinematics/get_joint_range` | nothing | `success` true and the present ranges, in degrees |
| `/arm_kinematics/init_finish` | nothing | `success` true and an empty `message` |

### When something is wrong

The original catches no error in a service. So one bad request ends the whole program, and the dances and examples then [wait for answers without end](../api/manipulator.md#a-request-with-too-few-numbers-ends-the-arm-calculation). The table lists what the original does with each bad input; a rebuild [need not copy](#what-a-rebuild-should-not-copy) the ends.

| What comes in | What the original does |
|---|---|
| fewer than three numbers in `position`, two in `pitch_range` or five in `joint_value` | the program ends |
| more numbers than needed | the surplus is ignored |
| `get_current_pose` before the first servo state, or after one that lacks an arm servo | the program ends |
| a `pitch` or a range that is not a finite number | the program ends |
| a number in `position` or `resolution` that is not finite | no solution |
| a `joint_value` that is not a number (NaN) | it passes the test of the ranges, because it is neither below nor above them; then the program ends in the search for the eigenvector |
| an infinite `joint_value` | `solution` false |
| `link1` or `link2` set to 0 | the next `set_pose_target` divides by zero, and the program ends. If both are smaller than 0.000001 there is no solution instead. A request for a place works |
| a length set to NaN or infinite | `set_pose_target` finds no solution. A request for a place ends the program if it is `base_link`, `link1` or `link2`, and otherwise returns a place that is not finite. After a NaN `get_link` ends the program |
| a joint range set with its ends swapped | no angle lies in it: no solution, and `solution` false |
| a joint range set with a NaN | `set_pose_target` finds no solution, a request for a place takes that end as open, and `get_joint_range` ends the program |
| `/controller_manager` stops | the node goes on with the last positions |

A servo state that lacks some of the five arm servos is a case of its own, because `set_pose_target` then finds no nearest solution. It writes `choose solution error` to the log, in green, once for each yaw that has solutions. It answers with `pulse` and `rpy` empty, `current_pulse` the shorter list, and `min_variation` 5000. A state with none of the five counts as no state. If only one is left, the original compares all five counts with that one. A state that names an arm servo twice, so that the list has more than five numbers, gives the same line and answer as one that lacks a servo. The answer is also the same, but without the line in the log, if all five servos are there and every solution has a sum of moves of 5000 or more. Then `current_pulse` holds all five positions. This needs very wide joint ranges or a servo state far outside 0 to 1000, so the maker's programs never meet it.

After NaN, `get_link` and `get_joint_range` end the program because the node compares the numbers of its two calculations, and NaN equals nothing. A rebuild that keeps the numbers once has no such comparison.

### At the end

Nothing is saved and nothing is sent. The original does not catch Ctrl+C or a stop signal, so it ends with Python's error text on the screen and an exit code other than 0 (inferred). Nothing depends on that, and a rebuild may end silently.

How this is known: Hiwonder's code (`search_kinematics_solutions_node.py`, `transform.py`, the two compiled files). That an error in a service ends the program follows from [rclpy](../overview/references.md#ros2-rclpy-source); not tried. What follows from odd lengths and ranges was seen in the simulator, with the maker's node beside it. The end by a NaN or an infinite length in a request for a place was seen on a PC with numpy 1.26.4, not with the robot's 1.24.4. That lists arrive as `array.array` is how ROS 2 builds its Python message types; the maker's node converts both.

## The arm in the calculation

The rest of the page is the calculation that the node calls, and it begins with the arm that the calculation believes in: a turntable that carries three straight parts in one upright plane. The real arm has small sideways offsets, which the [robot model](robot-description.md#arm-and-gripper-base) holds, a few millimeters in all. The calculation leaves them out.

The drawing shows the arm straight up, as it stands with servos 19 to 23 at 500: the lengths that the arm calculation uses are on the left, those of the robot model on the right, and the red arrows show which way each joint turns when its angle in the robot model grows. The calculation counts the tilts of servos 20 to 22 the other way.

![The arm from the side, straight up at angle zero, with its five joints, link lengths, camera and gripper](../images/mechanical/arm-from-the-side.svg)

### Origin, axes and lengths

Everything is measured from one origin: x ahead, y to the left, z up, in meters. The origin is on the turning axis of servo 19, 0.195 m below the axis of servo 20.

| Length | Name | Value (m) |
|---|---|---|
| height of the axis of servo 20 | `base_link`, B | 0.195 |
| axis of servo 20 to axis of servo 21 | `link1`, a1 | 0.08 |
| axis of servo 21 to axis of servo 22 | `link2`, a2 | 0.08 |
| axis of servo 22 to the wrist turn (servo 23) | `link3` | 0.05186 |
| from there to the meant point of the gripper | `tool_link` | 0.115 |

Only the sum L = `link3` + `tool_link` = 0.16686 m enters the formulas. The point at its end is the "place of the gripper" everywhere on this page. It is not the point at which the robot model ends the arm, which lies [about 37 mm short of it](../hardware/mechanical.md#where-the-arm-ends).

You need one more number if you compare a place with the frames on `/tf`, the topic on which the robot publishes where its parts are. There `base_link` is not the length above but the frame of the robot's body. In that frame the origin of the calculation lies at (0.065, 0, -0.069) m, and the axes have the same directions. So a place in `base_link` is the place of this calculation plus (0.065, 0, -0.069).

### Angles and their ranges

The calculation has five angles of its own, t1 to t5. The table gives them in terms of the count c of each servo and of the joint angle m that the [servo program](servo-program.md#angles-and-counts) publishes for the same count.

| Angle | Servo | In degrees | By the published joint angle | Range (degrees) |
|---|---|---|---|---|
| t1 | 19 | -120 + 0.24 c | m1 | -120.2 to 120.2 |
| t2 | 20 | 30 - 0.24 c | -90 - m2 | -180.2 to 0.2 |
| t3 | 21 | 120 - 0.24 c | -m3 | -120.2 to 120.2 |
| t4 | 22 | 30 - 0.24 c | -90 - m4 | -200.2 to 20.2 |
| t5 | 23 | -120 + 0.24 c | m5 | -120.2 to 120.2 |

With all counts at 500 the arm stands straight up. t2 is the angle of the first part below the level, so -90 is up and 0 is straight ahead. Each range is a round number of degrees, widened by 0.2 at both ends against rounding.

Three more angles describe the gripper:

- **Pitch** is its angle below the level: p = t2 + t3 + t4 + 90 degrees. **A positive pitch points down**, 90 straight down, -90 straight up, and beyond 90 either way back toward the robot.
- **Yaw** is its compass direction, positive to the left.
- **Roll** is its turn about its own axis.

How this is known: Hiwonder's code; the comparison with the robot model and the origin in `base_link` were worked out from its joint origins (joint1 and joint2).

## From angles to a place

With these lengths and angles the easier direction is a chain of three straight parts. It serves the two services that ask for a place. Input are t1 to t5 in radians. If one lies outside its range, there is no result (the original returns False); the ends themselves are allowed. Otherwise, with p = t2 + t3 + t4 + pi/2:

```text
h = a1 cos(t2) + a2 cos(t2 + t3) + L cos(p)          distance from the turning axis
x = h cos(t1)
y = h sin(t1)
z = B - a1 sin(t2) - a2 sin(t2 + t3) - L sin(p)
R = Rz(t1) Ry(p) Rx(t5)                              rotation matrix of the gripper
```

Rx, Ry and Rz are the usual right-handed turns about fixed axes. So the gripper's own axes are x along the gripper, y to its left and z up when it is level and straight ahead.

The reply gives the direction as a **quaternion**, four numbers x, y, z, w that stand for a rotation. A level gripper straight ahead has (0, 0, 0, 1). Use the unit quaternion that belongs to R, with w not below 0. When w is 0, as with a gripper turned by half a turn, both signs of the other three mean the same rotation. Which one the original gives there depends on rounding in the last digit, so do not try to match it. A roll, pitch, yaw taken from this quaternion are t5, p and t1.

The original finds the quaternion as the eigenvector of the largest eigenvalue of a symmetric 4 x 4 matrix made from R, which also serves a slightly inexact R.

How this is known: Hiwonder's compiled file. The formulas agree with it for 550 random positions.

## From a place to angles

The way back is harder, because a place can have several solutions or none. This part takes a full pose: x, y, z in meters, and roll, pitch and yaw in degrees. It returns a list of solutions, each [t1, t2, t3, t4, t5] in radians, or an empty list. The [search](#the-search-for-a-pitch) calls it many times.

Build the steps as they stand first. They give the answers of the original, with its [two faults](#two-places-where-the-original-goes-wrong), and so do the expected values of the [tests](manipulator-kinematics-program-tests.md). Two terms are used throughout. The function **snap(v)** gives 0 if v lies between -0.000001 and 0.000001, else v. **In range** here means strictly between the two ends. Where a second value is dropped because it is **equal**, it must be exactly the same number; two values that differ in the last digit give two solutions.

1. **The gripper's axes.** From roll, pitch p and yaw w, make R = Rz(w) Ry(p) Rx(roll). Call its columns n (along the gripper), o and a.
2. **The wrist.** Step back from the place: X = x - L n_x, Y = y - L n_y, H = z - L n_z - B.
3. **t3, the bend of servo 21.** Let c = (X^2 + Y^2 + H^2 - a1^2 - a2^2) / (2 a1 a2). If c lies outside -1.000001 to 1.000001, there is no solution. Let s = snap(1 - c^2); below 0 means no solution. Let T = snap(atan2(snap(sqrt(s)), snap(c))). The possible values are T, then -T, each if in range; an equal second one is dropped.
4. **t2, for each t3.** Let A = a1 + a2 cos(t3), b = a2 sin(t3), D = snap(A^2 + b^2 - H^2). D is the square of the wrist's distance from the turning axis.
   - If D is below 0, there is no solution.
   - If b - H is within 0.000001 of 0, the only value is pi, without a test of the range.
   - Otherwise the values are snap(2 atan((A + sqrt(D)) / (b - H))), then the same with minus before the root, each if in range; an equal second one is dropped.
5. **t1, for each t2.** Let r = a1 cos(t2) + a2 cos(t2 + t3). Take r from these two angles, not from X and Y.
   - If r is within 0.000001 of 0, take t1 = 0, without a test of the range (the wrist stands over the turning axis).
   - Otherwise t1 = snap(atan2(snap(Y / r), snap(X / r))), if in range. A negative r is allowed: the arm then leans back over its base.
6. **t4.** Let q = t2 + t3 and g = n_x cos(t1) + n_y sin(t1). Then t4 = atan2(snap(-(g cos(q) - n_z sin(q))), snap(-g sin(q) - n_z cos(q))), which lies between -pi and pi. Let W be 360 degrees plus the present lower end of joint 4, so 159.8 degrees at the start and another number after `set_joint_range`.
   - If t4 is W or more, accept it as it is, also if it is in range.
   - Otherwise accept it, snapped, if it is in range.
7. **t5.** With u = (cos(t1) cos(q + t4), sin(t1) cos(q + t4), -sin(q + t4)): t5 = snap(atan2(snap(u . o), snap(u . a))), if in range. The point stands for the scalar product.
8. **The entry.** If t4 is W or more, subtract 360 degrees and snap it. Add [t1, t2, t3, t4, t5] to the list.

Nothing checks whether the yaw fits the direction to the place. The search always gives a fitting one. A program of your own that calls this part with a yaw the arm cannot take gets no solution, or one whose place and direction are wrong; the last of the [direct calls](manipulator-kinematics-program-tests.md#direct-calls-of-the-functions) in the tests shows it.

How this is known: Hiwonder's compiled file, functions `getTheta1` to `getTheta5` and `get_position_ik`. The simulator and these steps gave the same lists in the same order, in 17,000 requests, a part of them with other joint ranges.

## The search for a pitch

The steps above answer for one pitch. The search tries them for one pitch after another until the place can be reached. It is the function `get_ik(position, pitch, pitch_range, roll=0, resolution=1)`, where `resolution` is the step. All angles are in degrees.

1. yaw = atan2(y, x), in degrees. The opposite yaw is yaw + 180, less 360 if that is above 180.
2. Let lo and hi be the distances from the wanted pitch P to the lower and the upper end of the range, both without sign. Let N be the whole part of min(lo, hi) / step.
3. Try, in this order: P, P + step, P - step, P + 2 step, P - 2 step, and so on up to N steps each way. If P itself lies below the lower end, the tries change: P and each P - k step below the lower end are replaced by the upper end and the upper end minus k step. **The tries P + k step are never replaced**, also below the range.
4. If nothing was found, go on alone to the farther end: if lo is smaller than hi, P + lo + k step, otherwise P - hi - k step, for k = 1, 2, ... up to the whole part of the difference between lo and hi, divided by the step. The original works out this number and N before the first try. So an infinite end of the range stops it with an error even if the wanted pitch would work.
5. At each pitch, calculate the solutions for yaw and for the opposite yaw. If at least one of the two lists is not empty, stop and return them: a list with one or two entries, first yaw, then opposite yaw, each entry [list of solutions, [roll, pitch, yaw]].
6. If no pitch works, return an empty list.

The opposite yaw matters for places close to the robot: the gripper then points back toward the base. So one pitch can have up to four solutions, two bends of servo 21 for each yaw. A positive t3, a count of servo 21 below 500, comes first.

Four details complete the steps:

- **The first number of the range is always the lower end.** The search does not sort the two. If they are swapped, it follows the steps literally: a wanted pitch between them lies below the "lower end", so P and each P - k step are replaced and the tries leave the range.
- **Each try is worked out from P or from an end,** as the formulas stand, not by adding the step to the try before. Only the last digit of a step that is not whole can differ from the original's.
- **A step of 0 raises a `ZeroDivisionError`.** With a negative step nothing is tried and the list is empty, or P alone is tried if an end of the range is less than one step away. The node never sends either.
- **Nothing limits the number of tries.** A range of a million degrees keeps the program busy, and it answers nobody else meanwhile.

For the range -3 to 5 and the wanted pitch 0 the tries are 0, 1, -1, 2, -2, 3, -3, 4, 5. A wanted pitch above the range is tried too, and one below it begins at the far end: for -5 the tries begin with 5, -4, 4. None of the maker's running programs asks for a pitch outside its range, so only your own can meet this. [More examples](manipulator-kinematics-program-tests.md#the-order-of-the-pitch-search) are among the tests.

How this is known: Hiwonder's compiled file, function `get_ik`; the order was also seen in the simulator.

### Two places where the original goes wrong

For most places these steps are right, but for two kinds of place they are not. A rebuild that shall move like the original keeps both faults, because one of them shapes the maker's [dances](app-programs-dances.md#arm-places). If you want the arm to go where it is asked, put the two corrections below behind one switch that is off at first. The original has no such switch and no program of the maker's looks for one, so its form is yours, for example a parameter of the node. Then you can test your copy against the original's answers and turn the corrections on afterwards.

#### The wrist over the turning axis

Step 4 of [the way back](#from-a-place-to-angles) snaps D, the square of the wrist's distance from the turning axis. Snapping it to 0 means that a wrist less than 1 mm from the axis is treated as if it stood on it. Then r in step 5 is about 0, and the original does one of two wrong things. It takes t1 = 0, whatever the yaw, or it finds a direction of about 180 degrees off and drops the solution.

This hits places at the distance L from the axis with a level gripper, which is where the maker's dances and the color tracking keep the arm. For a place straight ahead t1 = 0 is right. For the place 0.16686, 0.01, 0.33 servo 19 stays at 500 and the gripper ends 1 cm to the side; for 0, 0.16686, 0.3 it ends more than 0.2 m away.

To correct it, take t1 = yaw in step 5 whenever step 4 has snapped D to 0, if in range, and keep D at 0 for t2. Bring a yaw outside -180 to 180 degrees into that span by whole turns first; only a direct call of `get_position_ik` can hand in one. The place is then at most 1 mm off. Do not test r instead: it is only about 0 here and can point the wrong way.

#### One part of the arm level

b equals H in step 4 in two cases, and in both the original looks at one value only:

- **The second part lies level** (t2 + t3 is 0). The solution t2 = 2 atan(-(b + H) / (2 A)) is not calculated.
- **The first part lies level and points back.** The only value, pi, is the same direction as -180 degrees, which servo 20 reaches at count 875. But the original keeps it as +180 degrees, count -625, which step 4 of [the service](#on-a-request-for-servo-positions) limits to 0. Then the first part of the arm would point ahead and down instead of straight back, for example for the place 0.08686, 0, 0.275 with a level gripper.

A place must hit this height to 0.001 mm, so the fault is rare. For the same reason the original loses some poses with servo 20 at 875, whenever rounding gives t2 as just below +180 instead of -180 degrees.

To correct it, take two values if b - H is within 0.000001 of 0: first pi, then 2 atan(-(b + H) / (2 A)). Leave the second out if A is 0, because the formula then gives no second one; that needs a joint 3 that may bend by 180 degrees or changed lengths. In every case subtract 360 degrees from a value that is at least 360 degrees plus the lower end of joint 2 (179.8 degrees at the start), and only then snap it and test the range.

How this is known: Hiwonder's compiled file, and both cases seen in the simulator. The corrections are this spec's own; they were tried on 20,000 random positions, not on the robot.

### The field resolution turns the wrist

A third oddity lies not in the calculation but in the way the node calls it. The node hands the search four values in a row, and the fourth is the roll. So a request with `resolution` 1.0, which all of the maker's programs send, asks for a gripper turned by 1 degree. By the code the answer is count 504 for servo 23 instead of 500, `rpy` begins with 1.0, and the step stays 1.

The place is not changed by it. A `resolution` of 0 gives count 500 and does no harm. Any other value turns the wrist by that many degrees, 4.17 counts each.

Copy this if your node must answer like the original. If you rather pass the value as the step, refuse 0, which the search would divide by.

How this is known: the argument order in the compiled file; not tried on the robot.

## Counts and angles

The calculation works in angles and the servos in counts, so the module `transform` turns one into the other. It holds two kinds of constants:

- **Lengths and ranges:** `base_link`, `link1`, `link2`, `link3`, `tool_link` (m), and `joint1` to `joint5` (ranges as [lowest, highest] in degrees, already widened). Their values are [above](#the-arm-in-the-calculation).
- **Maps:** `joint1_map` to `joint5_map`. Each is a list of six numbers: lowest, highest and middle count, then the three angles that belong to them.

| Map | Content |
|---|---|
| `joint1_map`, `joint5_map` | 0, 1000, 500, -120, 120, 0 |
| `joint2_map`, `joint4_map` | 0, 1000, 500, 30, -210, -90 |
| `joint3_map` | 0, 1000, 500, 120, -120, 0 |

The functions of the module follow. The node needs the first two: `pulse2angle` for a request for the place, and `angle2pulse` for a request for servo positions.

| Function | What it does |
|---|---|
| `pulse2angle(pulse)` | five counts to a tuple of five angles in radians: (count - 500) / 1000 x (last angle - first angle) + middle angle, for each joint |
| `angle2pulse(angle, convert_int=False)` | a **list of solutions** in radians to a list of lists of counts, by the reverse formula, not limited. With `convert_int` true the fraction is cut off, toward 0; nothing is rounded |
| `angle_transform(angle, param, inverse=False)` | one joint and one map: a count to an angle in **degrees**; with `inverse` true an angle in degrees to a count: (angle - middle angle) / (last angle - first angle) x 1000 + 500 |
| `rot2rpy(R)` | 3 x 3 `numpy` matrix to a list [roll, pitch, yaw] in degrees, by the rule below; one that is no rotation raises an assertion error |
| `rot2qua(M)` | 3 x 3 matrix to a `Quaternion` message, w not below 0 |
| `qua2rpy(q)` | a `Quaternion` message, or a list x, y, z, w, to a tuple (roll, pitch, yaw) in degrees, by the formulas of [`sdk.common.qua2rpy`](maker-libraries.md#rotations-and-matrices), but with the argument of asin limited to -1 to 1 |
| `isRotationMatrix(R)`, `safe_asin(v)`, `safe_acos(v)` | the test of a rotation, below; arc functions that limit v to -1 to 1 |

**Keep the order of the formula in `angle2pulse`, because the fraction is cut.** It turns radians into degrees first, with `math.degrees`, and then uses the formula in the order written, in double precision. `pulse2angle` ends with `math.radians` in the same way. For the same reason a solution near the end of a range can give a count that the other direction refuses. Servo 20 is accepted from 125 to 875 and servo 22 from 41 to 959, but the search can return 124 and 40.

For `rot2rpy`, count rows and columns from 0 and let s = sqrt(R00^2 + R10^2). Then roll = atan2(R21, R22), pitch = atan2(-R20, s) and yaw = atan2(R10, R00). If s is below 0.000001, roll = atan2(-R12, R11) and yaw = 0. A matrix counts as a rotation if the norm of (unit matrix minus R transposed times R) is below 0.000001.

Do not take the pitch of the gripper from `qua2rpy` if it can point back toward the robot: this function never gives a pitch beyond 90 degrees either way. At 90 its roll and yaw come from rounding alone.

How this is known: Hiwonder's code (`transform.py`).

## The two calculation modules

You now have all the mathematics; this section gives the calls under which the original offers it. Other programs could import these, so keep the names. No program of the maker's except the node and the demonstration does.

| Call | Result |
|---|---|
| `ForwardKinematics(debug=False)` | an object with the lengths and ranges of `transform` |
| `.get_fk(angles)` | [[x, y, z], `Quaternion`], or False if an angle is out of range. Other than five angles raise a `ValueError`. With `debug` true one line is printed for the first angle that is out of range: its name, its value and its range, all in rad |
| `.set_link(base_link, link1, link2, link3, tool_link)`, `.get_link()` | set; read as a list of five, m |
| `.set_joint_range(j1, j2, j3, j4, j5, unit='rad')`, `.get_joint_range(unit='rad')` | set; read as five pairs. Units are `rad` and `deg`. With any other the first prints a text and changes nothing, and the second returns None without a text |
| `inverse_kinematics.get_ik(position, pitch, pitch_range, roll=0, resolution=1)` | [the search](#the-search-for-a-pitch). `position` and `pitch_range` must be lists; other types, also tuples and `array.array`, raise a `TypeError` |
| `inverse_kinematics.get_position_ik(x, y, z, roll, pitch, yaw)` | [one pose](#from-a-place-to-angles), angles in degrees, all six needed |
| `inverse_kinematics.set_link`, `get_link`, `set_joint_range`, `get_joint_range` | as above, for this module alone. The unit must be given |
| `inverse_kinematics.enable_print(p)` | 1 makes it print a text (in Chinese: a singular point without solution) for each t2 at which the wrist stands over the turning axis; 0 at the start |

No program reads the printed texts, so write your own. A list that is too short raises an `IndexError`, in `get_ik` as in `pulse2angle`; surplus numbers are ignored.

Some parameters of the original have other names than in the table, which matters only to a caller that passes them by name. They are `pluse` in `get_fk`, `l0` to `l4` in `inverse_kinematics.set_link`, and `j1` to `j5` in both `set_joint_range`. A `ForwardKinematics` object also keeps its numbers as attributes: `debug`, `base_link`, `link1`, `link2`, `link3`, `tool_link`, and `joint1` to `joint5` (pairs in rad).

<details>
<summary>More functions of the compiled file, which nothing uses: get_rpy_ik and nine small ones</summary>

A rebuild may leave out `get_rpy_ik(position, orientation, tolerance, resolution=1)`. It tries turned poses around a full orientation until one has a solution, and returns [solutions, [roll, pitch, yaw]] for the pose that worked, or an empty list. `position` is [x, y, z] in m. `orientation` and `tolerance` are [roll, pitch, yaw] in degrees, and `resolution` is the step in degrees. The first three must be lists.

For each angle with tolerance T it takes the values 0, step, 2 step ... below 2 T + step. It cuts each to a whole number i, and adds i to the wanted angle if i is even and -(i + 1) if it is odd; for yaw half of that. Each trio goes to `get_position_ik`. Roll changes slowest, yaw fastest. Two examples for the orientation 10, 20, 30 and a step of 1 show it. With the tolerance 2, 0, 0 the roll is 10, 8, 12, 6, 14. With 0, 0, 2 the yaw is 30, 29, 31, 28, 32. So roll and pitch go twice as far as the tolerance says. A step of 0 raises a `ZeroDivisionError`. A negative step gives an empty list, unless its size is more than twice each of the three tolerances: then the wanted pose is tried.

The other nine are the single steps of the calculation: `radians`, `degrees`, `float2zero` (the snap), `remove_same` (drops exactly equal entries of a list) and `getTheta1` to `getTheta5`. No program of the maker's imports them. If you want them all the same, [the tests](manipulator-kinematics-program-tests.md#the-small-functions) give the parameters and results of each.

</details>

How this is known: Hiwonder's compiled files; `get_rpy_ik` was watched in the simulator, not compared by formula.

## Helpers for other programs

The programs that ask the node share two small functions, which save them from filling the request field by field. They are in the module `arm_kinematics.kinematics_control`. Both only return a request object; the caller sends it.

| Function | Returns |
|---|---|
| `set_pose_target(position, pitch, pitch_range=[-180.0, 180.0], resolution=1.0, duration=1.0)` | a `SetRobotPose` request, with every number but `duration` turned into a float. So pass `duration` as a float; `rclpy` refuses a whole number there |
| `set_joint_value_target(joint_value)` | a `SetJointValue` request with floats |

HAZARD: do not start this file as a program on a robot. It then moves the arm without end, and the arm jumps to its first place in 0.1 s.

Started that way, the file asks for the places 0.15, 0, 0.18 to 0.27 m and then 0.18 to 0.09 m in steps of 0.01 m, with pitch 0 in the range -90 to 90. It sends each answer with a move time of 0.1 s, servos 23 and 24 at 500. A rebuild can leave this part out.

How this is known: Hiwonder's code (`kinematics_control.py`); not tried.

## Constants

The lengths, ranges and maps stand in the sections above, and services can change the first two. The numbers below are fixed in the program; no setting changes them while it runs.

| What | Value | Unit |
|---|---|---|
| counts for a turn of 240 degrees | 1000 | counts |
| values taken as zero (snap) | below 0.000001 in size | rad, m or none |
| widening of each joint range | 0.2 | degrees |
| step of the pitch search | 1 | degrees |
| largest sum of moves a solution may have | below 5000 | counts |
| servo numbers read from the servo states | 19 to 23 | -- |

How this is known: Hiwonder's code.

## Check your copy

You can compare your program with the original without a robot. Run it beside a stand-in for the servo program that offers `/controller_manager/init_finish` and publishes `/controller_manager/servo_states` with the positions 500, 720, 130, 150, 500 for the servos 19 to 23. That is the pose in which the maker's programs carry the arm.

Then send the request of the example above to `/arm_kinematics/set_pose_target`: position 0.15, 0, 0.18, pitch 0, range -90 to 90, `resolution` 1.0. The reply must hold `pulse` 500, 707, 6, 265, 504, `rpy` 1, 35, 0 and `min_variation` 256.

One right answer proves little. The complete tests, each with its expected result, are on a page of their own, [manipulator kinematics program: tests](manipulator-kinematics-program-tests.md). They cover the requests in both directions, changed lengths and ranges, the two faults with and without the corrections, direct calls of the functions, the order of the search, and 20,000 random positions.

How this is known: worked out by evaluating the maker's compiled code in the simulator and following the node's steps in a script; not measured on the robot.

## What a rebuild should not copy

A copy that passes the tests has the faults of the original too. A user meets some of them, and these are listed under [known problems](../api/manipulator.md#known-problems) of the manipulator. Leave out or change these:

- **The end of the program** on a list that is too short or on an early `get_current_pose`. Answer without a solution instead.
- **The silent wait at the start.** Write a message.
- **`success` true in every case,** if you may change the callers, since they test `pulse`.
- **The [two weak places](#two-places-where-the-original-goes-wrong) of the geometry.** Correct them behind a switch. The sideways sweeps of the [dances](app-programs-dances.md#arm-places) then look a little different, because servo 19 turns near the middle too.

You may also use the limits stored in the servos as joint ranges (servo 21: 50 to 950, for example; see [servos](../hardware/servos.md#limits-stored-in-each-servo)), because the maker's ranges let the search return counts that the servo refuses. Fewer places are then found, so the maker's programs may find none where they found one.

## What it must copy to stay compatible

The maker's programs send whatever comes out straight to the servos, so another answer is another movement of the arm. Keep these as they are:

- the order of the search and the choice of the nearest solution
- the cut fractions
- the names, also that `set_pose_target` moves nothing
- degrees in `rpy`
- `init_finish` as the last service

The [roll of 1 degree](#the-field-resolution-turns-the-wrist) is harmless either way.

How this is known: Hiwonder's code, for this section and the one before.

**Next:** the [tests](manipulator-kinematics-program-tests.md) for your copy, then the [gamepad and keyboard programs](gamepad-and-keyboard-programs.md), with which a person drives the legs and the arm.

## Open questions

The calculation is known completely; what is open is how well it describes the real arm. So the [tests](manipulator-kinematics-program-tests.md) tell whether your copy answers like the original, but not how close the real gripper comes to a place.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The field resolution turns the wrist:** with the robot's programs running, call `/arm_kinematics/set_pose_target` for 0.1, 0, 0.3, pitch 0, range -180 to 180, once with `resolution` 1.0 and once with 0.0. It moves nothing. Note `pulse` and `rpy`: the fifth count should be 504 and then 500.
- TODO(robot-on): **The arm in the calculation:** on a stand, send the arm to 500, 720, 130, 150, 500 and measure with a ruler where the closed fingertips are, from the axis of servo 19 and from the bottom of the robot's body, against the calculated 0.128 m ahead and 0.225 m high.
- TODO(robot-on): **What you need:** the time from request to reply of the original for a place that has no solution, with the range -180 to 180.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
