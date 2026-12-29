<!--
title: "Example programs that carry objects: tests for picking a block"
description: "How to check a copy of automatic_pick and intelligent_pick -- pictures, speeds, turning, counts and servo positions with the results that must follow."
part: rebuild
status: draft
order: 88
group: Examples, voice and large models
-->
# Example programs that carry objects: tests for picking a block

These tests tell a wrong copy of the two picking programs, `automatic_pick` and `intelligent_pick`, from the original. The programs walk the robot to a colored block and take it with the arm. The
walking program, the arm calculation and the servo program carry out what they ask for, so a small mistake in a formula becomes a wrong step or a grip beside the block. Each test gives an input and the result that must follow.
Run all but the last test without the robot, against listeners that only record, because with the real programs the same messages move the legs and the arm.

The expected results are worked out, not seen: they come from a program written from the description and OpenCV 4.11.0, on a PC. How well the original grips on the robot stays open.

Read first: [picking a block](example-programs-transport-picking.md), which holds the rules that are tested here and explains the names.

<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip form=short -->
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](example-programs-transport-picking.md))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows the way of one picture through the program. Each box is a rule with a test below, and each arrow says what it hands on.

```mermaid
flowchart TB
  A["find the patch"] -->|center of the patch| B["speeds"]
  A -->|angle of the patch| C["turning in align"]
  B -->|both speeds 0| C
  C -->|sides square| D["counting"]
  D -->|27th picture| E["place of the block"]
  E -->|servo positions| F["order of the messages"]
```

## How to read the results

A picture passes the rules in the order of the drawing, so test them in this order: a wrong center spoils every later result. Allow 1 pixel, 1 degree, 1 count (the unit of a servo position) and 1 mm.
The wanted pixel is the place in the picture at which the block must lie before the robot grips.

## Finding the patch

