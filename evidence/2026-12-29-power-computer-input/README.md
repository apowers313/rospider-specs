# What the computer draws from a wall supply, 2026-12-29

Readings of the power monitor inside the computer's module, which measures the module's 5 V input, and counts of the over-current alarms in the kernel log.

- `maker-system.txt`: under the maker's system (kernel 4.9), with the names that the system gives to the three inputs of the monitor. Only the first input was read.
- `another-system.txt`: under another system than the maker's (kernel 7.2), started from a second memory card, at rest and with processor, graphics processor and depth camera busy.
- `file-rights.txt`: who may read the files of the power monitor under the maker's system.

State of the robot: the computer ran from a wall supply, which its owner called USB-C power. Make and rating of the supply, and the cable, are not recorded. The main switch was off, so the servos had no supply; the control
board hung on its data cable. The robot did not move.

How the lines beginning with `fit` were worked out: a straight line through all single readings of that series (140 under the maker's system, 110 under the other), voltage over current. "open" is the voltage at no current, and the
resistance is that of supply, cable and board together. So it belongs to this supply and cable and not to the robot. On the next day, with a wall supply again, 4.58 V was read at 0.75 A
([reading](../2026-12-30-power-on-battery/alarm-counts.txt)), far below this line.

How the counts by clock were made: the highest clock of the graphics processor was set, then a test program multiplied and added 32-bit numbers on it for 8 seconds at 20:02 and for 10 seconds at 20:29, while an endless loop ran on each of the four
processor cores where the line says so. "operations" counts every multiplication and every addition. A pass has wrong answers if its results differ from those of the first pass; at 20:29 this was not kept. "interrupts" is the kernel's own count of the alarm; "alarms" is
the number of lines in the log, which can hold only the latest. The clock written as 460 MHz is 460.8 MHz.
The highest clock was set as administrator, by writing the number in Hz to `/sys/class/devfreq/57000000.gpu/max_freq`: 921600000, 768000000, 614400000 and 76800000 at 20:02, and 768000000, 691200000, 614400000, 460800000 and
76800000 at 20:29. After a start of that system the file did not exist until a program had used the graphics processor (seen at 20:50 the same day).

What it does not show: nothing was compared with a meter, and the sensor sees only the module, not what the carrier board gives to USB devices elsewhere. The load on the graphics processor was not tried under the maker's system. In the run of
20:51 to 21:15 the highest power is the product of one voltage and the current read just after it. One robot.

Cleaned as CONTRIBUTING.md says.
