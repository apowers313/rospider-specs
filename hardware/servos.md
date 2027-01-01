<!--
title: Servos
description: "The 24 serial bus servos -- which ID drives which joint, their models, position units, what each reports, what makes one let go, stored limits, and how to replace one."
part: hardware
status: draft
order: 11
group: Servos and mechanics
-->
# Servos

The 24 servos move every joint of the robot: 18 turn the legs and 6 the arm. Each is a motor in a housing with electronics of its own, which goes to
the position it is told and holds it there. Walking, gripping and aiming the camera all depend on them. They hang on one shared line, the servo bus,
behind the [control board](control-board.md). That board passes on the commands of the robot's programs and feeds the servos straight from the battery.
Remember one thing: a servo holds only while it has power, stays cool enough and has not been told to let go. Otherwise its joint goes limp, and the robot
or its arm sinks.

The IDs, limits, temperatures and voltages on this page were read from the examined robot; the figures of the three models come from the maker's manuals. No servo has been taken
off, no label has been read, and no stored setting has been changed, so the model at each joint is [inferred](#which-model-sits-where) and the replacement steps are not tried.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows where the 24 servos sit. Each circle is a joint, and the number in it is the ID by which its servo is called. Every joint stands at 500, the middle of the servo's range of 0 to 1000 (the unit is called a count).
Look at the red words: they tell which way a part moves when its count rises, and left and right legs move opposite ways. The legs are counted 1 to 6 counterclockwise from the left front one.

![The robot from above, its middle legs from behind and its arm from the right, with the name of each leg, the ID of each of the 24 servos, the body axes, and the way each joint moves when its count rises](../images/servos/robot-from-above-with-servo-ids.svg)

## How an angle becomes a joint position

The second drawing follows one command from a program to the turning shaft. Everything in the lower box happens inside the servo; no program on the computer takes part in it.

```mermaid
flowchart TB
  subgraph computer [Computer]
    walking["Walking program, /controller"]
    servoprogram["Servo program, /controller_manager"]
    driver["Board driver, /ros_robot_controller"]
  end
  board[Control board]
  subgraph servo [" "]
    electronics["Servo 3: electronics with ID and limits"]
    motor[Motor turns shaft and horn]
    sensor[Position sensor]
  end
  walking -- "ID, position, time on /servo_controller" --> servoprogram
  servoprogram -- "position kept within 0 to 1000" --> driver
  driver -- "USB cable" --> board
  board -- "servo bus: ID 3, position 320, time" --> electronics
  electronics --> motor --> sensor
  sensor -- "position" --> electronics
```

Follow one command to the left front leg. The walking program (`/controller`) wants the upper leg at an angle of 0.75 rad. It turns the angle into a servo position, 320, where this joint also stands when the robot stands.
It publishes that number with the servo's ID, 3, and a move time on the topic `/servo_controller` (a topic is a named stream of [ROS 2](../api/ros2-basics.md) messages). The servo program (`/controller_manager`) keeps the position
within 0 to 1000. It passes the command to the board driver (`/ros_robot_controller`), which sends it over the USB cable to the control board.

The control board writes one short packet on the servo bus. All 24 servos hear it, but only the one with ID 3 obeys. It stays within the position limits stored in it and
turns its shaft. A horn, a disc on the shaft's teeth, moves the leg with it. A potentiometer, a sensor inside the housing, measures the position, and at 320 the servo holds. While the robot walks, a new target follows about every 22 ms.

This has four consequences:

- **The ID decides which joint moves, not the socket.** All sockets are one line, so a servo with a wrong ID moves as the wrong joint.
- **Nobody is told whether the joint arrived.** A servo does not answer a move command, and the joint positions that the robot publishes [repeat the command](../api/servo-control.md).
- **The servos do not start together.** The board sends one packet after another, so the last of 24 starts about 23 ms after the first.
- **Programs may stop while the servos go on holding.** Each servo keeps its last target by itself.

How this is known: the path from Hiwonder's code and the control board's [firmware file](../overview/references.md#maker-control-board-firmware), told in full on
[control layers](../api/control-layers.md#how-a-command-reaches-the-servos); the 22 ms and the holding without programs measured on 2026-12-28; the 23 ms inferred, from [1.00 ms for each servo](../api/control-board-serial-protocol.md#timing).

## Servo map

Because the ID decides which joint moves, you need it to move or replace a servo. In the legs the IDs follow a pattern. Counting starts at the front and at the foot end: front legs have 1 to 6, middle legs 7 to 12, rear
legs 13 to 18. Odd is left, even is right. The maker names a leg by side and place, so LF is left front and RM is right middle.

| Leg | Lower leg (`tibla`) | Upper leg (`femur`) | Hip (`coxa`) |
|---|---|---|---|
| LF, leg 1 | 1 | 3 | 5 |
| RF, leg 6 | 2 | 4 | 6 |
| LM, leg 2 | 7 | 9 | 11 |
| RM, leg 5 | 8 | 10 | 12 |
| LR, leg 3 | 13 | 15 | 17 |
| RR, leg 4 | 14 | 16 | 18 |

The hip swings the whole leg forward and backward, the upper leg joint raises and lowers the leg, and the lower leg joint is the knee. A joint's name in the maker's code joins part and leg, as in
`tibla_LF_joint`; "tibla" is the maker's spelling.

The arm counts on from its foot to its fingers. Lowest and highest position are the limits stored in the servo:

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,role,limit_low,limit_high where=group:arm sort=servo_id notes=no -->
| Servo ID | Joint | Role | Lowest position | Highest position |
|---|---|---|---|---|
| 19 | joint1 (Hiwonder's code) | turns the arm left and right (Hiwonder's document) | 20 | 980 |
| 20 | joint2 (Hiwonder's code) | first tilt joint of the arm (Hiwonder's document) | 0 | 1000 |
| 21 | joint3 (Hiwonder's code) | second tilt joint of the arm (Hiwonder's document) | 50 | 950 |
| 22 | joint4 (Hiwonder's code) | third tilt joint of the arm (Hiwonder's document) | 80 | 980 |
| 23 | joint5 (Hiwonder's code) | wrist roll (Hiwonder's document) | 50 | 950 |
| 24 | r_joint (Hiwonder's code) | gripper (Hiwonder's document) | 380 | 800 |
<!-- END GENERATED -->

All leg servos and servo 20 have the full range, 0 to 1000. The row to remember is the gripper: servo 24 accepts only 380 to 800, so a command for a wider or tighter grip [stops at that limit](#limits-stored-in-each-servo).
The [full map](#every-servo-with-its-model-and-position-limits) has one row for each servo.

How this is known: IDs and limits measured on 2026-12-28; joint names and the parts of the leg from Hiwonder's code; the parts of the arm from the
[maker's manual](../overview/references.md#maker-manual) section 1.3.5.3.

## Position units

The IDs tell which joint moves; counts tell how far. A count is the servo's unit of position: 0 to 1000 over 240 degrees, in all three models. So one count is 0.24 degrees (0.0042 rad), and 500 is the middle.

The maker's code turns a joint angle into a count like this, with the angle in radians, the center at 500 for every joint, and a direction of +1 or -1:

`position = center + direction x angle / 0.0041888`

For the upper leg of servo 3 the direction is -1, so 0.75 rad gives 500 - 0.75 / 0.0041888 = 320.95. The maker's programs drop the fraction and do not round, so 320 is sent, and 619.9 would become 619.
Do the same if your program must match theirs.

**At 500 the housings line up.** The hip bracket continues the hip servo's housing, the housing of the upper leg servo is level, that of the lower leg servo upright, and the arm points straight up.
[Servo set-up](../rebuild/servo-setup.md#trim-the-zero) shows this pose with its measures. Each servo also stores an offset, a small correction that shifts what 500 means, because a horn
fits only in steps. The offset belongs to that one unit, so never copy it to another robot. Those of the examined robot lie between -24 and +26 counts, and a second reading two days later, after the robot had been switched off and on, gave the same 24 numbers; they stand only in `data/hardware/servos.yaml`, as a reading. To read your own robot's, see
[servo control](../api/servo-control.md#ask-a-servo-where-it-really-is).

How this is known: counts and travel from the manuals of the three servos; formula, center and the dropped fraction from Hiwonder's code (`kinematics/config.py` and `servo_controller.yaml`); offsets measured on [2026-12-28](../evidence/2026-12-28-servo-readings/README.md) and
[2026-12-30](../evidence/2026-12-30-servo-holding/README.md).

### Which way a joint moves, and where it stands

A bigger count does not mean "up" everywhere, because left and right legs are mirrored. The table gives the direction as the robot itself faces, the sign for the formula above, and the position commanded in the
pose that the robot takes after every start:

| Leg joint | Higher counts, left | Higher counts, right | Sign in the formula, left and right | Count when standing, left and right |
|---|---|---|---|---|
| Hip | forward | backward | -1 and -1 | front 470 and 530, middle 500 and 500, rear 530 and 470 |
| Upper leg | down | up | -1 and +1 | 320 and 680 |
| Lower leg | down | up | -1 and +1 | 660 and 340 |

So the counts of a left joint and its right partner in the same pose add up to 1000. If you add the same number to both, they move opposite ways. For the lower leg "down" means that the foot goes inward, and "up" outward.

In the arm the sign is +1 everywhere. Servos 19 and 23 turn left when the count rises, and servo 24 opens the gripper; all three stand at 500. The tilt joints 20, 21 and 22 move backward, from upright toward the rear, and stand at
720, 130 and 150. On which side the driven shaft must sit for all this is on [servo set-up](../rebuild/servo-setup.md#build-the-servo-in), and how to check the directions on a robot you have put together is on
[first movements](../rebuild/commissioning-joints.md).

You can build a walking program of your own on these tables. One that is not the maker's used the joint of each servo ID, these signs and the center 500, and the examined robot stood, walked ahead and to both sides
and turned in the ordered directions. Its six legs stood alike in two poses (reported by its owner), so most likely no horn of a leg sits a whole tooth, 14.4 degrees, off. By eye nobody would see a smaller error.
The servos cannot tell you this: each reports its own shaft, not the leg on it ([how to look](../rebuild/commissioning-joints.md#check-your-copy)).

How this is known: directions of movement from the [maker's manual, chapter 2](../overview/references.md#maker-manual-chapter-2) page 44; signs from Hiwonder's code; standing counts measured, as the positions that
the robot's programs commanded on 2026-12-29. The walks of 2026-12-31 are in
[ordered-and-by-lidar.csv](../evidence/2026-12-31-hip-joint-signs/ordered-and-by-lidar.csv), six of them with the way told and the way measured by lidar.
The second of the two poses, with the feet in the air, is in [angles-while-holding.txt](../evidence/2026-12-30-leg-joints-standing-alike/angles-while-holding.txt).

### Servo 12 has two signs

One joint breaks the pattern, but only in what the robot reports. The maker's two settings files contradict each other for the right middle hip: the walking program uses -1 (`kinematics/config.py`), as at the other five hips, and the servo program uses +1
(`servo_controller.yaml`). The -1 is right, because the maker's robot model shows this servo built in like the other five, and a second team saw the leg go backward where the servo program's sign says forward.
Walking on the examined robot agrees. While a foot was down and the robot went ahead, servo 12 counted up at about the same rate as the other two right hips. With the opposite sign this foot would have pushed
against the other five in every step.

Walking is not affected, because the walking program sends counts. But the angle that the robot publishes for this joint, and the place of this leg in the published frames, turn the wrong way when the hip moves
([known problem](../api/servo-control.md#the-reported-angle-of-the-right-middle-hip-has-the-wrong-sign)). If your program sends servo 12 an angle instead of a count, or reads its angle, turn the sign round, after you have checked it on your robot.

How this is known: Hiwonder's code and robot model; the movement from the [second team's measurements](../overview/references.md#cosmo0511-rospider-measurements) section 2. The counts while walking were measured
on 2026-12-31 under [another program than the maker's](../overview/as-examined.md#readings-under-another-system) ([hips-while-walking-ahead.csv](../evidence/2026-12-31-hip-joint-signs/hips-while-walking-ahead.csv)). That -1 is the right sign is inferred from all these; nobody watched this leg of the examined robot for it, and the angle that the maker's programs report was not compared.

## What a servo reports

All counts so far are commands. Where a joint really stands only its servo can tell, and it speaks only when asked. It then tells its position, its temperature, its supply voltage and the settings stored in it. The maker's
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) has no question for current, load, speed, the model or a fault. So a blocked or overloaded servo announces nothing. A program can only see that the
position stays short of its target and the temperature climbs.

The control board forwards the questions, and for a servo that stays silent it replies with the status -1. In ROS 2 the service `/ros_robot_controller/bus_servo/get_state` asks them. Read
[servo control](../api/servo-control.md#ask-a-servo-where-it-really-is) before you call it, because the wrong question stops all motion:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

To judge your own readings, compare them with these. They are from the 24 servos of the examined robot, in two readings with the robot standing and running from its battery:

| Reading | Range | Remark |
|---|---|---|
| Temperature | 23 to 66 degrees C | highest: servo 19, right after a walk; 37 in the other reading. The arm's servos 21 to 24 stayed at 40 or below |
| Supply voltage | 11.0 to 11.4 V | servos 21 to 24 report it only in whole steps of 0.1 V; servos [differ by more than 0.2 V](sensors.md#how-far-the-servos-agree-on-the-voltage) at one moment |
| Holding force | on, in all 24 | also with the maker's programs stopped |

Watch servo 19 first: under the arm's turntable it was the hottest, although it stayed well below its limit of 85. Why is not known for that day. With another program than the maker's it
heated up while it rested 3 counts beside its target. How warm each servo gets, and how late and how exactly a joint follows its target, is on [servos at work](servos-at-work.md).

### A limp joint can stand outside the range

A servo reports where its shaft is, also where no command could bring it. A limp joint therefore may read below 0 or beyond the limits stored in the servo. On the examined robot the left front upper leg, servo 3, lay limp at
about -9 counts, 122 degrees from its middle, and the next day at -5. The elbow, servo 21, which accepts 50 to 950, was found at count 23, and at count 4 after a person had moved the arm.

So treat a position as a number with sign, and do not take one outside the range for a faulty reading. Two things follow for a program. By the code the maker's ROS service [ends on a number below 0](../api/servo-control.md#ask-a-servo-where-it-really-is). And a
joint beyond its limits [moves even when it is ordered to the place where it lies](../api/servo-control.md#take-hold-again-without-a-jump).

How this is known: measured on [2026-12-30](../evidence/2026-12-30-servo-holding/README.md) and [2026-12-31](../evidence/2026-12-31-servo-limits/README.md) with all servos released, the robot on a box and on its battery, while another system than the maker's ran. The counts are worked out
from recorded angles.

### What a servo can do besides

A servo can do more than this robot lets you use. The control board never sends the commands for the servo's light, for its alarms, for turning without end (motor mode), or for starting several prepared moves at one moment.
These need the maker's separate [debugging board](../overview/references.md#maker-servo-debug-board-manual) for servos.

How this is known: readings measured on 2026-12-28; what the board forwards from its [firmware file](../overview/references.md#maker-control-board-firmware); the rest from the servo bus protocol.

## What makes a servo let go

Temperature and voltage are worth watching, because a servo that leaves its limits lets go. Without holding force it turns freely, and the weight on the joint pulls it down; only a joint that carries next to nothing [may stay up](../api/servo-control.md#a-joint-that-stays-up-can-still-be-limp). The drawing shows what takes the force away and what brings it back.

```mermaid
stateDiagram-v2
  state "Limp: turns freely" as limp
  state "Holds its position" as holds
  state "Motor off to protect itself: limp too" as off
  limp --> holds: move command or hold command
  holds --> limp: told to let go, or supply gone
  holds --> off: too hot, or voltage outside its limits
  off --> holds: back inside the limits
```

The first and the last cause need a new command afterwards; the two in the middle end by themselves:

| Cause | What happens |
|---|---|
| Its supply is gone: power switch, empty battery, unplugged cable | no force until the supply returns and the next command comes |
| It is hotter inside than its stored limit | switches its motor off; works again by itself when it has cooled below the limit |
| Its supply voltage is outside its two stored limits | switches its motor off; works again when the voltage is back inside (inferred: the protocol says it only for heat) |
| It is told to let go | no force until it is told to hold or to move |

Heat needs the most care, because it [builds up while the robot only stands](servos-at-work.md#how-warm-a-servo-gets).

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go -->
- HAZARD: **A servo that is too hot or outside its voltage limits lets go.** Do not leave the robot standing for long, block a joint or keep a load on the arm without watching the servo temperatures. By the maker's protocol a servo switches its motor off when its inside is hotter than its limit, and again when its supply voltage is outside its limits. The joint then goes limp, and one leg that lets go can make a standing robot sag. Let the robot rest on its belly or on a support between runs, and read the temperatures now and then. To recover: Support the body and the arm and let the servo cool; by the protocol it works again below its limit. On 2026-12-28 the hottest servo, 19, read 66 degrees C shortly after a walk, against a stored limit of 85; servos 21 to 24 have a limit of 70. On 2026-12-31 leg servo 3 warmed from 32 to 54 in 2.5 minutes of standing. No servo was seen to let go. (Known by: Hiwonder's document.)
<!-- END GENERATED -->

The command to let go hides behind a wrong name. The maker's library has the two names the wrong way round, and [holding force](../api/servo-control.md#holding-force) tells how to use them:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

Do not count on two protections that you might expect. **A blocked shaft is not on the list.** The manuals speak of protection against stalling, which means being held still against a command. But they do not say what the servo does or after how long, and they warn that a stalled
servo can be damaged. **The lower voltage limit does not protect the battery either.** It is set to 4.5 V in all 24 servos, half of what the servos' own manuals give as the lowest supply. So your program must watch the
[battery](power.md#voltages-at-which-something-happens) and any joint that does not arrive.

How this is known: the maker's documents, for heat the [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) page 8, for voltage page 7 and for the command to let go page 9, with the board's firmware file. No servo of the examined robot was seen to let go by itself.
Measured there: the command to let go, a move command that makes a limp servo hold, and that no servo holds after switching on until the first command ([more](../api/servo-control.md#holding-force)).

## Limits stored in each servo

The limits that decide when a servo stops or lets go are kept in the servo itself, also without power. Servos 1 to 20 switch off above 85 degrees C, servos 21 to 24 at the end of the arm already above 70. Whether 70 is that model's own value or was set for this arm is not known.
The voltage limits are 4.5 and 14 V in all 24. Position limits are in the [servo map](#servo-map).

A target beyond a position limit takes the servo to that limit and no further. Nothing reports this, so a program notices it only if it reads the position. On the examined robot servos 21 to 24 of the arm were ordered past both limits in small steps:

| Servo | Lower limit | Ordered, reached | Upper limit | Ordered, reached |
|---|---|---|---|---|
| 21 | 50 | 12, 49 | 950 | 988, 951 |
| 22 | 80 | 54, 83 | 980 | 988, 966 |
| 23 | 50 | 12, 50 | 950 | 977, 941 |
| 24 | 380 | 342, 380 | 800 | 833, 799 |

"Reached" is the farthest position that the servo reported. Six of the eight ends lie within 3 counts of the limit. Servos 22 and 23 stopped 14 and 9 counts before their upper limits, and why is not known. So do not plan a pose right at a limit. **Do not repeat this with the gripper,** servo 24, because its gears
[can part above 700 counts](../api/manipulator.md#opening-and-closing-the-gripper), long before its limit stops it.

When you replace a servo, write the limits of its place into the new one. They are not peculiar to one unit: a student team read the same position limits from [its own robot](../overview/references.md#rospider-2nd-robot-measurements). Only the
offset is different on each robot.

Do not expect a new servo to hold them already. The maker's protocol names 85 degrees C, and 6.5 to 12 V, as the values of a new servo, but all servos read out in the maker's manuals and guides hold 4.5 to 14 V, [without a word of their model](../rebuild/servo-setup.md#what-a-new-servo-holds). So read a new servo before you trust it, and never copy one
servo's limits to another model.

The [reference section](#reference) has the row of each servo.

How this is known: limits measured on 2026-12-28, the temperature limits again with the same result on 2026-12-30; the orders past the position limits measured on 2026-12-31 ([farthest positions](../evidence/2026-12-31-arm-joint-ranges/motor-test.csv), [last ten orders toward each end](../evidence/2026-12-31-servo-limits/README.md)), the robot lying, on its battery, with another program than the maker's; the values of a new servo from the [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) pages 8 and 12, and from the
manuals of the [HX-35H](../overview/references.md#maker-hx-35h-user-manual) page 16 and the [HTS-20H](../overview/references.md#maker-hts-20h-user-manual) page 17, with the guides in the [servo folder](../overview/references.md#maker-servo-folder).

## Models

If you buy a spare, you need the model of its place as well. The maker names three for this robot, all bought parts with a manual of their own:
[HX-35H](../overview/references.md#maker-hx-35h-user-manual), [HTS-20H](../overview/references.md#maker-hts-20h-user-manual) and [HX-12H](../overview/references.md#maker-hx-12h-user-manual). Compare them by stall torque, the
load at which the servo stops turning. All figures are the maker's, stated at 11.1 V:

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,stall_torque_nm,no_load_speed_rad_s,stall_current_ma notes=no -->
| Model | Stall torque (N m) | No-load speed (rad/s) | Stall current (mA) |
|---|---|---|---|
| HX-35H | 3.43 | 5.8 | 3000 |
| HTS-20H | 1.96 | 5.8 | 3000 |
| HX-12H | 1.18 | 5.2 | 1300 |
<!-- END GENERATED -->

The number in a name is this torque in the older unit kgf cm. For lasting work count on much less: the manuals of the HX-35H and the HTS-20H recommend a load of one fifth to one third of the stall torque, while that of the HX-12H gives no advice. No document gives a rated torque (the load for lasting work), a working temperature or
a current for holding still.

Look at the last column too. By its manual one HX-35H may draw 3 A when it is held against its command, and nothing on the control board limits the current to the servos ([power](power.md#what-is-protected-and-what-is-not)).
So never hold a joint against a stop, because a leg that is held fast can [overload its first plug](wiring.md).

All three are made for a supply of 9 to 12.6 V, and a full battery of the robot has 12.6 V. Their driven shafts have 25 teeth, so a horn goes on only in steps of 14.4 degrees, 60 counts. The horns of the robot are on
[servo set-up](../rebuild/servo-setup.md#what-you-need), size and mass on [mechanical](mechanical.md#size-and-mounting-of-boards-and-parts). The maker also publishes the shape of each as a STEP file:
[HX-35H](../overview/references.md#maker-hx-35h-3d-model), [HTS-20H](../overview/references.md#maker-hts-20h-3d-model), [HX-12H](../overview/references.md#maker-hx-12h-3d-model).

How this is known: the manuals; the load advice from the HX-35H manual page 6 and the HTS-20H manual pages 6 and 7; the teeth counted in the maker's robot model; the overload of a plug worked out from the maker's figures, not measured.

### Which model sits where

The labels have not been read, so which joint has which model is inferred, from two signs that agree. Look at the label of a servo before you order its spare.

| Servos | Model (inferred) | Shape in the maker's robot model | Temperature limit stored in the servo |
|---|---|---|---|
| 1 to 18 and 20 | HX-35H | the housing at each hip, in each upper and lower leg and in the first part of the arm has the size of the HX-35H's STEP file | 85 degrees C |
| 19 | HTS-20H | the one housing of the HTS-20H's size sits under the arm's turntable | 85 degrees C; does not tell it from an HX-35H |
| 21 to 24 | HX-12H | the housings in the second, third and fourth part of the arm and in the base of the gripper have the HX-12H's size | 70 degrees C |

So the strongest model sits in every leg joint and at the first tilt joint of the arm, and the weakest in the outer arm. Least certain is servo 19, because only its shape speaks for the HTS-20H.

How this is known: shapes compared in the maker's robot model, temperature limits measured. Labels of the HX-35H can be read at four hips in a photograph of another robot in the
[maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 34. A student team lists the same models for the arm of [its own robot](../overview/references.md#rospider-2nd-servo-map).

## Wiring

The model also decides which cable fits. Each servo gets supply and commands through one cable with three wires, and can pass both on to the next servo through another socket of its own. All servo sockets on the control board are one bus.
Which socket feeds which leg, and the order inside a leg, is on [wiring](wiring.md#servo-cables).

**Two kinds of plugs are in use,** so a cable from one model may not fit another. The manuals name type 5264 for the HX-35H and PH with 2.0 mm pitch (the distance between two contacts) for the HTS-20H, and the kit holds spare cables of both. For the HX-12H the manual says 5264 and the shop page PH.
The maker's drawing of it has sockets of PH size, and the photograph in its manual shows the shape of a PH socket (inferred), but look at the socket before you order a cable.

### Sockets of the servos

All sockets of one servo are joined inside, so any of them may take the incoming cable. Each has three contacts, in the same order in all models: pin 1 is ground, pin 2 the supply, 11.1 V and at most 12.6 V, and pin 3 the signal, which runs both ways. What differs is which way up the socket sits in the servo.
**Go by the key of the socket, not by the side of the servo.** The key is the shape that lets the plug in only one way round: a wide gap in one wall of a PH socket, two slanted corners on a 5264. With the key side up, ground is the left contact in all three models. In the HX-12H the sockets sit upside down compared with the other two, so there ground appears on the right.

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,family,pitch_mm,pin_1_mark where=board:servo notes=no -->
| Designator | Purpose | Family | Pitch (mm) | Where pin 1 is |
|---|---|---|---|---|
| HX-35H, two alike | Supply and servo bus; one takes the cable from the board or the servo before, the other leads on. | 5264 (Molex) or compatible | 2.5 (part maker's document) | The left contact, looking into the socket with its two slanted corners up. Seen from the back with the shaft at the top, the corners are up, so pin 1 is the left contact of each socket. |
| HTS-20H, three alike | Supply and servo bus; any of the three takes the incoming cable, the others lead on. | PH, 2.0 mm (JST) or compatible | 2.0 | The left contact, looking into the socket with the wide gap of its wall up. With the driven shaft up the gap is up. |
| HX-12H, two alike | Supply and servo bus; one takes the incoming cable, the other leads on. | PH, 2.0 mm (JST) or compatible (inferred) | unknown (measure it during the teardown) | The left contact, looking into the socket with the wide gap of its wall up, as at the HTS-20H. In the maker's photograph, from the back with the shaft at the top, both gaps are down, so pin 1 is the right contact. The picture marks only the left socket. |
<!-- END GENERATED -->

The supply is always the middle contact and carries the battery's voltage. The outer two change places if a cable is turned round at one end, which joins ground to signal. Before you use a cable of your own, check it with a meter.

How this is known: the manuals of the three servos and the maker's [list of servo cables](../overview/references.md#maker-servo-wire-specification); no socket of the examined robot has been looked at.

## Replace a servo

With the ID, the limits, the model and the plug known, you can put in a new servo. You need this when a joint stays limp or its servo does not answer, although cable and supply are good. The new servo must first learn the ID and limits of its place.
It must learn them alone on the bus, because every new servo answers to ID 1, which is also the ID of a leg joint:

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all -->
- HAZARD: **One wrong ID write can give many servos the same ID.** Do not write an ID to address 254, and do not press "Default" in the maker's program `servo_tool`, while more than one servo is connected. All servos share one bus and every one that is addressed obeys and stores the ID. The button "Default" writes ID 1 to address 254 and asks for the ID. If the answer is 1, it stores for ID 1 an offset of 0, position limits of 0 to 1000, voltage limits of 4.5 to 14 V and a temperature limit of 85, and moves to 500 at full speed; every servo that took ID 1 obeys. With several servos their answers may collide, and then the program stops after the ID. Every servo of the examined robot has an offset of its own, servo 19 and servos 21 to 24 have narrower position limits (the gripper, 24, has 380 to 800), and 21 to 24 a temperature limit of 70. Servos with equal IDs cannot be told apart again without unplugging them. Connect only the one servo whose ID you want to change, with the robot supported, and address it by its present ID. To recover: Connect the servos one at a time and write each its own ID, offset and limits again. Note them down before you change anything. Read from the code; not tried on the robot. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

These steps were not done on the examined robot; they are put together from the maker's servo documents. [Servo set-up](../rebuild/servo-setup.md) has every packet, a program that sends them, and how to put the horn on.

1. Rest the body and the arm on a support. If the old servo still answers, note its ID, its offset and its limits. Then switch the robot off and unplug the data cable of the computer as well, because
   [that cable keeps the control board powered](power.md#what-the-data-cable-keeps-alive).
2. Unplug all other servos, so that **only the new servo** is on the bus, and bring supply and data cable back. It should answer to ID 1. If it stays silent, ask again up to three times.
3. Give it the old servo's ID and the position, temperature and voltage limits of that place, from the [servo map](#servo-map) and the [stored limits](#limits-stored-in-each-servo). Then read everything back. Do not skip the
   voltage limits: by the maker's document a new servo stops above 12.0 V, and a full battery has 12.6 V.
4. Send it to 500, its middle. **The shaft turns** and then holds, so keep your fingers away while it turns. Mount the horn and the part so that the joint is in its zero position:
   [the shape of the robot with all servos at 500](../rebuild/commissioning.md#5-put-the-horns-on-at-count-500).
5. Correct the small error that stays because the horn fits only in steps. Do not take over the old servo's offset; it is of use only if you put the old servo back. Up to 30 counts are a matter for the offset; more means that the horn sits on the wrong tooth. **Setting the offset does not store it;** storing
   is a command of its own.
6. Only then connect the other servos again, with the robot switched off, the data cable unplugged and the body still supported.

If something went wrong, unplug all servos but one and write that one its ID, limits and offset again. The commands are on [servo bus protocol](../api/servo-bus-protocol.md) and
[servo control](../api/servo-control.md#settings-that-a-servo-keeps). With the maker's debugging board the steps are in its [ID guide](../overview/references.md#maker-servo-id-setting-guide), but the supply voltage in that guide is for
another servo.

How this is known: the ID of a new servo from the [HX-35H manual](../overview/references.md#maker-hx-35h-user-manual) pages 5 and 6; the storing of the offset from the
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) page 6; the 30 counts are half a tooth.

## Limits and known problems

The worst mistake when you buy a spare is an HX-12H for the wrong voltage, because the robot's battery would overload it. The wrong sign of [servo 12](#servo-12-has-two-signs) and the missing protection of a [blocked servo](#what-makes-a-servo-let-go) are told above.

<!-- BEGIN GENERATED problems page=hardware/servos.md -->
### The maker states two supply voltages for the HX-12H servo

- **Affects:** servos 21 to 24
- **What you see:** The servo's manual says 9 to 12.6 V, the table on its shop page 6 to 8.4 V. On this robot the servo sockets carry battery voltage, so only the first can be right for it.
- **What to do:** Ask the seller for the 9 to 12.6 V version when you buy a spare.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-hx-12h-user-manual](../overview/references.md#maker-hx-12h-user-manual) section 2.1; [maker-hx-12h-product-page](../overview/references.md#maker-hx-12h-product-page); [maker-schematic](../overview/references.md#maker-schematic) sheet 2, servo sockets
<!-- END GENERATED -->

## Reference

The first table is the one most readers look for. The folded ones hold the rest of what is recorded about each servo, each model and each socket.

### Every servo with its model and position limits

Search it by ID or by joint name. IDs and limits were measured, in counts; every other cell says how it is known.

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,role,model,limit_low,limit_high sort=servo_id notes=no -->
| Servo ID | Joint | Role | Model | Lowest position | Highest position |
|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 2 | tibla_RF_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 3 | femur_LF_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 4 | femur_RF_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 5 | coxa_LF_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 6 | coxa_RF_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 7 | tibla_LM_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 8 | tibla_RM_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 9 | femur_LM_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 10 | femur_RM_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 11 | coxa_LM_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 12 | coxa_RM_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 13 | tibla_LR_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 14 | tibla_RR_joint (Hiwonder's code) | lower leg: raises and lowers the lower leg at the knee (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 15 | femur_LR_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 16 | femur_RR_joint (Hiwonder's code) | upper leg: raises and lowers the leg at the hip (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 17 | coxa_LR_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 18 | coxa_RR_joint (Hiwonder's code) | hip: swings the whole leg forward and backward (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 |
| 19 | joint1 (Hiwonder's code) | turns the arm left and right (Hiwonder's document) | HTS-20H (inferred) | 20 | 980 |
| 20 | joint2 (Hiwonder's code) | first tilt joint of the arm (Hiwonder's document) | HX-35H (inferred) | 0 | 1000 |
| 21 | joint3 (Hiwonder's code) | second tilt joint of the arm (Hiwonder's document) | HX-12H (inferred) | 50 | 950 |
| 22 | joint4 (Hiwonder's code) | third tilt joint of the arm (Hiwonder's document) | HX-12H (inferred) | 80 | 980 |
| 23 | joint5 (Hiwonder's code) | wrist roll (Hiwonder's document) | HX-12H (inferred) | 50 | 950 |
| 24 | r_joint (Hiwonder's code) | gripper (Hiwonder's document) | HX-12H (inferred) | 380 | 800 |
<!-- END GENERATED -->

### More about each servo

The first of these folded tables is for a program that moves joints and for checking whether a joint stands right. "Position read" is what the servo itself reported on 2026-12-28; it differs from the command by up to 10 counts.

<details>
<summary>Direction, standing count and position read, 24 servos</summary>

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,leg,direction,rising_counts_move,standing_count,position_read sort=servo_id -->
| Servo ID | Joint | Leg | Direction | Higher counts move it | Count when standing | Position read |
|---|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | LF | -1 (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | 657 |
| 2 | tibla_RF_joint (Hiwonder's code) | RF | 1 (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 345 |
| 3 | femur_LF_joint (Hiwonder's code) | LF | -1 (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | 310 |
| 4 | femur_RF_joint (Hiwonder's code) | RF | 1 (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 679 |
| 5 | coxa_LF_joint (Hiwonder's code) | LF | -1 (Hiwonder's code) | forward (Hiwonder's document) | 470 (measured) | 472 |
| 6 | coxa_RF_joint (Hiwonder's code) | RF | -1 (Hiwonder's code) | backward (Hiwonder's document) | 530 (measured) | 527 |
| 7 | tibla_LM_joint (Hiwonder's code) | LM | -1 (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | 662 |
| 8 | tibla_RM_joint (Hiwonder's code) | RM | 1 (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 330 |
| 9 | femur_LM_joint (Hiwonder's code) | LM | -1 (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | 317 |
| 10 | femur_RM_joint (Hiwonder's code) | RM | 1 (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 686 |
| 11 | coxa_LM_joint (Hiwonder's code) | LM | -1 (Hiwonder's code) | forward (Hiwonder's document) | 500 (measured) | 501 |
| 12 | coxa_RM_joint (Hiwonder's code) | RM | -1 (Hiwonder's code) | backward (Hiwonder's document) | 500 (measured) | 498 |
| 13 | tibla_LR_joint (Hiwonder's code) | LR | -1 (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | 654 |
| 14 | tibla_RR_joint (Hiwonder's code) | RR | 1 (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 345 |
| 15 | femur_LR_joint (Hiwonder's code) | LR | -1 (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | 310 |
| 16 | femur_RR_joint (Hiwonder's code) | RR | 1 (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 686 |
| 17 | coxa_LR_joint (Hiwonder's code) | LR | -1 (Hiwonder's code) | forward (Hiwonder's document) | 530 (measured) | 529 |
| 18 | coxa_RR_joint (Hiwonder's code) | RR | -1 (Hiwonder's code) | backward (Hiwonder's document) | 470 (measured) | 465 |
| 19 | joint1 (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | 501 |
| 20 | joint2 (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | backward (Hiwonder's document) | 720 (measured) | 719 |
| 21 | joint3 (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | backward (Hiwonder's document) | 130 (measured) | 126 |
| 22 | joint4 (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | backward (Hiwonder's document) | 150 (measured) | 149 |
| 23 | joint5 (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | 500 |
| 24 | r_joint (Hiwonder's code) | does not apply | 1 (Hiwonder's code) | open (Hiwonder's document) | 500 (measured) | 500 |

- **1:** The maker's manual counts the legs 1 to 6 from the left front one, counterclockwise as seen from above: LF, LM, LR, RR, RM, RF. A new servo answers to ID 1, as this one does.
- **12:** The maker's two settings files contradict each other here: the walking code counts down with the angle (-1), as at the other five hips, and the servo program's file counts up (+1). -1 is right: the maker's robot model shows this servo built in the same way as the other five, and a second team saw the leg of its own ROSpider go backward where the servo program's sign says forward. The examined robot, too, walked in the ordered directions under another program than the maker's that gives this servo the same sign as the other five hips. So the angle that the robot publishes for this joint, and the place of this leg in the published frames, turn the wrong way when the hip moves (not looked at on the examined robot).
- **20:** The position read is from the earlier of two readings of that day; in the later one this joint stood at 841, away from the standing pose.
- **22:** The position read is from the later of two readings of that day; in the earlier one this joint stood at 270, away from the standing pose.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

The maker's leg code has a second numbering of the leg joints, besides the servo ID. It goes leg by leg from 1 to 6 and in each leg from hip to lower leg, so leg 1 has 1, 2 and 3, and leg 6 has 16, 17 and 18.

<details>
<summary>Number in the maker's code, count at angle zero and origin, 24 servos</summary>

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,group,leg,maker_index,center_count,origin sort=servo_id notes=no -->
| Servo ID | Joint | Group | Leg | Number in the maker's code | Count at angle zero | Origin |
|---|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | leg | LF | 3 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 2 | tibla_RF_joint (Hiwonder's code) | leg | RF | 18 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 3 | femur_LF_joint (Hiwonder's code) | leg | LF | 2 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 4 | femur_RF_joint (Hiwonder's code) | leg | RF | 17 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 5 | coxa_LF_joint (Hiwonder's code) | leg | LF | 1 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 6 | coxa_RF_joint (Hiwonder's code) | leg | RF | 16 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 7 | tibla_LM_joint (Hiwonder's code) | leg | LM | 6 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 8 | tibla_RM_joint (Hiwonder's code) | leg | RM | 15 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 9 | femur_LM_joint (Hiwonder's code) | leg | LM | 5 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 10 | femur_RM_joint (Hiwonder's code) | leg | RM | 14 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 11 | coxa_LM_joint (Hiwonder's code) | leg | LM | 4 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 12 | coxa_RM_joint (Hiwonder's code) | leg | RM | 13 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 13 | tibla_LR_joint (Hiwonder's code) | leg | LR | 9 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 14 | tibla_RR_joint (Hiwonder's code) | leg | RR | 12 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 15 | femur_LR_joint (Hiwonder's code) | leg | LR | 8 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 16 | femur_RR_joint (Hiwonder's code) | leg | RR | 11 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 17 | coxa_LR_joint (Hiwonder's code) | leg | LR | 7 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 18 | coxa_RR_joint (Hiwonder's code) | leg | RR | 10 (Hiwonder's code) | 500 (Hiwonder's code) | off the shelf |
| 19 | joint1 (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
| 20 | joint2 (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
| 21 | joint3 (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
| 22 | joint4 (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
| 23 | joint5 (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
| 24 | r_joint (Hiwonder's code) | arm | does not apply | does not apply | 500 (Hiwonder's code) | off the shelf |
<!-- END GENERATED -->

</details>

The next table is for the limits that you write into a replacement.

<details>
<summary>Temperature and voltage limits stored in each servo, 24 servos</summary>

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,temperature_limit_c,voltage_limit_low_mv,voltage_limit_high_mv,known_by sort=servo_id notes=no -->
| Servo ID | Joint | Temperature limit (C) | Lowest voltage (mV) | Highest voltage (mV) | Known by |
|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 2 | tibla_RF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 3 | femur_LF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 4 | femur_RF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 5 | coxa_LF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 6 | coxa_RF_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 7 | tibla_LM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 8 | tibla_RM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 9 | femur_LM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 10 | femur_RM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 11 | coxa_LM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 12 | coxa_RM_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 13 | tibla_LR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 14 | tibla_RR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 15 | femur_LR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 16 | femur_RR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 17 | coxa_LR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 18 | coxa_RR_joint (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 19 | joint1 (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 20 | joint2 (Hiwonder's code) | 85 | 4500 | 14000 | measured |
| 21 | joint3 (Hiwonder's code) | 70 | 4500 | 14000 | measured |
| 22 | joint4 (Hiwonder's code) | 70 | 4500 | 14000 | measured |
| 23 | joint5 (Hiwonder's code) | 70 | 4500 | 14000 | measured |
| 24 | r_joint (Hiwonder's code) | 70 | 4500 | 14000 | measured |
<!-- END GENERATED -->

</details>

### More about each model

These tables say in full what the maker states about the HX-35H, the HTS-20H and the HX-12H, with the places where its own documents disagree.

<details>
<summary>Supply, torque, speed and current without load, 3 models</summary>

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,stated_at_mv,voltage_low_mv,voltage_high_mv,stall_torque_nm,no_load_speed_rad_s,no_load_current_ma -->
| Model | Stated at (mV) | Lowest supply (mV) | Highest supply (mV) | Stall torque (N m) | No-load speed (rad/s) | No-load current (mA) |
|---|---|---|---|---|---|---|
| HX-35H | 11100 | 9000 | 12600 | 3.43 | 5.8 | 300 |
| HTS-20H | 11100 | 9000 | 12600 | 1.96 | 5.8 | 100 |
| HX-12H | 11100 | 9000 | 12600 | 1.18 | 5.2 | 300 |

- **HX-35H:** Stated as 35 kgf cm at stall and 0.18 s for 60 degrees; converted here. The manual prints the speed under the label rotation range. The maker's product page gives 100 mA without load and a supply of 9 to 12 V instead. Used for the 18 leg joints and the first tilt joint of the arm (inferred).
- **HTS-20H:** Stated as 20 kgf cm at stall and 0.18 s for 60 degrees; converted here. The manual gives the lowest supply as 9.6 V in its table (page 5) and as 9 V in its text (page 6); the lower one is entered. Used for the turning joint of the arm (inferred).
- **HX-12H:** Stated as 12 kgf cm at stall and 0.2 s for 60 degrees; converted here. Used for the last four joints of the arm, servos 21 to 24 (inferred). Before you order a spare, ask the seller which supply voltage it is made for. Another source says: The table on the maker's product page describes this servo with a supply of 6 to 8.4 V and 6 kgf cm at 7.4 V. The four servos of this kind on the examined robot reported a supply of 11.0 to 11.3 V while they worked, so the manual's figures are the ones that fit the robot.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Travel, position sensor and rated torque, 3 models</summary>

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,travel_deg,counts_full_travel,position_sensor,rated_torque_nm,known_by notes=no -->
| Model | Travel (degrees) | Counts over the travel | Position sensor | Rated torque (N m) | Known by |
|---|---|---|---|---|---|
| HX-35H | 240 | 1000 | potentiometer | unknown (ask Hiwonder) | Hiwonder's document |
| HTS-20H | 240 | 1000 | potentiometer | unknown (ask Hiwonder) | Hiwonder's document |
| HX-12H | 240 | 1000 | potentiometer | unknown (ask Hiwonder) | Hiwonder's document |
<!-- END GENERATED -->

</details>

<details>
<summary>Shaft, sockets and what comes in the package, 3 models</summary>

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,shaft_teeth,shaft_diameter_mm,shaft_screw,sockets,delivered_with,known_by notes=no -->
| Model | Teeth of the driven shaft | Shaft over the teeth (mm) | Screw in the driven shaft | Sockets | Comes with | Known by |
|---|---|---|---|---|---|---|
| HX-35H | 25 (Hiwonder's code) | 6.0 (Hiwonder's code) | M3 x 6 (Hiwonder's document) | two side by side on the back, the side of the support shaft (Hiwonder's document) | a driven and a support horn of metal with four holes each, a 200 mm cable, one M3 x 6 machine screw, one M3 x 5 x 7 washer-head self-tapping screw, ten M2 x 6 flat-head screws whose thread is coated with thread lock (Hiwonder's document) | Hiwonder's document |
| HTS-20H | 25 (Hiwonder's code) | 6.0 (Hiwonder's code) | unknown (measure it during the teardown) | three, one on each of three sides of the housing (Hiwonder's document) | plastic arms and a plastic horn, a cable, a bag of screws; the metal horn is sold separately, as "Metal Servo Horn", article 21100041 (Hiwonder's document) | Hiwonder's document |
| HX-12H | 25 (Hiwonder's code) | 5.9 (Hiwonder's code) | M3, thread 5.5 mm deep (Hiwonder's document) | two side by side on the back, the side of the support shaft (Hiwonder's document) | a driven horn of metal with four holes, a support horn of plastic with eight holes, a ball bearing 3 x 8 x 4 mm for the support shaft, a 200 mm cable, screws (Hiwonder's document) | Hiwonder's document |
<!-- END GENERATED -->

</details>

<details>
<summary>Manual, product page and 3-D model of each servo, 3 models</summary>

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,references notes=no -->
| Model | Documents |
|---|---|
| HX-35H | [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([entry](../overview/references.md#maker-hx-35h-user-manual)); [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([entry](../overview/references.md#maker-hx-35h-product-page)); [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([entry](../overview/references.md#maker-hx-35h-3d-model)); [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([entry](../overview/references.md#maker-servo-folder)) |
| HTS-20H | [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([entry](../overview/references.md#maker-hts-20h-user-manual)); [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HTS-20H product page](https://www.hiwonder.com/products/hts-20h) ([entry](../overview/references.md#maker-hts-20h-product-page)); [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) ([entry](../overview/references.md#maker-hts-20h-3d-model)); [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([entry](../overview/references.md#maker-servo-folder)) |
| HX-12H | [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([entry](../overview/references.md#maker-hx-12h-user-manual)); [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-12H product page](https://www.hiwonder.com/products/hx-12h) ([entry](../overview/references.md#maker-hx-12h-product-page)); [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([entry](../overview/references.md#maker-hx-12h-3d-model)); [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([entry](../overview/references.md#maker-servo-folder)) |
<!-- END GENERATED -->

</details>

<details>
<summary>Who makes the servos, and whether their design is public</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,origin,public_design,known_by where=page:hardware/servos.md -->
| Name | Made by | Model | Origin | Source or design public | Known by |
|---|---|---|---|---|---|
| Serial bus servos (24) | Hiwonder | HX-35H, HTS-20H and HX-12H (Hiwonder's document) | off the shelf | no | Hiwonder's document |

- **Serial bus servos (24):** The maker sells servos of these names as products of their own. No label on the examined robot has been read yet.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Pins of the servo sockets

Pin 1, 2 and 3 have the same job in all three models. The folded table gives each contact with its voltage.

<details>
<summary>The three contacts of each model's socket, 9 rows</summary>

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,direction,voltage_mv,max_voltage_mv,known_by where=board:servo notes=no -->
| Connector | Pin | Signal | Direction | Voltage (mV) | Highest allowed (mV) | Known by |
|---|---|---|---|---|---|---|
| servo-hx-35h-socket | 1 | GND | ground | not recorded | not recorded | Hiwonder's document |
| servo-hx-35h-socket | 2 | VIN | power-in | 11100 | 12600 | Hiwonder's document |
| servo-hx-35h-socket | 3 | SIG | both | not recorded | not recorded | Hiwonder's document |
| servo-hts-20h-socket | 1 | GND | ground | not recorded | not recorded | Hiwonder's document |
| servo-hts-20h-socket | 2 | VIN | power-in | 11100 | 12600 | Hiwonder's document |
| servo-hts-20h-socket | 3 | SIG | both | not recorded | not recorded | Hiwonder's document |
| servo-hx-12h-socket | 1 | GND | ground | not recorded | not recorded | Hiwonder's document |
| servo-hx-12h-socket | 2 | VIN | power-in | 11100 | 12600 | Hiwonder's document |
| servo-hx-12h-socket | 3 | SIG | both | not recorded | not recorded | Hiwonder's document |
<!-- END GENERATED -->

</details>

### What the robot does not use

Each servo has a light that could warn of a fault. No program on this robot can switch it or choose its alarms, because the control board does not send those commands.

<details>
<summary>The light on a servo</summary>

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,color,what_it_does,origin,known_by where=board:servo -->
| Name | Color | What it does | Origin | Known by |
|---|---|---|---|---|
| Light in each bus servo | unknown (read it from the robot while it is switched on) | Can be switched on and off, and can flash when the servo is too hot, gets a voltage outside its limits or is blocked; which of the three make it flash is a setting stored in the servo. | off the shelf | Hiwonder's document |

- **Light in each bus servo:** The maker's document numbers the state 0 as on and 1 as off.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [mechanical](mechanical.md), for the legs and the arm that the servos move, [servo control](../api/servo-control.md) to move a servo from your own program, or [servo set-up](../rebuild/servo-setup.md) to prepare and mount a new one.

## Open questions

Three gaps matter to you. Which model sits at which joint waits for a look at the labels, so check the label before you buy. No document says whether a blocked servo lowers its force, so do not count on it to protect itself.
And how much load a servo bears for long is not stated. For the HX-35H and the HTS-20H keep to the maker's advice of one fifth to one third of the stall torque; for the HX-12H there is none.

<details>
<summary>Values of the servos and models not known yet: one to measure, three to ask the maker</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/servos.yaml,data/hardware/servo-models.yaml -->
**Measure it during the teardown** (1)

- `data/hardware/servo-models.yaml` hts-20h, shaft screw: the bore in the maker's 3-D model fits M3; the page of the servo shows its metal horn with five small pan-head screws and names no size

**Ask Hiwonder** (3)

- `data/hardware/servo-models.yaml` hx-35h, rated torque nm: no document states it; the manual (page 6) advises a load of one fifth to one third of the stall torque, which is 0.69 to 1.14 N m
- `data/hardware/servo-models.yaml` hts-20h, rated torque nm: no document states it; the manual (pages 6 and 7) advises a load of one fifth to one third of the stall torque, which is 0.39 to 0.65 N m
- `data/hardware/servo-models.yaml` hx-12h, rated torque nm: no document states it, and this manual gives no advice on the load
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Limits stored in each servo:** confirm on one HX-35H and one HTS-20H that a command outside its stored limits takes it to the nearer limit, as the HX-35H's manual says and as servos 21 to 24 did, only on a servo that is off the robot and turns freely. Never do it on the gripper or a fitted joint: if the servo does not keep to its limit, it is driven against a stop and can be damaged.
- TODO(teardown-photo): **Sockets of the servos:** confirm for each model which contact is ground, supply and signal and on which side the key is, with a meter at a plugged cable; the entries come from the maker's pictures.
- TODO(teardown-photo): **Which model sits where:** the label of every servo where it sits, without undoing it, servo 19 first. This settles the models.
- TODO(teardown-photo): **Wiring:** the sockets of servos 21 to 24 and the cable between servos 20 and 21. This settles which plug the HX-12H has.
- TODO(robot-on): **What a servo reports:** photograph the light of one servo of each model with the robot on, for its color and normal state.
- TODO(ask-maker): **What makes a servo let go:** what each model does when its shaft is blocked, and after how long.
- TODO(ask-maker): **Limits stored in each servo:** whether 70 degrees C is the HX-12H's own value or was set for this arm.
- TODO(ask-maker): **Models:** the torque for lasting load, the working temperature and the current for holding still, for each model.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>28 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>42 places cited</summary>

  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LF_joint
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RF_joint
  - src/simulations/rospider_description/meshes/body/tibla_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LF_joint
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RF_joint
  - src/simulations/rospider_description/meshes/body/femur_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LF_joint
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LM_joint
  - src/simulations/rospider_description/meshes/body/tibla_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RM_joint
  - src/simulations/rospider_description/meshes/body/tibla_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LM_joint
  - src/simulations/rospider_description/meshes/body/femur_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RM_joint
  - src/simulations/rospider_description/meshes/body/femur_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LR_joint
  - src/simulations/rospider_description/meshes/body/tibla_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RR_joint
  - src/simulations/rospider_description/meshes/body/tibla_RR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LR_joint
  - src/simulations/rospider_description/meshes/body/femur_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RR_joint
  - src/simulations/rospider_description/meshes/body/femur_RR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RR_joint
  - src/simulations/rospider_description/meshes/arm/link1.STL
  - src/simulations/rospider_description/meshes/arm/link2.STL
  - src/simulations/rospider_description/meshes/arm/link3.STL
  - src/simulations/rospider_description/meshes/arm/link4.STL
  - src/simulations/rospider_description/meshes/arm/gripper_link.STL
  - src/driver/kinematics/kinematics/config.py SERVOS

  </details>

- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.3.5.3
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, servo sockets
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 34
  - page 39
  - section 1.8.2.7
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 44
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))

  <details>
  <summary>7 places cited</summary>

  - page 8
  - pages 8 and 12
  - page 6
  - section 4, command 22 (voltage limits) and command 24 (temperature limit)
  - section 4, command 31
  - section 4, command 13
  - pages 9 and 10, commands 33 to 36

  </details>

- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))

  <details>
  <summary>6 places cited</summary>

  - page 16
  - pages 5 and 6
  - pages 2, 4 and 5
  - pages 3 and 5
  - page 3
  - pages 3 to 5

  </details>

- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
  - page 17
  - pages 2, 5 and 6
  - pages 3, 4 and 6
  - page 4
  - pages 4 to 6
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual))

  <details>
  <summary>6 places cited</summary>

  - pages 3, 4 and 5
  - page 2
  - pages 2 and 6
  - section 2.1
  - page 6
  - pages 2 and 5

  </details>

- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page))
- [HTS-20H product page](https://www.hiwonder.com/products/hts-20h) ([details](../overview/references.md#maker-hts-20h-product-page))
- [HX-12H product page](https://www.hiwonder.com/products/hx-12h) ([details](../overview/references.md#maker-hx-12h-product-page))
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](../overview/references.md#maker-servo-folder))
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](../overview/references.md#maker-hx-35h-3d-model))
- [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) ([details](../overview/references.md#maker-hts-20h-3d-model))
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))
- [Servo debugging board manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf) ([details](../overview/references.md#maker-servo-debug-board-manual))
- [Servo cable types](https://drive.google.com/drive/folders/1D73JTO6mecfFVXBRFmzTqvqdP-nhZKh3#Wire%20Specification.pdf) ([details](../overview/references.md#maker-servo-wire-specification)): page 1
- [Servo ID setting guide](https://drive.google.com/drive/folders/1QCxap8D4mqGYGRTbqA97uHhhzbMHkmtm#Servo%20ID%20Setting%20Method.pdf) ([details](../overview/references.md#maker-servo-id-setting-guide))
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification)): page 1
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) ([details](../overview/references.md#rospider-2nd-servo-map))
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements))
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): section 2

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
