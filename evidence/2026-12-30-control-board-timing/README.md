# Packets and times of the control board, 2026-12-30

The robot lay with its body on a box, feet in the air, on its battery (11.4 to 11.7 V). The computer ran another system than the maker's, started from a second
card, with a newer Linux kernel. None of the maker's programs ran. A test script had the control board's serial port to itself, at 1000000 bit/s, and wrote down
every packet it sent and received.

| File | What it holds |
|---|---|
| `packets.txt` | The bytes of a motion, a gamepad and a battery report, of six questions to one servo with their answers, and of three questions that no servo answered |
| `times.txt` | How long answers took: 2400 questions in each of two runs, 20 questions to a servo that does not exist in each, and questions sent directly behind moves |
| `opening-the-port.txt` | The port closed and opened 100 times while all servos held: one opening, and the results |
| `missed-answers.csv` | How many questions to servos that are there brought no value |
| `three-questions-at-once.txt` | Three questions to three servos in one write: one try whole, and the results of all 40 |
| `line-faults.csv` | Packets with a wrong checksum, and the longest gap between two motion reports, in about an hour of recordings |
| `battery-and-gamepad-reports.csv` | How often the battery report and the gamepad report came, in 15 minutes of test scripts and 26 minutes of a later program |

**How the times were taken.** A time runs from just before the question is written to the port until its whole answer has been read, so it holds the way through the USB cable and
the script. The board's own reports arrived in between. The 2400 questions took 5.33 seconds in all, from the script's own time stamps, which is 53 ms for the positions of all 24
servos. For the last table of `times.txt` each move told the servos to go where they already were, in 100 ms, and the question for the position of servo 24 followed in the next write.

**How the port was opened.** Linux switches RTS and DTR on when it opens a port. Directly after that the script switched both off with one system call. At closing it left both
lines alone (the setting HUPCL was off). It waited 0.05 seconds between closing and opening. After each opening it read position and holding force of all 24 servos. The answer to
the first of these questions was there 2.7 to 4.1 ms after the opening, 2.9 ms in the middle, in all 100 cases (counted in the script's full log, which is not here). That shows that the board had not restarted. The first
report does not show it, because reports that arrive in a bunch directly after an opening can have waited since before it. An
earlier run of the same trial ended after 62 openings, because servo 20 missed a question (in `packets.txt`), not because of a reset.

**How the rates of the reports were counted.** In two recordings of 99 and 192 seconds by further scripts of the same evening the battery report came 0.95, the motion report 114.0 and the gamepad
report 20.0 times a second. These recordings are not here. Without the first second after the opening of the port, when waiting packets arrive in a bunch, the motion report comes 113.9 times a second
([counts](../2026-12-30-motion-sensor-rate/packets.csv)).

**How the distances between reports were counted.** The first eight rows of `battery-and-gamepad-reports.csv` come from the test scripts of that evening, which kept every packet. A distance runs from the arrival of one report to the
arrival of the next, and "middle" is the median. Distances across a closing of the port are left out, and that is also why the longest recording, which opens the port 163 times, shows fewer reports a second. Over all eight there are 849 distances between battery reports, 1.050 seconds in the middle; 848 of them
lie between 1.005 and 1.089 seconds. The one of 0.49 seconds stands directly after an opening, so its first report had probably waited in the computer (inferred). All 18,488 gamepad packets were the same 12 bytes, `AA 55 08 07 00 00 00 00 00 00 00 8D`.
The last row comes from the program that ran the robot on 2026-12-31, lying and standing. It kept each gamepad report decoded and with a time stamp, and each stamp was counted once; in all 31,318 every stick, the direction pad and every button were at rest.
Whether the gamepad itself was switched on was not noted in either set.

**How the misses were counted.** The first eight rows of `missed-answers.csv` count the answers in the logs of all scripts of that evening: 67,627 with a value and 2 with the status FF, without the 40
questions to servo 30. Each of the two servos answered when it was asked the next time. The other rows come from recordings of the program that later ran the robot, 26 minutes of 2026-12-30 and 2026-12-31 with the battery at
10.7 to 12.3 V. That program counted each question that brought no value, whether the board reported a silent servo or nothing came in time, so the two cannot be told apart there. Values
were counted by their time stamps, once for each new one. Two recordings are left out, those in which the legs moved after button `K2` was held
([board answers after K2](../2026-12-30-control-board-after-k2/README.md)). No packet from the board came with a wrong checksum in these recordings.

**How three questions at once were tried.** The script wrote the questions for the positions of servos 5, 3 and 1 as one piece of 21 bytes and waited for three answers, 20 times with the servos released and 20 times with them holding. The three answers were there after 5.13 to 6.17 ms,
5.8 ms in the middle of both rows of tries, and always in the order of the questions. More than three were not tried.

**How the faults of the line were counted.** The first eight rows of `line-faults.csv` come from test scripts that kept every byte: 15.5 minutes, 192,621 packets and 3,962,880 bytes. Every checksum was worked out once more. Not counted are the bytes that were read directly after the
first opening of a script, because they begin in the middle of a packet. The longest recording without closing the port lasted 3.2 minutes, because the longest one of all opens it 163 times. The last two rows come from the program that later ran the robot, standing, walking,
lying and moving the arm. It kept no bytes, but a count of wrong checksums, which stayed at 0 for 52 minutes. Three of these recordings are cut off at their end and count up to there. Gaps of the motion reports are between times of arrival at the program; a gap across a closing of the port or across the
edge of two recordings is left out. So the 40 ms may be a pause of the script and not of the board.

What it does not show: the time a question takes through the maker's ROS service; the times on the servo bus itself, where no analyzer was connected; whether moves are lost when they come faster
than the board can pass them on; what the board does when RTS is on and DTR is off. One robot.

Cleaned as CONTRIBUTING.md says.
