<!--
title: "First movements: directions, travel and a program"
description: "What each joint must do when it first moves -- direction and standing count of every servo, how far a joint may go, a posture in which the robot can be switched off, and a program that moves one joint and reads the state of all 24 servos."
part: rebuild
status: draft
order: 3
group: Start here
-->
# First movements: directions, travel and a program

The first movements of a rebuilt robot are made joint by joint, so that a servo that sits the wrong way round shows itself before all 24 move at once. This page gives what you need beside you for that: which way each joint must turn, at which count it stands in the start pose, how far it may go, and a program that moves a single joint slowly. It belongs to [stage 8](commissioning.md#8-join-everything-with-the-programs-off) of the first power-on. For every owner it also describes a [posture](#a-posture-in-which-the-robot-can-be-switched-off) in which the examined robot did not drop when its servos let go. Remember that a wrong direction is a mounting fault: turn the servo, never a sign in the software.

The directions are the maker's, the standing counts were commanded on the examined robot, and the counts that you should keep to come from the maker's stored motions. How far the joints really turned was measured on the examined robot. The program ran against a simulated board, not against a robot.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

## How to use the counts

A servo's position is given in counts: 1000 counts are 240 degrees, and 500 is the middle, at which the [horns were set](commissioning.md#5-put-the-horns-on-at-count-500). Take servo 5, the left front hip. You send it to 500, and the leg points outward in line with the servo's housing. You send it to 520, and the leg must swing forward by about 5 degrees. If it does, servo, horn and number are right, and you go on to the next joint. At the end you send it to 470, where it stands in the start pose, and so on for all others.

So for each joint you need two facts, the direction and the standing count, and as a guard the ends of its travel. The next two sections give them.

## Which way each joint moves, and where it stands

Left and right legs are mirrored, so a higher count moves them opposite ways, and the standing counts of a left joint and its right partner add up to 1000. The standing count is the one of the start pose. Directions are the robot's own, as it faces ahead.

| Joint | Higher counts, left leg | Higher counts, right leg | Count when standing, left | Count when standing, right |
|---|---|---|---|---|
| hip | forward | backward | front 470, middle 500, rear 530 | front 530, middle 500, rear 470 |
| upper leg | down | up | 320 | 680 |
| lower leg | down | up | 660 | 340 |

In the arm, higher counts turn servos 19 and 23 to the left and open the gripper, servo 24; all three stand at 500. The tilt joints 20, 21 and 22 move backward and stand at 720, 130 and 150.

A joint that goes the other way has its servo [mounted the wrong way round](commissioning.md#which-way-round-the-servo-goes). The full table under [Reference](#reference) has one row for each servo.

How this is known: the directions from [chapter 2 of the manual](../overview/references.md#maker-manual-chapter-2) page 44; the standing counts were commanded on the examined robot. With these directions [it walked and turned in the ordered directions](../hardware/servos.md#which-way-a-joint-moves-and-where-it-stands) under a program that is not the maker's.

## How far a joint may go

The maker's own stored motions, which its robots play without touching themselves, stay within the counts of the second column, so keep to them until you know your robot. The third column shows how far every joint of the kind was turned by its own servo on the examined robot. Single leg joints went farther, as the [full table](#reference) shows:

| Joint | Lowest and highest count in the maker's motions | Reached on the examined robot |
|---|---|---|
| hips | 235 to 795 | 470 to 528 |
| upper legs, left; right | 50 to 677; 353 to 900 | 58 to 414; 586 to 939 |
| lower legs, left; right | 138 to 817; 184 to 862 | 514 to 849; 150 to 439 |
| 19, 20 | 180 to 820; 150 to 810 | 20 to 980; 15 to 923, held back there |
| 21, 22 | 15 to 500; 130 to 500 | 49 to 951; 83 to 966 |
| 23, 24 | 498 to 501; 460 to 700 | 50 to 941; 380 to 799 |

These are the ends of single joints in different motions. Two joints at their ends together can still meet, legs beside each other above all. The 15 lies below the limit of 50 stored in servo 21, so that servo stops at 50.

**The third column is not the end of travel.** Nothing held a leg joint back at these counts, and the real ends of the legs lie farther out. In the arm the servos end most movements, not the metal: servos 21 to 24 stopped [at the limits stored in them or a little before](../hardware/servos.md#limits-stored-in-each-servo), and servo 19 got to within 3 counts of its own. Servo 20 followed to 15 at the front, where its orders ended. The table gives the farthest position reported; a servo can rest a count before it. Do not take servo 24 there again: above 700 counts [the gears of the gripper can part](../api/manipulator.md#opening-and-closing-the-gripper).

**Servo 20 is the exception, because something stops it.** The elbow, servo 21, was folded forward as far as it goes. Then the arm leaned back was held at 923 counts, about 101 degrees from upright, and it rested at 919. Most likely it met the top plate, but nobody looked. Without holding force the folded arm lay there at 916 to 930 counts. The straight arm [meets the plate earlier](frame-and-legs.md#move-every-joint-by-hand) by the robot model, at about 901.

**A joint that hangs loose can lie outside all these counts.** With no holding force a left front upper leg was found at [about count -9](../hardware/servos.md#a-limp-joint-can-stand-outside-the-range) and a left middle knee at about 880, close to where the drawn parts [first touch](frame-and-legs.md#move-every-joint-by-hand). So let your program expect a position below 0. By the code such a position can end the maker's board driver if you [ask for it through ROS](../api/servo-control.md#ask-a-servo-where-it-really-is).

**The order counts in the arm.** From count 500, where the arm points straight up, send servo 20 to its standing count before 21 and 22. Then the gripper stays at the height of its standing pose or above, 0.18 m over the body's zero height. If 20 goes last, the gripper comes down to 0.08 m, about 0.16 m ahead of the body's middle and close over the front of the robot.

How this is known: the ends of travel were read from the stored motion files on the robot, without the motion `wave_and_grip`, which is made for another robot. The heights in the arm were worked out from the joint tree of the robot model for the frame between the jaws; the zero height is that of the frame `base_link`. The third column was measured on 2026-12-30 and 2026-12-31 on the examined robot, on its battery. [Another system than the maker's](../overview/as-examined.md#readings-under-another-system) ran on the computer, and another program than the maker's moved the servos. The leg joints were turned with the feet in the air and in ordinary walking, the arm with the robot lying, except servo 19, which turned while it stood. Files: [legs](../evidence/2026-12-30-leg-joint-ranges/README.md), [arm](../evidence/2026-12-31-arm-joint-ranges/README.md), [both in use](../evidence/2026-12-31-folded-posture-joints/README.md).

## A posture in which the robot can be switched off

A robot that stands drops when its servos let go. There is a posture from which it does not: on its belly, with the legs drawn in and the arm folded back. The examined robot was brought there 13 times, all servos were released, and every joint stayed within 9 counts of its order, about 2 degrees. In some of these times single hips were ordered up to 17 counts away from the table below, also in the one after which the main switch was turned off and on. After that the robot still lay as before.

| Joint | Count, left | Count, right |
|---|---|---|
| hip: front, middle, rear | 470, 500, 530 | 530, 500, 470 |
| upper leg | 65 | 935 |
| lower leg | 784 | 216 |

The arm stands at 500 for servo 19, 896 for 20, 62 for 21, 167 for 22 and 500 for 23; the gripper does not matter.

**Fold the arm first, before the legs move.** At 896 counts of servo 20 a straight arm is only about 5 counts from the top plate by the robot model, so bring servo 21 to 62 before you lean servo 20 that far back. This does not contradict the [order for the arm above](#how-far-a-joint-may-go), which takes an upright arm to its standing counts. Start from those, with servo 20 at 720. How much room the folded arm leaves was not measured.

**Never send these counts at once to a standing robot,** because the way there matters. In the run shown here the arm was already folded, and the left front leg first lifted its foot and stepped to the hip count of the table. Then the legs moved together for about 2 seconds, upper and lower leg at the same time, so that the body came down level:

| Seconds | Upper leg, left | Lower leg, left | Upper leg, right | Lower leg, right |
|---|---|---|---|---|
| 0 | 319 | 662 | 676 | 359 |
| 0.6 | 252 | 707 | 747 | 297 |
| 1.4 | 143 | 760 | 857 | 240 |
| 2.2 | 65 | 784 | 935 | 216 |

Only then were the servos released.

`joints.py` below cannot do this, because it moves one leg joint after the other and refuses 896 and 935. With the maker's programs the way was not tried. So keep a hand under the body and the arm until you have seen your robot stay.

How this is known: measured on 2026-12-31 on the examined robot, on its battery, on a carpet and on a box. Four earlier times on tiles, with the arm only half folded, are in the same file. Another system than the maker's ran on the computer, and another program than the maker's moved the servos ([files](../evidence/2026-12-31-folded-posture-joints/README.md); the times in the table count from 2.8 s in `way-down.csv`).

## A program that moves one joint

This program does the three jobs of stage 8: it reads the state of all servos, moves one joint, or takes the standing pose joint by joint. Save it as `joints.py` beside [`set_up_servo.py`](servo-setup.md#a-program-that-does-it), whose packets it uses. Run it where that program runs, in a shell in the container, with the robot's programs and the service `button_scan` stopped (not tried on the robot).

**The robot moves.** Keep it on the stand, feet free, arm supported, hands clear. Never use this program on a robot that stands on the floor, because it moves one leg joint after the other and would tip it over. The program refuses counts outside the second column of the table under [how far a joint may go](#how-far-a-joint-may-go), the maker's own motions. It leaves servos 21, 22 and 23 a little more room, because their test goes to 520. To stop a move, switch the robot off with a hand under the arm. Ctrl-C ends only the program, not the move that is on its way.

- `python3 joints.py state` prints position, supply voltage, temperature and holding state (1 is on) of each servo; `None` means that it gave no answer.
- `python3 joints.py move 5 520 1` moves servo 5 to 520 in one second.
- `python3 joints.py stand` takes the standing pose, 3 s for each joint.

```python
import struct, sys, time
from set_up_servo import Bus

STAND = [660, 340, 320, 680, 470, 530,  660, 340, 320, 680, 500, 500,  660, 340, 320, 680, 530, 470,  500, 720, 130, 150, 500, 500]
ORDER = [24, 23, 20, 21, 22, 19, *range(1, 19)]     # 20 before 21 and 22, so that the gripper stays high
ARM = {19: (180, 820), 20: (150, 810), 21: (50, 520), 22: (130, 520), 23: (480, 520), 24: (460, 700)}
LEG = [((138, 817), (184, 862)), ((50, 677), (353, 900)), ((235, 795), (235, 795))]   # lower, upper, hip: left, right

def move(bus, servo, count, seconds):
    low, high = ARM[servo] if servo > 18 else LEG[(servo - 1) % 6 // 2][servo % 2 == 0]
    if not (low <= count <= high and 0.5 <= seconds <= 30):
        raise SystemExit("servo %d: only %d to %d counts, 0.5 to 30 s" % (servo, low, high))
    bus.send(0x01, *struct.pack("<HBBH", round(seconds * 1000), 1, servo, count))
    time.sleep(seconds + 0.5)
    print("servo", servo, "sent to", count, "stands at", bus.ask(0x05, servo, "h"))

def state(bus):
    for n in range(1, 25):
        print("servo", n, "position", bus.ask(0x05, n, "h"), "supply mV", bus.ask(0x07, n, "H"),
              "degrees C", bus.ask(0x09, n, "B"), "holding", bus.ask(0x0D, n, "B"))

if __name__ == "__main__":
    import serial
    port = serial.Serial(None, 1000000, timeout=0.02)
    port.rts = port.dtr = False
    port.port = "/dev/rrc"
    port.open()
    time.sleep(0.5)
    bus = Bus(port)
    if sys.argv[1] == "state":
        state(bus)
    elif sys.argv[1] == "stand":
        for n in ORDER:
            move(bus, n, STAND[n - 1], 3)
    else:
        move(bus, int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]))
```

How this is known: the program is this spec's own; its packets follow the [serial protocol](../api/control-board-serial-protocol.md).

## Check your copy

Whether the joints pass is easy to see: all 24 move 20 counts in the direction of the table, and after `stand` each stands within 10 counts of its standing count. The full list is under [Servos](acceptance-tests.md#servos) in the acceptance tests.

**Then look at the six legs, because the counts cannot show a horn on the wrong tooth.** A servo reports the angle of its own shaft, not that of the leg on it. So with a horn one tooth off it still reports the right count, while its part of the leg stands 14.4 degrees wrong. Let all legs hold the standing pose on the stand, feet in the air, and compare them from the front and from both sides. Left and right must mirror each other, and all six feet must hang at the same height. If one leg stands apart, [set its horn again](commissioning.md#check-and-trim-each-joint).

The examined robot passed this look. Its servos reported the same pose for all six legs within 1 degree, and no leg stood differently (reported by its owner). So most likely none of its leg horns sits a tooth off. A few degrees would not have been noticed by eye; for those you need the square and the [marks at count 500](servo-setup.md#trim-the-zero).

How this is known: the angles were measured on 2026-12-30 on the examined robot, on its battery, with the body on a box. Another system than the maker's ran on the computer, and another program than the maker's moved the servos ([reading](../evidence/2026-12-30-leg-joints-standing-alike/README.md)). The look was by eye, without a tool.

## Reference

The table holds direction and standing count servo by servo, with the maker's joint names. There `coxa` is the hip, `femur` the upper leg and `tibla`, the maker's spelling, the lower leg; the letters say left or right, then front, middle or rear. The column "Direction" is the sign with which the walking program (`/controller`) turns an angle into counts. You do not need it for the first movements.

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,rising_counts_move,standing_count,direction,known_by sort=servo_id notes=no -->
| Servo ID | Joint | Higher counts move it | Count when standing | Direction | Known by |
|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | -1 (Hiwonder's code) | measured |
| 2 | tibla_RF_joint (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 1 (Hiwonder's code) | measured |
| 3 | femur_LF_joint (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | -1 (Hiwonder's code) | measured |
| 4 | femur_RF_joint (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 1 (Hiwonder's code) | measured |
| 5 | coxa_LF_joint (Hiwonder's code) | forward (Hiwonder's document) | 470 (measured) | -1 (Hiwonder's code) | measured |
| 6 | coxa_RF_joint (Hiwonder's code) | backward (Hiwonder's document) | 530 (measured) | -1 (Hiwonder's code) | measured |
| 7 | tibla_LM_joint (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | -1 (Hiwonder's code) | measured |
| 8 | tibla_RM_joint (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 1 (Hiwonder's code) | measured |
| 9 | femur_LM_joint (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | -1 (Hiwonder's code) | measured |
| 10 | femur_RM_joint (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 1 (Hiwonder's code) | measured |
| 11 | coxa_LM_joint (Hiwonder's code) | forward (Hiwonder's document) | 500 (measured) | -1 (Hiwonder's code) | measured |
| 12 | coxa_RM_joint (Hiwonder's code) | backward (Hiwonder's document) | 500 (measured) | -1 (Hiwonder's code) | measured |
| 13 | tibla_LR_joint (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | -1 (Hiwonder's code) | measured |
| 14 | tibla_RR_joint (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | 1 (Hiwonder's code) | measured |
| 15 | femur_LR_joint (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | -1 (Hiwonder's code) | measured |
| 16 | femur_RR_joint (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | 1 (Hiwonder's code) | measured |
| 17 | coxa_LR_joint (Hiwonder's code) | forward (Hiwonder's document) | 530 (measured) | -1 (Hiwonder's code) | measured |
| 18 | coxa_RR_joint (Hiwonder's code) | backward (Hiwonder's document) | 470 (measured) | -1 (Hiwonder's code) | measured |
| 19 | joint1 (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | 1 (Hiwonder's code) | measured |
| 20 | joint2 (Hiwonder's code) | backward (Hiwonder's document) | 720 (measured) | 1 (Hiwonder's code) | measured |
| 21 | joint3 (Hiwonder's code) | backward (Hiwonder's document) | 130 (measured) | 1 (Hiwonder's code) | measured |
| 22 | joint4 (Hiwonder's code) | backward (Hiwonder's document) | 150 (measured) | 1 (Hiwonder's code) | measured |
| 23 | joint5 (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | 1 (Hiwonder's code) | measured |
| 24 | r_joint (Hiwonder's code) | open (Hiwonder's document) | 500 (measured) | 1 (Hiwonder's code) | measured |
<!-- END GENERATED -->

The second table shows how far each joint of the examined robot was turned by its own servo, and where it stood in the [posture on the belly](#a-posture-in-which-the-robot-can-be-switched-off). Read it with the remarks under [how far a joint may go](#how-far-a-joint-may-go).

<details>
<summary>Positions reached and lying posture, all 24 joints</summary>

<!-- BEGIN GENERATED table file=data/hardware/joints.yaml columns=joint,reached_low_count,reached_high_count,lying_count where=driven_by:servo notes=no -->
| Joint | Lowest position reached (counts) | Highest position reached (counts) | Count when lying folded |
|---|---|---|---|
| coxa_LF_joint | 369 (measured) | 529 (measured) | 470 (measured) |
| femur_LF_joint | 57 (measured) | 417 (measured) | 65 (measured) |
| tibla_LF_joint | 495 (measured) | 849 (measured) | 784 (measured) |
| coxa_LM_joint | 425 (measured) | 571 (measured) | 500 (measured) |
| femur_LM_joint | 58 (measured) | 414 (measured) | 65 (measured) |
| tibla_LM_joint | 504 (measured) | 849 (measured) | 784 (measured) |
| coxa_LR_joint | 470 (measured) | 619 (measured) | 530 (measured) |
| femur_LR_joint | 56 (measured) | 432 (measured) | 65 (measured) |
| tibla_LR_joint | 514 (measured) | 850 (measured) | 784 (measured) |
| coxa_RF_joint | 467 (measured) | 625 (measured) | 530 (measured) |
| femur_RF_joint | 581 (measured) | 940 (measured) | 935 (measured) |
| tibla_RF_joint | 150 (measured) | 493 (measured) | 216 (measured) |
| coxa_RM_joint | 420 (measured) | 575 (measured) | 500 (measured) |
| femur_RM_joint | 586 (measured) | 939 (measured) | 935 (measured) |
| tibla_RM_joint | 149 (measured) | 439 (measured) | 216 (measured) |
| coxa_RR_joint | 377 (measured) | 528 (measured) | 470 (measured) |
| femur_RR_joint | 579 (measured) | 942 (measured) | 935 (measured) |
| tibla_RR_joint | 150 (measured) | 549 (measured) | 216 (measured) |
| joint1 | 20 (measured) | 980 (measured) | 500 (measured) |
| joint2 | 15 (measured) | 923 (measured) | 896 (measured) |
| joint3 | 49 (measured) | 951 (measured) | 62 (measured) |
| joint4 | 83 (measured) | 966 (measured) | 167 (measured) |
| joint5 | 50 (measured) | 941 (measured) | 500 (measured) |
| r_joint | 380 (measured) | 799 (measured) | does not apply |
<!-- END GENERATED -->

</details>

**Next:** back to [stage 9](commissioning.md#9-calibrate-the-motion-sensor) of the first power-on.

## Open questions

The real ends of travel are the largest gap, above all at the legs. Whoever has a robot on a stand can measure them by hand.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How far a joint may go:** robot on a stand, the servos of one leg released and the leg held by hand: turn each joint by hand until parts touch, and read the position at both ends. The counts reached so far are in the table; no leg joint was held back there. For the arm, with a second person holding it, do the same for every joint, because there the servos' stored limits ended most movements. Look what it meets when it is leaned back with the elbow folded, at about 920 counts of servo 20, and why servos 22 and 23 stopped at 966 and 941, short of their limits of 980 and 950.
- TODO(robot-on): **A posture in which the robot can be switched off:** reach it with the maker's programs on a soft surface, two people supporting body and arm, and measure the gap between the folded arm and the top plate.
- TODO(robot-on): **Check your copy:** robot on a stand in its standing pose, feet in the air: photograph it straight on from the front and from both sides, with a ruler, so that the angles of the six legs can be compared.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>27 places cited</summary>

  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/kinematics/kinematics/config.py SERVOS
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RR_joint
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint1
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint2
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint3
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint4
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint5
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_joint

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 44
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): section 2

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
