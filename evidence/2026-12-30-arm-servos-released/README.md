# What the folded arm does when its servos let go, 2026-12-30 and 2026-12-31

Twelve times a program released all servos while the robot lay and the arm was folded. The pose was ordered as 720, 130 and 149 counts for servos 20, 21 and 22, within 1 count the pose
that the maker's programs give the arm at the start. The camera was on the arm, the gripper empty. The robot lay on a box or on a tiled floor, on its battery (11.0 to 12.0 V). The
computer ran another system than the maker's, and another program than the maker's held the control board's serial port.

- `releases.csv`: for each release and each of the servos 19 to 23 the order, the last position with all servos holding, the last position before the servos held again or the
  recording ended, and the lowest and highest position in between. Servo 24, the gripper, is left out.
- `elbow-first-second.csv`: how servo 21, the elbow, moved in the first second.

How the tables were worked out: the recordings hold angles, written down 30 times a second. Count = 500 + angle / 0.24 degrees, rounded; it comes out whole for each of these servos.

What they show: the elbow sank by 16 to 30 counts, 3.8 to 7.2 degrees, within about 0.2 seconds of its first movement, and came to rest at 99 to 105. Servo 20 stood at most
4 counts away from where it had been held, servo 22 and the others at most 1.

What they do not show: an arm that is raised or stretched out, a power switch that is turned off, or whether the elbow came to rest on a part or is held by its own resistance.

One robot, one pose. Cleaned as CONTRIBUTING.md says.
