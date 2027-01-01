<!--
title: Sensors
description: "Every sensor on the robot, also those inside other parts -- what each one measures, where it sits, how its reading reaches a program, and what the robot cannot sense."
part: hardware
status: draft
order: 13
group: Sensors
-->
# Sensors

The robot's sensors tell a program three things: what is around the robot, how its body moves, and how its battery, servos and computer are doing. Every
program that avoids an obstacle, grips by sight or watches the battery depends on them. Two sensors look outward: the lidar, which measures distances all around with a laser, and the
depth camera on the arm. The motion sensor and the battery measurement sit on the [control board](control-board.md). More sensors are hidden inside each servo, the motor of a joint, and inside
the [computer](computer.md). Remember what is missing: the robot cannot feel the floor, its lidar reports nothing behind it, and the joint positions that its programs publish are the last
commands, not measurements.

What the sensors delivered was read on the examined robot from 2026-12-28 to 2026-12-31; what they can do at best comes from documents. No reading was compared with a meter or another
instrument from outside the robot, the computer's power monitor was read more than once only at its whole input, and the sensors of other kits were not there to try.

## How a reading reaches your program

The drawing shows every way from a sensor of the examined robot to your program. Look at the three drivers in the computer, the programs that each speak with one device: every reading
passes one of them, except those of the computer's own sensors.

```mermaid
flowchart TD
  servos["In each of 24 servos:<br/>position, temperature,<br/>voltage (only when<br/>asked, on no topic)"]
  gamepad[Gamepad receiver]
  lidar[Lidar]
  camera[Depth camera]
  subgraph board [Control board]
    battery[Battery measurement]
    imu["Motion sensor (IMU)"]
    mcu[Microcontroller]
  end
  subgraph computer [Computer]
    lidardriver["Lidar driver<br/>/LD19"]
    cameradriver["Camera driver<br/>/aurora/aurora"]
    boarddriver["Board driver<br/>/ros_robot_controller"]
    own["Its own temperatures<br/>and power"]
    program[Your program]
  end
  lidar -- "serial line through<br/>the expansion board" --> lidardriver
  camera -- "USB" --> cameradriver
  battery --> mcu
  imu --> mcu
  gamepad --> mcu
  servos -.-> mcu
  mcu -- "USB data cable" --> boarddriver
  lidardriver -- "topics" --> program
  cameradriver -- "topics" --> program
  boarddriver -- "topics" --> program
  own -- "files" --> program
```

Follow one reading of the battery voltage. The battery feeds the control board, and the voltage is measured there, behind the power switch. Two resistors
bring it down to one eleventh, which the board's microcontroller, its small processor, can measure. The microcontroller turns the result into millivolts, smooths it, and sends a report about once a
second over the USB data cable. On the computer, the board driver (`/ros_robot_controller`) takes the report and publishes the number on the topic
`/ros_robot_controller/battery`. A [topic](../api/ros2-basics.md) is a named stream of messages, and your program listens to it.

The other sensors share this way or go around it. The motion sensor (IMU), the board's buttons and the gamepad's receiver report through the same microcontroller, cable and driver. The
servos are joined to the same microcontroller, but they answer only when a program asks. The lidar and the depth camera bypass the control board, and each has a driver of its own. The camera
is joined to the computer by USB, the lidar by a serial line through the [expansion board](expansion-board.md), a small board on top of the computer. The computer's temperatures are plain files that any program can read.

This has three consequences:

- **Battery, motion sensor, buttons and gamepad can fail together.** If the control board is silent for five seconds, their messages stop and
  [do not come back](../overview/known-problems.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds) until the robot's programs are started again (not tried on the robot).
