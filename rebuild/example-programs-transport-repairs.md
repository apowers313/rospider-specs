<!--
title: "Example programs that carry objects: what to repair"
description: "Repairs for a copy of the carrying examples -- time limits, refused and overlapping requests, a failed grip, the looking pose, lost pictures, the stop at the end, second goals."
part: rebuild
status: draft
order: 88
group: Examples, voice and large models
-->
# Example programs that carry objects: what to repair

The four programs that carry a block have faults that a copy should not have: they wait without end, count a failed grip as a grip, and stop nothing when they end. This page says what a repaired copy does instead, with a number or a
rule for every choice, so that two copies behave alike. The [transport programs](example-programs-transport.md) and the [picking programs](example-programs-transport-picking.md) stay compatible with
the maker's other programs, because no name, type or value of `status` changes. Remember that a repaired copy differs from the original only when something goes wrong, except in its pose at the start.

The faults were read in the maker's code. The remedies and their numbers are this spec's own proposals; nobody has tried them on a robot, so treat every number as a first value.

Read first: [picking a block](example-programs-transport-picking.md), which explains the phases, the marks and the arm poses that are named here. The worst faults stand there too, with
what you would see: [lost pictures, a missing distance, and the pixel that is not stored](example-programs-transport-picking.md#what-a-rebuild-should-not-copy).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## How a repaired pick ends

Follow a pick that finds no block. In the original the robot steps on the spot until somebody ends it. In a repaired copy the approach has 60 s. Then the picking program sends the stance that ends the walk, puts `status` back to the value it had before the
call ([the exact rule](#what-counts-as-a-grip)), and sends no goal. So the transport program sees the same `status` as before, and your next click on the map tries the same step again.

Every failure takes this one way: end the walk, put `status` back, send no goal, log the reason. You therefore need the way back only once, and the transport program needs no new value of `status`.

## Time limits

The original has none, so choose them alike. This table names each wait and what follows when it has passed:

| Wait | Limit | Then |
|---|---|---|
| approach to the block or to the put-down place, from the reply on | 60 s | the way of every failure |
| `/arm_kinematics/get_current_pose`, to exist and to answer | 5 s each | [as without a distance](#what-counts-as-a-grip); do the same if it answers with `solution` false |
| `/arm_kinematics/set_pose_target`, to exist and to answer | 5 s each | as without a solution |
| `/navigation_transport/place`, to exist and to answer | 10 s each | log it; `status` keeps `pick_finish`, or `get_target` after the find sequence, so a click on the map goes on |
| the reply to a change of `status`, in the action thread | 5 s | log it and go on |
| color or depth picture during an approach | 1 s | standard stance, then 2 s without any velocity, then go on |
| transport programs: `get_parameters`, `find`, `pick` and `place` of the picking program, to exist and to answer | 10 s each | log it and end the journey; the next click tries again |

The limits of the last row hold once the transport program has started. At its start it waits for the picking program and the navigation without a limit, as in the original, but writes a line in the log now and then.
The 10 s leave room for `pick` and `place`, which reply only after 2 s.

In 60 s the robot covers at most 1.2 m, because the walking law never asks for more than 0.02 m/s. The 2 s after a stance are its duration: a velocity sent earlier
[pulls the legs away](walking-program-commands.md#take-a-stance). The time in which pictures were missing counts toward the 60 s. After missing pictures keep the phase, the tolerance and both counters, and do not search or count the pictures of the 2 s.
The time in which the spoken message `find_target` plays is no missing picture.

Wait for a reply without a loop that spins. The original asks "is it there?" without a pause, which keeps one processor core busy for as long as it waits.

## Requests at the wrong moment

A request can arrive while another is still being carried out. The original accepts all of them, with these results:

| Call | During | What the original does |
|---|---|---|
| `find` | the approach to the block | goes on steering while the arm looks for the tag |
| `place` | the approach to the block | goes on walking to the pick pixel, but now to the color and the tolerance of `place`; it grips there, and then puts down |
| `pick` | the approach to the put-down place | walks to the block and grips; from the start of the grip on it again seeks the put-down place, so the legs are steered while the arm moves. With `place_without_color` it puts the block down as soon as the next goal is sent |
| `pick` or `place` | an arm sequence | steers the legs while the arm moves |

In a copy two rules replace this. The newest request clears all five marks before it sets its own. And during an arm sequence every request gets `success` false and the message `busy`. The sequence begins with its first stance and ends with its last wait, so in `automatic_pick` the high stance after a grip
and its 2 s belong to it. End the sequence before you call `/navigation_transport/place`, because the answer to that call may already be the next request.

The transport program must then look at the reply. On `success` false with the message `busy` it waits 1 s and calls the same service again, up to 15 times after the first call, because the longest arm sequence lasts 12 s. After that it logs the failure and ends the
journey, and the next click tries again. Any other refusal ends the journey at once.

There is one such refusal. In the original a `pick` or `place` ends the program with an error if the parameter with its wanted pixel is missing. In a copy look for the parameter first. If it is missing, answer `success` false and `no pixel`,
and leave the legs, the marks and `status` as they are.

## What counts as a grip

Set `status` to `pick_finish` only when the arm has run a grip. These are the cases:

- **A solution was found:** the arm grips at the measured place. This counts.
- **No solution in `automatic_pick`:** the fixed grip runs, as in the original, and counts too. The block lies at the stored pixel then, which is the place that this grip is made for (inferred).
- **No solution in `intelligent_pick`:** the arm does not move. This is a failure: put `status` back and send no goal.
- **No distance at the wanted pixel:** do not grip. Send zeros, and stay in the phase `align` with the tolerance 30 and `n_still` 5, but set `n_square` to 0. The program then squares the block once more and tries again 22 pictures later, until the 60 s
  have passed. The maker's public `automatic_pick` [does the same](example-programs-transport-picking.md#how-the-public-automatic_pick-differs), but without an end.

"Back" means the last value that `status` had other than `start_pick` and `start_place`. For `pick` that is `start` or, from the second round on, `place_finish` in the first pair, and `get_target` in the second. The two values are left out because a request can interrupt another
approach. If `status` went back to `start_pick`, every goal would do nothing, and the pair would be stuck. After a failure leave the legs in the standard stance;
the high stance of `automatic_pick` and the middle stance belong to a robot that carries on. For a `place` that is not finished in time go back in the same way, to `pick_finish`.

Neither program can feel the block. If a copy is to know more, compare the position of servo 24 after closing with its order of 450; how far a block keeps it open is [not measured](example-programs-transport-picking.md#open-questions).

## One looking pose

The stored pixel fits only pose A, in which it was stored. Two starts of the original look from another pose:

- `automatic_pick` takes pose B at its start, in which the camera is tilted 2.4 degrees less. So its first pick aims beside the block.
- `intelligent_pick` sends no pose at its start. If you call `pick` without `find` before it, the arm is still in the [stored pose `slam`](../api/stored-motions.md) of its launch file: 499, 719, 118, 143, 498 for servos 19 to 23. The gripper is then
  26 mm further ahead and 20 mm higher than in pose A and tilted 35 degrees down instead of 48, and servo 24 stands at 499 instead of 700. The program does not open the jaws before the grip, so they may push the block.

In a copy send pose A with servo 24 at 700 in 1 s at the start of both programs. Wait up to 30 s for the service `/init_pose/init_finish` before, because the [start pose program](stored-motion-files.md) offers it only
after it has played `slam`; otherwise that motion can overrun yours. If the service has not appeared by then, log it and send pose A all the same. After the pose `automatic_pick` takes the standard stance at once and waits 2 s, as the original does,
while `intelligent_pick` only waits 1 s and leaves the legs alone. The hand must be empty then, as in the original, whose start opens the gripper too. All later requests find the arm in pose A already.

## Storing the pixel

A repaired copy treats [`debug`](example-programs-transport-picking.md#storing-the-pixel-with-debug) alike in both programs:

- `pick` stores the pick pixel, `place` the put-down pixel. In `automatic_pick` take red for both and store at the 11th picture. `place` works only with `place_without_color` false; otherwise log that and start normally.
- Any other word is logged as an error, and the program starts normally.
- If the picture at which it would store shows no patch, it goes on counting and stores at the next picture that shows one.
- The counting has the 60 s of an approach for itself. When the pixel is stored, the approach begins with 60 s of its own.

## The stop at the end

Ctrl+C in the launch file's terminal ends the walking program too, so the legs stop. But if only the picking program ends, for example after `ros2 run`, the legs go on at the last velocity. So send the
standard stance (`gait` -2, `time` 2.0) as the last message, also after an error.

A plain `finally` around `rclpy.spin()` is not enough. By default `rclpy.init()` installs its own handler for Ctrl+C, which shuts ROS down before your code runs, and the message is lost. Call `rclpy.init()` with `signal_handler_options` set to
`SignalHandlerOptions.NO` (from `rclpy.signals`), catch `KeyboardInterrupt`, and turn the signal SIGTERM into the same. Then stop the picture thread, send the stance, wait 0.5 s so that the message can leave, and only then shut ROS down.

With the handler switched off, `rclpy.spin()` [notices Ctrl+C only when the next message arrives](example-programs-body-and-vision.md#ctrlc-in-a-program-that-handles-events) (inferred). A transport program that waits for a goal gets none, so it would not end. Therefore call `spin_once(timeout_sec=0.1)` of the executor
in a loop, in all four programs, and take the interruption during the start in the same way.

A transport program that ends alone leaves its journey to the navigation, which walks on to the goal (inferred). In a copy end the journey first:

1. Let the loop that [watches the journey](example-programs-transport.md#on-a-goal) see that the program ends, and leave. Wait up to 2 s for it, because the navigator must not be used from two threads.
2. If a goal was handed over and its end not seen, call `cancelTask()` of the navigator in a thread that does not hold up the end of the program (`daemon`), and wait up to 2 s for it. When Ctrl+C ends a whole launch file, the navigation may be gone already, and the call would then wait without end (inferred).
3. Shut ROS down.

## Goals of the transport programs

Three faults of the transport programs are explained [on their page](example-programs-transport.md#what-a-rebuild-should-not-copy). The copy settles them like this:

- **A second goal during a journey is refused** with a line in the log. The first journey keeps its service, so what the arm does at its end stays clear. Click again when that journey has ended. The journey lasts until its service has replied.
- **The journey that nobody watches does not count.** `intelligent_transport` never sees the end of the journey that it starts at `place_finish`. So a new goal is not refused then. It replaces the old one, as in the original.
- **A goal that the navigation refuses** (`goToPose()` returns false) ends there: log it, call no service.
- **The mark and the service belong to one goal,** so nothing is left over from a journey that failed.

How this is known: the faults from Hiwonder's code; the remedies are proposals and were not tried. The pose `slam` was worked out with the [arm calculation](manipulator-kinematics-program.md), and the 22 pictures were counted with the walking function of the maker's public code on a PC.

## Check your copy

These tests need no robot, only [stand-ins](example-programs-transport.md#the-transport-program-with-stand-ins) that record. The original fails all of them but two: it lets both goals at `place_finish` through, and it ends on Ctrl+C.

| Do this | Expect this |
|---|---|
| Call `pick` and feed pictures without red for 60 s | one `Traveling` with `gait` -2, `status` as before the call, no goal |
| Feed quiet pictures with a depth of 0 everywhere | no arm message, and no `Traveling` before the 60 s have passed |
| Feed the patch 332, 318 with the angle 90, the depth 0 for 27 pictures and 250 from then on | the grip begins at the 49th picture |
| Call `pick`, and `place` during its approach, with `place_without_color` false and no patch in view for 60 s | `status` goes back to the value before the first call, not to `start_pick` |
| Call `pick` without the parameter `pick_stop_pixel_coordinate` | `success` false, message `no pixel`, no `CmdParam`, and the program goes on |
| Stop the depth pictures during a walk, then send them again | one `Traveling` with `gait` -2 after 1 s, no `Twist` in the 2 s after it, then the walk goes on |
| Call `place` during an arm sequence | `success` false, message `busy`, no `CmdParam` |
| Call `place` during an approach, with `place_without_color` true | the arm puts down once and does not grip |
| Press Ctrl+C during a walk after `ros2 run` | the last message is `Traveling` with `gait` -2 |
| Send a second goal during a journey | one journey, one call of a service |
| Send two goals to `intelligent_transport` at `place_finish`, one after the other | both reach the navigation |
| Press Ctrl+C in a transport program that has had no goal | it ends within a few seconds |
| Let `pick` answer `busy` without end | 16 calls, one a second, then a line in the log |

**Next:** [tests for picking a block](example-programs-transport-picking-tests.md), which check that the rest of your copy equals the original.

## Open questions

No try has shown yet whether 60 s suffice for a usual approach.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Time limits:** with a second person ready to catch the robot, a clear floor, and only after the stop has been tested, let a copy walk to a block from 1 m away, and enter how long the approach takes from the reply to the grip.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
