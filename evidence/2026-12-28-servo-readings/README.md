# What all 24 servos reported after a walk, 2026-12-28

`servos.txt` holds position, ID, stored offset, temperature, supply voltage and holding state of the 24 servos. The robot stood on the floor after a walk,
on its battery. The maker's system ran, but the robot's programs had been stopped, and a script asked the servos through the control board.

The command that printed the lines left out the stored limits; they are in `data/hardware/servos.yaml`.

What it is good for: the offsets can be compared with those read two days later, in
[after-power-on.txt](../2026-12-30-servo-holding/after-power-on.txt). All 24 are the same.

Cleaned as CONTRIBUTING.md says.
