# How often and how evenly the motion sensor's packets come, 2026-12-30 and 2026-12-31

The control board sends one packet (function 0x07) for each reading of its motion sensor. Here they are counted in recordings of the serial line.
The robot ran on its battery. The computer ran another system than the maker's, started from a second card, and another program than
the maker's held the serial port and wrote down every packet with the time at which it had read it. One robot.

- `packets.csv`: nine recordings between 20:18 and 20:37 UTC on 2026-12-30, 24 to 370 seconds long, with the body on a box and the feet in the air. In most of
  them the same program also asked servos for values or moved single joints. The rate is the number of packets less one, divided by the time from the first to the last.
  The first second after each opening of the port is left out, because packets that had waited in the computer come all at once then.
- `offset-by-minute.csv`: what the same packets held, as averages of up to one minute, from 1 to 19 minutes after the start of the computer.
- `pauses-by-activity.csv`: 371748 times from one packet to the next, from the recordings of 2026-12-30, 20:41 UTC, to 2026-12-31, 17:11 UTC, sorted by what the robot did.
  It rested on a box, stood and walked on tiles and on carpet, and lay with released servos.

All times are those of arrival at the computer, after the USB cable, not those at which the sensor measured. In `packets.csv` 29 times are above 15 ms, the longest 39.8 ms.
Each of these is followed by one or more packets that come at once or much sooner than usual, so there the reading program was late and not the board. The program behind `pauses-by-activity.csv` was
quicker, and its longest time is 14.5 ms.

What it does not show: how the packets come on USB power alone, whether the rate changes with the temperature, and what the maker's board driver receives.
The time between start and first reading in `offset-by-minute.csv` is counted from the computer's start. That the control board was cold then was not checked, and its temperature was not recorded.

Cleaned as CONTRIBUTING.md says.
