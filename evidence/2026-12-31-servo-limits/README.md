# Servos at and beyond the limits stored in them, 2026-12-31

The computer ran another system than the maker's, started from a second card, and another program than the maker's held the control board's serial port. The robot was on its battery.

- `ordered-past-the-limits.csv`: the arm's servos 21 to 24 ordered past both of their stored limits. The robot lay, the arm stood upright, and the jaws were empty. One joint moved at a time, in steps of about 10 counts
  and 0.2 seconds; each end was tried once. Only the last ten orders before the turning point are in the table. Worked out from the packets sent to and received from the board.
- `limp-joints.txt`: joints found lying outside the range while all servos were released: servo 3 below count 0 (121.2 and 121.4 degrees, counts -5 and -6) and servo 21 below its
  limit of 50 (-114.5 and -119.0 degrees, counts 23 and 4). A person had moved the joints by hand before the last reading.
- `held-beyond-the-limit.csv`: servo 21 lying limp at count 4, ordered to hold exactly there. It turned to count 45 and, the second time, to 48, close to its limit of 50, while the order was still 4.
  The order was a position command with a move time of at most 100 ms. The program itself cut no order at the servo's limits, so the servo did it.

How counts and angles belong together: one count is 0.24 degrees, and 500 is angle zero. The angle of servo 21 rises with the count; that of servo 3 falls.

What the files do not show: servos 1 to 20, which are of other models (inferred), why servos 22 and 23 stopped 14 and 9 to 10 counts before their upper limits, and how fast
a joint beyond its limit turns when it is given a longer time.

Do not repeat the trial on the gripper: 799 counts lies past the 700 at which its gear teeth can part.

One robot. Cleaned as CONTRIBUTING.md says.
