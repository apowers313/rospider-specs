# How the servos hold, follow and warm under the robot's weight, 2026-12-31

The examined robot stood and walked on the floor on its battery (11.4 to 12.2 V). The computer had been started from a second card with another system
than the maker's, and another program than the maker's held the control board's serial port. Stance and gait were that program's own, so the load on
each joint, and with it the heat, can differ under the maker's programs. Two sessions, times in UTC:

- 00:04 to 00:27, "tiles": polished tiles, by the owner's report.
- 16:28 to 17:11: first on a box with the feet in the air ("air" in the tables), from 16:42 on the floor ("carpet", by the owner's report).

The tables were worked out from what the program wrote down 30 times a second: for each servo the target last sent, the last position read, the time of
that reading, and the temperature. Every position is used once. How each value was worked out stands at the top of its table.

- `standing-still.csv`: how far each leg servo rests from its target. In part of the carpet session one leg after the other was lifted.
- `body-lower-by-calculation.csv`: what these angles mean for the height of the body. Calculated, not measured with a ruler.
- `walking-delay.csv`: how late each leg servo follows while walking, and how far the upper legs stand off.
- `largest-distance-in-motion.csv`: how far the leg servos are from their targets in motion when 0.1 s of delay is taken out.
- `past-the-last-target.csv`: how far a joint runs on when its stream of targets stops.
- `stroke-the-joints-make.csv`: how much of an ordered step the leg joints make, in the air, on carpet and on tiles. Calculated from the angles read, each at the time
  of its own reading, with a delay of 92 ms and the leg lengths of the maker's robot model; the way really gone comes from matching the lidar's scans.
- `fastest-turn.csv` and `keeping-up-with-fast-targets.csv`: how fast the leg servos turned, and how close they stayed to fast targets.
- `elbow-at-rest.csv`: how far servo 21, in the arm, rests from its target, and from where it had come.
- `arm-in-five-poses.txt`: how far each joint of the arm was from its target in five poses; output of two test programs.
- `servo-voltages-standing-and-walking.csv`: each servo's supply voltage against the control board's, let go, standing and walking.
- `rested-temperatures.csv`: the temperatures of all 24 servos at two moments after a rest.
- `temperatures.csv`: all 24 servos during four stands.
- `servo-19-beside-its-target.txt`: servo 19 every 20 s while it held beside its target; printed by a program that read the recording.
- `servo-19-told-to-stay.csv`: the same servo while it was told to hold where it stood.

What they do not show: short dips of the voltage, because the board smooths its value over about a second, and no voltmeter was used; the top speed of a servo; play in the gears and bending of the metal, because all positions are the servos' own readings; a stand of ten minutes; the
temperature of the room, which was not noted. One robot.

Cleaned as CONTRIBUTING.md says.
