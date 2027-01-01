# What the control board answered after button K2 was held, 2026-12-30

The same episode as in [button K2](../2026-12-30-button-k2/README.md), seen from the serial port: what the board still answered while the legs moved by themselves. The robot rested on a box with
its feet in the air, on its battery, with all servos holding. Another system than the maker's ran on the computer, and another program than the maker's held the serial port. It asked the servos
for about 300 positions a second and sent targets 30 times a second.

`button-events.txt` tells when that program acted on the two presses of a button: its own records, put into words, with their times. For `K2` it acted on one packet only, by its source code: function 0x06 with the payload `02 02`, which is button 2
and the event "held". So the board sent that packet (inferred; the bytes were not recorded). For `K1` it acted on any report of button 1, so this press shows only that a report came. `K1` was pressed once and briefly,
and nothing moved; that program used it as its stop button.

The person at the robot heard a beep when `K2` was held. By its source code that program ordered a tone of 2 seconds when it acted on `K2`. The order itself was not looked up in the recording, so the beep does not show whether the board also made a sound of its own.

`board-answers.csv` has one row for each 0.1 seconds, from 2 seconds before to 13 seconds after the program acted on `K2`:

- `questions_without_value`: how far the program's count of failed readings went up. It counts a servo that the board reported as silent and an answer that did not come in time alike.
- `new_positions`: how many positions with a new time stamp came in.
- `motion_reports`: how many reports of the motion sensor came in.
- `largest_turning_rate_deg_s`: the largest turning rate of the body in that time, after the mean of the 40 seconds before was taken off. It shows when the robot shook.

What it shows: in the 40 seconds before, no question stayed without a value. From 0.2 to 7.4 seconds 386 did, about 54 a second, and only about 19 new positions a second came in place of 299. From 7.4 seconds on answers came at the
normal rate again. The reports of the motion sensor went on at 114 a second all the time. The body shook from about 0.3 to 7.6 seconds and was at rest again from about 7.7 seconds until the program began to lay the robot down at
12.0 seconds. So the legs moved for about 7 seconds; about 9 seconds come out only if the press itself is counted in.

Four more tables come from the same recording:

- `joint-ranges.csv`: for each joint the middle angle in the 2 seconds before, the smallest and the largest angle from 0.2 to 7.6 seconds, the number of readings in that time, and the middle angle from 8 to 11.9 seconds. Only angles with a new time stamp count. With 5 to 12 readings
  for each joint the extremes are the least that happened. The counts of the leg servos are 500 plus or minus the angle divided by 0.24 degrees.
- `turning-beat.csv`: how fast the body turned about the vertical, from the motion sensor, after the mean of the 40 seconds before was taken off. The swings a second are the two strongest peaks of a frequency analysis of that stretch.
- `battery.csv`: the board's own battery reports.
- `joints-after-k1.csv`: all joints in the 5 seconds before and the 30 seconds after the short press of `K1`. The robot held its standing pose, and the program sent the same targets all the time. No middle angle changed by more than one count of the servo.

They show that all 18 leg joints moved and that arm and gripper did not. Up to 5.1 seconds the body swung about 1.7 times a second, a beat of about 0.6 seconds. From then on it swung 3.6 times as strongly and faster. The person at the robot saw a pause between the two; the motion sensor shows none, only the change.
The legs came to rest in another stance than before. At 7.6 seconds most joints stood where that program had not sent them, so the stance is not that program's (its targets are in [leg-angles.csv](../2026-12-30-button-k2/leg-angles.csv)). For these it sent the places found as new targets only after that.

It follows that many angles in the columns "is" of [leg-angles.csv](../2026-12-30-button-k2/leg-angles.csv) between 0.2 and 7.4 seconds are older than their row: they stay the same until the servo answered again.

What it does not show: why the servos' answers were missing. The bytes on the cable and on the servo bus were not recorded. One press of each button, one robot.

Cleaned as CONTRIBUTING.md says.
