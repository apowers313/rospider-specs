<!--
title: "Manipulator kinematics program: tests"
description: "How to check a copy of the arm calculation -- requests to its services, direct calls, the order of the pitch search and random positions, each with the result that must follow."
part: rebuild
status: draft
order: 62
group: The robot programs
-->
# Manipulator kinematics program: tests

These tests tell a wrong copy of the arm calculation (`/arm_kinematics`) from the original. The maker's programs send its answers straight to the servos, so a small mistake in a formula becomes a wrong movement of the arm. Each test gives a
request or a call and the result that must follow. No robot is needed, because the program only calculates. Run the requests first. If one fails, the direct calls tell whether the fault lies in the calculation or in the program around it.

The expected results were worked out from the maker's compiled code, not measured on the robot. So they tell whether a copy answers like the original, not how well either describes the real arm.

Read first: [manipulator kinematics program](manipulator-kinematics-program.md), which holds the formulas and explains the names. It also describes the [stand-in for the servo program](manipulator-kinematics-program.md#check-your-copy)
that must run beside your program.

## How to read the results

Positions of the servos 19 to 23 are given as **counts**: 1000 counts are 240 degrees, and 500 is the middle. A count may differ by 1 where the exact value lies very close to a whole number. The **pitch** is the angle at which the gripper
points below the level. If you make requests of your own from places of whole counts, expect such differences often: about one solution in four, against the original, because rounding in the last digit then decides which way the count is cut. The angles themselves must agree to a billionth of a radian. `rpy` holds roll, pitch and yaw in degrees, and `min_variation` is the sum of the moves of the five servos.

You can run the tests without ROS 2 if you put small stand-ins in the place of `rclpy` and the message classes. Let them hand over every list of numbers as `array.array`, as the real classes do. With plain Python lists a copy can pass here and still end at its first real request.

The original goes wrong for [two kinds of place](manipulator-kinematics-program.md#two-places-where-the-original-goes-wrong). Test your copy with these faults first, and then with the two corrections switched on.

## Requests for servo positions

Before you publish the first servo state, send the first row: it must give empty lists. Then publish the positions 500, 720, 130, 150, 500 and send each row to `/arm_kinematics/set_pose_target`, with `resolution` 1.0 unless the row says
otherwise. `current_pulse` is 500, 720, 130, 150, 500 whenever there is a solution. These answers stay the same with the two corrections switched on.

| Position (m) | Pitch, range | `pulse` | `rpy` | `min_variation` | What it tests |
|---|---|---|---|---|---|
| 0.15, 0, 0.18 | 0, -90 to 90 | 500, 707, 6, 265, 504 | 1, 35, 0 | 256 | search upward |
| the same, `resolution` 0 | 0, -90 to 90 | 500, 707, 6, 265, 500 | 0, 35, 0 | 252 | the field is the roll |
| 0.15, 0, 0.18 | 80, -90 to 90 | 500, 450, 357, 54, 504 | 1, 63, 0 | 597 | far side of the range |
| 0.15, 0, 0.18 | -45, -90 to 0 | empty | empty | 0 | no solution, `success` true |
| 0.2, 0, 0.22 | 0, -180 to 180 | 500, 626, 4, 427, 504 | 1, 16, 0 | 501 | search upward, wide range |
| 0.2, 0.1, 0.15 | 30, -180 to 180 | 610, 469, 27, 503, 504 | 1, 30, 26.565051 | 821 | left is a higher count |
| 0.1, 0, 0.3 | 0, -180 to 180 | 500, 797, 175, 151, 504 | 1, 0, 0 | 127 | wanted pitch works |
| 0.16686, 0, 0.27 | 0, -180 to 180 | 500, 748, 2, 365, 504 | 1, 2, 0 | 375 | search upward, wide range |
| 0.18, -0.05, 0.02 | 80, -180 to 180 | 435, 144, 428, 218, 504 | 1, 80, -15.524111 | 1011 | low, near the height of the origin |
| 0.12, 0, 0.12 | -5, -3 to 5 | 500, 855, 996, 760, 504 | 1, 3, 0 | 1615 | wanted pitch below the range |
| 0.06, 0, 0.34 | -20, 0 to 60 | 500, 836, 220, 147, 504 | 1, -19, 0 | 213 | the second try, P + 1, is not replaced; a copy that replaces it finds nothing |
| 0, 0, 0.5 | -90, -180 to 180 | 500, 626, 247, 626, 504 | 1, -90, 0 | 691 | wrist over the turning axis; the other bend is 500, 373, 752, 373 |
| 0.03, 0.11, 0.1 | 90, -180 to 180 | 811, 395, 228, 126, 504 | 1, 90, 74.744881 | 762 | two solutions, see below |
| 0.3268, 0, 0.195 | 0, -180 to 180 | 500, 131, 486, 506, 504 | 1, 0, 0 | 1305 | just within reach |
| 0.3269, 0, 0.195 | 0, -180 to 180 | empty | empty | 0 | just beyond |

Repeat the row 0.03, 0.11, 0.1 with a servo state that says the arm was last sent to 61, 604, 771, 873, 500. The answer must then be 61, 604, 771, 873, 504 and yaw -105.255119, which shows that your program picks the nearest solution.

To test the limit for the sum of moves, publish the positions 30000, 720, 130, 150, 500 and send the first row again. The answer must be `pulse` and `rpy` empty, `current_pulse` 30000, 720, 130, 150, 500 and `min_variation` 5000, with no line in the log. Do this only beside the stand-in, never on the robot.

More places stand on other pages: seven for the [dances](app-programs-dances.md#arm-places-in-the-tests), and two complete picks in the [tests of the picking programs](example-programs-transport-picking-tests.md).

## Requests that show the two faults

These five requests meet the two weak places. A faithful copy gives the original's answer. With the two corrections switched on it gives the last column, and `rpy` changes only where that column says so.

| Position (m) | Pitch, range | `pulse` | `rpy` | `min_variation` | Fault | Corrected: `pulse`; `min_variation` |
|---|---|---|---|---|---|---|
| 0.16686, 0.01, 0.33 | 0, -180 to 180 | 500, 635, 229, 260, 504 | 1, 0, 3.429661 | 298 | wrist over the turning axis | 514, 635, 229, 260, 504; 312 |
| 0, 0.16686, 0.3 | 0, 0 to 0 | 500, 704, 91, 125, 300 | 1, 0, 90 | 280 | wrist over the turning axis | 875, 704, 91, 329, 504; 613 |
| 0.16686, 0.015, 0.3 | 0, -180 to 180 | 521, 677, 140, 290, 504 | 1, 4, 5.136838 | 218 | wrist over the turning axis: the level pose is dropped | 521, 704, 91, 329, 504; 259, with `rpy` 1, 0, 5.136838 |
| 0.24686, 0, 0.275 | 0, 0 to 0 | 500, 125, 875, 125, 504 | 1, 0, 0 | 1369 | one part level: the nearer pose is missed | 500, 500, 125, 500, 504; 579 |
| 0.08686, 0, 0.275 | 0, -180 to 180 | 500, 0, 125, 125, 504 | 1, 0, 0 | 1379 | one part level: count -625 limited to 0 | 500, 875, 125, 125, 504; 189 |

## Requests for a place

The opposite direction is tested through `/arm_kinematics/set_joint_value_target`. The first row is the arm straight up. The last two lie on both sides of the end of a range, so the last has no answer. A quaternion with all four signs reversed is the same rotation, but `w` must not be below 0.

| `joint_value` | Place (m) | Quaternion x, y, z, w |
|---|---|---|
| 500, 500, 500, 500, 500 | 0, 0, 0.52186 | 0, -0.7071, 0, 0.7071 |
| 500, 720, 130, 150, 500 | 0.12781, 0, 0.22466 | 0, 0.2588, 0, 0.9659 |
| 500, 650, 40, 215, 500 | 0.13091, 0, 0.14833 | 0, 0.4446, 0, 0.8957 |
| 610, 469, 27, 503, 504 | 0.19985, 0.09920, 0.14914 | -0.0517, 0.2558, 0.2183, 0.9403 |
| 200, 400, 600, 500, 700 | 0.01006, -0.03095, 0.51494 | -0.1470, -0.6917, -0.1470, 0.6917 |
| 500, 125, 500, 500, 500 | 0.32686, 0, 0.195 | 0, 0, 0, 1 |
| 500, 124, 500, 500, 500 | `solution` false, zeros | 0, 0, 0, 1 |

The maker's picking programs send the arm to 500, 110, 430, 390, 500 to put a block down. Servo 20 lies outside the range there, so the answer for this pose is `solution` false too.

`/arm_kinematics/get_current_pose` must give the place of the second row while the servo state holds 500, 720, 130, 150, 500.

## Changed lengths and ranges

A copy that ignores the services that set lengths and ranges would pass everything so far. First read the numbers right after the start. `/arm_kinematics/get_link` gives 0.195, 0.08, 0.08, 0.05186, 0.115. `/arm_kinematics/get_joint_range` gives -120.2, 120.2; -180.2, 0.2; -120.2, 120.2; -200.2, 20.2; -120.2, 120.2.

Then make one change at a time, send the request, and set the first numbers again before the next row. The servo state is 500, 720, 130, 150, 500 and `resolution` is 1.0. The faults of the original play no part here.

| Change | Position (m); pitch, range | `pulse` | `rpy` | `min_variation` | What it tests |
|---|---|---|---|---|---|
| lengths 0.1, 0.1, 0.06, 0.03, 0.09 | 0.12, 0.05, 0.15; 20, -180 to 180 | 594, 605, 22, 414, 504 | 1, 20, 22.619865 | 585 | all five lengths are used |
| joint 3 from -90 to 90 | 0.15, 0, 0.18; 0, -90 to 90 | 500, 601, 135, 188, 504 | 1, 48, 0 | 166 | the range of the search |
| joint 3 from 90 to -90 | the same | empty | empty | 0 | swapped ends let nothing through |
| joint 1 from 10 to 120 | 0, 0, 0.5; -90, -180 to 180 | 500, 626, 247, 626, 504 | 1, -90, 0 | 691 | t1 = 0 is not tested over the turning axis |
| joint 1 from 10 to 120 | 0.15, 0, 0.18; 0, -90 to 90 | empty | empty | 0 | t1 is tested elsewhere |
| joint 4 from -300 to 100 | 0.03, 0, 0.15; 150, 120 to 180 | 500, 280, 457, 1000, 504 | 1, 129, 0 | 1971 | the turn of 360 degrees follows the range; the sum is from before the limit to 1000 |
| none, but swapped ends of the pitch range | 0.1, 0, 0.3; 0, 90 to -90 | 500, 788, 187, 144, 504 | 1, 1, 0 | 135 | the first number is taken as the lower end |

With the lengths of the first row the counts 500, 720, 130, 150, 500 give the place 0.05954, 0, 0.149. With joint 1 from 10 to 120 they give `solution` false.

The corrections of a rebuild test t1 against its range over the turning axis too. With them switched on the fourth row gives empty lists.

## Direct calls of the functions

These calls leave out the services and test the module `inverse_kinematics` alone. The solutions are given as counts, by `angle2pulse` without cutting.

| Call | Must give |
|---|---|
| `get_ik([0.2, 0.0, 0.22], 0, [-180, 180])` | one entry, `rpy` [0, 16, 0], one solution: 500, 626.287, 4.465, 427.581, 500 |
| `get_ik([0.1, 0.0, 0.42], -60, [-90, 90])` | one entry with two solutions, in this order: 500, 697.755, 7.556, 669.688, 500 and 500, 205.312, 992.444, 177.245, 500 |
| `get_position_ik(0.2, 0, 0.2, 0, 0, 0)` | an empty list; the gripper cannot be level there |
| `get_position_ik(0.2, 0, 0.15, 0, 30, 20)`, a yaw that does not fit | 343.391, 463.682, 34.085, 430.876, 340.755, although the place these counts reach is 0.1542, -0.1187, 0.1111 |
| `get_position_ik(0, -0.16686, 0.3, 0, 0, 270)`, wrist over the turning axis | two solutions: 500, 704.106, 91.787, 125, 704.106 and 500, 295.894, 908.213, 125, 295.894. With the corrections one: 125, 704.106, 91.787, 329.106, 500, the same as for the yaw -90 |
| `get_ik([0.1, 0.1], 0, [-90, 90])` | an `IndexError` |

### The small functions

You need this table only if your copy also offers the [nine small functions](manipulator-kinematics-program.md#the-two-calculation-modules) that no program uses. Angles are in rad and lengths in m. Each `getTheta` function returns the list of values that lie in the range of its joint, with [the same steps](manipulator-kinematics-program.md#from-a-place-to-angles) and oddities as the full calculation. `px`, `py`, `pz` are the place of the wrist, with `pz` counted from the axis of servo 20 (X, Y, H in the steps).

<details>
<summary>Parameters and an example for each of the nine small functions</summary>

| Function and parameters | Result | Example |
|---|---|---|
| `radians(degrees)`, `degrees(randians)` | the angle in the other unit; the second parameter is spelled so | 180 gives 3.141593, and back |
| `float2zero(num)` | the snap | 0.0000005 gives 0; 0.000001 stays |
| `remove_same(num_list)` | the list without exactly equal later entries | 1, 2, 1, 1, 3 gives 1, 2, 3 |
| `getTheta3(px, py, pz)` | t3 | 0.1, 0, 0.05 gives 1.594236, -1.594236 |
| `getTheta2(theta3, pz)` | t2 | 1.594236, 0.05 gives -1.260766 |
| `getTheta1(theta3, theta2, px, py)` | t1 | 2, -0.5, 0.1, 0 gives 0; with the first two exchanged the list is empty |
| `getTheta4(theta3, theta2, theta1, ax, ay, az)` | t4, before 360 degrees are taken off; `ax`, `ay`, `az` is the direction along the gripper (n in the steps) | 2, -0.5, 0.3, 0.9553, 0.2955, 0 gives -3.070796 |
| `getTheta5(theta4, theta3, theta2, theta1, nx, ny, nz, ox, oy, oz)` | t5; `nx`, `ny`, `nz` is a of the steps, and `ox`, `oy`, `oz` is o with the opposite sign | -3.0708, 2, -0.5, 0.3, 0.0587, -0.1898, 0.9801, 0.2896, -0.9363, -0.1987 gives 0.20002 |

</details>

## The order of the pitch search

If `get_ik` gives another pitch than expected, look at the order in which it tries them. These examples check [steps 2 to 4 of the search](manipulator-kinematics-program.md#the-search-for-a-pitch) alone. All are for the range -3 to 5 and a
step of 1 degree:

| Wanted pitch | Tries, in this order |
|---|---|
| 0 | 0, 1, -1, 2, -2, 3, -3, 4, 5 |
| 4 | 4, 5, 3, 2, 1, 0, -1, -2, -3 |
| 0.5 | 0.5, 1.5, -0.5, 2.5, -1.5, 3.5, -2.5, 5 |
| 10, above the range | 10, 11, 9, 12, 8, up to 15 and 5, then 4 down to -3 |
| -5, below the range | 5, -4, 4, -3, 3, then -2 up to 5 |

Two more cases show how the steps run on. With the same range, the wanted pitch 0.3 and a step of 0.7 the tries are 0.3, 1, -0.4, 1.7, -1.1, 2.4, -1.8, 3.1, -2.5, 4.3, 5. With the ends swapped, 5 to -3, the wanted pitch 1 and a step of 1 they are -3, 2, -4, 3, -5, 4, -6, 5, -7.

## Many random positions

The last test shows faults that no single row meets. It needs the two corrections switched on:

1. Take 20,000 random sets of five counts from 0 to 1000 whose angles lie in the ranges, and calculate the place of each.
2. Work out the pitch as t2 + t3 + t4 + 90 degrees, and add or subtract 360 until it lies between -180 and 180. Do not take it from `qua2rpy`, which cannot tell 100 from 80 degrees.
3. Call `get_ik` with the place, this pitch and the same pitch as both ends of the range. Turn each solution into whole counts and calculate the place again. If a cut count lies just outside the range, add 1.

With the corrections every request has a solution, and every place agrees within 3.1 mm, because each count is worth 0.24 degree. Without them, as in the original, about 30 of the 20,000 have none; single runs of a right copy gave from 18 to 43. About 4 in 1000 solutions are then farther off, some
by more than 20 cm.

How this is known, for all tests: the tables were worked out by evaluating the maker's compiled code ([Hiwonder's code](../overview/references.md#maker-code)) in a simulator and following the node's steps in a script. The requests, the places and the rows with changed lengths and ranges were worked out again with the maker's node itself, run on a PC with stand-ins for ROS 2 and the simulated calculation. The order of every
example of the search was also seen in the simulator. The small functions and the row with 30000 were run in the same way. How often a cut count differs was counted for 491 solutions, whose angles differed by less than 1e-13 rad. The corrected answers and the test with random positions were run with programs that follow the steps of the [program's page](manipulator-kinematics-program.md). Nothing was measured on the robot.

**Next:** [what a rebuild should not copy](manipulator-kinematics-program.md#what-a-rebuild-should-not-copy), the faults that a copy can pass these tests with, then the [gamepad and keyboard programs](gamepad-and-keyboard-programs.md).

## Open questions

No result here needs the robot. What only the real arm can show is listed on [manipulator kinematics program](manipulator-kinematics-program.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
