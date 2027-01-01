# Walking with the same sign at all six hips, 2026-12-31

A walking program that is not the maker's moved the robot. It used the joint of each servo ID, the signs and the center count 500 as this spec gives them, with -1 for servo 12 as at the other five hips.

- `ordered-and-by-lidar.csv`: six walks, how far the robot was told to go and how far it went by its lidar.
- `hips-while-walking-ahead.csv`: what the hip servos and upper leg servos reported during 4 seconds of the first walk ahead.

State of the robot: walking on tiles, on its battery (11.6 to 12.2 V). Another system than the maker's ran on the computer, and that other program held the serial port of the control board.

What it shows: in the 4 seconds of `hips-while-walking-ahead.csv`, while the foot was down, servo 12 counted up by about 70 counts a second, like servos 6 and 18 (about 73 and 65), and servos 5, 11 and 17
counted down by about 55 to 80. While the foot was raised all six went the other way. The foot counts as raised here when the upper leg is in the upper half of its movement. The rates are the sum of the
changes between neighboring rows in both of which the foot counts as down, divided by the time between those rows. Over the whole walk the robot went 0.74 m ahead. So with rising counts the right middle leg goes to the rear. With the opposite sign its foot would have pushed against the other five in every step.

How the way was worked out: each scan of the lidar was laid over those before it. This is good to about 2 cm and 1 degree. The positions come from the program's own recording.

What it does not show: nobody watched the right middle leg for this purpose, so the sign remains inferred. The maker's programs were not running, so nothing here tests the angle that they
report for this joint. An error of the center by one tooth of the horn, 14.4 degrees, would most likely have been seen by eye; a smaller one would not. One robot.

Cleaned as CONTRIBUTING.md says.
