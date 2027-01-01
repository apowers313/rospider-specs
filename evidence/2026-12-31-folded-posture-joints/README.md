# Lying folded on the belly with all servos released, 2026-12-31

The robot was brought from standing onto its belly many times, legs drawn in, and then all servos were told to let go. These files show where the joints stood before and after.

- `positions-after-release.csv`: 17 times, the last position ordered and the position reported 2 to 6 seconds after the release. From the fifth time on the arm was folded back as well.
- `way-down.csv`: one of these times from the standing pose to the release, 5 rows a second, for both front legs and the arm.
- `positions-after-restart.txt`: the positions, in degrees, after the last of these times, once the main switch had been turned off and on again.
- `arm-while-walking.csv`: the folded arm while the robot stood and walked.
- `positions-in-use.csv`: the lowest and the highest position of every servo in all these sittings.

State of the robot: on its battery (11.5 to 12.2 V), without a microphone array on the top plate, jaws empty. Of the 17 times, 1 to 4 were on tiles, 5 to 10 on a
box and 11 to 17 on a carpet. Another system than the maker's ran on the computer, and another program than the maker's held the serial port of the control board.

How the tables were worked out: that program recorded 30 times a second the position it ordered and the position each servo reported. It calculates in angles; the tables hold them turned back
into counts and rounded, 0.24 degrees a count. In `positions-after-restart.txt` the names begin with the leg (`lf` left front, `lm` left middle, `lr` left rear, `rf`, `rm`, `rr` on the
right); the joints of the arm are named by the ID of their servo, `servo_19` to `servo_23`, and the gripper is `servo_24`. Degrees count from 500. Plus means more counts at the arm, a raised upper leg, a foot turned outward at the knee, and a hip turned counterclockwise as seen from above.

What it does not show: that the posture can be reached with the maker's programs; how much room was left between the folded arm and the top plate, which nobody measured; and the ends of any joint's
travel. In the first four times servo 21 rested about 30 counts below its order; why is not known. One robot.

Cleaned as CONTRIBUTING.md says.
