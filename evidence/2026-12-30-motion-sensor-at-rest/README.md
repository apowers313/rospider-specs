# What the motion sensor reads while the robot does not move, 2026-12-30 and 2026-12-31

The readings are from four starts of the computer, all on the battery. The computer ran another system than the maker's, started from
a second card, and another program than the maker's held the control board's serial port. One robot.

- `after-two-starts.txt`: battery voltage and motion sensor within a minute of two starts on 2026-12-30; the first of them, at 18:00 UTC, is not among the three starts of the other two files. It shows that the sensor sent again after its silence on USB power on 2026-12-29.
  Turned back to the axes of the sensor and divided by 9.80665, the accelerations are -0.036, 0.026, 1.005 g and -0.004, 0.047, 1.003 g, which is 2.5 and 2.7 degrees from upright.
- `rest-10-seconds.csv`: 161 averages of 10 seconds in which the robot did not move, each with the time since the start of the computer. The three starts were on 2026-12-30 at 20:17 and 23:51 UTC and on 2026-12-31 at 16:17 UTC.
- `heading-at-rest.csv`: 17 rests of 51 to 60 seconds. For each the average of its first 100 packets is taken as the offset of the turning rate about z, as the maker's `/imu_calib` does
  with the first 100 messages that it receives, and the rest of the turning rate is added up.

What it does not show: the temperature of the board, which was not recorded; how level the box and the floors were; and what the maker's filter makes of the readings, because the topic `/imu` did not exist then. The maker's board driver passes on
fewer than half of the packets, so its 100 messages cover a longer time than the 100 packets here. No rest was longer than one minute.

Cleaned as CONTRIBUTING.md says.
