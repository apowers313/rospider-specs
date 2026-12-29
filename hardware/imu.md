<!--
title: IMU
description: "The inertial sensor that measures turning and acceleration -- how a reading reaches your program, which way its axes point, how far to trust it, how it is set up, and how to calibrate it."
part: hardware
status: draft
order: 16
group: Sensors
-->
# IMU

The IMU (inertial measurement unit) is the robot's motion sensor: it tells the robot how its body turns and which way is down. It is a single chip on the
[control board](control-board.md), and it measures turning rate and acceleration along three axes. The heading in the robot's
[position estimate](../api/sensor-interfaces.md#position-filter) comes from it alone.
The control board passes its readings to the computer, where three programs convert them, correct them and work out how the body is tilted.

Remember one consequence: the raw turning rate is not zero when the robot stands still. The robot measures that error anew at each start of its programs, so
keep it still then. And check that the sensor sends at all, because no program reports when it is silent.

This page rests on readings of the examined robot at rest and in three walks, and on the firmware file that the maker publishes for the control board.
The examined board probably runs another version of it (inferred;
[comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)). Nobody has yet tilted or turned the examined robot by a
known angle to test the axes and the scale.

The drawing shows the way of a reading from the chip to a program. Watch where readings are dropped, and where the offset, the error that the chip shows at rest, is taken out.

```mermaid
flowchart TB
  chip["IMU chip"] -- "counts, about 114 readings a second" --> board["Control board firmware:<br/>turns counts into g and degrees per second"]
  board -- "USB cable, one packet per reading" --> driver["Board driver /ros_robot_controller:<br/>changes the units, drops more than half of the readings"]
  driver -- "/ros_robot_controller/imu_raw<br/>36 to 45 a second, offset still in it" --> calib["/imu_calib:<br/>corrects the acceleration,<br/>takes out the offset"]
  calib -- "/imu_corrected" --> filter["/imu_filter:<br/>works out the orientation"]
  filter -- "/imu" --> programs["Your program and the position filter"]
```

## How a turn reaches your program

Suppose the robot turns left at 20 degrees per second. The chip reports the turn as a count, a whole number in which each step stands for 1/512 degree per second.
Each time the chip signals a new value, the control board's firmware, the program inside the board, reads it. The firmware turns the count into degrees per second and
sends it to the computer over the USB cable, in a packet together with the acceleration. It subtracts nothing, so the chip's offset is still in the value. On the examined robot
the offset about the vertical axis is -0.33, so the packet says about 19.7.

The board driver (`/ros_robot_controller`), the program on the computer that talks to the control board, turns this into 0.343 rad/s. It stamps the message
with the time at which it passes it on, and publishes it on the [topic](../api/ros2-basics.md) `/ros_robot_controller/imu_raw`, a named stream that any program can read.
But the driver looks for a packet only once in 20 milliseconds or more. It takes the first that came since its last look, not the newest, and the others are dropped.

The program `/imu_calib` then subtracts the offset, which it took from the average of the first 100 readings after its start. It also
corrects the acceleration with a stored file. Its output on `/imu_corrected` is 0.349 rad/s, the 20 degrees per second of the turn. Last, `/imu_filter` adds
the orientation, that is, how the body is turned and tilted, and publishes the result on `/imu`.

This has three consequences:

- **Keep the robot still for the first 40 seconds after its programs are launched** ([why so long](../rebuild/small-devices-integration.md#what-apply_calib-does)).
  `/imu_calib` takes whatever the sensor reads in its first seconds for zero, and it has no test for movement. If the robot moves, its sense of turning is wrong until the next start.
- **A reading can be older than its time stamp says,** because the stamp is the time at which the driver passed it on, not the time at which the chip took it.
- **If the chip is silent, everything after it is silent,** because each step only answers the one before.

What each step calculates is on [small devices](../rebuild/small-devices-integration.md#from-the-chip-to-imu).

How this is known: the board's part from the [maker's firmware file](../overview/references.md#maker-control-board-firmware); the board driver from the maker's code; `/imu_calib`
measured, and the source of the package `imu_calib` in the robot's container read; rates, offset and the time that the zero setting takes measured on 2026-12-28. The turn is a worked example, not a recording.

## At a glance

The chip at the start of this chain is a QMI8658, part `U3` on the control board. Its manufacturer is QST. The table says where it sits and under which frame, a named set of axes, its readings are given.

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,measures,location,frame,fitted where=page:hardware/imu.md notes=no -->
| Sensor | Measures | Location | Frame | On the examined robot |
|---|---|---|---|---|
| IMU (inertial sensor) | Acceleration and turning rate, each along three axes. | On the control board, inside the body. (Hiwonder's schematic) | imu_link (Hiwonder's code) | fitted |
<!-- END GENERATED -->

The chip exists as an A type and a C type, and the last letter of the fitted one has not been read. Use the
[QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet), because the rate speaks for the A type (inferred). About 114 readings a second were counted, and the same
setting gives 112.1 on the A type and 125 on the C type.

The chip runs from the control board's 3.3 V, the same supply as the microcontroller, the board's small processor. It answers at address 0x6A on a bus inside the control
board, so no tool on the computer can find it there. Its registers, the memory cells that hold its settings, are on
[buses and registers](buses-and-registers.md#what-the-firmware-writes-to-the-motion-sensor), and the packet that brings its readings to the computer is on
[control board serial protocol](../api/control-board-serial-protocol.md).

How this is known: the chip's name from the maker's [manual](../overview/references.md#maker-manual-chapter-1) section 1.8.2.2 and its
[schematic](../overview/references.md#maker-schematic) sheet 2, which also gives part number and supply; the address from the firmware file; the rate measured.

## Check that the sensor sends

Do this before you rely on tilt or heading, because the chip can stay silent while the rest of the board works. The robot's programs must be running, and the robot may stand still.
The command only reads. Type it in [a shell in the container](../api/ros2-basics.md#get-a-shell). The rate was measured on the examined robot; whether with this very command is not recorded.

```sh
ros2 topic hz /ros_robot_controller/imu_raw
```

You should see about 45 messages a second at rest, and 36 to 39 while the robot walks. Stop it with Ctrl+C.

If nothing comes, look at `/ros_robot_controller/battery` in the same way. If the battery messages go on, only the sensor is silent, as in
[known limits](#the-motion-sensor-sent-nothing-while-the-board-ran-from-the-usb-cable). If they are missing too, the board driver may have
[stopped receiving](../api/control-board-serial-protocol.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds).

For your own program, start from `/imu`, which holds the corrected readings and an orientation. The message and its fields are on [sensor interfaces](../api/sensor-interfaces.md#imu).

How this is known: the rates measured on 2026-12-28; the silent sensor beside a working battery report measured on 2026-12-29; that the driver can stop receiving from the maker's code.

## Mounting and axes

Once readings arrive, you need to know which way they point. **The sensor's x axis points to the robot's right, not to the front.** The drawing compares its axes with those of the
[body](../overview/conventions.md#body-axes): the two sets differ by a quarter turn, and only z is the same.

![The body from above twice: the body's x axis points to the front and y to the left; the sensor's x axis points to the right and y to the front; both z axes point up](../images/imu/sensor-axes-and-body-axes.svg)

The table gives the same directions, for a program that has to turn readings into body axes.

| Sensor axis | Direction on the robot | In body axes |
|---|---|---|
| x | right | -y |
| y | forward | x |
| z | up | z |

So a body leaning to its nose or tail shows in the sensor's y acceleration, not in its x. None of the programs between the chip and `/imu` turns the axes, so your program must do it.
The frame `imu_link`, whose name stands in every message, tells it how: the maker's robot model turns it by -90 degrees about z against the body's frame `base_link`.
A program that uses [frames](../api/sensor-interfaces.md#coordinate-frames) gets the direction right by that.

The robot model also gives the sensor a place, 4.8, 11.2, -5.7 mm from the origin of the body. Do not rely on it, because the shape drawn there was moved by hand. The true place has
not been measured.

How this is known: three of the maker's sources agree on the axes, namely the robot model, the arrows printed on the control board (photograph in the
[manual](../overview/references.md#maker-manual-chapter-1) page 32) and the drawing in the calibration lesson
([chapter 2](../overview/references.md#maker-manual-chapter-2) page 64). A [student team](../overview/references.md#cosmo0511-rospider-measurements) found the same by tilting its own
ROSpider. On the examined robot, standing level, z read +1 g, which confirms up; the other two have not been tried.

## How far to trust the numbers

With the axes clear, the next question is how good the numbers are. The raw readings of the examined robot were steady but not centered: at rest they barely changed, yet the turning rate stood several degrees per second
off zero. The table shows both, and what walking adds. "Spread" and "shaking" are standard deviations, a measure of how far single readings lie from their average.
Compare your own robot with it, but expect another offset, because the offset belongs to the single chip.

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,measured_value,unit where=page:hardware/imu.md,kind:measured notes=no -->
| Quantity | Measured | Unit |
|---|---|---|
| Offset of the turning rate, x, y, z | -5.15, 3.26, -0.33 | degrees per second |
| Spread of the turning rate at rest, x, y, z | 0.045, 0.046, 0.044 | degrees per second |
| Acceleration at rest, x, y, z | -0.011, 0.057, 1.001 | g |
| Spread of the acceleration at rest, x, y, z | 0.0002, 0.0002, 0.0002 | g |
| Smallest step, turning rate and acceleration | 1/512 degrees per second and 1/8192 g | does not apply |
| Fastest turning seen while walking, x, y, z | 22.0, 22.8, 44.9 | degrees per second |
| Shaking of the turning rate while walking, x, y, z | 0.048 to 0.051, 0.059 to 0.061, 0.081 to 0.084 | rad/s |
| Shaking of the acceleration while walking, x, y, z | 0.05 to 0.06, 0.27 to 0.29, 0.10 | m/s2 |
<!-- END GENERATED -->

The first row matters most. Somebody who adds up the raw x rate of this robot sees a turn of about 5 degrees every second while it stands still. `/imu_corrected` and
`/imu` have that offset taken out, but only as it was at the start. The chip's offset also changes with temperature, and how much it does so on the robot has not been measured.

The heading in `/imu` drifts all the same and starts at an arbitrary direction, because there is no compass in the robot to hold it. Tilt has a fixed reference, the direction
"down" from the acceleration. But the acceleration at rest holds both the chip's offset and any tilt of the robot. The two were not separated, so do not read the small x and y values
in the table as errors of the chip.

While the robot walks, the turning rate shakes about 60 to 110 times as much as at rest. So judge the chip only by readings taken at rest.

Whether the scale is right has not been tested. The data sheet's table gives a typical error of 1.5 percent for the turning rate, so a turn of 90 degrees can come out about 1.4 degrees too large or too small.

How this is known: measured on 2026-12-28, straight from the control board at rest and from the recordings of three walks; conditions and evidence are in the
[reference](#reference). The comparison of walking with rest is calculated from the table. The change with temperature and the error of the scale are from the
[QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9. That the heading drifts is inferred.

## What is fixed and what you can change

What the numbers can show at all is decided in two places: by the control board's firmware, which sets up the chip, and by the programs on the computer. You can change only
the second, because the control board has no command for the first.

**The firmware fixes range, rate and filter.** The range is the largest value that the chip can report. The firmware sets it to +-4 g and +-64 degrees per second, and
faster turning is reported as too slow. The chip also smooths its readings. By its data sheet, changes faster than about 3 Hz fade from the acceleration, and changes faster than about 15 Hz fade from the turning rate.

The firmware does this once, when the control board starts, and does not check whether it worked. So a sensor that did not start well stays silent at least until the board is restarted. The
order of the writes, the registers read for each sample and the byte order are on [control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md#motion-sensor).

**The computer's side has one file and one filter.** The file `imu_calib.yaml` corrects the acceleration, and you can [make it anew](#calibrate-the-acceleration). It is the only
setting here that belongs to one single robot. The orientation comes from the public filter in [imu_tools](../overview/references.md#ccny-imu-tools-source). Its parameter `gain` (0.1) decides how strongly the
acceleration corrects the orientation, and `use_mag` (false) tells it that there is no compass.

The table says what each setting does to a reading. The first five rows are set in the firmware, the next three are written into the board driver, and only the last is a file of its own.

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,value,unit,effect where=page:hardware/imu.md notes=no -->
| Setting | Value as shipped | Unit | Effect |
|---|---|---|---|
| Range of the acceleration | +-4 | g | Sets the largest acceleration that can be reported and how fine the steps are. |
| Range of the turning rate | +-64 | degrees per second | Sets the fastest turning that can be reported and how fine the steps are. Faster turning about any axis is reported as too slow. |
| Output rate and filter of the chip | Rate setting 6 for both sensors; low-pass filter on for both, mode 0 for acceleration and mode 3 for turning rate | does not apply | Sets how many readings the chip makes and how fast changes can be and still show in them. |
| Correction of the resting offset on the control board | none | does not apply | The board sends the readings with the chip's resting offset still in them, several degrees per second on the examined robot. A program must take it out itself, or read `/imu_corrected`. |
| Self-test bits of both sensors | on, and never switched off again | does not apply | The first readings after the control board starts, for about half a second, may not be of the robot's movement. (inferred) |
| gravity | 9.80665 | m/s2 per g | Turns the acceleration from g, as the control board sends it, into m/s2. |
| Degrees to radians | 0.0174533 | rad per degree | Turns the turning rate from degrees per second, as the control board sends it, into rad/s. |
| Covariances in the message `/ros_robot_controller/imu_raw` | 0.01 for orientation and turning rate; 0.0004 for acceleration x and y, 0.004 for z | rad2, (rad/s)2 and (m/s2)2 | Tells later programs how far to trust the readings. The numbers are written into the program, not measured. The message also states one for the orientation, which it does not hold. |
| imu_calib.yaml | A 3 by 3 matrix (SM) and three offsets (bias) for the acceleration | does not apply | Corrects scale, axes that are not at right angles, and offset of the acceleration in `/imu_corrected`. It holds nothing for the turning rate, whose offset is measured anew at each start, as the average of the first 100 readings; the robot must stand still until then. |
<!-- END GENERATED -->

**Take no scale from the maker's code for its general board,** a [relative of this one](control-board.md#how-this-board-differs-from-the-makers-general-board) for wheeled robots.
The [source project](../overview/references.md#maker-rrc-qmi8658-source) for version 1.2 of that board sets the same chip to +-8 g and +-1024 degrees per second, with its filters off
(its file `QMI8658.c`). A program that uses those scales here gets wrong values.

How this is known: the chip's settings from the maker's firmware file. The examined board uses the same two ranges, because all its readings are whole multiples of the steps that belong to them (measured). The two
smoothing figures come from the data sheet for the filter modes in the firmware file; nothing was measured. The calibration file and the parameters of `/imu_calib` were read on the robot.

## Calibrate the acceleration

Of those settings, `imu_calib.yaml` is the one you may have to make anew, for example when it does not belong to your robot's own sensor. It takes small errors of scale and direction out of
the acceleration. You hold the robot in six positions, in which gravity serves as the known value, and a program works out the file from them. The procedure is the maker's, from
[chapter 2 of its manual](../overview/references.md#maker-manual-chapter-2) section 2.15. **It was not tried on the examined robot.**

Before you begin:

- **HAZARD: the robot is turned onto each side and upside down by hand.** Do it with two people, one to hold and one to type. The servos may still hold while the robot's programs are stopped; if one lets go, the arm or a leg swings.
  Hold the robot by its body and keep fingers out of the joints. Do not rest its weight on the arm, the camera or the lidar.
- **It overwrites this robot's own calibration file,** so step 1 copies it. The file in the maker's public code holds other values and must not be used in its place.
- Have the battery charged and switched on, and [check that the sensor sends](#check-that-the-sensor-sends). Without readings the program waits without a word.

1. In [a shell in the container](../api/ros2-basics.md#get-a-shell), save the present file:

   ```sh
   cp ~/ros2_ws/src/peripherals/config/imu_calib.yaml ~/imu_calib.saved.yaml
   ```

2. Support the body and the arm, because walking and arm control end now. Then [stop the robot's programs](../software/operations.md#stop-the-robots-programs):

   ```sh
   ~/.stop_ros.sh
   ```

3. Start only the board driver, so that raw readings arrive again:

   ```sh
   ros2 launch ros_robot_controller ros_robot_controller.launch.py
   ```

4. In a second shell in the container, start the calibration. Give the output file as shown, or the result lands in the folder where you stand:

   ```sh
   ros2 run imu_calib do_calib --ros-args -r imu:=/ros_robot_controller/imu_raw --param output_file:=/home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml
   ```

5. The program asks for six positions. Turn the robot, hold it still, and only then press Enter. Hold each for about 15 seconds, because the program does not notice movement:

   | It asks for this axis up | Position of the robot |
   |---|---|
   | X+ | on its left side, right side up |
   | X- | on its right side, left side up |
   | Y+ | on its tail, front up |
   | Y- | on its nose, tail up |
   | Z+ | standing upright |
   | Z- | upside down |

6. It reports `Success!`, but it does so [even if it could not write the file](../rebuild/small-devices-integration.md#oddities-of-the-two-programs). So check with `ls -l` that the file is new. Then set the robot on a stand or a support with hands clear, because legs and arm move to the start pose when you
   [start the robot's programs again](../software/operations.md#start-the-robots-programs-again). Then leave it
   still, because `/imu_calib` measures the offset of the turning rate during that start.

To undo it, copy the saved file back and start the programs again. How exact the positions must be, and how to tell a good result, is on
[settings and calibration](../rebuild/settings-and-calibration.md#motion-sensor).

The manual says that this corrects the turning rate. It corrects the acceleration: the six positions use gravity, and the file holds nothing for the turning rate.

How this is known: the maker's manual, and the source of the package `imu_calib` in the robot's container, read.

## Known limits

The worst limit is silence: the sensor sent nothing in one reading of the examined robot, and then tilt and heading are missing too. The other two concern the numbers themselves.

<!-- BEGIN GENERATED problems page=hardware/imu.md -->
### The motion sensor sent nothing while the board ran from the USB cable

- **Affects:** `/ros_robot_controller/imu_raw` and everything made from it
- **What you see:** On 2026-12-29, with the control board fed only by the USB cable, no motion message came in 8 seconds while battery and gamepad messages did. On 2026-12-28, on battery, the sensor worked. Without it `/imu` and `/odom` are silent too.
- **Why:** The firmware may have failed to set up the sensor at the start. (inferred)
- **What to do:** Check that `/ros_robot_controller/imu_raw` sends before you rely on it. Whether a restart of the board (button RST, robot supported) brings it back has not been tried.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topics /ros_robot_controller/imu_raw, /imu, /odom, /ros_robot_controller/battery; pending: reading of 2026-12-28, control-board.json, packets per second

### The raw turning rate is not zero at rest

- **Affects:** `/ros_robot_controller/imu_raw`
- **What you see:** With the robot at rest the raw values showed turning rates of about -5.2, 3.3 and -0.3 degrees per second.
- **Why:** The control board sends the values of the sensor without correction. (inferred)
- **What to do:** Use `/imu_corrected` or `/imu`, or subtract the mean of a few seconds at rest.
- **Known by:** measured
- **Evidence:** pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest

### Turns faster than 64 degrees per second are cut off

- **Affects:** motion sensor
- **What you see:** When the robot is turned by hand, falls or is bumped, the turning rate can stop at 64 degrees per second.
- **Why:** The published firmware sets the sensor to a range of 64 degrees per second either way.
- **What to do:** Do not add up turning rates over a quick turn. In the three recorded walks the largest rate was about 45 degrees per second.
- **Known by:** Hiwonder's firmware file
- **Evidence:** [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0800FAB8; pending: reading of 2026-12-28, the recordings of the three walks, topic /ros_robot_controller/imu_raw
<!-- END GENERATED -->

The robot's odometry topic, its estimate of how far it has moved, rests on the IMU alone and does not follow the walking; see
[known problems](../overview/known-problems.md#the-odometry-topic-does-not-follow-the-walking).

## Reference

The complete records follow, each folded, in the order in which a reading passes the parts. The first table is the chip's own data sheet. Use it to judge whether a reading is
normal. It states an offset of +-10 degrees per second for the turning rate, and the offset measured on the examined robot is within that. The table describes what the
QMI8658A can do, not how this robot sets it up: of the ranges and rates in it, the firmware chooses +-4 g, +-64 degrees per second and 112.1 readings a second.

<details>
<summary>Data sheet figures with limits, conditions and places (15 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,minimum,typical,maximum,unit,conditions,evidence where=page:hardware/imu.md,kind:specified -->
| Quantity | Minimum | Typical or stated | Maximum | Unit | Conditions | Evidence |
|---|---|---|---|---|---|---|
| Selectable ranges, acceleration | does not apply | +-2, +-4, +-8, +-16 | does not apply | g | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Selectable ranges, turning rate | does not apply | +-16, +-32, +-64, +-128, +-256, +-512, +-1024, +-2048 | does not apply | degrees per second | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9 |
| Resolution | does not apply | 16 | does not apply | bits | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Noise, acceleration | does not apply | 150 | does not apply | ug per square root of Hz | 1.8 V supply, 25 degrees Celsius, high-resolution mode | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Noise, turning rate | does not apply | 13 | does not apply | mdps per square root of Hz | 1.8 V supply, 25 degrees Celsius, high-resolution mode, up to 896.8 readings per second | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9 |
| Offset, acceleration | does not apply | +-100 | does not apply | mg | 1.8 V supply, 25 degrees Celsius, chip on a board | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Offset, turning rate | does not apply | +-10 | does not apply | degrees per second | 1.8 V supply, 25 degrees Celsius, chip on a board | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9 |
| Error of the scale, acceleration | does not apply | +-1 | does not apply | percent | 1.8 V supply, 25 degrees Celsius, chip on a board | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Error of the scale, turning rate | does not apply | +-1.5 | does not apply | percent | 1.8 V supply, 25 degrees Celsius, chip on a board | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9 |
| Change of the offset with temperature, acceleration | does not apply | +-0.7 | does not apply | mg per degree Celsius | -40 to 85 degrees Celsius | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 8 |
| Change of the offset with temperature, turning rate | does not apply | +-0.035 for x and y, +-0.01 for z | does not apply | degrees per second per degree Celsius | -40 to 85 degrees Celsius | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 9 |
| Selectable output rates | does not apply | 28.0, 56.1, 112.1, 224.2, 448.4, 896.8, 1793.6, 3587.2, 7174.4 | does not apply | Hz | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 13 |
| Bandwidth (faster changes are smoothed out) with the filters that the control board sets | does not apply | 3.0 for acceleration, 15.0 for turning rate | does not apply | Hz | output rate 112.1 Hz, both sensors on, filter mode 0 for acceleration and mode 3 for turning rate | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 12; [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 14; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0800E9A2; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0800E774 |
| Supply voltage | 1.71 | 1.8 | 3.6 | V | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 6 |
| Operating temperature | -40 | does not apply | 85 | degrees Celsius | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) page 1 |

- **Noise, turning rate:** mdps is thousandths of a degree per second.
- **Error of the scale, turning rate:** The first page of the same data sheet says +-3 percent.
- **Selectable output rates:** The control board sets the rate 112.1; about 114 readings a second were counted.
- **Bandwidth (faster changes are smoothed out) with the filters that the control board sets:** The figures are the data sheet's for these modes; that these modes are set is read from the control board's firmware file. Nothing was measured.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The sensor's record: part, documents, origin (1 row)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,component,chip,references,origin,known_by where=page:hardware/imu.md -->
| Sensor | Part | Chip | Documents | Origin | Known by |
|---|---|---|---|---|---|
| IMU (inertial sensor) | control-board | control-board-imu | [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([entry](../overview/references.md#qst-qmi8658a-data-sheet)); [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-2)); [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([entry](../overview/references.md#maker-control-board-firmware)); [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([entry](../overview/references.md#lewisxhe-sensorlib-source)); [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([entry](../overview/references.md#cosmo0511-rospider-measurements)) | off the shelf | measured |

- **IMU (inertial sensor):** The sensor's x axis points to the robot's right side, its y axis to the front and its z axis up, so its axes are not those of the body. The maker's robot model, the drawing in its manual and the arrows printed on the board agree, and a student team found the same by tilting its own ROSpider. It has not been tried on the examined robot.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Place and rotation in the maker's robot model, beside the measured place (1 row)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,frame,parent_frame,position_mm,rotation_deg,position_measured_mm where=page:hardware/imu.md notes=no -->
| Sensor | Frame | Parent frame | Position x, y, z (mm) | Rotation roll, pitch, yaw (degrees) | Position measured x, y, z (mm) |
|---|---|---|---|---|---|
| IMU (inertial sensor) | imu_link (Hiwonder's code) | base_link (Hiwonder's code) | 4.8, 11.2, -5.7 (Hiwonder's code) | 0, 0, -90 (Hiwonder's code) | unknown (measure it during the teardown) |
<!-- END GENERATED -->

</details>

<details>
<summary>How the control board reaches the chip: bus and address (1 row)</summary>

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,bus,address,address_kind,address_set_by,how_to_check,known_by where=page:hardware/imu.md -->
| Device | Bus | Address | Kind of address | Address set by | How to check | Known by |
|---|---|---|---|---|---|---|
| Motion sensor (IMU) of the control board | control board I2C bus | 0x6A | i2c-7-bit | pin 1 of the chip (SDO/SA0), which R16 ties to 3V3 (Hiwonder's schematic) | in the container, `ros2 topic hz /ros_robot_controller/imu_raw` | Hiwonder's firmware file |

- **Motion sensor (IMU) of the control board:** Not visible from the computer's own I2C buses. On 2026-12-29, with the control board supplied only by the data cable, no readings came; the cause is not known.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>The two streams on the raw topic: format, unit, rate (2 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,read_through,size,format,unit,rate_hz,known_by where=page:hardware/imu.md -->
| Stream | Read through | Size | Format | Unit | Rate at the sensor (Hz) | Known by |
|---|---|---|---|---|---|---|
| Acceleration, x, y, z | `/ros_robot_controller/imu_raw` | 3 values | sensor_msgs/msg/Imu, field linear_acceleration: 64-bit floating point; 32-bit in the board's packet | m/s2 | 114 (measured) | measured |
| Turning rate, x, y, z | `/ros_robot_controller/imu_raw` | 3 values | sensor_msgs/msg/Imu, field angular_velocity: 64-bit floating point; 32-bit in the board's packet | rad/s | 114 (measured) | measured |

- **Acceleration, x, y, z:** The control board sends both kinds in one packet, about 114 times a second. The topic passes on only about 45 a second at rest and 36 to 39 in the recordings with walking, because the program that reads the board looks once in 20 milliseconds or more and drops what came in between; what it takes is the first packet since its last look, not the newest. The board's own unit is g. With the control board on USB power only, on 2026-12-29, no IMU reading arrived at all. The cause is not known. By its firmware file the board sets the chip up once, when it starts, and neither checks the result nor tries again.
- **Turning rate, x, y, z:** Same packet and same topic as the acceleration. The board's own unit is degrees per second. The chip's offset is still in these values; it is taken out in `/imu_corrected`.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Range of each stream, and the value that marks a missing reading (2 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=stream,no_reading_value,range,known_by where=page:hardware/imu.md notes=no -->
| Stream | Value for no reading | Range as delivered | Known by |
|---|---|---|---|
| Acceleration, x, y, z | none (Hiwonder's code) | -39.2 to 39.2, which is +-4 g (Hiwonder's firmware file) | measured |
| Turning rate, x, y, z | none (Hiwonder's code) | -1.117 to 1.117, which is +-64 degrees per second (Hiwonder's firmware file) | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>Measurements on the examined robot with conditions and evidence (8 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=quantity,measured_value,unit,conditions,known_by,evidence where=page:hardware/imu.md,kind:measured -->
| Quantity | Measured | Unit | Conditions | Known by | Evidence |
|---|---|---|---|---|---|
| Offset of the turning rate, x, y, z | -5.15, 3.26, -0.33 | degrees per second | At rest, robot's programs stopped, 3.5 seconds (401 readings) on 2026-12-28, straight from the control board | measured | pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest |
| Spread of the turning rate at rest, x, y, z | 0.045, 0.046, 0.044 | degrees per second | At rest, robot's programs stopped, 3.5 seconds (401 readings) on 2026-12-28, straight from the control board; standard deviation | measured | pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest |
| Acceleration at rest, x, y, z | -0.011, 0.057, 1.001 | g | At rest, robot's programs stopped, 3.5 seconds (401 readings) on 2026-12-28, straight from the control board | measured | pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest |
| Spread of the acceleration at rest, x, y, z | 0.0002, 0.0002, 0.0002 | g | At rest, robot's programs stopped, 3.5 seconds (401 readings) on 2026-12-28, straight from the control board; standard deviation | measured | pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest |
| Smallest step, turning rate and acceleration | 1/512 degrees per second and 1/8192 g | does not apply | All 16734 raw readings of three walks on 2026-12-28 are whole multiples of these steps | measured | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /ros_robot_controller/imu_raw |
| Fastest turning seen while walking, x, y, z | 22.0, 22.8, 44.9 | degrees per second | Largest raw reading without its sign in three walks on 2026-12-28, 16734 readings; the resting offset is still in it | measured | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /ros_robot_controller/imu_raw |
| Shaking of the turning rate while walking, x, y, z | 0.048 to 0.051, 0.059 to 0.061, 0.081 to 0.084 | rad/s | Robot walking straight ahead, about 6500 readings of the topic in three walks on 2026-12-28; standard deviation of each walk | measured | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /ros_robot_controller/imu_raw between walk_out_begin and walk_out_end |
| Shaking of the acceleration while walking, x, y, z | 0.05 to 0.06, 0.27 to 0.29, 0.10 | m/s2 | Robot walking straight ahead, about 6500 readings of the topic in three walks on 2026-12-28; standard deviation of each walk | measured | pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), topic /ros_robot_controller/imu_raw between walk_out_begin and walk_out_end |

- **Offset of the turning rate, x, y, z:** A reading 12 minutes earlier gave the same within 0.02. The offset belongs to this unit; another robot will have another.
- **Acceleration at rest, x, y, z:** Holds both the offset of the chip and any tilt of the robot; the two were not separated.
- **Smallest step, turning rate and acceleration:** With 16-bit values these are the steps of the ranges +-64 degrees per second and +-4 g, which the control board's firmware file sets.
- **Fastest turning seen while walking, x, y, z:** The range ends at 64 degrees per second. Walking did not reach it; turning the robot by hand can.
<!-- END GENERATED -->

</details>

<details>
<summary>Settings: defaults, where each is set and when a change takes effect (9 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=setting,part_default,kind,set_in,applied_by,takes_effect,known_by where=page:hardware/imu.md -->
| Setting | Default without it | Kind | Set in | Applied by | Takes effect | Known by |
|---|---|---|---|---|---|---|
| Range of the acceleration | +-2 g (part maker's document) | firmware | the control board's firmware | the IMU chip | firmware-only | Hiwonder's firmware file |
| Range of the turning rate | +-16 degrees per second (part maker's document) | firmware | the control board's firmware | the IMU chip | firmware-only | Hiwonder's firmware file |
| Output rate and filter of the chip | rate setting 0, filters off (part maker's document) | firmware | the control board's firmware | the IMU chip | firmware-only | Hiwonder's firmware file |
| Correction of the resting offset on the control board | does not apply | firmware | the control board's firmware | does not apply | firmware-only | Hiwonder's firmware file |
| Self-test bits of both sensors | off (part maker's document) | firmware | the control board's firmware | the IMU chip | firmware-only | Hiwonder's firmware file |
| gravity | does not apply | scale-factor | src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py | node `/ros_robot_controller` | driver-restart | Hiwonder's code |
| Degrees to radians | does not apply | scale-factor | src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py | node `/ros_robot_controller` | driver-restart | Hiwonder's code |
| Covariances in the message `/ros_robot_controller/imu_raw` | does not apply | fixed-in-program | src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py | node `/ros_robot_controller` | driver-restart | Hiwonder's code |
| imu_calib.yaml | does not apply | calibration-file | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml in the container | node `/imu_calib` | driver-restart | measured |

- **Range of the acceleration:** The recordings of 2026-12-28 agree with it. All their raw readings are whole multiples of 1/8192 g, the step that belongs to this range.
- **Range of the turning rate:** The recordings of 2026-12-28 agree with it. All their raw readings are whole multiples of 1/512 degrees per second, the step that belongs to this range.
- **Output rate and filter of the chip:** By the data sheet of the QMI8658A, setting 6 gives 112.1 readings a second when both sensors are on. The examined board sent about 114, which fits; the C type would give 125 with the same setting, so the fitted chip is probably of the A type (inferred).
- **Correction of the resting offset on the control board:** The firmware file never writes to the chip's command register, through which the chip could be told to calibrate itself, and it only turns the readings into g and degrees per second.
- **Self-test bits of both sensors:** A user of a public library for this chip got half the true acceleration with these bits on and the turning rate switched off. Here both sensors run, and the acceleration at rest was 1.00 g on 2026-12-28, so the bits do not spoil its scale. The scale of the turning rate has not been checked against a known turn.
- **imu_calib.yaml:** The values in the examined robot's file differ from those in the maker's public code; whether they were made with this very unit is not known. The maker's manual, chapter 2, section 2.15, describes how to make new ones: the robot's programs are stopped first, the robot is held on each of its six sides, and the program do_calib writes the file. The file's format, the arithmetic and a neutral file are on rebuild/small-devices-integration.md. Rounded values, and how exact the positions must be, are on rebuild/settings-and-calibration.md.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>ROS 2 parameters of the board driver, the correction and the filter (22 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,node,shipped_value,unit,set_in,effect,known_by where=page:hardware/imu.md -->
| Parameter | Node | Value as shipped | Unit | Set in | Effect | Known by |
|---|---|---|---|---|---|---|
| imu_frame | /ros_robot_controller | imu_link | does not apply | driver/ros_robot_controller/launch/ros_robot_controller.launch.py, argument imu_frame, which driver/controller/launch/controller.launch.py hands down | The name of the coordinate frame written into the header of every message on /ros_robot_controller/imu_raw. | Hiwonder's code |
| calib_file | /imu_calib | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml (Hiwonder's code) | does not apply | peripherals/launch/imu_filter.launch.py | The file with the corrections (a 3 by 3 matrix and three offsets) that the program applies to the acceleration. (part maker's document) | measured |
| calibrate_gyros | /imu_calib | true | does not apply | nothing sets it; the program's default applies | If true, the program works out the resting value of the turning rates from its first readings and subtracts it from then on, so the robot must stand still when the program starts. (part maker's document) | measured |
| gyro_calib_samples | /imu_calib | 100 | messages | nothing sets it; the program's default applies | The number of readings at the start from which the resting value of the turning rates is worked out. (part maker's document) | measured |
| queue_size | /imu_calib | 5 | messages | nothing sets it; the program's default applies | How many messages the program's input and output queues hold. (part maker's document) | measured |
| constant_dt | /imu_filter | 0.0 | s | nothing sets it; the program's default applies | The time step between two readings that the filter assumes; 0.0 means that it is taken from the time stamps of the messages. | part maker's document |
| declination | /imu_filter | 0.0 | rad | nothing sets it; the program's default applies | The angle between magnetic and true north, subtracted from the heading. | part maker's document |
| fixed_frame | /imu_filter | imu_link (Hiwonder's code) | does not apply | peripherals/launch/imu_filter.launch.py | The name of the fixed frame in the transform that the filter publishes if publish_tf is true. | part maker's document |
| gain | /imu_filter | 0.1 | does not apply | nothing sets it; the program's default applies | How strongly the acceleration corrects the orientation. A higher value settles faster and is noisier; a lower one is slower and smoother. | part maker's document |
| mag_bias_x | /imu_filter | 0.0 | unknown (look it up in the part maker's documents) | nothing sets it; the program's default applies | The offset subtracted from the x value of a compass reading. It has no effect while use_mag is false. | part maker's document |
| mag_bias_y | /imu_filter | 0.0 | unknown (look it up in the part maker's documents) | nothing sets it; the program's default applies | The offset subtracted from the y value of a compass reading. It has no effect while use_mag is false. | part maker's document |
| mag_bias_z | /imu_filter | 0.0 | unknown (look it up in the part maker's documents) | nothing sets it; the program's default applies | The offset subtracted from the z value of a compass reading. It has no effect while use_mag is false. | part maker's document |
| orientation_stddev | /imu_filter | 0.05 (Hiwonder's code) | rad | peripherals/launch/imu_filter.launch.py | The standard deviation of the orientation that the filter reports; its square goes into the orientation covariance of the messages on /imu. It does not change the orientation itself. | part maker's document |
| publish_debug_topics | /imu_filter | false | does not apply | nothing sets it; the program's default applies | If true, the filter publishes extra topics for finding faults. | part maker's document |
| publish_tf | /imu_filter | false (Hiwonder's code) | does not apply | peripherals/launch/imu_filter.launch.py | If true, the filter also publishes the orientation as a transform. | part maker's document |
| remove_gravity_vector | /imu_filter | false | does not apply | nothing sets it; the program's default applies | If true, gravity is taken out of the acceleration in the messages on /imu. False means that the acceleration on /imu includes gravity. | part maker's document |
| reverse_tf | /imu_filter | false | does not apply | nothing sets it; the program's default applies | If true, the transform is published in the opposite direction; it matters only if publish_tf is true. | part maker's document |
| stateless | /imu_filter | false | does not apply | nothing sets it; the program's default applies | If true, each orientation is worked out from one reading alone, without the filter. | part maker's document |
| use_mag | /imu_filter | false (Hiwonder's code) | does not apply | peripherals/launch/imu_filter.launch.py | If true, the filter waits for and uses compass readings. False means that the heading is not a compass direction. | part maker's document |
| world_frame | /imu_filter | enu (Hiwonder's code) | does not apply | peripherals/launch/imu_filter.launch.py | Which way the axes of the world point: enu is east, north, up; ned is north, east, down; nwu is north, west, up. | part maker's document |
| yaw_offset | /imu_filter | 0.0 | rad | nothing sets it; the program's default applies | An angle added to the heading. | part maker's document |
| zeta | /imu_filter | 0.0 | rad/s | nothing sets it; the program's default applies | How strongly the filter corrects a slow drift of the turning-rate sensor. | part maker's document |

- **calib_file:** If the file cannot be read, the program ends.
- **calibrate_gyros:** Until the resting value has been worked out, the program publishes nothing.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [sensor interfaces](../api/sensor-interfaces.md#imu), to read the sensor from a program; [sound](sound.md), for the last of the sensors, the microphones of some kits; or
[control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md#motion-sensor), to set up the same chip on a board of your own.

## Open questions

The gaps do not hinder a program that reads tilt from `/imu`. They matter if you add up turning rates or rely on the heading: the scale of the turning rate, the drift of the heading and the change of the
offsets as the board warms up have not been measured. Until the axes have been tried on the examined robot, test their signs on yours.

<!-- BEGIN GENERATED unknowns files=data/hardware/sensors.yaml,data/hardware/sensor-streams.yaml,data/hardware/sensor-specifications.yaml,data/hardware/sensor-settings.yaml where=page:hardware/imu.md -->
**Measure it during the teardown** (1)

- `data/hardware/sensors.yaml` imu, position measured mm
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **At a glance:** read the full marking on the chip, with the suffix that tells its variant, and compare it with the schematic. The A and the C version have different output rates.
- TODO(teardown-photo): **At a glance:** the chip with a legible marking, and the control board with the chip's place and its pin 1 mark annotated.
- TODO(teardown-measure): **Mounting and axes:** measure the chip's position on the board and the board's position in the body.
- TODO(teardown-photo): **Mounting and axes:** show the chip's own axes, from its document, drawn on a photograph of the installed board.
- TODO(robot-on): **Mounting and axes:** check each axis and sign by tilting and turning the robot by hand, and enter the result as a table of motion, axis and sign.
- TODO(robot-on): **How far to trust the numbers:** measure how far the estimated heading drifts at rest over ten minutes or more.
- TODO(robot-on): **How far to trust the numbers:** measure how the offsets change from switch-on until the board is warm.
- TODO(robot-on): **What is fixed and what you can change:** on a stand, turn the robot by hand faster than 64 degrees per second and watch `/ros_robot_controller/imu_raw`: the value should stop at about 1.12 rad/s. This confirms the range.
- TODO(robot-on): **What is fixed and what you can change:** keep the robot still for 5 seconds, turn it by hand through a measured 90 degrees in about 5 seconds, keep it still again, and add up the turning rate less its value at rest. 90 confirms the scale.
- TODO(robot-on): **Known limits:** with the robot's programs stopped, record the control board's serial line for 60 seconds with the time of every packet. This settles the true rate, counted so far only over 3.5 seconds (about 114 a second), and whether the packets come evenly.
- TODO(robot-on): **Known limits:** with the board on USB power only and the robot supported, listen to `/ros_robot_controller/imu_raw`, press `RST` on the control board and listen again. Readings after the press mean that the sensor had not started well; none points to the USB supply.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>12 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>12 places cited</summary>

  - src/simulations/rospider_description/urdf/imu.urdf.xacro
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py class attribute gravity and function pub_imu_data
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py function pub_imu_data, math.radians
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py function pub_imu_data
  - src/simulations/rospider_description/urdf/imu.urdf.xacro joint imu_joint
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py imu_queue and function packet_report_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py class RosRobotController, function __init__
  - src/driver/controller/launch/controller.launch.py argument imu_frame
  - src/peripherals/launch/imu_filter.launch.py
  - src/peripherals/launch/imu_filter.launch.py imu_calib_node
  - src/peripherals/launch/imu_filter.launch.py imu_filter_node

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheet 2, U3
  - sheet 2, U3 and R16
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.8.2.2
  - page 32
  - section 1.2.2.4, page 32
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - page 64
  - section 2.15
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>15 places cited</summary>

  - address 0x0800E8DE
  - address 0x0800E942
  - address 0x0800E692
  - address 0x0800E704
  - address 0x0800E8E2
  - address 0x0800E696
  - address 0x0800E980
  - address 0x0800E9A2
  - address 0x0800E752
  - address 0x0800E774
  - address 0x0800FAB8
  - address 0x0800E3D4
  - address 0x0800E9BE
  - address 0x0800E790
  - address 0x0800EBBA

  </details>

- [Sister board v1.2: IMU source project](https://drive.google.com/drive/folders/10YHbPCggtZNZQUWcW0gMFTe9HW6KREEw#rosrobotcontrollerm4_IMU.rar) ([details](../overview/references.md#maker-rrc-qmi8658-source))
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))

  <details>
  <summary>10 places cited</summary>

  - table 9
  - table 23
  - section 13
  - table 8
  - table 13
  - table 12
  - table 14
  - table 6
  - page 1
  - page 10

  </details>

- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([details](../overview/references.md#lewisxhe-sensorlib-source))
- [SensorLib issue 2](https://github.com/lewisxhe/SensorLib/issues/2) ([details](../overview/references.md#lewisxhe-sensorlib-issue-2))
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source))
  - file imu_filter_madgwick/src/imu_filter_ros.cpp at tag 2.1.4, constructor
  - file imu_filter_madgwick/src/imu_filter_ros.cpp at tag 2.1.4, function reconfigCallback
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source)): file src/apply_calib.cpp
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): line 146

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
