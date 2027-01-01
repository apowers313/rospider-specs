# The robot on its battery: the battery's voltage and the computer's 5 V, 2026-12-30 and 2026-12-31

All readings were taken under another system than the maker's, started from a second memory card, and another program than the maker's held the control board's serial port and made the robot walk. All times are UTC. One robot.

- `battery-readings.txt`: the battery's voltage before and after a charge, and at the start and the end of two sessions of about an hour. The robot lay with its servos limp, except in the reading marked "standing".
- `battery-while-walking.csv`: the battery's voltage by what the robot did.
- `computer-input.csv`: the computer's 5 V input while the control board fed it, second by second for 31 minutes of the first session.
- `alarm-counts.txt`: lines with `OC ALARM` in the kernel log, on a wall supply before the first session and on the battery in it.

**The charge.** The robot was switched off after the reading of 20:57 on 2026-12-30. Its owner reported at 21:04 that the battery was charging and at 23:22 that it was charged. So the charge took at most 2 hours 18 minutes. When
it began to the minute, and when the charger's light turned green, was not noted. The robot was switched on about half an hour after the second message.

**The two sessions.** In both the computer ran all the time. The robot lay limp most of the time, stood, moved its arm and walked for some minutes: in the first on a box with its feet in the air and then on polished stone tiles, in the second
on a box, then on a floor whose covering was not noted ("floor" in the table), and then on carpet. That the battery was full at the start of the second session is not recorded.

**How the table of the walks was worked out.** The recordings hold the last battery reading of the control board about 30 times a second, beside the state of the robot. Entries in a row with the same state and the same walking command make one row;
rows under 2 seconds are left out. "walking" means that a walking command other than zero was being carried out. "limp" means that the servos had no holding force. The board sends a new value about once a second and smooths it, so
short dips do not show, and the first value of a row still belongs to the state before. The speeds are those ordered, not measured. Over all readings while walking, from the same recordings:

| Test | Walking | Median | Lowest |
|---|---|---|---|
| tiles, 2026-12-31 00:04 to 00:06 | 80 s | 11.743 V | 11.634 V |
| tiles, 00:16 to 00:19 | 72 s | 11.595 V | 11.523 V |
| carpet, 16:53 to 16:55 | 59 s | 11.657 V | 11.586 V |

In the pauses on carpet, standing for 67 s, the median was 11.759 V and the lowest 11.613 V. Two readings are not in the table because their state lasted less than 2 s: 12.000 V, lying limp just before the test on carpet, and 11.435 V, the lowest
of a later walk on carpet (17:07:29).

**What the robot did while the computer's input was read.** It lay limp from 23:52:01 to 23:57:44. It stood and walked on the box from 23:57:49 to 23:59:39. Limp again from 23:59:45 to 00:04:08, it was carried to the tiles. There it stood and
walked from 00:04:13 to 00:06:01, stood and moved its arm from 00:08:00 to 00:11:08, and stood and walked from 00:15:59 to 00:16:13 and from 00:16:40 to 00:19:21. Depth camera and lidar ran for part of the time. The lowest value, at 00:01:58, fell into seconds in which the
depth camera stopped sending (first error at 00:01:54) and was started again (00:02:03). Whether the one caused the other is not known. The kernel log that was saved from this start to 00:22:59 holds no line with `OC ALARM`. The computer's clock was set forward by about six minutes just after the start, so two seconds of `computer-input.csv` from before are left out.

What it does not show: no value was compared with a meter. The computer's voltage was read inside its module, behind cable, plugs and carrier board, not at the control board's socket. The graphics processor was not under load. Neither session emptied the battery.

Cleaned as CONTRIBUTING.md says.
