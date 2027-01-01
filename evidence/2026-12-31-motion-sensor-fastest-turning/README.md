# The fastest turns that the motion sensor reported, 2026-12-30 and 2026-12-31

The question was how close the robot comes to the sensor's limit of 64 degrees per second. The robot ran on its battery. The computer ran another
system than the maker's, started from a second card, and another program than the maker's held the control board's serial port, walked the robot with a
gait of its own and wrote down every packet of the sensor. That gives 371813 packets, about 54 minutes at 113.9 a second. One robot.

- `largest.csv`: the largest value about each axis, sorted by what the robot did. Most of the packets come from a robot that lay or stood still, with its body on a box, on tiles or on
  carpet. It walked on tiles and on carpet; the three largest values of its own movement were read there.
- `packets-at-the-peaks.csv`: the packets around the six largest values, to show that each is a smooth rise and fall over several packets and not a single wrong packet.

How the rows were told apart: by what the program had ordered and by whether the servos held. Two rows were cut out by time, because there the turning did not come from the legs:

- From 00:16:49.6 to 00:17:00.5 UTC on 2026-12-31 a person picked the standing robot up and moved it (reported by its owner).
- From 00:18:49.15 to 00:18:50.3 UTC the robot turned and rocked although the ordered angles of its legs had not changed since the end of a turn, and no
  leg servo reported a move of more than 1.5 degrees from one reading to the next. So something outside moved it, or it slipped. What it was is not recorded.

What it does not show: that the sensor cuts off at 64 degrees per second, because no value came there; how fast the robot turns with the maker's gaits; falls and
knocks; and the true rates, because the offset at rest was not taken out.

Cleaned as CONTRIBUTING.md says.