Fill a picture of 640 x 400 with gray 128, 128, 128 and draw a filled turned rectangle in pure red (0, 0, 255 in OpenCV's order). The [search](example-programs-transport-picking.md#finding-the-colored-patch) must return:

| Center, width, height, angle | Color asked | Result x, y, angle |
|---|---|---|
| 332, 318, 60, 60, 0 | red | 332, 318, 90 |
| 300, 200, 80, 40, 20 | red | 299, 199, 20 |
| 300, 200, 80, 40, 60 | red | 299, 199, 60 |
| 300, 200, 6, 6, 0 | red | -1, -1, -1 (too small) |
| 300, 200, 60, 60, 0 | blue | -1, -1, -1 |
| the same in pure blue (255, 0, 0) | blue | 300, 200, 90 |

The fourth and fifth rows are the ones in which nothing may be found.

## Speeds

The center now becomes a forward speed in m/s and a turning speed in rad/s, by the [walking law](example-programs-transport-picking.md#from-pixels-to-speeds). Each cell gives the two in this order, with the wanted pixel 332, 318 for the block:

| Patch at | Block, tolerance 20 | Block, tolerance 30 |
|---|---|---|
| 332, 298 | 0, 0 | 0, 0 |
| 332, 297 | 0.0094, 0 | 0, 0 |
| 332, 284 | 0.02, 0 | 0.02, 0 |
| 332, 339 | -0.0074, 0 | 0, 0 |
| 332, 354 | -0.0134, 0 | -0.0134, 0 |
| 311, 318 | 0, 0.031 | 0, 0 |
| 354, 318 | 0, 0 | 0, 0 |
| 355, 318 | 0, -0.013 | 0, 0 |
| 200, 318 | 0, 0.142 | 0, 0.142 |
| 8, 318 | 0, 0.2 | 0, 0.2 |

The row 354, 318 shows an oddity that a copy must keep: at 22 pixels to the right the robot still does not turn.

For the [put-down place](example-programs-transport-picking.md#walking-to-the-put-down-place), with the wanted pixel 352, 227, a patch at 352, 196 gives 0.01876, 0; 352, 150 gives 0.02, 0; 383, 227 gives 0, -0.021; 10, 227 gives 0, 0.33.

## Turning in `align`

When both speeds are 0, the angle of the patch decides. `linear.y` is the speed sideways and `angular.z` the turning speed in rad/s, which differs between the programs:

| Angle found | `linear.y` (m/s) | `angular.z`, `automatic_pick` | `angular.z`, `intelligent_pick` |
|---|---|---|---|
| 90, 89 or 0.5 | 0 | 0 | 0 |
| 88 (counts as square) | -0.0018 | 0.010 | 0.015 |
| 87 (not square) | -0.0027 | 0.015 | 0.0225 |
| 80 | -0.0090 | 0.050 | 0.075 |
| 45 | -0.0405 | 0.225 | 0.3375 |
| 40 | -0.0450 | 0.250 | 0.375 |
| 39 | 0.0351 | -0.195 | -0.2925 |
| 30 | 0.0270 | -0.150 | -0.225 |
| 10 | 0.0090 | -0.050 | -0.075 |

The sign changes between 40 and 39, because angles below 40 are taken as those of the block's other side.

## Counting

The grip begins only after a row of quiet pictures. Feed a patch at 335, 310 with the angle 90 again and again. Every `Twist`, the velocity message, is zero and the mark *grip* is set at the 27th picture in both programs. With
the angle 70 the first five are zero; from the 6th on `linear.y` is -0.018 and `angular.z` is 0.1 or 0.15, without end.

Four more rows test the counters. All values are the same for both programs:

| Feed | Expect |
|---|---|
| always 332, 318 with angle 88 | *grip* at the 27th picture, although the robot turns a little from the 6th on |
| always 332, 318 with angle 87 | no *grip*, however long you feed it |
| 16 pictures at 332, 318 with angle 90, then one at 307, 318, then 332, 318 with angle 60 | zeros at the 17th picture, because the tolerance is now 30, and *grip* at the 27th |
| the same, but the 17th picture at 297, 318 | `angular.z` 0.045 at the 17th, then only zeros, and *grip* 17 pictures after it, at the 34th |

In the last row the angle 60 never turns the robot, because the block is [squared only once](example-programs-transport-picking.md#what-follows-from-these-numbers).

## Place of the block

At the 27th picture the program works out [where the block is](example-programs-transport-picking.md#from-a-pixel-to-a-place-for-the-gripper). Take the wanted pixel 332, 318, all depth values 250, `fx = fy = 450`, `cx = 320`, `cy = 200` and the arm in pose A:

| | `automatic_pick` | `intelligent_pick` |
|---|---|---|
| Point in the camera's frame (m) | -0.0029, 0.0695, 0.265 | the same |
| Point in the gripper's frame (m) | 0.164, 0.0139, -0.0245 | 0.164, 0.0209, -0.0245 |
| Place in the arm's coordinates (m) | 0.1894, 0.0139, 0.0520 | 0.1894, 0.0209, 0.0520 |
| Sent to the arm calculation (m), pitch 80 | 0.1794, -0.0061, 0.0220 | 0.1894, 0.0209, 0.0520 |
| Servos 19 to 23 | 491, 192, 337, 261, 504 | 526, 200, 409, 189, 504 |

The arm calculation (`/arm_kinematics`) cuts its counts to whole numbers and turns the wrist by 1 degree, which gives the 504. An answer with 500 for servo 23 comes from a copy that does not treat [`resolution`](manipulator-kinematics-program.md#the-field-resolution-turns-the-wrist) like the original.

Then set the depth rows 313 to 317 to 0 and the column 327 to 10000 and repeat. Nothing in the table may change, because these values do not count.

## While storing

The programs can also store the wanted pixel themselves. Start with [`debug:=pick`](example-programs-transport-picking.md#storing-the-pixel-with-debug) and feed the same patch again and again. The first 11 `Twist` messages of `automatic_pick` and the first 21 of `intelligent_pick` are zero. Then the file holds the center of the patch, and *grip* is set 27 pictures later. With `broadcast` true `automatic_pick` plays `find_target` at the 12th picture and not before, and the `Twist` of that picture follows only when the sound has ended.

## Length of the arm sequences

The arm sequences have no reply to wait for, so a wrong pause shows only in the clock. Let the stand-ins answer at once and take the time from the `Traveling` message with `gait` -2 that opens the sequence. The third column counts the messages on `/servo_controller`:

| Sequence | Program | Arm messages | New `status` after (s) | Next goal after (s) |
|---|---|---|---|---|
| grip, with a solution | `automatic_pick` | 4 | 7.5 | 9.5 |
| grip, with a solution | `intelligent_pick` | 4 | 7.5 | 7.5 |
| grip, without a solution | `automatic_pick` | 6 | 7.1 | 9.1 |
| grip, without a solution | `intelligent_pick` | 0 | 2.0 | 2.0 |
| put down | both | 6 | 6.4 | none |
| find | `intelligent_pick` | 2 | none | 12.0 |

The fourth row is the original's; a [repaired copy](example-programs-transport-repairs.md#what-counts-as-a-grip) puts `status` back there and sends no goal. If your copy waits for the reply to each change of `status`, it may be a little slower.

## Order of the messages

With the values right, look at the order in which they go out. Record all topics during one grip with stand-ins for the services. No `Twist` may follow the `Traveling` message with `gait` -2 that opens an arm sequence. The original can fail this test, `intelligent_pick` [more easily](example-programs-transport-picking.md#when-grip-is-set-and-when-the-last-zeros-go-out); your program must not.

## On the robot

Only when all of this fits, go to the robot (not tried). With the robot supported on a stand, the feet clear and the gripper empty, let only the picture part run, and compare the commands with the tables. Do not start the original programs for a comparison
on a standing robot before the stop has been tested ([walking](../api/walking.md#stop-the-robot)).

How this is known: all results of this page were computed on 2026-12-29. The servo positions come from a program written from the [page of the arm calculation](manipulator-kinematics-program.md). A program written from the description and a restatement of the original's walking law gave the same speeds and the same moment of the grip for 76,853 random pictures. The original's own steering functions, run alone on a PC with stand-ins for ROS, gave the same speeds and the same place of the block as a second such program for 127,019 more, and the same arm sequences. The search of the original and that of a copy written from the description found the same center and angle, and drew the same marks, in 3000 random pictures with OpenCV 4.11.0.

**Next:** [what a rebuild should not copy](example-programs-transport-picking.md#what-a-rebuild-should-not-copy), the faults that a copy can pass these tests with, or [voice programs](voice-programs.md), which make the robot walk on spoken orders.

## Open questions

No result here needs the robot. What only the running robot can show is listed on [picking a block](example-programs-transport-picking.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