- **No topic holds what the servos measure.** The topics `/joint_states` and `/controller_manager/servo_states` look as if they did, but they repeat the last command. The section on [servo readings](#servo-readings) says how to ask.
- **A message can be younger than its reading.** The control board smooths the battery voltage, and the lidar's driver waits for a full turn before it sets the time. See [time stamps](#time-stamps).

How this is known: the topics and rates measured; the way through the control board from Hiwonder's schematic and
[firmware file](../overview/references.md#maker-control-board-firmware); the work of the board driver and the end after five seconds from Hiwonder's code.

## All sensors

Which of these sensors do you need? Start from what you want to know. The last column leads to the page or section that says more.

| You want to know | Sensor | Where it is | Read it through | More |
|---|---|---|---|---|
| how far things are, all around in one plane | lidar | front of the body, below the arm | `/scan_raw` | [lidar](lidar.md) |
| what is in view, and how far away | depth camera | on the arm, moves with it | `/depth_cam/rgb/image_raw`, `/depth_cam/depth/image_raw` | [depth camera](depth-camera.md) |
| how the body turns and speeds up | motion sensor (IMU) | on the control board | `/ros_robot_controller/imu_raw` | [IMU](imu.md) |
| how full the battery is | battery voltage measurement | on the control board | `/ros_robot_controller/battery` | [battery voltage](#battery-voltage) |
| where a joint is, how hot its servo is | three sensors in each servo | inside each of the 24 servos | a question to the control board | [servo readings](#servo-readings) |
| what the hand controller does | wireless gamepad | its receiver is on the control board | `/ros_robot_controller/joy` | [gamepad](#gamepad) |
| how hot the computer is, what it draws | five temperatures and a power monitor | in the computer module | files under `/sys` | [the computer's own sensors](#the-computers-own-sensors) |

To read one of the topics from a program, go on to [sensor interfaces](../api/sensor-interfaces.md), which has a command to try, the message types and the rates. How often a topic delivers,
and whether it is there after a normal start, is also on [ROS 2 topics](../api/ros2-topics.md).

Not every robot has the same set, because the sensors depend on the [kit](components.md#kits). The Starter kit has a plain color camera in place of the depth camera. Two kits add a
[voice device](sound.md): the Advanced kit the WonderEcho Pro, a box with a microphone, and the Ultimate kit a ring of six microphones. The examined robot is of the Advanced kit, but its voice device was not connected. Without a voice device the robot hears nothing, because the computer has no microphone.

The complete list, with the exact place of each sensor, is under [where each one sits](#where-each-one-sits).

How this is known: the sensors in the table were seen at work on the examined robot, except the gamepad. Reports show that its receiver is plugged
in (inferred), but no gamepad was used. The kits are from the maker's manual.

## What the robot cannot sense

What this set of sensors leaves out matters as much when you plan a program. Look for the thing you need on the left. The right side says what can stand in for it, if anything.

| Not sensed | What can stand in for it |
|---|---|
| Whether a foot touches the floor | nothing directly. A foot that found no floor may show as a tilt in the IMU |
| Load, torque or current of a servo | the servo's position stays short of its target, and its temperature climbs |
| Current drawn from the battery | nothing; only its voltage is reported |
| Anything behind the robot, from 120 to 240 degrees | turn the robot: the lidar's driver blanks this sector |
| Anything lower or higher than the lidar's scan plane | the depth camera, in the direction in which the arm holds it |
| An edge or a step down in front of the feet | the depth camera, pointed at the floor |
| Compass direction | nothing: the IMU has no compass |
| How far it has walked | the lidar, by comparing scans; the topic `/odom` does not follow the walking |

The rows on the lidar matter most for a robot that walks by itself. A scan with nothing in it does not say that the way back is free, so do not let the robot
[walk backward](lidar.md#the-lidar-reports-nothing-behind-the-robot) because of it. It does not say that the floor ahead is clear either, because the lidar sees only one flat slice of the room.

How this is known: the first three rows follow from what can be asked. By its
[firmware file](../overview/references.md#maker-control-board-firmware) the control board reports only battery voltage, buttons, motion sensor and gamepad by itself, and by the
[servo bus protocol](../overview/references.md#maker-servo-bus-protocol) a servo answers only for position, temperature, supply voltage and its settings. The others are told in full on [lidar](lidar.md),
[IMU](imu.md) and [sensor interfaces](../api/sensor-interfaces.md#position-filter).

## Battery voltage

Of the readings without a page of their own, the battery voltage is the one to watch first, because as far as is known the robot only beeps when the battery runs low and does not stop by itself. The topic `/ros_robot_controller/battery` gives
millivolts, not a charge in percent. The manual says to stop and charge at 10 V, so let your program stop the robot there, at a value of 10000. The other limits are under
[voltages at which something happens](power.md#voltages-at-which-something-happens), and the command is under [reading the battery from a program](power.md#reading-the-battery-from-a-program).

Three things keep you from misreading the number:

- **It sags while the robot walks,** by some tenths of a volt, and recovers when the robot stops. On the battery it lay between 10753 and 12062 mV on the examined robot on 2026-12-28; a freshly charged battery [shows more](power.md#battery-and-charger).
- **It follows a sudden change only after about a second,** because the control board smooths it. A short dip hardly shows.
- **A value near 3400 is not the battery.** The board gave 3410 to 3484 mV when only the USB data cable fed it. The [likely cause](power.md#what-the-data-cable-keeps-alive) is on the power page.

The number can be wrong by 4.3 percent either way (inferred), about half a volt at 11 V. The reason is that the board takes its internal voltage reference and the two resistors for exact, which they are not. The error of the
measuring circuit itself would come on top. In one comparison the board reported 11031 mV, and the servos, read one after the other, reported 11000 to 11178 mV. The two agree, but neither was checked with a meter. Later comparisons are under
[servo readings](#how-far-the-servos-agree-on-the-voltage).
The steps of the calculation are under [settings](#settings).

How this is known: the values measured on 2026-12-28, the 3410 to 3484 mV on 2026-12-29; the smoothing from Hiwonder's firmware file; the error worked out from the
[data sheet of the microcontroller](../overview/references.md#st-stm32f407-data-sheet) table 72 and the tolerance of the two resistors in the [schematic](../overview/references.md#maker-schematic) sheet 2. The 10 V are from the
maker's manual, and what the robot does when the battery runs low is told, with its sources, on [power](power.md#voltages-at-which-something-happens).

## Servo readings

The [servos](servos.md) measure the voltage too, each at its own end of the cable. They also tell you where a joint really is and how hot its servo is. None of this is sent by itself, so a program asks one servo at a time.
The way you ask matters, because a request through ROS, while the robot's programs run, can stop all motion:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

So support the body and the arm, stop the robot's programs, and ask through the control board, as [servo control](../api/servo-control.md#ask-a-servo-where-it-really-is) describes. Ask in a separate process that you can end,
because by the code of the maker's [control board library](../api/python-libraries.md#control-board-library) the call [waits without end](../api/control-board-serial-protocol.md#reading-a-servo-has-no-time-limit) if the answer is lost.

A position comes in servo counts, where 1000 counts are 240 degrees, so 1 count is 0.24 degrees. While the robot stood, the 24 servos gave 126 to 841 counts. A position can also be below 0, and a limp leg [did read so](servos.md#a-limp-joint-can-stand-outside-the-range), so read it as a
number with sign. Which temperatures and voltages are normal, and what a hot servo does, is on [servos](servos.md#what-a-servo-reports).

The servos' manuals state an accuracy of 0.3 degrees for the models HX-35H and HX-12H and of 0.2 degrees for the HTS-20H. They do not say whether this is the accuracy of the reading or of reaching a position.
No document states how exact the temperature and the voltage are.

A reading seldom equals the command. On the examined robot a leg joint in motion was about 0.1 s late. At rest most stood within about 1 degree of their target, but under the robot's weight an upper leg stood up
to 3.5 degrees off. The figures are on [servos at work](servos-at-work.md#how-closely-a-joint-follows-its-target).

How this is known: the values measured in two readings on 2026-12-28, the distances from the target on 2026-12-30 and 2026-12-31 with [another program than the maker's](../overview/as-examined.md#readings-under-another-system); a position below 0 measured on 2026-12-30, and named by the servo protocol; that a request through ROS ends the program from Hiwonder's code, deliberately not tried.

### How far the servos agree on the voltage

Twenty-four servos on one battery give 24 different voltages. At one moment the highest and the lowest lay more than 0.2 V apart, and each servo keeps its own difference from the control board's value, whether it holds or not.
So the differences are most likely errors of their meters. The mean of all 24, however, came within 0.02 V of the board.

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:voltage -->
| What was measured | Robot | Result |
|---|---|---|
| each servo's reading minus the battery voltage that the control board reports | not moving | from 0.10 V below to 0.17 V above; the mean of all 24 is 0.012 to 0.016 V above |
| between the highest and the lowest servo at one moment | not moving | 0.22 to 0.26 V |
| change of a leg servo's average against the board, from let go to standing | standing | 0.012 V lower to 0.009 V higher |
| change of a leg servo's average against the board, from let go to walking | walking | 0.018 V lower to 0.025 V higher; single readings up to 0.41 V below the board |

- **each servo's reading minus the battery voltage that the control board reports:** Servo 20 read highest in all four, by about 0.16 V. Neither side was compared with a meter.
- **between the highest and the lowest servo at one moment:** As large with the servos let go as with all holding. A servo that is let go should draw very little, so the differences are most likely errors of the servos' meters and no losses in the cables (inferred).
- **change of a leg servo's average against the board, from let go to walking:** Stepping with the feet in the air, from far fewer readings, the leg servos read 0.01 to 0.07 V higher against the board than let go. All this bounds the average only. The board smooths its value over about a second and the servos do not, so single readings scatter widely and a short dip at one servo would not stand out. No voltmeter was used.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

For the battery voltage, take the mean of the servos or the board's value, never one servo. To find a poor plug or a thin wire, write down each servo's usual difference from the board and look for a change. Standing and walking on the floor
moved the average of a leg servo by less than 0.03 V, and stepping on a stand by up to 0.07 V in a short test. So a lasting change of more than 0.1 V is worth a look at the cable (limit is advice).

How this is known: measured on 2026-12-30 and 2026-12-31 on one robot, on its battery, while the computer ran another system than the maker's and another program than the maker's held the serial port
([at rest](../evidence/2026-12-30-servos-following-in-the-air/README.md), [standing and walking](../evidence/2026-12-31-servos-under-weight/README.md)). That the meters are at fault is inferred.

## Gamepad

The gamepad senses your hands, not the robot, but a program reads it like any other sensor. Its buttons and sticks arrive as 8 axes and 16 buttons on `/ros_robot_controller/joy`. The receiver plugs into the USB socket of the
control board marked `USB-OTG`, not into the computer, so the readings take the same way as the battery voltage. Your program is not the only listener:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

Messages come all the time, also when nobody holds a gamepad, and then every value is 0. So a message shows only that the receiver is plugged in, not that a gamepad is switched on.
How to connect it, and what each control does to the robot, is on [display, buzzer, lights, buttons and gamepad](display-and-controls.md#gamepad).

How this is known: the messages with only zeros measured; the socket from the maker's manual; that reports come only with a receiver from Hiwonder's firmware file; that a touched stick makes the robot walk from Hiwonder's code, not tried on the robot.

## The computer's own sensors

These last sensors need neither the control board nor ROS. The operating system offers them as files, and a program reads the file whenever it wants a value. The commands, and how the fan is controlled by the temperatures, are on
[computer](computer.md#temperature-sensors-and-cooling).

The files give five temperatures. The two to watch are `CPU-therm`, of the processor cores, and `GPU-therm`, of the graphics unit. They stayed between 26.5 and 52.5 degrees Celsius, far from the
97.0 degrees at which the computer [begins to slow itself down](computer.md#temperature-sensors-and-cooling). The readings move in steps of 0.5 degrees.

Other files give the voltage, current and power of three supplies, measured by a chip of the type INA3221: the module's whole input (`POM_5V_IN`), the graphics unit (`POM_5V_GPU`) and the processor cores (`POM_5V_CPU`). The files are
under `/sys/bus/i2c/drivers/ina3221x/6-0040/iio:device0/`. Only read them: NVIDIA warns that writing to any file in this folder can damage the module. They belong to the administrator, and without these rights you
get no value. These lines print name, millivolts and milliamperes of the whole input (a script read the same files on the examined robot; the lines as they stand here were not run there):

```sh
cd /sys/bus/i2c/drivers/ina3221x/6-0040/iio:device0
sudo cat rail_name_0 in_voltage0_input in_current0_input
```

Put 1 or 2 in place of 0 for the other two. On the examined robot those were read only once, under another system than the maker's and with little to do: [8 and 64 mA](../evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt). With the maker's programs running the whole input gave 4.83 V and up to 0.91 A, on a wall supply. What the input showed under load and on the battery, and what follows from it, is on
[supply of the computer](computer-supply.md). Another system than the maker's offers the same values in another folder, `/sys/class/hwmon`, as `in1_input` and `curr1_input`.

Two readings are of no use. The fan speed (`rpm_measured`) was 0 every time, also while the computer was driving its fan output, so it does not tell whether the fan turns. The fan itself [does report its speed](computer.md#temperature-sensors-and-cooling); the maker's system does not count it (inferred). The temperature `PMIC-Die` was exactly 50.0 degrees Celsius every time, whatever the
others were. The entry `thermal-fan-est` is not a sensor either, but an average of `CPU-therm` and `GPU-therm` from which the fan is controlled.

How this is known: the temperatures and the two useless readings measured on 2026-12-28 and 2026-12-29, at rest and walking; names, rights and values of the power monitor measured on 2026-12-29
([readings](../evidence/2026-12-29-power-computer-input/README.md)); the limit and the meaning of the power monitor's files from NVIDIA's
[Jetson Nano power guide](../overview/references.md#nvidia-jetson-nano-power-guide), and the chip's own figures from the [INA3221 data sheet](../overview/references.md#ti-ina3221-data-sheet).

## Time stamps

Whichever sensor you read, you may want to know when the reading was taken. The time in a message does not always say that:

| Message | What its time means |
|---|---|
| `/scan_raw`, `/scan` | when the driver published the turn, so after its last reading; the first reading is a tenth of a second older |
| `/ros_robot_controller/imu_raw`, `/ros_robot_controller/joy` | when the program on the computer passed the reading on, not when the chip took it |
| the camera's pictures | the time that the camera's library gives the frame, in whole milliseconds; a color picture and its depth picture carry the same |
| battery, buttons | no time in the message |

The first row matters most: part of each scan is older than its time says, which shifts what the lidar saw while the robot turned. All the times come from the computer's clock. **That clock is [wrong for a while after each start](../software/startup.md#the-clock-is-wrong-for-a-while-after-the-start)** until the network sets it, and then it jumps. So wait for the network before you
record, or readings from before and after the jump will not fit together. More on this is on [sensor interfaces](../api/sensor-interfaces.md#time-stamps).

How this is known: the lidar and the camera inferred from the source of the [lidar's driver](../overview/references.md#ldrobot-ldlidar-ros2-source) and the
[camera's driver](../overview/references.md#deptrum-aurora-930-ros2-driver-source); the control board's messages from Hiwonder's code. How long an event takes to show in a message has not been measured.

## Reference

The complete tables, for looking up an exact name or number. The first lists every reading and where to take it.

### How each one is read

Each row is one kind of reading, so a sensor with several kinds has several rows. "Read through" is the first interface that gives it to a program: a topic, a file, or for the servos a command of the
[control board's protocol](../api/control-board-serial-protocol.md#reading-a-servo). A range marked "seen" is what the examined robot delivered, not what the sensor can do. Walks 2 and 3 are two of the three walks recorded on 2026-12-28.

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=sensor,stream,read_through,unit,range,known_by notes=no -->
| Sensor | Stream | Read through | Unit | Range as delivered | Known by |
|---|---|---|---|---|---|
| lidar | Distances of one turn | `/scan_raw` | m | 0.024 to 10.5 seen, besides the few 0.0; the message states 0.02 to 25 | measured |
| lidar | Strength of the returned light, one value for each distance | `/scan_raw` | does not apply | 6 to 255 seen | measured |
| depth-camera | Color picture | `/depth_cam/rgb/image_raw` | does not apply | 0 to 255 | measured |
| depth-camera | Distance picture | `/depth_cam/depth/image_raw` | mm (part maker's document) | 152 to 4000 seen in walks 2 and 3, below 489 only a few specks | measured |
| depth-camera | Infrared picture | `/depth_cam/ir/image` | does not apply | 0 to 255 | measured |
| depth-camera | Colored points in space | `/depth_cam/points2` | m (part maker's document) | unknown (read it from the robot while it is switched on) | measured |
| imu | Acceleration, x, y, z | `/ros_robot_controller/imu_raw` | m/s2 | -39.2 to 39.2, which is +-4 g (Hiwonder's firmware file) | measured |
| imu | Turning rate, x, y, z | `/ros_robot_controller/imu_raw` | rad/s | -1.117 to 1.117, which is +-64 degrees per second (Hiwonder's firmware file) | measured |
| battery-voltage | Supply voltage | `/ros_robot_controller/battery` | mV | 10753 to 12062 seen on the battery on 2026-12-28; 3410 to 3484 on USB power alone on 2026-12-29 | measured |
| servo-position | Position of one servo | control board function 5 (bus servo), subcommand 0x05 | servo counts; 1000 counts are 240 degrees | 126 to 841 seen, standing; by the servo protocol it can also be below 0 | measured |
| servo-temperature | Temperature of one servo | control board function 5 (bus servo), subcommand 0x09 | degrees Celsius | 23 to 66 seen, standing after a walk | measured |
| servo-voltage | Supply voltage at one servo | control board function 5 (bus servo), subcommand 0x07 | mV | 11000 to 11422 seen, standing | measured |
| gamepad | Buttons and sticks | `/ros_robot_controller/joy` | does not apply | axes -1 to 1, buttons 0 or 1 (Hiwonder's code) | measured |
| computer-ao-therm | Temperature | /sys/class/thermal/thermal_zone0/temp | thousandths of a degree Celsius | 31.0 to 57.0 degrees Celsius seen | measured |
| computer-cpu-therm | Temperature | /sys/class/thermal/thermal_zone1/temp | thousandths of a degree Celsius | 27.5 to 52.5 degrees Celsius seen | measured |
| computer-gpu-therm | Temperature | /sys/class/thermal/thermal_zone2/temp | thousandths of a degree Celsius | 26.5 to 49.5 degrees Celsius seen | measured |
| computer-pll-therm | Temperature | /sys/class/thermal/thermal_zone3/temp | thousandths of a degree Celsius | 24.5 to 49.0 degrees Celsius seen | measured |
| computer-pmic-die | Temperature | /sys/class/thermal/thermal_zone4/temp | thousandths of a degree Celsius | always 50.0 degrees Celsius seen | measured |
| computer-power-monitor | Voltage of three supplies | /sys/bus/i2c/drivers/ina3221x/6-0040/iio:device0/in_voltage0_input, and the same with 1 and 2 | mV | 4520 to 5264 seen at input 0 (measured) | part maker's document |
| computer-power-monitor | Current of three supplies | /sys/bus/i2c/drivers/ina3221x/6-0040/iio:device0/in_current0_input, and the same with 1 and 2 | mA | up to 1720 seen at input 0 (measured) | part maker's document |
| computer-power-monitor | Power of three supplies | /sys/bus/i2c/drivers/ina3221x/6-0040/iio:device0/in_power0_input, and the same with 1 and 2 | mW | unknown (read it from the robot while it is switched on) | part maker's document |
| computer-fan-speed | Fan speed | /sys/devices/pwm-fan/rpm_measured | turns per minute, by the name of the file | always 0 seen | measured |
| wonderecho-pro-microphone | Recorded sound | sound card listed as "USB PnP Audio Device", device 0 (Hiwonder's document) | does not apply | unknown (read it from the robot while it is switched on) | Hiwonder's document |
| wonderecho-pro-microphone | Sound played by the loudspeaker of the box | sound card listed as "USB PnP Audio Device", device 0 (inferred) | does not apply | unknown (read it from the robot while it is switched on) | Hiwonder's document |
| wonderecho-pro-microphone | Wake word and recognized commands | /dev/ring_mic | does not apply | the wake word, falling asleep, and 8 commands for moving | Hiwonder's code |
| six-microphone-array | Direction of the wake word | `/awake_node/angle` | degrees | 0 to 359 (Hiwonder's code) | Hiwonder's code |
| six-microphone-array | Sound after noise reduction | sound device hw:CARD=XFMDPV0018,DEV=0 | does not apply | unknown (read it from the robot while it is switched on) | Hiwonder's code |
| usb-camera | Color picture | `/depth_cam/rgb/image_raw` | does not apply | 0 to 255 | Hiwonder's code |
<!-- END GENERATED -->

To decode a reading you also need its format, and the value that marks a missing one. For the lidar, the depth camera, the IMU and the microphones these are on their own pages. For the sensors told here they are in this fold:

<details>
<summary>Format, size, rate and missing values of the 15 readings told on this page, with remarks</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-streams.yaml columns=sensor,stream,size,format,rate_hz,no_reading_value where=page:hardware/sensors.md -->
| Sensor | Stream | Size | Format | Rate at the sensor (Hz) | Value for no reading |
|---|---|---|---|---|---|
| battery-voltage | Supply voltage | does not apply | std_msgs/msg/UInt16: 16-bit whole number | 0.95 (measured) | none (Hiwonder's code) |
| servo-position | Position of one servo | does not apply | 16-bit whole number with sign | does not apply | none, but the third byte of the reply, after the servo ID and the subcommand, is not 0 if the reading failed (Hiwonder's code) |
| servo-temperature | Temperature of one servo | does not apply | 8-bit whole number | does not apply | none, but the third byte of the reply, after the servo ID and the subcommand, is not 0 if the reading failed (Hiwonder's code) |
| servo-voltage | Supply voltage at one servo | does not apply | 16-bit whole number | does not apply | none, but the third byte of the reply, after the servo ID and the subcommand, is not 0 if the reading failed (Hiwonder's code) |
| gamepad | Buttons and sticks | 8 axes and 16 buttons | sensor_msgs/msg/Joy: axes as 32-bit floating point, buttons as 0 or 1 | 20 (measured) | none; every value is 0 when no gamepad is in use (measured) |
| computer-ao-therm | Temperature | does not apply | whole number as text, in steps of 500 | does not apply | unknown (read it from the robot while it is switched on) |
| computer-cpu-therm | Temperature | does not apply | whole number as text, in steps of 500 | does not apply | unknown (read it from the robot while it is switched on) |
| computer-gpu-therm | Temperature | does not apply | whole number as text, in steps of 500 | does not apply | unknown (read it from the robot while it is switched on) |
| computer-pll-therm | Temperature | does not apply | whole number as text, in steps of 500 | does not apply | unknown (read it from the robot while it is switched on) |
| computer-pmic-die | Temperature | does not apply | whole number as text | does not apply | unknown (read it from the robot while it is switched on) |
| computer-power-monitor | Voltage of three supplies | 3 values: 0 is the module's input (POM_5V_IN), 1 the graphics unit (POM_5V_GPU), 2 the processor cores (POM_5V_CPU) | whole number as text | does not apply | unknown (read it from the robot while it is switched on) |
| computer-power-monitor | Current of three supplies | 3 values: 0 is the module's input (POM_5V_IN), 1 the graphics unit (POM_5V_GPU), 2 the processor cores (POM_5V_CPU) | whole number as text | does not apply | unknown (read it from the robot while it is switched on) |
| computer-power-monitor | Power of three supplies | 3 values: 0 is the module's input (POM_5V_IN), 1 the graphics unit (POM_5V_GPU), 2 the processor cores (POM_5V_CPU) | whole number as text | does not apply | unknown (read it from the robot while it is switched on) |
| computer-fan-speed | Fan speed | does not apply | whole number as text | does not apply | 0 (inferred) |
| usb-camera | Color picture | 640 x 480 | sensor_msgs/msg/Image, made from YUYV pictures | 30 | none |

- **battery-voltage:** The value falls by some tenths of a volt while the robot walks and recovers when it stops. It is smoothed on the control board, so it follows a sudden change only after about a second. A comment in the maker's library calls the unit mAh; it is mV.
- **servo-position:** Sent only when asked for, one servo at a time. The topics `/controller_manager/servo_states` and `/joint_states` do not hold this reading: they repeat the last command.
- **servo-temperature:** Sent only when asked for, one servo at a time.
- **servo-voltage:** Sent only when asked for. Read it through the control board with the robot's programs stopped, never through ROS: the ROS request for it ends the program that drives the servos.
- **gamepad:** The rate is that of the reports from the control board; fewer messages leave on the topic (hardware/display-and-controls.md, Gamepad). No gamepad was used in any reading, so only the zero state has been seen. The control board's packet also tells when a stick is pressed down and when the direction pad is pushed to a corner; the maker's library does not pass these on.
- **computer-ao-therm:** Read the file on the computer whenever a value is wanted.
- **computer-cpu-therm, computer-gpu-therm, computer-pll-therm, computer-pmic-die:** Read in the same way as AO-therm.
- **computer-power-monitor:** By NVIDIA's guide. The names of the three inputs are those that the maker's system gives in the files rail_name_0 to rail_name_2. Only an administrator can read the files. Inputs 1 and 2 were read only once, under another system than the maker's with little to do: 4888 mV and 8 mA at input 1, 4920 mV and 64 mA at input 2. NVIDIA warns that writing to any of the files in this folder can damage the module. The lowest and the highest values were read under another system than the maker's; under the maker's system input 0 gave 4792 mV to about 4880 mV and up to 1072 mA.
- **usb-camera:** What the maker's settings ask of the camera; the examined robot does not have it. The topic has the same name as the depth camera's, but the picture is 80 rows higher.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Where each one sits

You need the place when you look for a sensor on the robot, or turn its readings into directions seen from the body. Find the sensor on the left. The third column says which board or limb to look at. The lidar, the depth camera and the IMU also have a position in millimeters and a rotation, on [mechanical](mechanical.md#sensor-positions). The body axes are defined in
[conventions](../overview/conventions.md#units-axes-and-number-formats), and how the frames hang together is on [sensor interfaces](../api/sensor-interfaces.md#coordinate-frames).

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,measures,location,fitted,known_by notes=no -->
| Sensor | Measures | Location | On the examined robot | Known by |
|---|---|---|---|---|
| Lidar | Distance to the nearest surface, and strength of the returned light, all around the robot in one plane. | At the front of the body, below the base of the arm. (Hiwonder's code) | fitted | measured |
| Depth camera | Color, infrared light, and distance for each point of the picture. An infrared camera sees a pattern of dots that the camera projects, and the camera works out the distances itself. | On the arm, on the link that joint 4 moves (link4), so it moves with the arm. (Hiwonder's code) | fitted | measured |
| IMU (inertial sensor) | Acceleration and turning rate, each along three axes. | On the control board, inside the body. (Hiwonder's schematic) | fitted | measured |
| Battery voltage measurement | Supply voltage of the control board behind its power switch, which is the battery voltage while the robot runs on the battery. | On the control board: two resistors, R27 and R26, divide the voltage and feed pin PB0 of the microcontroller. | fitted | Hiwonder's schematic |
| Servo position (one in each of the 24 servos) | Position of the servo's output shaft, by a potentiometer inside the servo. | Inside each servo. | fitted | measured |
| Servo temperature (one in each of the 24 servos) | Temperature inside the servo. | Inside each servo. | fitted | measured |
| Servo voltage (one in each of the 24 servos) | Supply voltage at the servo. | Inside each servo. | fitted | measured |
| Wireless gamepad with its receiver | Buttons and sticks of the hand controller. | The receiver plugs into the USB socket of the control board marked USB-OTG, not into the computer. | fitted (inferred) | Hiwonder's document |
| Computer temperature, AO-therm | Temperature of the part of the processor that is always on. | Inside the processor of the computer module. | fitted | measured |
| Computer temperature, CPU-therm | Temperature of the processor cores. | Inside the processor of the computer module. | fitted | measured |
| Computer temperature, GPU-therm | Temperature of the graphics unit. | Inside the processor of the computer module. | fitted | measured |
| Computer temperature, PLL-therm | Temperature of the clock circuits of the processor. | Inside the processor of the computer module. | fitted | measured |
| Computer temperature, PMIC-Die | Temperature of the chip that makes the module's supply voltages. | Inside the power supply chip of the computer module. | fitted | measured |
| Computer power monitor | Voltage and current of three supplies of the computer module: its whole input, the graphics unit and the processor cores. | On the computer module. | fitted | measured |
| Computer fan speed | Turning speed of the computer's fan. | A signal of the fan, counted by the computer. | fitted (measured) | measured |
| Microphone of the WonderEcho Pro voice box | Sound, and by itself the wake word and fixed spoken commands. | In the voice box, which is screwed to the four inner holes of the top metal sheet and has a loudspeaker as well. | in-kit-not-connected (measured) | Hiwonder's document |
| Six-microphone array | Sound from all directions, and the direction from which the wake word was spoken. | Screwed to the four outer holes of the top metal sheet with four screws. The maker's robot model draws it there, with the middle of the ring 38.4 mm behind the origin of base_link and the ring board 110 mm above it. | other-kit | Hiwonder's document |
| Color camera without depth (USB) | Color pictures. | On the arm, in place of the depth camera. (Hiwonder's document) | other-kit | Hiwonder's document |
<!-- END GENERATED -->

In the column "On the examined robot", `in-kit-not-connected` means that the sensor came with the robot but was not plugged in, and `other-kit` that it is sold only with another kit.

The next fold is for ordering a spare or finding a data sheet. "Part" is the part that is the sensor or holds it, with its maker and model on [components](components.md).

<details>
<summary>Part, chip, documents and page of all 18 sensors, with remarks</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensors.yaml columns=name,component,chip,page,references,origin -->
| Sensor | Part | Chip | Page | Documents | Origin |
|---|---|---|---|---|---|
| Lidar | lidar | does not apply | [hardware/lidar.md](lidar.md) | [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([entry](../overview/references.md#ldrobot-ld19-development-manual)); [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([entry](../overview/references.md#ldrobot-ld19-data-sheet)); [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([entry](../overview/references.md#ldrobot-stl-19p-data-sheet)); [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([entry](../overview/references.md#ldrobot-ldlidar-ros2-source)); [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) ([entry](../overview/references.md#maker-manual-chapter-3)) | off the shelf |
| Depth camera | depth-camera | does not apply | [hardware/depth-camera.md](depth-camera.md) | [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([entry](../overview/references.md#deptrum-aurora-930-data-sheet)); [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([entry](../overview/references.md#maker-aurora-930-introduction)); [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([entry](../overview/references.md#maker-depth-camera-introduction)); [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([entry](../overview/references.md#maker-aurora-930-ros-guide)); [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) | off the shelf |
| IMU (inertial sensor) | control-board | control-board-imu | [hardware/imu.md](imu.md) | [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([entry](../overview/references.md#qst-qmi8658a-data-sheet)); [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-2)); [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([entry](../overview/references.md#maker-control-board-firmware)); [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([entry](../overview/references.md#lewisxhe-sensorlib-source)); [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([entry](../overview/references.md#cosmo0511-rospider-measurements)) | off the shelf |
| Battery voltage measurement | control-board | does not apply | [hardware/sensors.md](sensors.md) | [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([entry](../overview/references.md#maker-schematic)); [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([entry](../overview/references.md#maker-control-board-firmware)) | custom (Hiwonder) |
| Servo position (one in each of the 24 servos) | bus-servos | does not apply | [hardware/sensors.md](sensors.md) | [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([entry](../overview/references.md#maker-hx-35h-user-manual)); [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([entry](../overview/references.md#maker-hts-20h-user-manual)); [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([entry](../overview/references.md#maker-hx-12h-user-manual)) | off the shelf |
| Servo temperature (one in each of the 24 servos) | bus-servos | does not apply | [hardware/sensors.md](sensors.md) | [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([entry](../overview/references.md#maker-hx-35h-user-manual)); [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([entry](../overview/references.md#maker-hts-20h-user-manual)); [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([entry](../overview/references.md#maker-hx-12h-user-manual)) | off the shelf |
| Servo voltage (one in each of the 24 servos) | bus-servos | does not apply | [hardware/sensors.md](sensors.md) | [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([entry](../overview/references.md#maker-hx-35h-user-manual)); [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([entry](../overview/references.md#maker-hts-20h-user-manual)); [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([entry](../overview/references.md#maker-hx-12h-user-manual)) | off the shelf |
| Wireless gamepad with its receiver | gamepad | does not apply | [hardware/sensors.md](sensors.md) | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([entry](../overview/references.md#maker-control-board-firmware)) | unknown |
| Computer temperature, AO-therm | computer-module | computer-module-processor | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Computer temperature, CPU-therm | computer-module | computer-module-processor | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Computer temperature, GPU-therm | computer-module | computer-module-processor | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Computer temperature, PLL-therm | computer-module | computer-module-processor | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Computer temperature, PMIC-Die | computer-module | computer-module-power-management | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)); [MAX77620 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt) ([entry](../overview/references.md#linux-max77620-binding)) | off the shelf |
| Computer power monitor | computer-module | computer-module-power-monitor | [hardware/sensors.md](sensors.md) | [INA3221 data sheet](https://www.ti.com/lit/ds/symlink/ina3221.pdf) ([entry](../overview/references.md#ti-ina3221-data-sheet)); [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Computer fan speed | computer-fan | does not apply | [hardware/sensors.md](sensors.md) | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf |
| Microphone of the WonderEcho Pro voice box | wonderecho-pro | does not apply | [hardware/sound.md](sound.md) | [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([entry](../overview/references.md#maker-wonderecho-pro-introduction)); [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([entry](../overview/references.md#maker-wonderecho-pro-overview)); [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([entry](../overview/references.md#chipintelli-ci1302-data-sheet)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | off the shelf |
| Six-microphone array | six-microphone-array | does not apply | [hardware/sound.md](sound.md) | [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([entry](../overview/references.md#maker-ring-microphone-lesson)); [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)); [JetRover voice chapter](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html) ([entry](../overview/references.md#maker-jetrover-voice-course)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | unknown |
| Color camera without depth (USB) | usb-camera | does not apply | [hardware/sensors.md](sensors.md) | [Hiwonder's manual, chapter 4](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html) ([entry](../overview/references.md#maker-manual-chapter-4)); [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) ([entry](../overview/references.md#maker-usb-camera-introduction)); [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([entry](../overview/references.md#ros-usb-cam-source)) | unknown |

- **Lidar:** It reaches the computer over a serial line, opened as /dev/lidar. By the LD19 data sheet it only sends; it takes no commands. Which model it is has not been read off its label. For LD19: the maker's manual, and the product name LDLiDAR_LD19 in the launch file that starts its driver. For STL-19P: the maker's product page, and the measured 5000 readings a second, the figure in LDROBOT's data sheet for that model, where the LD19 gives 4500.
- **Depth camera:** On 2026-12-28 the camera gave its name as Aurora 930 and its firmware version as 2.0.8. The pictures name two other frames, depth_camera_link for distance and points and rgb_camera_link for color. The maker's launch file puts both at the same point as depth_cam_link and turns them so that z points along the view, x to the right and y down. The camera driver also publishes the place of rgb_camera_link, about 10 mm from depth_camera_link, from the calibration of the camera. So this frame is published twice with different places; a program that asked on 2026-12-29 got no distance between the two.
- **IMU (inertial sensor):** The sensor's x axis points to the robot's right side, its y axis to the front and its z axis up, so its axes are not those of the body. The maker's robot model, the drawing in its manual and the arrows printed on the board agree, and a student team found the same by tilting its own ROSpider. The examined robot agrees: on 2026-12-31 it tilted its body with its own legs by 6 to 8 degrees and turned, on its battery, with another program than the maker's in command, and all three axes and their signs came out so.
- **Battery voltage measurement:** With the computer on a wall supply and the control board fed only through the USB data cable, the reading was 3.41 to 3.48 V on 2026-12-29. That is not the battery's voltage.
- **Wireless gamepad with its receiver:** The reports show that a receiver is connected, not that a gamepad is switched on: without a gamepad all values are zero. By the firmware file the board accepts only receivers with the USB numbers 2563:0526 and 2563:0575. By the manual the gamepad goes to sleep if it is not connected within 30 seconds or not used for 5 minutes; START wakes it.
- **Computer temperature, CPU-therm:** The system also lists thermal-fan-est. That is not a sensor but an average of CPU-therm and GPU-therm from which the fan is controlled.
- **Computer temperature, PMIC-Die:** It read exactly 50.0 degrees Celsius in every reading taken on 2026-12-28 and 2026-12-29, whatever the other temperatures were. Do not use it as a measurement.
- **Computer fan speed:** The maker's system offers the reading but it was 0 every time, also while the fan was driven at 80 on 2026-12-29. The fan does report its speed, because another system read 1114 turns a minute at the lower setting 64 the same day. Do not take the 0 for a fan that stands still.
- **Microphone of the WonderEcho Pro voice box:** Packed with the Advanced kit, which is the examined robot's kit. The computer's own sound devices are HDMI output and unused internal links; the computer has no microphone or loudspeaker.
- **Six-microphone array:** Packed with the Ultimate kit. It is made of two boards, a ring with six microphones and a processing board named R818 with software of iFLYTEK. The bare boards connect with two USB cables, one for sound and one for commands. In the robot's housing the manual shows only one cable, from a USB-C socket underneath to the lower right USB socket of the computer, so a hub probably sits inside (inferred). The maker does not name the manufacturer of the boards.
- **Color camera without depth (USB):** The Starter kit has it instead of the depth camera. The examined robot has the depth camera, and its computer lists no other camera.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Accuracy and limits

The figures that matter most stand in the sections above. These tables hold all of them: what the documents promise, what each figure holds for, and the two things that were measured.

<details>
<summary>All 22 stated figures: minimum, typical and maximum</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,minimum,typical,maximum,unit,known_by where=page:hardware/sensors.md,kind:specified -->
| Sensor | Quantity | Minimum | Typical or stated | Maximum | Unit | Known by |
|---|---|---|---|---|---|---|
| battery-voltage | Error from the voltage reference and the two resistors | does not apply | does not apply | 4.3 | percent, either way | inferred |
| servo-position | Position range, HX-35H | 0 | 1000 counts are 240 degrees, so 1 count is 0.24 degrees | 1000 | counts | Hiwonder's document |
| servo-position | Accuracy, HX-35H | does not apply | 0.3 | does not apply | degrees | Hiwonder's document |
| servo-position | Position range, HTS-20H | 0 | 1000 counts are 240 degrees, so 1 count is 0.24 degrees | 1000 | counts | Hiwonder's document |
| servo-position | Accuracy, HTS-20H | does not apply | 0.2 | does not apply | degrees | Hiwonder's document |
| servo-position | Position range, HX-12H | 0 | 1000 counts are 240 degrees, so 1 count is 0.24 degrees | 1000 | counts | Hiwonder's document |
| servo-position | Accuracy, HX-12H | does not apply | 0.3 | does not apply | degrees | Hiwonder's document |
| servo-temperature | Accuracy of the temperature reading | does not apply | unknown (ask Hiwonder) | does not apply | degrees Celsius | unknown |
| servo-voltage | Accuracy of the voltage reading | does not apply | unknown (ask Hiwonder) | does not apply | mV | unknown |
| computer-cpu-therm | Temperatures at which the computer protects itself | does not apply | 97.0 slows down by software, 100.5 slows down by hardware, 102.0 shuts down, 102.5 is cut off | does not apply | degrees Celsius | part maker's document |
| computer-gpu-therm | Temperatures at which the computer protects itself | does not apply | 97.5 slows down by software, 101.0 slows down by hardware, 102.5 shuts down, 103.0 is cut off | does not apply | degrees Celsius | part maker's document |
| computer-pmic-die | Temperature at which the computer is cut off | does not apply | 120 | does not apply | degrees Celsius | part maker's document |
| computer-power-monitor | Voltage it can measure | 0 | does not apply | 26 | V | part maker's document |
| computer-power-monitor | Smallest step, voltage | does not apply | 8 | does not apply | mV | part maker's document |
| computer-power-monitor | Offset, voltage | -16 | +-8 | 16 | mV | part maker's document |
| computer-power-monitor | Smallest step of the voltage across the resistor in which it measures current | does not apply | 40 | does not apply | uV | part maker's document |
| computer-power-monitor | Offset of the voltage across that resistor | -80 | +-40 | 80 | uV | part maker's document |
| computer-power-monitor | Error of the scale, voltage and current | does not apply | 0.1 | 0.25 | percent | part maker's document |
| usb-camera | Largest picture and its rate | does not apply | 640 x 480 at 30 pictures per second | does not apply | pixels | Hiwonder's document |
| usb-camera | Field of view, corner to corner | does not apply | 70, 130 or 170, by lens | does not apply | degrees | Hiwonder's document |
| usb-camera | Distance of objects | 30 | does not apply | does not apply | cm | Hiwonder's document |
| usb-camera | Supply voltage | 4.75 | 5 | 5.25 | V | Hiwonder's document |

- **battery-voltage:** The report has not been compared with a meter. Reasoning: The firmware takes the chip's internal reference as exactly 1.21 V, while the chip's data sheet allows 1.18 to 1.24 V, which is 2.5 percent. Two resistors of 1 percent add up to 1.8 percent. The error of the converter itself is left out.
- **computer-cpu-therm:** When it starts, the examined computer reports the same two hardware limits.
- **usb-camera:** Hiwonder sells the camera with three lenses and recommends the one of 170 degrees for robot arms. It does not say which the Starter kit has.
- **usb-camera:** The document states 5 V, 5 percent either way.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Conditions of each figure, and where it is stated</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,part_model,conditions,evidence where=page:hardware/sensors.md,kind:specified notes=no -->
| Sensor | Quantity | Model the figure is for | Conditions | Evidence |
|---|---|---|---|---|
| battery-voltage | Error from the voltage reference and the two resistors | STM32F407 and the resistors R26 and R27 | worst case; -40 to 105 degrees Celsius | [st-stm32f407-data-sheet](../overview/references.md#st-stm32f407-data-sheet) table 72; [maker-schematic](../overview/references.md#maker-schematic) sheet 2, R26 and R27; [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0800F028 |
| servo-position | Position range, HX-35H | HX-35H | does not apply | [maker-hx-35h-user-manual](../overview/references.md#maker-hx-35h-user-manual) section 2 |
| servo-position | Accuracy, HX-35H | HX-35H | The manual does not say whether this is the accuracy of the reading or of reaching a position | [maker-hx-35h-user-manual](../overview/references.md#maker-hx-35h-user-manual) section 2 |
| servo-position | Position range, HTS-20H | HTS-20H | does not apply | [maker-hts-20h-user-manual](../overview/references.md#maker-hts-20h-user-manual) section 2 |
| servo-position | Accuracy, HTS-20H | HTS-20H | The manual does not say whether this is the accuracy of the reading or of reaching a position | [maker-hts-20h-user-manual](../overview/references.md#maker-hts-20h-user-manual) section 2 |
| servo-position | Position range, HX-12H | HX-12H | does not apply | [maker-hx-12h-user-manual](../overview/references.md#maker-hx-12h-user-manual) section 2.1 |
| servo-position | Accuracy, HX-12H | HX-12H | The manual does not say whether this is the accuracy of the reading or of reaching a position | [maker-hx-12h-user-manual](../overview/references.md#maker-hx-12h-user-manual) section 2.1 |
| servo-temperature | Accuracy of the temperature reading | does not apply | does not apply | none |
| servo-voltage | Accuracy of the voltage reading | does not apply | does not apply | none |
| computer-cpu-therm | Temperatures at which the computer protects itself | Jetson Nano | does not apply | [nvidia-jetson-nano-power-guide](../overview/references.md#nvidia-jetson-nano-power-guide) section "Thermal Specifications"; pending: reading of 2026-12-29, kernel-messages.txt, the lines of tegra_soctherm on cpu |
| computer-gpu-therm | Temperatures at which the computer protects itself | Jetson Nano | does not apply | [nvidia-jetson-nano-power-guide](../overview/references.md#nvidia-jetson-nano-power-guide) section "Thermal Specifications" |
| computer-pmic-die | Temperature at which the computer is cut off | Jetson Nano | does not apply | [nvidia-jetson-nano-power-guide](../overview/references.md#nvidia-jetson-nano-power-guide) section "Thermal Specifications" |
| computer-power-monitor | Voltage it can measure | INA3221 | does not apply | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| computer-power-monitor | Smallest step, voltage | INA3221 | does not apply | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| computer-power-monitor | Offset, voltage | INA3221 | does not apply | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| computer-power-monitor | Smallest step of the voltage across the resistor in which it measures current | INA3221 | does not apply | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| computer-power-monitor | Offset of the voltage across that resistor | INA3221 | does not apply | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| computer-power-monitor | Error of the scale, voltage and current | INA3221 | The resistor adds its own error to the current | [ti-ina3221-data-sheet](../overview/references.md#ti-ina3221-data-sheet) section 6.5 |
| usb-camera | Largest picture and its rate | Hiwonder's USB cameras | format YUY2 | [maker-usb-camera-introduction](../overview/references.md#maker-usb-camera-introduction) pages 2 and 3 |
| usb-camera | Field of view, corner to corner | Hiwonder's USB cameras | does not apply | [maker-usb-camera-introduction](../overview/references.md#maker-usb-camera-introduction) page 1 |
| usb-camera | Distance of objects | Hiwonder's USB cameras | fixed focus, which can be changed by turning the lens | [maker-usb-camera-introduction](../overview/references.md#maker-usb-camera-introduction) page 2 |
| usb-camera | Supply voltage | Hiwonder's USB cameras | fed through its USB cable | [maker-usb-camera-introduction](../overview/references.md#maker-usb-camera-introduction) page 2 |
<!-- END GENERATED -->

</details>

<details>
<summary>The two measured figures, with conditions and evidence</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-specifications.yaml columns=sensor,quantity,measured_value,unit,conditions,evidence where=page:hardware/sensors.md,kind:measured -->
| Sensor | Quantity | Measured | Unit | Conditions | Evidence |
|---|---|---|---|---|---|
| battery-voltage | Agreement with the voltages that the servos report | 11031 on the board; 11000 to 11178 at the servos | mV | Read one after the other on 2026-12-28, robot standing, programs stopped; no meter was used | pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, battery_mv and voltage_mv |
| computer-cpu-therm | Smallest step of the reading | 0.5 | degrees Celsius | All readings of the four processor temperatures on 2026-12-28 | pending: reading of 2026-12-28, jetson-sensors.csv of all six runs |
<!-- END GENERATED -->

</details>

### Settings

These are the numbers fixed in a circuit, in firmware, in a program's scale factor or in a calibration file, for the sensors told on this page. Four of the six lie in the control board's circuit
or firmware, so a program on the computer cannot change them. The other two are files on the computer: the scale of the gamepad's sticks and the calibration of the USB camera. A change
there takes effect when the driver starts again. ROS 2 parameters are on [ROS 2 parameters](../api/ros2-parameters.md).

<details>
<summary>The six settings: value and effect</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=sensor,setting,value,unit,effect,known_by where=page:hardware/sensors.md -->
| Sensor | Setting | Value as shipped | Unit | Effect | Known by |
|---|---|---|---|---|---|
| battery-voltage | Voltage divider R27 and R26 | 1/11 | does not apply | Brings the supply voltage down to what the microcontroller can measure: 12.6 V becomes 1.15 V. | Hiwonder's schematic |
| battery-voltage | From converter readings to millivolts | 1210 / (reading of the internal reference) x (reading of PB0) x 11 | mV | Measures against the microcontroller's own reference of 1.21 V, so the board's 3.3 V supply does not matter. The 11 undoes the voltage divider. A result above 20000 counts as 0. | Hiwonder's firmware file |
| battery-voltage | Smoothing of the supply voltage | 95 percent of the old value and 5 percent of the new reading, every 50 ms | does not apply | Evens out short dips. After a sudden change the report has covered about two thirds of it after one second. | Hiwonder's firmware file |
| gamepad | Stick travel to -1 to 1 | 1/127 for positive, 1/128 for negative values | does not apply | Turns the whole numbers of the sticks into -1 to 1. The left-right direction of both sticks is reversed, so that left is positive. | Hiwonder's code |
| gamepad | Shortest time between two questions to the receiver | 50 | ms | The receiver is asked no more often than this. The time that the receiver itself names is used only if it is longer. | Hiwonder's firmware file |
| usb-camera | camera_info.yaml | Focal length, center and distortion of a 640 x 480 picture | does not apply | Fills the calibration message of the USB camera. The depth camera does not use it, so on a robot with the depth camera the file has no effect. | Hiwonder's code |

- **battery-voltage:** The report to the computer is already in millivolts of the supply.
- **gamepad:** By its firmware file the control board turns the 0 to 255 of a stick into the whole numbers, right and up counting as positive. The two axes are turned differently, right being the value less 128 and up 127 less the value (rebuild/control-board-firmware-design.md). That the receiver sends 0 for left and up is the usual way of gamepads and was not checked; no gamepad was used.
- **gamepad:** By this setting no more than 20 reports a second should come. Two counts of 3.5 seconds on the examined robot agree with that. A third, of 3 seconds, gave 23.7 a second, which is not explained. Build for 20.
- **usb-camera:** The examined robot's copy holds other values than the maker's public one.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Where each is set, what applies it, and when a change takes effect</summary>

<!-- BEGIN GENERATED table file=data/hardware/sensor-settings.yaml columns=sensor,setting,kind,set_in,applied_by,takes_effect,one_unit_only where=page:hardware/sensors.md notes=no -->
| Sensor | Setting | Kind | Set in | Applied by | Takes effect | For one unit only |
|---|---|---|---|---|---|---|
| battery-voltage | Voltage divider R27 and R26 | scale-factor | resistors on the control board, 100 kilohms above 10 kilohms, 1 percent each | the circuit; the firmware multiplies back | firmware-only | no |
| battery-voltage | From converter readings to millivolts | firmware | the control board's firmware | the control board's firmware | firmware-only | no |
| battery-voltage | Smoothing of the supply voltage | firmware | the control board's firmware | the control board's firmware | firmware-only | no |
| gamepad | Stick travel to -1 to 1 | scale-factor | src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py | the control board library, function get_gamepad | driver-restart | no |
| gamepad | Shortest time between two questions to the receiver | firmware | the control board's firmware | the control board's firmware | firmware-only | no |
| usb-camera | camera_info.yaml | calibration-file | /home/ubuntu/ros2_ws/src/peripherals/config/camera_info.yaml in the container | the USB camera driver (usb_cam) | driver-restart | yes |
<!-- END GENERATED -->

</details>

### Only on robots without the depth camera

The Starter kit has a plain USB camera on the arm in place of the depth camera. It gives color pictures but no distances. The examined robot does not have it. Everything else about this
camera that is known stands in the tables above, in the rows named `usb-camera`.

#### The USB camera's driver

The driver makes the color picture under the same topic names as the depth camera's, so the other programs need no change. Only the picture is 80 rows higher. The kind of camera and its lens are not
known. Any USB camera that Linux serves as a video device and that gives YUYV pictures of 640 x 480 at 30 a second meets the settings. The program is `usb_cam_node_exe` of the package `usb_cam` 0.8.1, with the node name `usb_cam`.

<details>
<summary>The parameters with which the USB camera's driver is started</summary>

| Parameter | Value |
|---|---|
| `video_device` | `/dev/video0` |
| `framerate` | 30.0 |
| `io_method` | `mmap` |
| `frame_id` | `camera` |
| `camera_name` | `usb_cam` |
| `camera_info_url` | `package://peripherals/config/camera_info.yaml` |
| `pixel_format` | `yuyv2rgb`, set by the launch file; the settings file says `yuyv` |
| `av_device_format` | `YUV422P` |
| `image_width`, `image_height` | 640, 480 |
| `auto_white_balance`, `white_balance` | true, 4000 |
| `autoexposure`, `exposure` | true, 100 |
| `autofocus`, `focus` | false, -1 |
| `brightness`, `contrast`, `saturation`, `sharpness`, `gain` | -1 each, which leaves the camera's own value |

</details>

The launch file, which starts the driver with these settings, also renames its topics. It renames `image_raw` to `/depth_cam/rgb/image_raw`, `image_raw/compressed` to `/depth_cam/rgb/image_compressed`,
`image_raw/compressedDepth` to `/depth_cam/rgb/compressedDepth`, `image_raw/theora` to `/depth_cam/rgb/image_raw/theora`, and `camera_info` to `/depth_cam/rgb/camera_info`.

How this is known: the robot's own `usb_cam_param.yaml` and `usb_cam.launch.py` in the package `peripherals`, read; never run on the examined robot, which has the depth camera.

**Next:** [sensor interfaces](../api/sensor-interfaces.md), to read a first value yourself, or [lidar](lidar.md) and [depth camera](depth-camera.md), to learn what the two sensors that look outward can and cannot see.

## Open questions

None of these gaps keeps you from using the sensors. They matter if you need exact values: the delay of each reading is not known, and the power
monitor's inputs for the graphics unit and the processor cores were read only once, with little to do. A sensor that no document mentions may still turn up when the robot is taken apart.

<details>
<summary>Values not yet known, by how they can be found out</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/sensors.yaml,data/hardware/sensor-streams.yaml,data/hardware/sensor-specifications.yaml,data/hardware/sensor-settings.yaml where=page:hardware/sensors.md -->
**Read it from the robot while it is switched on** (9)

- `data/hardware/sensor-streams.yaml` computer-ao-therm, computer-cpu-therm, computer-gpu-therm, computer-pll-therm, computer-pmic-die, computer-power-voltage, computer-power-current, computer-power-power, no reading value
- `data/hardware/sensor-streams.yaml` computer-power-power, range: these files have not been read under the maker's system; under another system the power at input 0 reached 8.7 W (hardware/computer-supply.md)

**Ask Hiwonder** (4)

- `data/hardware/sensor-specifications.yaml` servo-temperature-accuracy, servo-voltage-accuracy: the whole record
- `data/hardware/sensor-specifications.yaml` servo-temperature-accuracy, servo-voltage-accuracy, typical: no document of the servos states it
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **All sensors:** look for sensors that no document mentions, on every board and inside the body, and enter each one found.
- TODO(teardown-measure): **Where each one sits:** measure the position of each sensor on the body.
- TODO(robot-on): **The computer's own sensors:** with the maker's programs running on the battery, read the power monitor as administrator, and only read it, while the robot stands and while it walks; read its inputs 1 and 2 and the files of the power too.
- TODO(robot-on): **Time stamps:** measure the delay from an event to the message that shows it, for each sensor.
- TODO(ask-maker): **All sensors:** ask which sensors differ between the kits and between the computer versions.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>40 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>22 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py function pub_imu_data
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py imu_queue and function packet_report_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_temp
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_vin
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function get_gamepad
  - src/xf_mic_asr_offline/scripts/awake_node.py class CircleMic
  - src/xf_mic_asr_offline/include/record_param.h RECORD_DEVICE_NAME and params
  - src/xf_mic_asr_offline/src/voice_control.cpp SND_PCM_FORMAT_S16_LE
  - src/peripherals/config/usb_cam_param.yaml
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py function bus_servo_read_and_unpack
  - src/peripherals/launch/include/ld19.launch.py product_name
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint1
  - src/peripherals/launch/include/aurora930.launch.py static_transform_publisher
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro
  - src/peripherals/config/usb_cam_param.yaml camera_info_url

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheet 2, U3
  - sheet 2, R26 and R27, and sheet 1, net VBAT_DAC
  - sheet 2, R26 and R27
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>8 places cited</summary>

  - section 1.8.2.6
  - section 1.8.2.4, page 98
  - section 1.2.2.4, page 32
  - section 1.2.1
  - section 1.3.5.1, page 56
  - section 1.1.2
  - section 1.8.2.5, page 99
  - section 1.1.1

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 64
- [Hiwonder's manual, chapter 3](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/3_LiDAR_Course.html) ([details](../overview/references.md#maker-manual-chapter-3))
- [Hiwonder's manual, chapter 4](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html) ([details](../overview/references.md#maker-manual-chapter-4))
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9))
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>14 places cited</summary>

  - address 0x0800FAB8
  - address 0x0800E8DE
  - address 0x0800E692
  - address 0x0800F098
  - address 0x0800F0D4
  - address 0x0800F028
  - address 0x0800AED6
  - address 0x0800A944
  - address 0x0800F03E
  - address 0x0800F04E
  - address 0x0800F0A4
  - address 0x0800EFD2
  - address 0x0800ABAA
  - address 0x0800AF66

  </details>

- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson))
  - page 5
  - pages 5 to 17
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](../overview/references.md#maker-ring-microphone-package))
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([details](../overview/references.md#maker-wonderecho-pro-introduction))
  - page 3
  - pages 3 and 4
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([details](../overview/references.md#maker-depth-camera-introduction))
- [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) ([details](../overview/references.md#maker-usb-camera-introduction))
  - pages 2 and 3
  - page 1
  - page 2
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
  - section 1.2
  - section 2
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual)): section 2
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual)): section 2.1
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](../overview/references.md#maker-aurora-930-introduction))
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([details](../overview/references.md#maker-wonderecho-pro-overview)): section 10.1.3.2
- [JetRover voice chapter](https://wiki.hiwonder.com/projects/JetRover/en/jetson-orin-nano/docs/9.Voice_Control_Course.html) ([details](../overview/references.md#maker-jetrover-voice-course))
- [INA3221 data sheet](https://www.ti.com/lit/ds/symlink/ina3221.pdf) ([details](../overview/references.md#ti-ina3221-data-sheet)): section 6.5
- [MAX77620 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt) ([details](../overview/references.md#linux-max77620-binding))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): table 72
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))
- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([details](../overview/references.md#lewisxhe-sensorlib-source))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet)): section 3.2
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source)): src/demo.cpp function ToLaserscanMessagePublish, start_scan_time
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet))
- [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([details](../overview/references.md#chipintelli-ci1302-data-sheet))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
  - src/ros2_device.cc function depth_frame_publish
  - src/ros2_device.cc function PointCloudFrameToColorRos
  - src/camera_parameters.cc function PublishDepthToRgbTf
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide)): section 4.3
- [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-power-guide))
  - section "Power Monitor Information"
  - section "Thermal Specifications"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([details](../overview/references.md#ros-usb-cam-source))
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): line 146

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
