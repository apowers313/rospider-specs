# The motion sensor while the robot tilts and turns by its own legs, 2026-12-31

The robot ran on its battery. The computer ran another system than the maker's, started from a second card, and another program than the maker's held the
control board's serial port, ordered the movements and wrote down the sensor's packets. One robot.

`tilts.csv` holds 14 seconds in which the robot stood on carpet and tilted its body: nose up, then nose down, then also onto its right side. The directions are those of the
ordered poses. They also show in the ordered angles of the knees: front knees raised for nose down, right knees raised for right side down. No tool measured the tilt. Worked out from the file:

| Change | Ordered | By the acceleration | By the turning rate, added up |
|---|---|---|---|
| level to nose up | 6.6 degrees | 6.0 degrees, y grows | 5.7 degrees, x positive |
| level to nose down | 6.8 degrees | 6.6 degrees, y falls | 6.2 degrees, x negative |
| right side down | 7.9 degrees | 7.5 degrees, x falls | 7.5 degrees, y positive |

The acceleration was averaged over the pieces in which the body held still, and the offset of the turning rate was taken from the 9 seconds before the first tilt, of which the file holds the last two.

`turns.csv` holds the turn about z, by the motion sensor and by the lidar, in 22 pieces recorded from 00:04 to 00:06 and from 16:30 to 17:08 UTC: 21 walks and one piece with the feet in the air,
in which the legs walked and the body stayed in place. The faster turns recorded between 00:10 and 00:19 UTC, up to 45 degrees per second, were not compared with the lidar. The lidar's turn comes from matching each of its scans to the one before. It is right to about 1 degree in a
short walk. The four of them that turned by more than 60 degrees: 77.5 by the lidar and 77.6 by the sensor, -194.8 and -192.1, 69.7 and 69.2, -91.4 and -91.3.

What it does not show: turns or tilts measured with a tool, the scale of x and y beyond these small tilts, and how well the two agree in turns faster than 24 degrees per second.

Cleaned as CONTRIBUTING.md says.
