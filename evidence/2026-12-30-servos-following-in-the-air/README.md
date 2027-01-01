# How the servos follow their commands with the feet in the air, 2026-12-30

The examined robot rested with its body on a box, its feet in the air, and ran on its battery (10.9 to 12.4 V). The computer had been started from a
second card with another system than the maker's, and another program than the maker's held the control board's serial port. So these readings say
how servos and control board behave, not how long the maker's programs take. Times are UTC.

Straight output of test programs:

- `first-movement.txt`: single moves, the gripper first, then 20 other joints one at a time: how soon a position read had changed by 2 counts, and how
  far from its target each joint ended. Three upper leg joints were left out because they stood outside the limits that the test program allows.
  The two result lines for the gripper, in square brackets, are in other words than the program's; their numbers are unchanged.
- `servo-19-beside-its-target.txt`: temperature and position of servo 19 while it held at its target, held a few counts beside it, and after it was let go.
- `servo-voltages-beside-the-board.csv`: the supply voltage by all 24 servos and by the control board at four moments; put into a table from the output of two programs.
- `rested-temperatures.csv`: the temperatures of all 24 servos at four moments after a rest; from the same output, the last one from a recording.
- `walking-delay-as-a-program-sees-it.txt`: how late the newest position known to the program lags behind its targets. It includes the age of the reading.

Tables worked out from what the program wrote down 30 times a second: for each servo the target last sent, the last position read, and the time of that
reading. Each joint was read about 6 to 12 times a second. Every reading is used once. How each value was worked out stands at the top of its table.
The two minutes in which [the board moved the legs by itself](../2026-12-30-button-k2/README.md) are left out.

- `standing-still.csv`: how far each leg servo rests from its target.
- `walking-delay.csv`: how late each leg servo follows while the legs step in the air.
- `largest-distance-in-motion.csv`: how far the leg servos are from their targets in motion when 0.1 s of delay is taken out.
- `past-the-last-target.csv`: how far a joint runs on when its stream of targets stops.
- `elbow-at-rest.csv`: how far servo 21, in the arm, rests from its target, and from where it had come.
- `fastest-turn.csv` and `keeping-up-with-fast-targets.csv`: how fast the leg servos turned, and how close they stayed to fast targets.
- `servo-voltages-standing-and-stepping.csv`: each servo's supply voltage against the board's, let go, standing and stepping in the air. Few readings while stepping.

What they do not show: the body rested on the housings of the hip servos, with sticky pads under two of them, so friction, delay and warming of those joints may
differ from normal. All positions are the servos' own readings; play in the gears does not show. No voltmeter was used. The room's temperature was not noted. One robot.

Cleaned as CONTRIBUTING.md says.
