# The legs moved after button K2 was held, 2026-12-30

`leg-angles.csv` holds the angles of the 18 leg joints from 1 second before to 13 seconds after a long press of button `K2` on the
control board. The robot rested on a box with its feet in the air, on its battery, with all servos holding. Not the maker's programs but another
program held the serial port. It wrote down, 30 times a second, the angle it had last sent to each servo and the angle the servo reported.

What it shows: at 0.6 seconds joints had moved by up to 11.6 degrees, while none of the angles sent had changed. From about 1.4 seconds on that program sent
new angles, but only to hold a joint where it had just been found; so later rows show both. The bytes on the cable were not recorded.

One robot, one press. The person at the robot pressed for about 2 seconds, heard a beep, and saw the legs move as in walking, pause, and move again.

Cleaned as CONTRIBUTING.md says.
