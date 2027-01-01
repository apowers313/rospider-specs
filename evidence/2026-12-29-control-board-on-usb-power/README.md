# The control board silent on USB power, 2026-12-29 to 2026-12-31

`readings.txt` holds what came from the control board while the robot's power switch was off and the computer ran from a wall supply of its own, so that the board had power only through its
USB data cable. Two later readings with the switch on stand at the end, for comparison. With the switch off the servos had no power from the battery.

On 2026-12-29 the computer ran the maker's system. From 2026-12-30 on it ran another system, started from a second card, and another program than the maker's held the port.
The log lines and check results of that program are left out of `readings.txt`; square brackets say in other words what they reported.

| When (UTC) | Switch | What the board sent |
|---|---|---|
| 2026-12-29 17:40 and 18:12 | off | its battery report, 3453 and 3484 mV |
| 2026-12-29 18:19 to 18:57, after the computer was restarted | off | nothing |
| 2026-12-29 19:04 to 19:07, after the computer had been without supply and the board's lights had gone out | off | nothing |
| 2026-12-30 00:56, 08:05 and 19:44; 2026-12-31 17:19 | off | nothing |
| 2026-12-30 18:00 and 2026-12-31 16:18, started with the switch on | on | everything: battery, motion sensor, all 24 servos |

The restart between 18:12 and 18:19 was not an ordinary one: another Linux kernel was started from the running system, it did not come up, and a watchdog reset the computer. Whether that matters is not known. The
USB serial chip of the board was there all the time. That the switch was off and that the lights went out is the word of the person at the robot.

How the port was listened to on 2026-12-29: once by a script that switched RTS and DTR off together after opening, and once with pySerial as the maker's library does it, with both lines off
before opening; each time with the robot's programs and the button service stopped. "reset sent" stands for RTS on with DTR off for 0.2 seconds, by the schematic the reset of the board's processor.
The line "sync in loader" is a try to start the processor's built-in loader through the same two lines; it did not answer either.

What it does not show: the cause. Nobody measured the board's voltages in this state, and the button `RST` was not pressed. A silent board is not a board without voltage. One robot.

Cleaned as CONTRIBUTING.md says.
