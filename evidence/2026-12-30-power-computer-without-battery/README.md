# The computer alone under power, with depth camera and lidar at work, 2026-12-30 and 2026-12-31

All readings were taken under another system than the maker's, started from a second memory card. Its own programs read the depth camera and the lidar. All times are UTC. One robot.

- `camera-and-lidar.txt`: how many pictures and scans arrived in each minute of an hour.
- `single-power-readings.txt`: three single moments of the computer's 5 V input, on the next day.

State of the robot: the computer ran from a wall supply of its own, the main switch was off, and the battery fed nothing. The data cable between computer and control board was plugged in, but the control board did not answer that system's program.
The robot did not move. That the switch was off is the word of the robot's owner from the evening before and from that morning; it fits that the control board still did not answer ten minutes before the hour began. Make and rating of the supply, and the cable,
are not recorded.

**The hour.** "color" counts pairs of one color and one depth picture, "scan" turns of the lidar. During the hour a further result was worked out from each picture on the graphics processor; it comes from no part of the robot, and its counts are left out.
A number was missing if the running numbers of two pictures or scans in a row were more than one apart.

**The single readings.** In the first one nobody used the robot; the programs of that system ran. Before the other two the camera's pictures had been recorded for about a minute, and they were being sent over the network. The power there is the
product of voltage and current of the same moment, so the current was 0.90 A and 0.77 A.

What it does not show: nothing was compared with a meter. What camera and lidar draw was not measured, because the sensor sees only the computer's module. How the maker's programs behave in this state is in
[the reading of 2026-12-29](../2026-12-29-computer-and-container/README.md).

Cleaned as CONTRIBUTING.md says.
