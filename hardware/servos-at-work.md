<!--
title: Servos at work
description: "How closely the servos follow their targets, and how warm they get -- the delay, the distance that stays at rest and under the robot's weight, and the temperatures in standing and walking."
part: hardware
status: draft
order: 11
group: Servos and mechanics
-->
# Servos at work

A servo is told where to turn, but it arrives a little late and not always exactly there, and it gets warm while it holds. Every program that moves the legs or the arm meets both. It
needs the distances to decide when a joint has arrived and when it is blocked. It needs the temperatures because a servo that gets too hot lets go, and then the joint goes limp. Remember one
thing: standing still is work for the servos, not rest.

This page rests on readings of the examined robot from 2026-12-30 and 2026-12-31, taken while [another program than the maker's](../overview/as-examined.md#readings-under-another-system) moved it. The maker's own programs were not measured
this way. Read first: [servos](servos.md), for the ID of each joint, the unit "count" and what a servo can report.

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go form=short -->
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](servos.md#what-makes-a-servo-let-go))
<!-- END GENERATED -->

## How closely a joint follows its target

A command and a reading are two different numbers. How far apart they are was measured on the examined robot, first with its body on a box and its feet in the air, then
on the floor. Three things come together: a moving joint is late, a resting joint stops short, and a loaded joint gives way.

**Late:** given a new target about 30 times a second, every leg joint followed about 0.1 s behind, in the air as on the floor. So compare a reading with the target of 0.1 s
before, not with the newest one. During a walk the newest was up to 19 degrees away at the moment a reading came in. For a program that holds the last reading until the next one comes
it was up to 27, already with the feet in the air. Nothing was wrong. With the delay taken out no leg joint was more than 5.3 degrees off,
and 95 percent of the readings lay within about 2.

**Short:** without load a joint came to rest within 5 counts of its target after a single move. The empty gripper came to rest exactly on its target. A leg joint that held a stance in the air stayed within 6.
Servo 21 in the arm can stay [up to 10 counts away](../api/manipulator.md#how-closely-the-arm-reaches-a-position). A program that waits for the exact count can wait forever, so allow for the difference.

**Giving way:** under the robot's weight most leg joints still stood within about 1 degree of their targets. The upper legs gave way most, in the median always so that the body hung lower. The left front
one, servo 3, stood 2.3 degrees off in the median and 3.5 at most. By calculation the body hung up to about 4 mm lower there. The upper legs stood off in the same direction while the robot walked.

The table holds the figures. Use them to decide when a joint counts as arrived, and when it is blocked. The [arm](../api/manipulator.md#how-closely-the-arm-reaches-a-position) and
the [step of a walking leg](../rebuild/servo-behavior-and-adapter.md#how-much-of-a-step-the-legs-make) have figures of their own:

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:position -->
| What was measured | Robot | Result |
|---|---|---|
| from a position command to the first movement seen, empty gripper (servo 24) | feet in the air | 41 to 59 ms, middle 49 |
| the same, 20 other joints, one at a time | feet in the air | 17 to 261 ms, mean 110 |
| distance from the target after a single move, 20 joints | feet in the air | 0 to 1.2 degrees (0 to 5 counts), mean 0.4 |
| distance from the target at rest, 18 leg servos | feet in the air | median of each servo 0 to 0.6 degrees, largest 1.6 |
| distance from the target at rest, the six upper leg servos | standing | median of each servo 0 to 2.3 degrees, largest 3.5 |
| distance from the target at rest, hips and lower legs | standing | median of each servo 0 to 0.6 degrees, largest 2.8 |
| how much nearer to the body the feet are than ordered | standing | median of each leg 0 to 3.9 mm, largest 5.6 |
| delay behind a stream of targets, 18 leg servos, feet in the air | feet in the air | 80 to 100 ms; 0.4 to 0.8 degrees (root mean square) remain |
| delay behind a stream of targets, 18 leg servos, walking | walking | 80 to 110 ms; 0.6 to 1.6 degrees (root mean square) remain |
| lasting distance of the upper leg servos from their targets | walking | median of each servo 0.3 to 1.6 degrees, toward a lower body |
| largest distance of a leg servo from its target in motion | walking | 4.1 degrees on tiles, 5.3 once on carpet; 95 percent below 2.1 |
| farthest past the last target when a stream of targets stops, leg servos, feet in the air | feet in the air | 2.0 degrees (8 counts); 95 percent below 0.9 |
| farthest past the last target when a stream of targets stops, leg servos, standing and walking | standing and walking | 1.1 degrees (5 counts); mostly the joint stops short |

- **from a position command to the first movement seen, empty gripper (servo 24):** The time to move 2 counts and to read the position, about 2 ms, are part of it, so the servo itself starts a little sooner. All six moves ended on the target. The maker's ROS programs were not running; they add a delay of their own that has not been measured.
- **the same, 20 other joints, one at a time:** At the speed ordered the first 2 counts alone take about 40 ms. The body rested on the housings of the hip servos, which can add friction, so these are not clean values for a leg servo.
- **distance from the target at rest, the six upper leg servos:** In the median always toward a lower body. Servo 3, left front, gave way most: 2.3 degrees in the median on tiles, 1.3 on carpet. Next came servos 15, 10 and 16 with 1.0 to 1.3; servos 4 and 9 stayed below 0.7. Why servo 3 gives way most is not known. The stance was that of another program than the maker's, and the values come from the servos, so play in the gears is not in them.
- **how much nearer to the body the feet are than ordered:** Most at the left front leg. Play in the gears and bending of the metal come on top.
- **delay behind a stream of targets, 18 leg servos, feet in the air:** A program that compares the newest position it holds with its targets sees about 165 ms, because the age of the reading comes on top.
- **delay behind a stream of targets, 18 leg servos, walking:** Without taking out the delay a joint was up to 18.8 degrees from the target last sent, counted at the moment each reading arrived. A program that compares the last reading it holds saw up to 27 degrees, with the feet in the air.
- **lasting distance of the upper leg servos from their targets:** On tiles servo 3 stood off most, 1.6 degrees; on carpet servo 15 with 1.3 and servo 3 with 1.1. With the feet in the air the same servos stood off the other way, by less than 0.6, so the weight is the likely cause.
- **largest distance of a leg servo from its target in motion:** With the feet in the air the largest was 3.4 degrees, in standing up and lying down 4.0. No joint was blocked in these recordings.
- **farthest past the last target when a stream of targets stops, leg servos, feet in the air:** Each joint was read only about every 0.1 s, so a shorter peak can have been missed: the largest seen, not an upper limit.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The commands went straight to the control board, so the maker's ROS programs add a delay of their own to these times. Stance and gait were those of another program too, and another stance loads the joints differently.

How this is known: measured on 2026-12-30 and 2026-12-31 on the examined robot, on its battery, while the computer ran another system than the maker's and another program than the maker's held the serial port; the
[readings in the air](../evidence/2026-12-30-servos-following-in-the-air/README.md) and [on the floor](../evidence/2026-12-31-servos-under-weight/README.md). That the weight makes the upper legs give way is inferred: with the feet in the air they did not.

## How warm a servo gets

A servo that pushes against a load, or against a target that it does not reach, turns current into heat. Standing is no rest for it. On the examined robot the upper leg servo 3 warmed from 32 to
54 degrees C in 2.5 minutes of standing, most of it in the first minute. In a walk of two minutes all 18 leg servos warmed, to 47 at most.

Even after a rest the servos do not read alike. Servo 19, which turns the arm left and right, reads highest or level with the highest. Servos 21 to 24, in the upper arm joints and the gripper, read a few degrees below the legs. So compare a servo with its own cool reading, not with its neighbor.

Which leg servos get hot changes. In a stand of 5.5 minutes servo 3 and other upper legs were hot first. After a few movements they cooled while the robot still stood, and servos 1, 13, 14 and 18 took their place. So
read all of them, not only the one that was hot last time.

**Servo 19, at the base of the arm, heats up while it only holds.** While it rested 3 counts beside its target it warmed from 40 to 61 degrees C in three minutes, and it cooled as soon as it was let go. When its own position
was sent to it as the new target, it stayed below 30 in stands just as long. So once the arm is at rest, read where servo 19 stands and send it that position (not tried with the maker's programs). Do not do this with the leg servos, because
each time the body would sink a little more.

The table gives each observation with what the robot was doing. Compare your own readings with the row that fits:

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:temperature -->
| What was measured | Robot | Result |
|---|---|---|
| all 18 leg servos | walking | from 27 to 29 degrees C; highest value of each servo 37 to 47 within 2 minutes |
| leg servos that carry most | standing | servo 3 from 32 to 54 degrees C in 2.5 minutes |
| leg servos in the longest stand recorded | standing and walking | after 5.5 minutes servos 1, 13, 14 and 18 at 48 to 51 degrees C, 11 at 45, the others at 27 to 35 |
| servo 19 while it rests 3 counts beside its target | standing and walking | from 40 to 61 degrees C in 3 minutes; 43 a minute after it was let go |
| servo 19 after its own position was sent as its new target | standing and walking | 27 to 29 degrees C throughout, in stands of up to 5.5 minutes |
| all servos after a rest | not moving | servo 19 at 26 to 30 degrees C, leg servos at 23 to 28, servos 21 to 24 at 18 to 25 |

- **all 18 leg servos:** The highest values are from readings 30 s apart, so a servo can have been a little warmer in between. At the end, when some had cooled again, they stood at 34 to 47. Hips and lower legs warmed as well as the upper legs. The temperature of the room was not noted.
- **leg servos that carry most:** Servos 4, 10, 12, 15 and 16 warmed by 17 to 19 degrees, servo 9 by 6; the other hips and the lower legs hardly changed or cooled. Most of the rise came in the first minute.
- **leg servos in the longest stand recorded:** In the first 2.5 minutes others had been the hot ones, servo 3 with 49 degrees; after a few movements they cooled while the robot went on standing. So which servos carry the load depends on how the feet happen to stand.
- **servo 19 while it rests 3 counts beside its target:** 61 was the highest reading of any servo in these sessions. That the distance causes the heat is likely but not proven: in two short trials with a target 3 counts beside the resting place the servo ended about 1 count short each time; it warmed in one, by 6 degrees in 26 s, and not in the other.
- **servo 19 after its own position was sent as its new target:** That the new target was sent follows from how that program works; the recording does not hold it. The arm was folded here and raised when the servo heated up, so the new target is the likely reason for the difference but not the only one possible.
- **all servos after a rest:** The order was much the same each time: servo 19 highest, twice level with leg servos (once servo 17, once servos 10 and 15), and servo 24 lowest, 6 to 9 degrees below servo 19. Whether servos 21 to 24 are cooler or only read lower is not known. How long the robot had rested, and the temperature of the room, were not noted.
<!-- END GENERATED -->

No servo let go by itself in these sessions, and all stayed well below their [stored limits](servos.md#limits-stored-in-each-servo), 85 degrees C, or 70 for servos 21 to 24. A stand of ten minutes has not been tried.

How this is known: measured on 2026-12-30 and 2026-12-31, in the same sessions and under the same conditions as the section above. That the legs would sink is reasoned, not tried.

**Next:** [what makes a servo let go](servos.md#what-makes-a-servo-let-go), for what happens when a servo passes its temperature limit, or [servo control](../api/servo-control.md), to move a servo and read its position from your own program.

## Open questions

Two gaps matter to you. How warm the servos get in a longer stand is not known, so read the temperatures during yours ([the test that is planned](../rebuild/acceptance-tests.md#endurance)). And the delay with the maker's programs, longer than the one given here, has not been measured.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How closely a joint follows its target:** measure the delay from a command on the topic `/servo_controller` to the movement, with the maker's ROS programs running.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 22 (voltage limits) and command 24 (temperature limit)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
