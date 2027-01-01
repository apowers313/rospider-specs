# The bytes of the lidar as it sends them, 2026-12-30

The bytes of the lidar were read straight from the computer's serial port `/dev/ttyTHS1` at 230400 bit/s, first for 3 seconds and about a minute later for 10.
The robot was at rest. The computer ran on a wall supply of its own, and the data cable to the control board was plugged in. The robot's main switch was off: its owner had said so
the evening before, and it was to stay off; it was not looked at again at that minute. Another system than the maker's ran on the computer. It had no program for the lidar,
so no driver and no filter touched these bytes. How legs and arm lay was not written down.
Just before the first reading the computer had been restarted by software, with its supply on, so the lidar may have been turning all along.

- `first-listening.txt`: both programs with their output: the number of bytes, one whole packet in hexadecimal, and the counters of the serial port.
  `fe` counts bytes with a wrong stop bit, `brk` counts breaks on the line, both since that restart of the computer.
- `counts.csv`: what the 10 seconds hold. A packet was counted if it began with `54 2C` and its last byte was the CRC-8 (polynomial 0x4D, start value 0) of the 46 before it.
  Packets and readings in a second come from the time stamps in the packets, so from the lidar's own clock. A turn is counted from one passing of angle 0 to the next.
- `near-readings-by-direction.csv`: how many readings lay in which range of distance, for each 10 degrees, **clockwise** from ahead. The angles between the first and the last
  of a packet were spread evenly. Everything from 230 mm on is in one column, because those readings show the room.
- `far-readings.csv`: the readings of more than 12 m, by direction in steps of 1 degree, **clockwise** from ahead, with their strengths, and beside them what else the same directions gave. Directions without such a reading
  are left out, except some neighbors. The last row is the whole circle.
- `scatter-at-rest.csv`: the circle was cut into 500 directions. For each one that held a distance in at least 80 of the 99 turns, the standard deviation of its distances was worked out.
  A row gives the middle one of the directions whose middle distance lies in the range, and the quartiles. Farther than 8 m there were only five directions, which were left out.

What it does not show: whether a distance is right, because nothing was measured with a tape; whether the readings of more than 12 m are true; what the lidar does when it first gets power; and the lidar's supply, because no meter
was used. The scatter is an upper limit, because a direction moves by up to one step from turn to turn and so adds the slope of the surface. One robot, one place.
The recording itself is not published, because it shows a home.

Cleaned as CONTRIBUTING.md says.
