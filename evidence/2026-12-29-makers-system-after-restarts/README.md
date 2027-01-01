# The maker's system after restarts, 2026-12-29

Readings of the maker's system in the minutes after a start, and of what is left from before it.

- `time-to-first-login.txt`: how long the system had been up when the first login over the network succeeded, in eleven starts.
- `logs-after-a-restart.txt`: which starts the system journal lists after a restart, and lines of `/var/log/kern.log` and `/var/log/syslog` from before it.
- `programs-with-a-silent-control-board.txt`: the maker's programs, their topics and the serial port after a start at which the control board sent nothing.
- `control-board-port-after-the-stop.txt`: who holds the control board's port after the maker's stop script and a stop of `button_scan.service`.
- `names-of-the-partitions.txt`: the partition names that the system listed, and those of the built-in memory alone.

The computer had a supply of its own and the main power switch was off, so the servos had no power and nothing moved. The control board was alive over its USB cable only. The robot was set to join an existing Wi-Fi network.
A card reader with a second memory card, not part of the robot, was plugged in.

**How the computer was started.** That day other kernels were tried on it by a handover from the running one. When a trial failed, the computer was reset, mostly by a watchdog, a timer that restarts a computer that no longer answers, and the maker's system came back.
In the first two trials, at 18:12 and 19:13 UTC, nobody had switched on a watchdog, and the one in the computer's power chip did it. From 19:17 to 19:46 the tester switched on one in the processor before each handover.
Nine of the eleven starts followed such a trial. One came after the computer's supply had been pulled out and put back, and one was ordered under another system than the maker's.

**How the times are to be read.** The value is the kernel's own clock, `/proc/uptime`, at the first login that succeeded. A login was tried only every few seconds, in most starts for the first time after a pause of 35 or 40 seconds from the handover. So each value is an upper limit: the
system may have been ready earlier. The time before the kernel, in which the start-up code runs, is not in it.

What this does not show: the time from the main power switch, a start into the robot's own hotspot, how large the journal may grow, and why the control board was silent. A board that is not plugged in was not tried. Of the services only `button_scan.service` was
stopped. The list of partition names does not say on which card a name is, nor in which order they lie. The names of the second card's partitions are left out. One robot.

Cleaned as CONTRIBUTING.md says.
