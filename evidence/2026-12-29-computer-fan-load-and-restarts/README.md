# The computer's fan, full load, card slot and restarts, 2026-12-29

Readings of the computer alone, all from one day. In all of them the computer ran from a wall supply of its own, the robot's power switch was off,
so the servos had no supply, and the robot did not move. Whether it lay or stood on a stand was not noted, nor was the temperature of the room. One robot.

Two systems were used, and each file names its own in its first lines. "The maker's system" is the one on the maker's memory card. "Another system than
the maker's" is a newer Linux, 7.2.11, on a memory card in a USB reader; the maker's card stayed in the computer's own slot.

| File | System | What it holds |
|---|---|---|
| `fan-speed.txt` | another | the speed of the fan at three settings; the processor's temperature after four equal runs, two with the fan at 64 and two with it at 0 |
| `load.txt` | another | temperature, power, voltage, alarms and fan speed, line by line, while processor, graphics processor and depth camera were busy |
| `card-read-speed.txt` | another | how fast the maker's card was read in the computer's own slot |
| `temperatures-after-20-hours.txt` | the maker's | the temperatures after 20 hours of the maker's programs |
| `card-slot.txt` | the maker's | the card slot's detect pin and supplies, and the switched supplies, as the running device tree names them |
| `reset-causes.txt` | the maker's | what the kernel prints about the cause of the last restart, after five restarts of different kinds |
| `kept-kernel-messages.txt` | the maker's | what was left of the previous kernel's messages after a restart |

What they do not show:

- **Fan:** nobody looked at it. Its make, its plug and its number of wires stay unknown. The turns a minute assume two pulses a turn, which is usual but was not
  checked. The maker's own way to set it (`target_pwm`) was not used. The two runs with the fan at 0 came last, so a part of their higher temperature may be heat left from the runs before.
- **Load:** the first load lasted 1182 seconds, nearly 20 minutes; a line that says "min" there stands for about 70 seconds. The clock limits and the handling of the alarms belong to the other system. The maker's kernel was not put under this load. The
  highest power and the lowest voltage need not have come at the same moment.
- **Card:** only reading was measured, and not under the maker's kernel. The built-in storage was not measured.
- **Temperatures after 20 hours:** they were read right after about 20 seconds with all four cores busy, so at rest they are at most this high.
- **Restarts:** in both cases of `PMIC_WATCHDOG_POR` given here, and in that of `TEGRA_WATCHDOG`, what hung was another kernel to which the maker's kernel had just handed over. A hang of the maker's own
  system was not seen. What was left in `/sys/fs/pstore` after a cut of the supply was not looked at.

The times by the clock were kept in `reset-causes.txt` because the time until the restart follows from them: the time of the later reading, less the seconds since the kernel started,
less the time at which the change to the other kernel was ordered. That gives 95 seconds for the first case and 146 seconds for the second.

Cleaned as CONTRIBUTING.md says.
