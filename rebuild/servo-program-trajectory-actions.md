<!--
title: "Servo program: trajectory actions"
description: "How the servo program plays a list of timed points -- the checks before a goal moves anything, the timing of each point, results, several goals, canceling, and tests with expected results."
part: rebuild
status: draft
order: 54
group: The robot programs
-->
# Servo program: trajectory actions

The trajectory actions let a program hand over a whole motion at once: a list of points, each with an angle per joint and a time from the start. The [servo program](servo-program.md) (`/controller_manager`) then sends one command for each point
when its time has come. There are three such actions, for the legs, the arm and the gripper. An action is a longer job that ends with a result, and one request for it is a goal. Remember one consequence: success means only that the time is
over, because the program never asks whether the joints arrived.

This page rests on the maker's code, read completely, and on that code run on a computer with stand-ins for ROS. Nothing on it was tried on the robot. None of the maker's programs was found to use the actions, so a robot works without
them. Read first: [servo program](servo-program.md), for the angles, the counts and the way of a command.

> HAZARD: Send a first goal only to the stand-in of [the tests](#check-your-copy), then with the robot on a stand, its feet clear and a hand at the power switch. A wrong angle or time in the leg group moves 18 servos at once.

## How a goal becomes commands

Follow a goal for the gripper with two points: angle 0 after 1 s and angle 0.5 after 3 s. A program sends it to `/gripper_controller/follow_joint_trajectory`, an action of the type `control_msgs/action/FollowJointTrajectory`. ROS accepts it at
once, and only then does the servo program look at it. It finds `r_joint`, works out that the first move may take 1 s and the second 2 s, and takes the present time as the start.

Then it sends count 500 with a move time of 1 s, waits until 1 s after the start, sends count 619 with a move time of 2 s, and waits until 3 s after the start. Then it reports success. So each command goes out at the time of the point
before it, and the servo should arrive at the time of its own point.

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`).

## Interfaces

The three actions differ only in the joints they move, which the [settings file](servo-program.md#the-groups-of-the-trajectory-actions) names:

| Action | Joints |
|---|---|
| `/leg_controller/follow_joint_trajectory` | the 18 leg joints |
| `/arm_controller/follow_joint_trajectory` | `joint1` to `joint4`, with `joint4` named twice |
| `/gripper_controller/follow_joint_trajectory` | `r_joint` |

How this is known: Hiwonder's code; the three names and their type were also measured (`ros-actions.txt`).

## Before anything moves

Every goal is accepted first and checked afterwards. All times are those of the node's ROS clock, which is the computer's clock unless `use_sim_time` is set.

1. No points: abort the goal, `error_code` 0.
2. A joint of the group is not named in `trajectory.joint_names`: abort, `error_code` 0. Names that are not of the group are ignored. The names may stand in any order, because each angle is found by the place of its joint's name. If a name stands there twice, the first place counts.
3. For each point i with time `t(i)` in seconds, work out the move time `d(i) = t(i) - t(i-1)`, with `d(0) = t(0)`.
4. The first point has no positions: abort, `error_code` -1 (`INVALID_GOAL`).
5. The start time `T` is `trajectory.header.stamp`, or now if the stamp is 0.
6. Collect the angles of each point. A later point **without** positions gets angle 0 for every joint. A point with **too few** raises an error: the goal ends as aborted, `error_code` 0, nothing has moved, and the program runs on.
7. If `T` is more than 0.01 s ahead, wait until it has come, looking every 0.001 s. There is no time limit.

In step 6, too few means that a joint of the group stands at a place in `joint_names` for which the point has no angle; missing angles of other joints do not matter. In step 3 the original subtracts seconds held as 64-bit fractions, so its
`duration` can differ from yours in the last digits (0.1 s arrives as 0.09999999999999998). That has no effect.

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`), also run on a computer; that a goal is accepted first, and what an error does, follow from [rclpy](../overview/references.md#ros2-rclpy-source).

## At each point

Then the program goes through the points in turn:

8. If `d(i)` is exactly 0, skip the point. A first point at time 0 is therefore never sent.
9. Turn the angles into counts, joint by joint in the order of the group, and pass them on with the move time `d(i)`, as steps 4 to 6 of [a command](servo-program.md#a-command-on-servo_controller) do.
10. Wait until the clock reaches `T + t(i)`, looking every 0.001 s. If that time has passed already, go on at once.

The arm group names `joint4` twice, so in step 9 servo 22 stands twice in the message and servo 23 not at all. The waits of step 10 follow the clock, so small delays do not add up.

Odd times are not refused. A time that goes backward gives a negative `d(i)`: the point is sent with the shortest move time, 0.02 s, without a wait. A start time in the past makes all points that are already over go out in one burst.

Nor is an angle of NaN (not a number) caught before the start. The points before it are played, and at its point the goal ends as aborted with `error_code` 0 and nothing sent for that point. The joint states then report positions that were
never sent, because the joints before the bad one in the group are already noted. An infinite angle is cut to the end of the range.

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`), also run on a computer.

## What the caller learns

At the end the goal succeeds with `error_code` 0, whether or not the servos got there. Most failures give 0 too, and `error_string` is empty in every case, so a caller must look at the status of the goal. Velocities, accelerations, effort
and all tolerances are ignored, and no progress is reported.

The original also writes to the log at level INFO: that a goal came in, the start and end time, the angles of each point as it is sent, and the end of the goal. A goal that fails step 1, 2 or 4 gives a line at level ERROR. No program reads
these lines.

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`).

## Several goals, and canceling

Goals run side by side, also two for the same group, and commands on `/servo_controller` pass between them. You need no special callback group (the ROS setting for what may run at the same time) for that. The action servers are in the node's
default group, which holds back only the short acceptance of a goal; rclpy then runs the goal as a task of the executor, outside every group. Each running goal holds one of the four threads, so by the code four goals at once keep all other
input waiting (inferred).

A request to cancel is [refused](../api/ros2-services.md#the-trajectory-actions-refuse-to-be-canceled), because the program does not tell ROS to accept it. Step 10 of the original looks for one all the same. If one were accepted, it would
stop waiting, send no further point, mark the goal as canceled and answer with `error_code` 0, while the servos finish the point under way.

The wait for the start in step 7 does not look for a request to cancel, so there the original would go on waiting and send the first point. Nor does the original look when the time of a point has passed already, because then it does not wait: a burst of late points would go out to the end. In yours, look in both waits and also directly before every point, and end the goal as canceled without sending more. Let both waits also stop
when ROS is shut down, and give the goal up without sending more. The original does not, so by the code the thread of a running goal can hold the process open for a while (inferred).

How this is known: Hiwonder's code (`joint_trajectory_action_controller.py`); refusing to cancel and running side by side follow from [rclpy](../overview/references.md#ros2-rclpy-source) (`rclpy/rclpy/action/server.py`).

## Check your copy

Use the stand-in for the board driver that the [servo program's tests](servo-program.md#check-your-copy) describe, and no robot. Send these goals with the stamp at 0, unless the row says otherwise. Watch when each message arrives, not only what
it holds. A message is written as its time and its pairs of servo and count:

| Goal | Must happen |
|---|---|
| gripper, `r_joint`, points (0 s: 0), (1 s: 0.5), (3 s: -0.5) | at once: 1.0, (24, 619). After 1 s: 2.0, (24, 380). Success after 3 s |
| arm, `joint1` to `joint4`, one point (1 s: 0.1 each) | 1.0, (19, 523), (20, 523), (21, 523), (22, 523), (22, 523) |
| arm, names `x`, `joint4`, `joint3`, `joint2`, `joint1`, one point (1 s: 9, 0.4, 0.3, 0.2, 0.1) | 1.0, (19, 523), (20, 547), (21, 571), (22, 595), (22, 595) |
| gripper, `r_joint` named twice, one point (1 s: 0.2, 0.7) | 1.0, (24, 547) |
| gripper, points (1 s: 0.3), (2 s: none) | original: 1.0, (24, 571), then 1.0, (24, 500), success. Corrected: aborted, `error_code` -1, nothing sent |
| arm, `joint1` to `joint3` only | aborted, `error_code` 0, nothing sent |
| gripper, no points | aborted, `error_code` 0 |
| gripper, one point without positions | aborted, `error_code` -1 |
| arm, `joint1` to `joint4`, one point (1 s: three angles) | aborted, `error_code` 0, nothing sent |
| arm, `joint1` to `joint4`, points (1 s: three angles), (2 s: none) | aborted, `error_code` 0, nothing sent |
| arm, `joint1` to `joint4`, points (0.1 s: 0.3 each), (0.2 s: 0.1, 0.1, NaN, 0.1) | original: 0.1, (19, 571), (20, 571), (21, 571), (22, 571), (22, 571), then aborted, `error_code` 0. Corrected: aborted, `error_code` -1, nothing sent |
| gripper, points (0.2 s: 0), (0.1 s: 0.5) | 0.2, (24, 500); after 0.2 s 0.02, (24, 619); success |
| gripper, stamp 10 s ago, points (1 s: 0), (3 s: 0.5) | both messages and the success at once |
| gripper, stamp 5 s ahead, one point (1 s: 0.3) | nothing for 5 s, then 1.0, (24, 571); success 1 s later |
| two goals for the gripper, the second 0.5 s after the first | both run; their messages mix |
| any, a request to cancel | original: refused, the motion goes on. Corrected: accepted, no further point, status canceled |

Two more tests tell an exact copy of the numbers. The angle of count 11 of the gripper, -2.048318410140545, sent in its action gives count 10. The angles of counts 4 and 9, -2.07763994157405 and -2.056695990550118, give 4 and 9; if these give 3
and 8, you [divide where the original multiplies](servo-program.md#why-a-position-can-come-out-one-count-lower).

How this is known: from running Hiwonder's code on a computer with stand-ins for ROS, except for the last two rows, which follow from the code and rclpy. Nothing was measured on the robot.

## What a rebuild should not copy

You can leave these faults behind, because none of the maker's programs uses the actions. The word "corrected" in the tests means a copy that follows this table:

| Fault of the original | Do this instead |
|---|---|
| a later point without positions sends all joints of the group to angle 0, which moves the legs far | check it before anything moves, and abort with `error_code` -1 |
| an angle of NaN ends the goal in the middle of the motion | look for NaN in all points before the first is sent, and abort with `error_code` -1 |
| a request to cancel is refused | accept it, and end the goal as described under [canceling](#several-goals-and-canceling) |
| the arm group names `joint4` twice, and no action moves `joint5` | keep the two entries if goals with `joint1` to `joint4` must still work, because a joint that stands in the group but not in the goal aborts the goal. If you write `joint5`, every goal must name it |

The two added checks need a place in the order, because a goal can have several faults. After steps 1 and 2, go through the points from the first to the last, and test each for these three in turn: no positions (`error_code` -1), too few (0), NaN in an angle that the group uses (-1). The first
fault found decides the answer.

Keep the rest, above all the names, the order of the checks and the times at which the commands go out. The wording of the log lines is free.

How this is known: Hiwonder's code.

**Next:** back to the [servo program](servo-program.md#check-your-copy) for its other tests, or on to the [walking program](walking-program.md).

## Open questions

Open is only whether the robot behaves as the code says, because nobody has sent a goal to one.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **At each point:** on a stand, send the second goal of "Check your copy" to the arm and record `/ros_robot_controller/bus_servo/set_position`, to confirm the double entry for servo 22.

</details>

## References

<!-- BEGIN GENERATED references -->
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
