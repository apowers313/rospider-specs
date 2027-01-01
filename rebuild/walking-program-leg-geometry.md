<!--
title: "Walking program: leg geometry"
description: "How to write the leg calculation -- hip places, link lengths, foot place to joint angles to servo counts, shifting and tilting the body, and the eight stances, with worked results to test a copy."
part: rebuild
status: draft
order: 56
group: The robot programs
-->
# Walking program: leg geometry

The leg calculation turns the place where a foot should be into three joint angles, and these into positions for the three servos of that leg.
Everything that moves the legs by foot places depends on it: walking, stances, tilting the body, single legs, and most of the maker's examples. It
stands between the walking program, which chooses the foot places, and the servo program, which passes the positions on. You write it as a Python
package that replaces a compiled library of the maker and the small modules around it. Remember one thing: the calculation believes in a simpler
leg than the robot has. Your copy must believe the same, or every stored stance and height would mean something else.

This page rests on the maker's compiled library, read instruction by instruction, and on [the maker's Python code](../overview/references.md#maker-code). The formulas were then put to the
test. Together with the [gaits](walking-program-gaits.md) and the [working loop](walking-program.md#the-working-loop) they give, to the count, every one of the
17,391 leg messages that the examined robot sent in three recorded walks. No copy was tried on the robot. Read first: [mechanical](../hardware/mechanical.md#legs),
for the real parts of a leg.

> HAZARD: Test a new leg calculation without a robot first, with the [results on this page](#check-your-copy), and then on a stand with the feet clear and a hand at the
> power switch. A fault moves 18 strong servos at once.

The drawing shows what goes into the package and what comes out. The gaits belong to the same package, but they have
[their own page](walking-program-gaits.md).

```mermaid
flowchart TB
  A["walking program and maker's examples<br/>choose where the feet go"]
  subgraph K["package kinematics, made here"]
    T["shift and tilt the body"]
    B["foot place to joint angles"]
    C["joint angles to servo positions"]
  end
  D["servo program<br/>/controller_manager"]
  A <-->|"six foot places, there and back"| T
  A -->|"leg number and foot place"| B
  B -->|"three angles for each leg"| C
  C -->|"servo numbers and counts"| D
  D --> E["leg servos"]
```

## How one foot place becomes three servo positions

The next drawing shows the robot as the calculation sees it. On the left are the six legs from above, on the right is one leg from the side. Each leg has three
joints. The hip swings the whole leg forward and back, the upper leg joint lifts it, and the knee moves the lower leg in and out.

![Hip axes, leg directions and feet of the six legs from above, and one leg from the side with its three lengths and two angles](../images/walking-program-leg-geometry/leg-angles-and-lengths.svg)

Take the left front foot in the normal stance. It stands 163.6 mm ahead of the body center, 140.8 mm to the left, and 70 mm below the height of the hip axes. The
calculation first subtracts the place of the left front hip. What is left points 51.9 degrees outward from straight ahead. At hip angle zero this leg points
45 degrees outward, so the hip must turn by 6.9 degrees.

Seen from the side, the rest is a flat triangle. Its corners are the upper leg axis, the knee and the foot, and all three sides are known: two are links of the leg, and the
third is the distance from the upper leg axis to the foot. So the other two angles are fixed. The upper leg rises 43.3 degrees above level, and the
lower leg is folded inward by 37.2 degrees from a right angle.

Last, each angle becomes a count, the servos' unit of position: 0 to 1000 over 240 degrees, with 500 for angle zero. Servo 5 at the hip gets 471, servo 3 at
the upper leg 319, and servo 1 at the lower leg 655.

This has three consequences:

- **A foot place decides the joints completely.** Two bends of the knee would reach the same place, and the calculation always takes the one with the knee up.
- **Parts that touch are not noticed.** The calculation refuses a place that the links cannot reach and an angle beyond the travel of a servo. It knows nothing of parts that touch before that.
- **The body stands higher than the numbers say.** The calculation takes count 500 for a level upper leg and an upright lower leg. The real leg most likely has
  [another shape there](../hardware/mechanical.md#where-angle-zero-is), so the robot stands about 25 mm higher.

How this is known: worked out with the formulas below; the examined robot sent the same three counts for this stance on 2026-12-28. The shape of the real leg is inferred.

## What you need

To write this you need little more than Python. The calculation runs on any PC, without a robot and without ROS, the robot's message system. Only the module
`x_joint_control` needs ROS, because it publishes the counts.

| What | Version on the examined robot | Where from | Used for |
|---|---|---|---|
| Python | 3.10.12 | [the container](../software/container.md) | the package |
| `scipy` | 1.8.0; any version with `Rotation` does | Ubuntu package `python3-scipy` | turning angles into quaternions |
| `servo_controller` | 0.0.0 | [servo program](servo-program.md#a-helper-for-other-programs) | the helper that publishes positions |
| `servo_controller_msgs` | 0.0.0 | [message definitions](interface-definitions.md#servo-positions-and-states-servo_controller_msgs) | the type of the published message |

A compiled library is not needed, because plain Python did the same work in the test above. Use `numpy` or a compiled language if a round of the
[working loop](walking-program.md#the-working-loop) takes too long on the Jetson Nano.

The maker's library is the file `kinematics.so`, written in Rust with PyO3 0.14.5, and it calls itself version 0.2.1. It is built for a 64-bit ARM processor with
Python 3.10 only, and there you can also [use it as it is](rebuild-overview.md).

How this is known: Hiwonder's code and the texts inside `kinematics.so`; versions measured (`container-python.txt`, `container-packages.txt`).

## Package and modules

Other programs import this package by the names of its modules and functions. Keep the names and the order of the arguments, or those programs fail.

The package is `kinematics`, version 0.0.0, of the kind `ament_python` (a ROS 2 package written in Python). It holds five modules and no program to start:

| Module | What it holds |
|---|---|
| `kinematics.kinematics` | the six calculating functions of the next table, and `__version__` with the text `0.2.1` |
| `kinematics.kinematics_calculate` | `transform_euler` and `transform_quat`, which [move all six feet at once](#shifting-and-tilting-the-body) |
| `kinematics.config` | the [table of joints](#the-table-of-joints) `SERVOS`, the list `LEG_LIST`, and the switch `SIMULATE`, which is false |
| `kinematics.x_joint_control` | the class [`JointControl`](#the-class-that-sends-the-counts) |
| `kinematics.pose_transformer` | a copy of `controller.pose_transformer`; see [body posture](walking-program-commands.md#body-posture) |

Around the modules stands the same frame as in the package `controller` ([package files](launch-tree.md#package-files)): `package.xml`, `setup.py`, a `setup.cfg` with the
folder `lib/kinematics`, the empty marker file `resource/kinematics`, and an empty `kinematics/__init__.py`. The original manifest names no dependencies; name `scipy`, `rclpy`, `servo_controller` and
`servo_controller_msgs` in yours. Its `setup.py` does not list the compiled library among the files to install. So the original package works only if the workspace is
[built with links](ros-setup.md) into the source folder (inferred), and a copy in plain Python works either way.

### The calculating functions

The six functions of `kinematics.kinematics` do the work that the maker compiled. The first two are described on this page, the other four on [gaits](walking-program-gaits.md).
A place is any sequence of exactly three numbers. A pose is any sequence of exactly six places, one for each foot, leg 1 first. Results are Python lists of floating-point numbers, not tuples.

| Function | Arguments | Result |
|---|---|---|
| `set_leg_position` | `leg` (whole number), second argument: the place of the foot | `[q1, q2, q3]` in rad |
| `transform_pose` | `leg`, `current_pos`, `translate`, `quaternions` (x, y, z, w) | `[x, y, z]` in mm |
| `set_step_mode` | `subdivision`, `step`, `leg_positions`, `gait`, `amplitude`, `height`, `direction`, `rotation` | 6 x `subdivision` places, see [gaits](walking-program-gaits.md#one-sixth-of-a-counted-step) |
| `cmd_vel_basic_data` | `velocity_x`, `velocity_y`, `angular_z`, `period` | four numbers, see [gaits](walking-program-gaits.md#walking-at-a-velocity) |
| `cmd_vel_aep_pep` | `cur_pose`, `aep_offset_x`, `aep_offset_y`, `frac_theta_2_sin`, `frac_theta_2_cos` | a list of two poses |
| `cmd_vel_new_point` | `gait`, `height`, `phase`, `aep`, `pep` | one pose |

The original takes the arguments by place or by these names; the maker's programs give all of them by place. The name of the second argument of `set_leg_position` is the single letter `p`.

### What nothing uses

Three leftovers of the original have no user, so you can leave them out. The first is `LEG_LIST`, which is `None, "LR", "LM", "LF", "RR", "RM", "RF"`; its order does not fit the leg numbers.
The second is a list of two servo kinds in the same module, `ServoType` with `BUS` 1 and `PWM` 2. The third is the launch file (a file that starts programs)
`kinematics_node.launch.py`. It names a program `search_kinematics_solutions` that this package does not hold, so it fails.

How this is known: Hiwonder's code; argument names, types and the kind of result read in `kinematics.so`; not run as a module.

## Axes, legs and lengths

The calculation knows the robot only by the constants of this section: the place and direction of six hips, and three lengths that are the same for all legs.

All places are in millimeters from the center of the body, at the height of the hip axes: x ahead, y to the left, z up. Angles are in
radians (rad). Legs are numbered counterclockwise seen from above, beginning at the left front. The direction `m` tells where a leg points at hip angle 0, measured
from straight ahead and positive to the left.

| Leg | Name | Hip axis x, `hx` (mm) | Hip axis y, `hy` (mm) | Direction at hip angle 0, `m` (rad) |
|---|---|---|---|---|
| 1 | left front, LF | 93.205 | 50.98 | pi/4 |
| 2 | left middle, LM | 0 | 73.535 | pi/2 |
| 3 | left rear, LR | -93.205 | 50.98 | 3 pi/4 |
| 4 | right rear, RR | -93.205 | -50.98 | -3 pi/4 |
| 5 | right middle, RM | 0 | -73.535 | -pi/2 |
| 6 | right front, RF | 93.205 | -50.98 | -pi/4 |

The three lengths are those of the side view, from the body outward:

| Length | Value (mm) | From -- to |
|---|---|---|
| `C` | 45.05032 | hip axis -- upper leg axis |
| `F` | 77.03 | upper leg axis -- knee axis |
| `T` | 123.5 | knee axis -- foot tip |

Do not mix up these hip places with the numbers 93.60 and 50.805 that the [stances](#the-built-in-stances) use. The maker has two slightly different sets, and a copy
needs both, each in its place.

How this is known: the constants in `kinematics.so` at 0x48D70 to 0x48E18; the stance numbers are in `build_in_pose.py`.

## Foot place to joint angles

With these constants, `set_leg_position(leg, (x, y, z))` works out the hip angle `q1`, the upper leg angle `q2` and the lower leg angle `q3`. The function moves nothing, in spite of its name. Its steps are:

1. If `leg` is not 1 to 6, raise a `ValueError` whose text begins with `Invalid leg index`.
2. Subtract the hip: `u = x - hx`, `v = y - hy`.
3. Hip angle: `q1 = atan2(v, u) - m`, brought into -pi to pi.
4. Reach outward from the upper leg axis: `r = sqrt(u^2 + v^2) - C`. It is negative if the foot is closer to the hip axis than `C`.
5. Straight distance from the upper leg axis to the foot: `D = sqrt(r^2 + z^2)`.
6. If `D` is 200.53 (= F + T) or more, the foot is too far for the leg: raise a `ValueError` whose text begins with `Unreachable position A`.
7. Work out `c = (D^2 + F^2 - T^2) / (2 F D)`. If its size is above 1, the foot is too close to fold the leg: raise a `ValueError` whose
   text begins with `Unreachable position B`. This happens for `D` below 46.47 (= T - F). `D` = 0 belongs to it: the original divides by zero and gets an infinite `c`, but Python would stop with another error, so test for 0 first.
8. Upper leg: `q2 = atan2(z, r) + acos(c)`.
9. Lower leg: `q3 = pi/2 - acos((D^2 - F^2 - T^2) / (2 F T))`.
10. Return `q1`, `q2`, `q3`.

### What the signs mean

A sign error sends a leg the wrong way. The signs mean the same on both sides of the body:

| Angle above 0 | What the leg does |
|---|---|
| `q1` | turns counterclockwise seen from above, so a left foot moves to the rear and a right foot to the front |
| `q2` | raises the knee |
| `q3` | swings the foot outward |

### Back from angles to a place

For tests you also need the way back. These formulas give the place of the foot from the three angles:

- `r = C + F cos q2 + T cos(q2 + q3 - pi/2)`
- `x = hx + r cos(m + q1)`
- `y = hy + r sin(m + q1)`
- `z = F sin q2 + T sin(q2 + q3 - pi/2)`

### Errors and odd inputs

Your copy need not match the texts of the errors beyond their beginning, because no program reads them; they only reach the log. After that beginning the original gives the leg
number, and for the errors A and B also the three numbers of the place, each with its letter.

A place without exactly three numbers, or a pose without exactly six places, raises a `ValueError` in all six functions; its text says which length was expected. An argument that is no sequence, or holds something that is no number, raises a `TypeError`.

A place that holds a NaN, the floating-point value for "not a number", is not refused here. The angles are then NaN as well, and the error comes when they are turned into counts.

The original works out `r` in another way that gives the same result: if the foot is within 0.001 mm of one of the two axes through the hip, it takes the
other distance alone. No result differs by more than 0.0000001 mm or rad because of it.

How this is known: `kinematics.so`, function at 0x9C58, read completely. Over 1,500 random places the formulas above and the library's own
instructions, carried out one by one in an interpreter, agreed to 0.000000000002 rad, and refused the same places. The kinds of error for wrong lengths follow from the public source of PyO3 0.14.5, whose text for them stands in the file; they were not provoked.

## Angles to servo positions

A servo understands counts, not angles, and left and right legs are mirrored. So each joint needs the number of its servo and a direction `d`, +1 or -1.
The calculation counts the joints from 1 to 18: hip, upper leg, lower leg of leg 1, then of leg 2, and so on. **These joint numbers are not the servo numbers.** Find the leg in the table, then read joint, servo and direction:

| Leg | Hip: joint, servo, d | Upper leg: joint, servo, d | Lower leg: joint, servo, d |
|---|---|---|---|
| 1 LF | 1, 5, -1 | 2, 3, -1 | 3, 1, -1 |
| 2 LM | 4, 11, -1 | 5, 9, -1 | 6, 7, -1 |
| 3 LR | 7, 17, -1 | 8, 15, -1 | 9, 13, -1 |
| 4 RR | 10, 18, -1 | 11, 16, +1 | 12, 14, +1 |
| 5 RM | 13, 12, -1 | 14, 10, +1 | 15, 8, +1 |
| 6 RF | 16, 6, -1 | 17, 4, +1 | 18, 2, +1 |

In words: all six hips are -1, the other left joints are -1, the other right joints are +1. The servo program has [the other sign for servo 12](servo-program.md#the-right-middle-hip). That
does not matter here, because counts are sent, not angles.

For the hips -1 means that a rising count turns the leg clockwise, seen from above. So a larger count of servo 5 takes the left front leg to the front, and a larger count of servo 6 takes the right front leg to the rear.
Walking on the examined robot agrees. With these signs it went ahead when told to, and while a foot was down the counts of servos 5, 11 and 17 fell and those of 6, 12 and 18 rose. A standing foot must go to the
rear to push the body ahead, so falling counts mean rearward on the left. If your copy walks backward when told to go ahead, look at the signs of the hips first.

How this is known: the signs are from Hiwonder's code. The walk was measured on 2026-12-31 on tiles, under [another program than the maker's](../overview/as-examined.md#readings-under-another-system) that uses the same signs ([counts and ways](../evidence/2026-12-31-hip-joint-signs/README.md)). What it says
about servo 5 alone is inferred, because nobody has moved that servo by itself and looked at the leg.

### From an angle to a count

An angle `q` in rad becomes a count in two steps. `W` is the whole travel of a servo, 240 degrees. Take it with all digits, as `math.radians(240)` = 4.1887902047863905 rad, because the count is cut and not rounded.

1. If the size of `q` is above `W/2` (2.0943951 rad, 120 degrees), raise a `ValueError` with the text `Invalid radians`, a space, and `q` with its sign and four decimals. An unknown joint number gives `Invalid joint id` and the number.
2. `count = (d q + W/2) / W x 1000`, then cut off the fraction. Do not round: a copy that rounds is off by one count in half of all cases.

### The table of joints

The table above stands in `kinematics.config` as the dictionary `SERVOS`. Its keys are the joint numbers as whole numbers, so `SERVOS[1]` is the left front hip. Each joint is again a dictionary:

| Key | Value |
|---|---|
| `name` | `coxa_joint_LF` (hip), `femur_joint_LF` (upper leg), `tibia_joint_LF` (lower leg) and so on, with the short name of the leg |
| `id` | servo number |
| `center` | 500 |
| `ticks` | 1000 |
| `direction` | `d` |
| `max_radians` | `W` |
| `offset` | 0; added to `q` before the direction |

These names differ from the names in the joint states, the joint angles that the servo program publishes. There the same joints are `coxa_LF_joint`, `femur_LF_joint` and `tibla_LF_joint`.

**Leave out joints 19 and 20 of the original.** Its table also holds `head_pan_joint` and `head_tilt_joint`, a rest of an older robot with a hobby servo head. They
carry the servo numbers 1 and 2 and a range of 500 to 2500, so a command to them would go to the lower legs of the two front legs.

### The class that sends the counts

`JointControl` joins the calculation to the robot: it takes angles, makes counts of them and publishes these. It is a ROS node (a program part with a name of its own) called `joint_control`. Its one publisher
sends on the topic, a named message channel, `servo_controller` (type `servo_controller_msgs/msg/ServosPosition`, queue 1).

`set_multi_joints(duration, data, joints_state=None)` moves several joints with one message:

1. Take `data`, any sequence of pairs of joint number and angle, and work out all counts in the given order. An unknown joint number or an angle that is too large raises a `ValueError`, and then nothing at all is sent.
2. Publish one message with `duration`, the unit `pulse` and one entry for each joint.
3. Return a copy of `joints_state`, a dictionary from joint name to angle in rad, with the new angles entered. If none was given, return nothing.

`set_joint(joint_id, radians, duration, joints_state=None)` does the same for one joint, with two differences. It enters the angle in the dictionary that was given, not in a copy, and returns that. It also limits
the count to 0 to 1000, which the test of the angle already ensures.

How this is known: Hiwonder's code (`config.py`, `x_joint_control.py`). That the counts are cut and not rounded also shows in every recorded message.

## Shifting and tilting the body

The same calculation also leans or raises the body, once the new foot places are known. The feet stay on the floor when the body moves, so in the body's own axes the feet move the other way.
`transform_pose(leg, p, t, quaternion)` gives the new place of one foot:

`p_new = R (p - t)`

- `p` is the place of the foot before, and `t` the shift of the body, both in mm.
- `R` is the ordinary 3 x 3 turning matrix of the quaternion, four numbers (x, y, z, w) that describe a turn.

The shift is taken off before the turn, and the turn is about the body center at the height of the hip axes. A leg number outside 1 to 6 raises the same `ValueError` as above, although the result does not depend on the leg.

The quaternion is used as it is, without bringing it to length 1, so the form of the matrix matters. It is the one with
1 - 2 (yy + zz), 1 - 2 (xx + zz) and 1 - 2 (xx + yy) on the diagonal. For example, the quaternion (0.1, 0.2, 0.3, 0.9) and the shift (3, -4, 5) bring the place (100, 50, -70) to (13.28, 103.96, -80.4).

### Which way the body goes

`R` turns the feet, not the body. This fixes the signs, and they are not what the words roll, pitch and yaw suggest:

| Value above 0 | Feet in the body's axes | The body (not tried on the robot) |
|---|---|---|
| shift x, y, z | move back, right, down | moves ahead, to the left, up |
| roll (about x) | left feet up, right feet down | leans to the left |
| pitch (about y) | front feet down, rear feet up | raises its front |
| yaw (about z) | turn counterclockwise | turns to the right |

### All six feet at once

Programs move the whole stance, so the module `kinematics_calculate` wraps the function for six feet:

- `transform_euler(pose, translate, axis, euler, degrees=True)` returns a tuple of six places, each a list `[x, y, z]`. It makes the quaternion with `Rotation.from_euler(axis, euler, degrees)` of `scipy`.
- `transform_quat(pose, translate, quaternion)` does the same with a quaternion that you give.

Hand `axis` on to `scipy` as it comes, because the maker's programs do not all use the same text. The walking program and most others use `xyz` in small letters, which means turns about fixed axes: first
roll, then pitch, then yaw, so `R = Rz(yaw) Ry(pitch) Rx(roll)`. The leaning circle of [`body_wave`](example-programs-body-and-vision.md#leaning-round-in-a-circle-body_wave) and the like one in the app's
`perform_actions.py` use `xy` with two angles.

How this is known: `kinematics.so`, function at 0xA3C4, compared with the formula like the one before; `kinematics_calculate.py`; for the axis texts, all calls in the maker's programs. That the body leans as
the table says follows from the code and was not looked at on the robot.

## The built-in stances

The calculation needs foot places to start from, and the stances supply them. A stance is six foot places and the height that the walking program writes down for it. Both stand as constants in the module
`controller.build_in_pose`: `DEFAULT_POSE` and so on for the feet, and `DEFAULT_POSE_TRANSFORM` and so on for the height.

All stances are mirrored left to right and front to rear, so four numbers describe each of them. The corner feet are at (+-xc, +-yc, -h) and the middle feet at (0, +-ym, -h), all in mm:

| Stance | xc | yc | ym | h | Written height |
|---|---|---|---|---|---|
| `DEFAULT_POSE` | 163.6 | 140.805 | 183.535 | 70 | 130 |
| `DEFAULT_POSE_M` | 163.6 | 140.805 | 183.535 | 95 | 155 |
| `NARROW_POSE` | 123.6 | 100.805 | 143.535 | 50 | 130 |
| `SLAM_POSE` | 163.6 | 140.805 | 183.535 | 100 | 160 |
| `HOLE_POSE` | 163.6 | 160.805 | 213.535 | 100 | 160 |
| `SHRINK_POSE` | 163.6 | 120.805 | 173.535 | 110 | 180 |
| `SIDE_SHIFT_POSE` | 93.6 | 185.805 | 185.805 | 70 | 130 |
| `RELAX_POSE` | 163.6 | 160.805 | 183.535 | 0 | none |

`DEFAULT_POSE` is the normal stance; [walking](../api/walking.md#take-a-built-in-stance) says what the others are for. Later [posture commands](walking-program-commands.md#body-posture) are
reckoned from the written height, so copy that column as it is. This holds for `NARROW_POSE` too: it has the height of `DEFAULT_POSE`, although its body is 20 mm lower.

Both are tuples of tuples, so a program that imports them cannot change them by accident. A stance is six tuples of three numbers, leg 1 first. Each value of the form `..._TRANSFORM` is `((0, 0, height), (0, 0, 0))`: shift in mm and turns in rad, as whole numbers. `RELAX_POSE` has none, so it cannot be asked for by name. The calculation refuses it as well, because
the middle upper legs would have to rise by 120.6 degrees.

How this is known: Hiwonder's code (`build_in_pose.py`); the refusal of `RELAX_POSE` was worked out.

## Check your copy

Test every part without ROS and without a robot, before a servo moves. If your counts differ by one here and there, look first at the cutting of the fraction, then at the hip places: with
the numbers of the stances (93.60, 50.805) in their place, the hips of the corner legs come out different.

### Foot place to angles and counts

Give each place to `set_leg_position` and turn the angles into counts. The counts are for the hip, upper leg and lower leg servo of the leg. The last three rows must raise an error.

| Leg | x, y, z (mm) | q1, q2, q3 (rad) | Counts |
|---|---|---|---|
| 1 | 163.6, 140.805, -70 | 0.1207, 0.7555, -0.6500 | 471, 319, 655 |
| 1 | 163.6, 140.805, -50 | 0.1207, 1.1007, -0.8203 | 471, 237, 695 |
| 2 | 0, 140, -50 | 0, 1.2664, -1.2799 | 500, 197, 805 |
| 2 | 20, 190, -60 | -0.1701, 0.9092, -0.6988 | 540, 282, 666 |
| 3 | -180, 120, -80 | 0.1136, 0.5998, -0.5815 | 472, 356, 638 |
| 4 | -150, -150, -50 | 0.2646, 1.1006, -0.8200 | 436, 762, 304 |
| 5 | -15, -170, -90 | -0.1543, 0.4323, -0.5734 | 536, 603, 363 |
| 6 | 190, -130, -40 | 0.1008, 1.2037, -0.7668 | 475, 787, 316 |
| 2 | 0, 319.2, 0 | refused, too far (A) | -- |
| 2 | 0, 118.6, -30 | refused, too close (B) | -- |
| 0 or 7 | any | refused, leg number | -- |

### Back from angles to places

With all three angles 0 a foot is `C + F` out and `T` below its hip axis. This puts the foot of leg 1 at (179.529, 137.304, -123.5) and that of leg 2 at (0, 195.615, -123.5).

Going there and back tests both directions at once: the place from the angles must be the first place again within 0.000001 mm, for all legs and stances.

### Stances

Work out all 18 counts of a stance to test the table of joints. A wrong servo number or direction shows here. (A [sum over the table itself](settings-and-calibration-tests.md#the-two-modules-configpy) also tests the names and ranges.) The counts stand in the order of servo 1 to 18. The first line is also what the examined robot sent on 2026-12-28.

| Stance | Servo 1 to 18 |
|---|---|
| `DEFAULT_POSE` | 655 344 319 680 471 528 664 335 318 681 500 500 655 344 319 680 528 471 |
| `DEFAULT_POSE_M` | 595 404 409 590 471 528 602 397 410 589 500 500 595 404 409 590 528 471 |
| `NARROW_POSE` | 819 180 202 797 443 556 798 201 197 802 500 500 819 180 202 797 556 443 |
| `SLAM_POSE` | 582 417 426 573 471 528 589 410 426 573 500 500 582 417 426 573 528 471 |
| `HOLE_POSE` | 549 450 427 572 448 551 527 472 431 568 500 500 549 450 427 572 551 448 |
| `SHRINK_POSE` | 578 421 464 535 500 499 577 422 463 536 500 500 578 421 464 535 499 500 |
| `SIDE_SHIFT_POSE` | 606 393 333 666 313 686 659 340 318 681 500 500 606 393 333 666 686 313 |

### Moving the body

Call `transform_euler(DEFAULT_POSE, shift, 'xyz', turns, degrees=False)`. A sign error in a turn shows at once in the second and third line. The last two columns are foot places in mm.

| Shift (mm) | Roll, pitch, yaw (rad) | Leg 1 | Leg 5 |
|---|---|---|---|
| 0, 0, 10 | 0, 0, 0 | 163.6, 140.805, -80 | 0, -183.535, -80 |
| 0, 0, 0 | 0.1, 0, 0 | 163.6, 147.090, -55.593 | 0, -175.630, -87.973 |
| 0, 0, 0 | 0, 0.1, 0 | 155.794, 140.805, -85.983 | -6.988, -183.535, -69.650 |
| 0, 0, 0 | 0, 0, 0.1 | 148.726, 156.434, -70 | 18.323, -182.618, -70 |
| 10, -5, 20 | 0.1, -0.05, 0.2 | 123.416, 182.213, -67.224 | 28.978, -166.214, -107.740 |

How this is known: worked out with the formulas of this page, which agree with the library itself. The counts of `DEFAULT_POSE` are also measured.

## What a rebuild should not copy, and what it must

Some oddities of the original look like faults but hold the maker's programs together. Others help nobody.

Copy these, or the maker's programs and your copy no longer fit together:

- The simple leg, with the upper leg level and the lower leg straight down at count 500. The robot then
  [stands about 25 mm higher](../hardware/mechanical.md#where-angle-zero-is) than the numbers say. But with a corrected leg every stored height, every stance and
  every maker program would mean something else.
- The direction of roll, pitch and yaw, because the maker's programs that tilt the body are written for it.
- Cutting instead of rounding, if you compare with the original count by count.

Do not copy these:

- Joints 19 and 20, `LEG_LIST`, and the launch file without a program.
- The silence about parts that touch. The original refuses only angles beyond 120 degrees, but a hip, for example,
  [touches much earlier](frame-and-legs.md#move-every-joint-by-hand). The servos can hold [limits of their own](../hardware/servos.md#limits-stored-in-each-servo), so set them on
  a new robot before you try far foot places. Those of the examined robot do not help here: its leg servos allow the [full range](../hardware/servos.md#servo-map), 0 to 1000.

How this is known: Hiwonder's code; the angles at which parts touch come from the maker's drawn parts, not from a real leg; the limits of the servos were measured.

**Next:** [the gaits](walking-program-gaits.md), which choose one foot place after the other for this calculation.

## Open questions

The calculation is complete. What stays open is how well its simple leg fits the real one, which matters if you want to improve it.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Shifting and tilting the body:** on a stand, send the posture messages of [the page on commands](walking-program-commands.md#check-your-copy) with roll 0.1 and then pitch 0.1, and note which side of the body goes down. By the code the left side for roll and the rear for pitch.
- TODO(robot-on): **Angles to servo positions:** on a stand, send servo 5 from 500 to 540 and note whether the left front leg swings to the front or to the rear. By the code it swings to the front, and the walks of the examined robot agree; this look at the single leg is still missing.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
