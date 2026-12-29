<!--
title: "First movements: directions, travel and a program"
description: "What each joint must do when it first moves -- direction and standing count of every servo, how far a joint may go, and a program that moves one joint and reads the state of all 24 servos."
part: rebuild
status: draft
order: 3
group: Start here
-->
# First movements: directions, travel and a program

The first movements of a rebuilt robot are made joint by joint, so that a servo that sits the wrong way round shows itself before all 24 move at once. This page gives what you need beside you for that: which way each joint must turn, at which count it stands in the start pose, how far it may go, and a program that moves a single joint slowly. It belongs to [stage 8](commissioning.md#8-join-everything-with-the-programs-off) of the first power-on. Remember that a wrong direction is a mounting fault: turn the servo, never a sign in the software.

The directions are the maker's, the standing counts were commanded on the examined robot, and the ends of travel come from the maker's stored motions. The program ran against a simulated board, not against a robot.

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

How this is known: the directions from [chapter 2 of the manual](../overview/references.md#maker-manual-chapter-2) page 44; the standing counts were commanded on the examined robot.

## How far a joint may go

The free travel has not been measured. The maker's own stored motions, which its robots play without touching themselves, stay within these counts, so keep to them until you know your robot:

| Joint | Lowest and highest count in the maker's motions |
|---|---|
| hips | 235 to 795 |
| upper legs, left; right | 50 to 677; 353 to 900 |
| lower legs, left; right | 138 to 817; 184 to 862 |
| 19, 20 | 180 to 820; 150 to 810 |
| 21, 22 | 15 to 500; 130 to 500 |
| 23, 24 | 498 to 501; 460 to 700 |

These are the ends of single joints in different motions. Two joints at their ends together can still meet, legs beside each other above all. The 15 lies below the limit of 50 stored in servo 21, so that servo stops at 50.

**The order counts in the arm.** From count 500, where the arm points straight up, send servo 20 to its standing count before 21 and 22. Then the gripper stays at the height of its standing pose or above, 0.18 m over the body's zero height. If 20 goes last, the gripper comes down to 0.08 m, about 0.16 m ahead of the body's middle and close over the front of the robot.

How this is known: the ends of travel were read from the stored motion files on the robot, without the motion `wave_and_grip`, which is made for another robot. The heights in the arm were worked out from the joint tree of the robot model for the frame between the jaws; the zero height is that of the frame `base_link`.

## A program that moves one joint

This program does the three jobs of stage 8: it reads the state of all servos, moves one joint, or takes the standing pose joint by joint. Save it as `joints.py` beside [`set_up_servo.py`](servo-setup.md#a-program-that-does-it), whose packets it uses. Run it where that program runs, in a shell in the container, with the robot's programs and the service `button_scan` stopped (not tried on the robot).

**The robot moves.** Keep it on the stand, feet free, arm supported, hands clear. Never use this program on a robot that stands on the floor, because it moves one leg joint after the other and would tip it over. The program refuses counts outside the table above. It leaves servos 21, 22 and 23 a little more room, because their test goes to 520. To stop a move, switch the robot off with a hand under the arm. Ctrl-C ends only the program, not the move that is on its way.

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

**Next:** back to [stage 9](commissioning.md#9-calibrate-the-motion-sensor) of the first power-on.

## Open questions

The real ends of travel are the largest gap. Whoever has a robot on a stand can measure them by hand.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How far a joint may go:** robot on a stand, the servos of one leg released and the leg held by hand: turn each joint by hand until parts touch, and read the position at both ends; the same for the arm with a second person holding it.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/kinematics/kinematics/config.py SERVOS
  - src/simulations/rospider_description/meshes/body/base_link.STL
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 44
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): section 2

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
