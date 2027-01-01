<!--
title: Small devices
description: "Buy, make, mount and connect the small devices -- display, motion sensor, buzzer, lights, buttons, gamepad and the expansion board, with their data formats and tests."
part: rebuild
status: draft
order: 22
group: Hardware
-->
# Small devices

The small devices let the robot feel its tilt, show a text, beep, and take orders from a hand or a voice. The control board, the maker's board between battery, servos and computer, carries the motion sensor, buzzer, light and two buttons, and serves the display and the gamepad. The expansion board on the computer adds two buttons, a light and the lidar's socket. You buy display, gamepad and voice device, and you make the expansion board. The robot walks without any of them, but the lidar needs its socket. Remember one thing: a device that sends its numbers in another form raises no error. It seems dead, or the robot goes the wrong way.

This page rests on the maker's code, firmware file, schematic, robot model and documents. Only four things were measured: the motion sensor's readings, the gamepad's reports at rest, the levels of three header pins, and that the control board [reports a press](../api/control-board-serial-protocol.md) of `K1` and of `K2`, each tried once. That the buzzer sounds is reported by the robot's owner. Nobody has built from this page. So measure your own parts before you cut. Sizes marked "(model)" were worked out from the drawing of the body in the maker's robot model, and sizes marked "(photograph)" from a picture of the maker's.

Read first: [control board circuit](control-board-circuit.md) and [control board firmware design](control-board-firmware-design.md), which say how the control board drives its side of each device.

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

The drawing shows the two ways to the computer at the bottom. Four devices go through the control board's microcontroller, the chip that runs its firmware. The lidar and the voice device do not.

```mermaid
flowchart TB
  DISP[Display]
  IMU[Motion sensor]
  BUZ["Buzzer, LED1,<br/>K1 and K2"]
  PAD["Gamepad's<br/>receiver"]
  LID[Lidar]
  VOICE[Voice device]
  MCU["Control board:<br/>microcontroller"]
  EXP["Expansion board:<br/>KEY1, KEY2, LED1, sockets"]
  PC[Computer]
  MCU -->|"text, I2C,<br/>socket P02"| DISP
  IMU -->|"readings,<br/>I2C"| MCU
  BUZ <-->|pins| MCU
  PAD -->|"reports, USB"| MCU
  LID -->|"distances,<br/>serial"| EXP
  MCU <-->|"USB serial, /dev/rrc"| PC
  EXP <-->|"40-pin header"| PC
  VOICE <-->|"USB: sound<br/>and serial"| PC
```

## How it works: one push of a stick

You push the left stick of the gamepad fully forward. The pad sends its state by radio to the receiver, a USB device in the control board's socket `USB-1`. Every 50 ms the control board asks the receiver for a report. In this one the byte for up and down is `00`.

The control board takes the seven bytes it needs and turns them so that up and right are positive, so the `00` becomes `7F`, which is 127. It sends them to the computer over the USB serial line, in a packet with the function number 0x08. The function number tells the computer what a packet holds.

On the computer the board driver (`/ros_robot_controller`) takes over. It is a node, a program that belongs to ROS 2. It turns the numbers into the range -1 to 1, so 127 becomes 1.0, and reverses the sideways axes so that left is positive. Then it publishes them as a `sensor_msgs/msg/Joy` message on a topic, a [named channel](../api/ros2-basics.md) that any program can read. The gamepad program (`/joystick_control`) makes a walk of it.

The motion sensor's readings take the same way up, and the display's text takes it down. The buttons and the light of the expansion board, the lidar and the voice device do not send through the control board: programs on the computer read and switch them directly.

This has two consequences. The computer never sees the gamepad's receiver, so any gamepad will do if the control board's program understands it and sends the same seven bytes. And a sign that is wrong at one step still gives a robot that walks, but to the wrong side.

How this is known: the maker's code and firmware file, read; no stick was moved on the robot.

## What you need

These are the parts to order or make for that path and the others. The full order list is the [bill of materials](bill-of-materials.md).

| Part | What to get | How sure |
|---|---|---|
| Display | Hiwonder's 0.91 inch [display module](../overview/references.md#maker-oled-module-manual), [order number](../overview/references.md#maker-oled-module-product-page) 21090039: 128 x 32 dots, SSD1306, blue, board 50 x 20 mm, 5 V, four pins; a cable comes with it | inferred: size, dots and chip agree with the robot model and the firmware file |
| Motion sensor | QMI8658A of QST, on the control board | the type from the schematic; the A inferred, because the examined board's 114 readings a second fit its 112.1, not the 125 of the C type |
| Buzzer | MLT-8530 with transistor S8050, on the control board | schematic |
| Gamepad | two-stick wireless pad with a USB receiver of USB number `2563:0526` or `2563:0575`, or any other if you write the [conversion](#gamepad) yourself. The maker's shop sells [one with a USB receiver](../overview/references.md#maker-ps2-gamepad-product-page), order number 21090170. Its page says that the pad works only with the maker's own servo controller, and names no USB number, so try one [on a computer](#which-receiver-fits) first | case and buttons look like those in the manual's pictures; its receiver was not checked |
| Voice device, optional | the box WonderEcho Pro, or a ring of six microphones; which one, and what comes with it, is on [voice devices](voice-devices.md#what-you-need) | the maker's document |
| Expansion board | make it from [the section below](#expansion-board), or take the maker's `JetsonAdapter V1.0`; a search of the maker's shop on 2026-12-29 did not show it | seen: a photograph of the examined robot shows a board of the same outline and print; its name and version could not be read |

Leave the voice device out of the first robot, because with it every start also starts voice control. The gamepad takes two AAA cells, which no packing list names.

For the work itself you need a meter and a Linux computer with USB sockets, to try the gamepad's receiver. The one piece of ready-made software that this page adds is the Ubuntu package `ros-humble-imu-filter-madgwick` 2.1.4.

How this is known: the maker's [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 24 to 27 and 56, the documents linked in the table, and the pages under [hardware](../hardware/README.md).

## Display

The display is the first device to settle, because its window is cut into the front plate. It tells the user the hotspot's name, the network address and the battery voltage. Choose the module and cut the plate together.

### Place and fixing

In the robot model the module stands behind the front plate, which is 83.4 mm wide, 32.0 mm high (z 1.5 to 33.5) and 1.5 mm thick. The table goes from the plate inward and gives all places in millimeters in `base_link`, the [frame of the body](../overview/conventions.md#body-axes): x to the front, y to the left, z up. The outer face of the plate is at x = 120.73.

| Item (model) | Size | Middle at y, z | x |
|---|---|---|---|
| Window in the plate | 34.5 wide, 11.5 high | 0.0, 21.0 | 119.23 to 120.73 |
| Two screw holes in the plate | 4.1 in diameter | -8.0 and +8.0, 11.6 | the same |
| [Sheet](frame-body-parts.md#display-window) behind the plate, clear or colored | 37.7 wide, 21.2 high, 2.0 thick, with the same two holes | 0.0, 18.1 | 117.23 to 119.23 |
| Two spacers, one on each screw, below the glass's lower edge | drawn 7 in diameter, take 6; 2.0 thick | -8.0 and +8.0, 11.6 | 115.23 to 117.23 |
| Glass with the picture | 27.0 wide, 11.5 high, 2.0 thick; with the film on it and the end for the flat cable 30.4 wide | -2.6, 20.6; film -1.3, 20.6 | 115.23 to 117.34 |
| Board of the module | 50.0 wide, 20.0 high, 1.7 thick | 0.2, 17.6 | 113.53 to 115.23 |
| Three holes in the board | 4.2 in diameter, drawn 8.15 apart, really 8.00 | -8.0, 0.2, 8.3 at z = 11.6 | the same |
| Two nuts behind the outer holes | 7.2 by 8.2, 3.3 thick | -8.0, 8.3 at z = 11.6 | 110.23 to 113.53 |
| Socket for the cable | 12.5 long, on the back at the robot's right end, opening to the side | -21.9, 17.6 | 108.53 to 113.53 |

So two M4 screws go through plate, sheet, spacers and board into nuts behind (inferred from the holes and the nuts). The drawn stack is 10.5 mm deep with the nuts, so take M4 x 12 (a proposal). The holes sit below the window. Seen from the front, the socket is at the left end and the glass's flat cable at the right.

The model is wrong in two small points, so do not copy them:

- **The holes of the module are 16.0 mm apart, not 16.3.** The maker's own drawing of the module gives twice 8.00 mm. So the outer holes meet those of plate and sheet exactly, and the middle one stays empty.
- **A spacer of 7 mm would press on the glass.** Its edge would stand 0.2 mm above the glass's lower edge. The metal ring around each hole of the module is about 6 mm wide, so take spacers of 6 mm.

The picture then stands upright with the set-up commands of the firmware. This is inferred: it is the usual way up for a module of this kind with the settings `A1` and `C8`. The shop's pictures do not settle it, because they show the module lit with the holes above and below. If yours stands on its head, send `A0` and `C0` instead.

Before you cut the window, light all dots of your module and lay the plate over it, because the maker does not state where the active area lies on the glass. That area is 22.4 x 5.6 mm on a glass of 30.0 x 11.5 mm. By the model the window (y -17.3 to 17.3, z 15.3 to 26.8) covers only the lowest 0.4 mm of that glass, so it hides dots only if they reach the glass's lower edge.

How this is known: the maker's code, `meshes/body/base_link.STL` of the package `rospider_description`, whose parts were measured one by one; it shows the same window and screws as the pictures in the [manual, chapter 2](../overview/references.md#maker-manual-chapter-2) pages 5 and 71. The module's figures: its [manual](../overview/references.md#maker-oled-module-manual); its holes and the rings around them from the drawing and pictures on its [shop page](../overview/references.md#maker-oled-module-product-page).

### Connection

With the module in place, its cable goes to socket `P02` of the control board. There it shares two wires with the motion sensor: an I2C bus, on which the board calls each chip by its address. The socket `P01` carries the same print, but the maker's firmware does not serve it. To tell them apart, find with a meter which header's `SCL` leads to pin PB10 of the microcontroller.

| Pin of `P02` | Signal | Pin of the module |
|---|---|---|
| 1 | 5 V | 1, supply |
| 2 | ground | 2, ground |
| 3 | `SDA`, 3.3 V level | 3, `SDA` |
| 4 | `SCL`, 3.3 V level | 4, `SCL` |

The cable therefore runs pin to pin if both sockets are the ones drawn (not tried on the robot). **Prove that before you join them,** because modules with another order of pins are common, and 5 V on a signal or a reversed supply can destroy the module or the board: with everything unplugged, find ground and 5 V at `P02` with the meter, plug the cable into the board only, and see that both arrive at the contacts that your module names so. The module's socket is as long in the model as a four-way XH socket, a JST type with 2.5 mm between pins (inferred). The shop sells the module with a four-wire cable that has the same white plug at both ends, so `P02` probably takes that plug too (inferred). The length of the cable is not stated. If you make board and cable yourself, take XH at both ends and [200 to 250 mm](wiring-harness.md#sensor-and-display-cables).

If you make the module yourself, its circuit is small:

- **Supply:** a diode in series with the 5 V protects against a reversed plug. A 3.3 V regulator (ME6209) feeds the bare 14-contact glass. A light with 1 kiloohm on the 5 V shows that the module has power.
- **Signals and reset:** three resistors of 5.1 kiloohm pull `SCL` (contact 10 of the glass), `SDA` (11) and the reset line (9) up to 3.3 V. 100 nF from reset to ground holds the glass in reset for a moment at power-on.
- **Glass:** contacts 5 and 8 go to 3.3 V, 7 to ground, 6 stays open. Contact 12, which sets the current, goes to ground through 560 kiloohm, 13 through 2.2 uF, and 14, the glass's own high voltage, through 100 nF and 10 uF. The voltage doubler has 1 uF between contacts 1 and 2 and another between 3 and 4. Compare these numbers with the data sheet of the glass you buy, because glasses can differ.
- **Supply capacitors:** 100 nF on the 5 V behind the diode, 1 uF at the regulator's input, 100 nF and 10 uF at its output.

How this is known: the maker's schematic of the [control board](../overview/references.md#maker-schematic) sheet 2 and of the [module](../overview/references.md#maker-oled-module-schematic); the bus from the firmware file.

### What it must show

Once it is connected, the control board's program sets the display up, draws and refreshes it. The commands, font and rows are in [control board firmware: sensor, display and controls](control-board-firmware-devices.md#display). Only the texts of lines 1 and 2 come from the computer, as `OLEDState` messages:

| Line | Exact text | Length |
|---|---|---|
| 1 | `SSID:` and the hotspot's name, no space between | 16 characters |
| 2 | `IP:` and the address in dotted numbers, no space; `IP:0.0.0.0` without one | 10 to 18 characters |
| 3 | `BAT:`, the millivolts, `mv`, no spaces | made by the control board |

A line holds 18 characters across the glass, so the longest address just fits and nothing is cut. When each text is sent is on [start-up chain](start-up-chain.md#the-program-startup_check).

How this is known: the robot's own programs `oled_show.py` and `startup_check.py`, read, not tried.

## Motion sensor

The display's neighbor on the two wires is the robot's sense of tilt: one chip on the control board, whose readings three programs on the computer refine. A copy must keep the axes, the units and the correction at rest, because the [position filter](launch-tree.md) trusts them.

### Chip, place and axes

The chip has 14 pins, and the table says where each goes. Two of them set how the chip talks: pin 12 chooses the two-wire bus I2C, and pin 1 its address there.

| Pins of the chip | Join to |
|---|---|
| 1 `SDO/SA0` | 3.3 V, so that it answers at address `0x6A` |
| 12 `CS` | 3.3 V, for I2C; do not leave it out of your drawing |
| 5 `VDDIO`, 8 `VDD` | 3.3 V, each with 100 nF to ground |
| 6, 7 | ground |
| 9 `INT2`, the signal of a new reading | PB12 of the microcontroller |
| 13 `SCL`, 14 `SDA` | PB10 and PB11, each with 1 kiloohm to 3.3 V |
| 2, 3, 4 (`INT1`), 10, 11 | nothing; pin 10 must not go to ground |

The [circuit page](control-board-circuit.md#motion-sensor-and-i2c-headers) says what else to mind when you lay out the board.

**Turn the chip so that, on the finished robot, its x axis points to the robot's right, its y axis to the front and its z axis up.** No program turns the readings. Only the frame `imu_link` in the robot model, turned by -90 degrees about z against `base_link`, says how they lie. If your board must sit another way round, turn the axes in the board's program and keep this result.

The chip's place matters little, because no program corrects for the distance. On the board it is the one [worked out from a photograph](control-board-circuit.md#outline-holes-and-places). For the frame `imu_link` keep the model's 4.8, 11.2, -5.7 mm.

### From the chip to `/imu`

A reading passes four steps before other programs use it, and each step takes the output of the one before. So if the chip is silent, `/imu` is silent too.

| Step | Input | What is done | Output |
|---|---|---|---|
| Control board | 16-bit counts, low byte first | acceleration / 8192 (g), turning rate / 512 (degrees per second); [set-up and reading](control-board-firmware-devices.md#motion-sensor) | function 0x07, six float32: ax, ay, az, gx, gy, gz |
| Board driver | the packet | acceleration x 9.80665, turning rate x pi / 180; orientation 0, 0, 0, 0; frame `imu_link`; time of publishing | `/ros_robot_controller/imu_raw` |
| `/imu_calib` | that topic | [correction](#the-correction-program-and-its-file) | `/imu_corrected` |
| `/imu_filter` | that topic | adds an orientation | `/imu` |

All three topics have the type `sensor_msgs/msg/Imu`. `imu_raw` carries three fixed covariances, the numbers that tell a reader how far to trust the values. Each is a diagonal: 0.01, 0.01, 0.01 for the orientation and for the turning rate, and 0.0004, 0.0004, 0.004 for the acceleration.

You do not write the last step yourself. `/imu_filter` is the ready-made program `imu_filter_madgwick_node` of the Ubuntu package `ros-humble-imu-filter-madgwick` 2.1.4. Give it five parameters: `fixed_frame` = `imu_link`, `use_mag` = false, `publish_tf` = false, `world_frame` = `enu` and `orientation_stddev` = 0.05 (rad). Everything else stays at the program's defaults, among them `gain` 0.1. Rename its input `/imu/data_raw` to `imu_corrected`, its output `imu/data` to `imu`, and `/tf` to `tf`.

How this is known: the axes from the maker's robot model, manual and board print, up measured; the arithmetic from the maker's code (`ros_robot_controller_node.py`, `imu_filter.launch.py`); the filter's parameters read from the running robot.

### The correction program and its file

The third step is a program that you have to write or port, because nobody offers it ready-made. The package `imu_calib` holds two programs: `apply_calib` runs all the time as `/imu_calib` and corrects each reading, and `do_calib` makes the file with the numbers for it. The package is a rewrite of a [ROS 1 package](../overview/references.md#dpkoch-imu-calib-source) for ROS 2 and has no public home, but its behavior is short enough to state in full.

#### File and formula

The file is YAML with two keys. `SM` is a list of nine numbers, the 3 x 3 matrix row by row. `bias` is a list of three numbers in m/s2. It has no `ros__parameters`, because `/imu_calib` opens it by itself. `do_calib` writes each number on a line of its own with up to 17 digits, but a reader must also take the short form in brackets. A neutral file, which changes nothing, is a safe start for a new robot:

```yaml
SM: [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
bias: [0.0, 0.0, 0.0]
```

With `a` the raw and `c` the corrected acceleration in m/s2, both as columns of x, y, z, the correction is

`c = SM * a - bias`

The bias is subtracted after the matrix, so it is not the raw offset of the chip.

The turning rate is not in the file, because the program measures its offset anew at each start: `w_out = w_raw - m`, where `m` is the mean of the first readings.

#### What `apply_calib` does

The program first averages, then corrects:

1. At start read the parameters: `calib_file` (text, default `imu_calib.yaml`), `calibrate_gyros` (default true), `gyro_calib_samples` (100), `queue_size` (5). If the file is missing or does not hold nine and three numbers, log `Calibration could not be loaded` as fatal and end. (The original logs this for a missing or unreadable file. If only the count of the numbers is wrong, a check inside most likely stops it without that text.)
2. Subscribe to `raw` and offer `corrected`, both reliable with a queue of `queue_size`. The launch file, which starts the program, renames them to `ros_robot_controller/imu_raw` and `imu_corrected`.
3. While the mean is being made: add each reading's turning rate to it and **publish nothing**. At the first reading log `Calibrating gyros; do not move the IMU`. After 100 readings log `Gyro calibration complete! (bias = [x, y, z])` with three decimals and go on.
4. After that, for each reading: copy the message, replace acceleration and turning rate by the corrected ones, publish. Header and covariances stay as they came, so the time is still that of the raw message.

Keep the robot still for the first 40 s after the launch, because step 3 takes any movement for the offset. At the usual 36 to 45 readings a second the step lasts 2 to 3 seconds, but during one busy start it took five, from 27 s to 32 s after the launch.

If no raw reading comes, the program waits without a message and without an end, and `/imu` stays silent too.

#### What `do_calib` does

This program finds the twelve numbers of the file from six positions, in which gravity is the known value. It subscribes to `imu` (queue 1) and has the parameters `measurements` (500, for each position), `reference_acceleration` (9.80665) and `output_file` (`imu_calib.yaml`).

1. The first reading starts it. Then for each of the six positions `X+`, `X-`, `Y+`, `Y-`, `Z+`, `Z-`, in this order, it asks on the terminal to turn the named sensor axis up and to press Enter, and then takes 500 readings.
2. For each reading `a` it sets up three equations, one for each axis `i`: `SM[i][0]*ax + SM[i][1]*ay + SM[i][2]*az - bias[i] = r[i]`. Here `r` is +9.80665 or -9.80665 on the axis that is up and 0 on the other two.
3. When all 9000 equations are there, it finds the twelve unknowns by least squares and writes the file. It then ends.

The sensor's axes are meant, not the robot's. So `X+` is the robot on its left side with its right side up, and `Y+` is the robot with its nose up.

HAZARD: for this the robot is held in the air, on its sides and upside down, with its programs stopped and its servos possibly holding. If one lets go, the arm or a leg swings. One person holds the robot, another types; the procedure and its safe order are on [settings and calibration](settings-and-calibration.md#motion-sensor).

Do not copy a file from another robot or from the maker's public code, whose numbers differ from the examined robot's.

#### Oddities of the two programs

These details matter only to a copy that shall behave alike:

- **Readings that are not counted.** Each question and the final calculation is set off by a reading of its own, so the program needs 3009 readings in all. The nine are: the very first, one before each of the six questions, one that finds no position left, and one that starts the calculation. On the terminal it also says when it records, when a position is done, whether the calculation succeeded, and that it saved the file; no program reads these texts.
- **One reading too early.** One reading can wait in the queue while the user turns the robot, and it is counted as the first of the new position. Drop it in your own copy.
- **A lost file is reported as a success.** `do_calib` never checks whether the output file could be opened. If the folder does not exist or may not be written, it prints `Success!` all the same, and the numbers are gone (read in the code, not tried). In your own copy check it, and print the twelve numbers as well.
- **Exit code 0 after a failure.** `do_calib` ends with it also after `Calibration failed`, which it says only on the terminal. No launch file looks at the code.
- **An unclean end.** When `apply_calib` finds no usable file, it shuts ROS down and then still tries to subscribe, so it most likely ends by an uncaught error. The launch system would then report exit code -6 (inferred). No program reads the code, so a copy may end with any code but 0.

How this is known: the source of the package in the robot's container (`accel_calib.cpp`, `apply_calib.cpp`, `do_calib.cpp`), read; that `/imu_calib` ran with these parameters, measured, as was the busy start, on 2026-12-28.

## Buzzer, light and buttons of the control board

These parts of the control board are simpler than the sensor: each needs only a pin. Their timing is part of the control board's program ([light and buzzer](control-board-firmware-devices.md#light-and-buzzer), [buttons](control-board-firmware-devices.md#buttons)). The table says how to wire them and which level acts; pins such as PA8 are those of the microcontroller.

| Device | Wiring | Acts at |
|---|---|---|
| Buzzer | 5 V to the MLT-8530, its other side to the collector of an S8050; base through 1 kiloohm from PA8 with 10 kiloohm from base to ground; emitter to ground. No diode across the buzzer is drawn | high = current |
| `LED1` | from 3.3 V through its resistor and the light to PD9 | low = lit |
| `K1`, `K2` | PE1 and PE0 to ground, with a pull-up | low = pressed |

`LED2` and `LED3` are drawn but never lit, so a copy may leave them out.

The buzzer makes no tone by itself. The pin gives it pulses that are high for a third of each period, so its loudness depends only on this share and on the pitch. It is loudest near 2700 Hz ([data sheet](../overview/references.md#huaneng-mlt-8530-data-sheet)). The maker's programs ask for the four pitches below, and the real pitch differs a little because a period is a whole number of steps of 10 microseconds:

| Asked for (Hz) | Steps in a period | High for | Real pitch (Hz) |
|---|---|---|---|
| 1900 | 52 | 17 | 1923 |
| 2000 | 50 | 16 | 2000 |
| 2100 | 47 | 15 | 2128 |
| 2500 | 40 | 13 | 2500 |

How this is known: the maker's schematic sheets 1 and 2; the pulse from the firmware file (address 0x0800F778), the table worked out from it.

## Gamepad

The gamepad is the one bought part that meets your own program in a format that no document gives. So two things must be right: the receiver must send what the control board's program reads, and the seven bytes to the computer must have the order that the board driver expects. How the one becomes the other is on [control board firmware: sensor, display and controls](control-board-firmware-devices.md#gamepad).

### Which receiver fits

The USB number alone does not settle it. The firmware understands the first layout here, while a device with an accepted number is known to send the second:

| Byte | Layout that the firmware reads | Layout read from another device with the number `2563:0575` |
|---|---|---|
| 0 | not looked at | buttons 1 to 8 |
| 1 | left stick, x | buttons 9 to 13 |
| 2 | left stick, y | direction pad |
| 3 | right stick, x | left stick, x |
| 4 | right stick, y | left stick, y |
| 5 | direction pad, lower four bits | right stick, x |
| 6, 7 | buttons | right stick, y; then other data |
| 19, 20 | byte 20 must not be `02` | first of four 16-bit values from 0 to 1023, low byte first; 27 bytes in all |

A receiver that stays in the second layout gives a gamepad that seems dead, although its USB number is accepted. The reason is the odd test of byte 20 (inferred). A tilt value at rest is near the middle, 512, whose high byte is `02`; a published recording of the other device shows just that. So the test throws away reports of the second layout, which would otherwise be read as wild stick movements.

**The delivered receiver sends the first layout** (inferred). With nobody touching the pad, the examined board reported seven zero bytes 20 times a second. By the conversion that needs `80 7F 80 7F` in bytes 1 to 4 and `F` in the direction pad. A second-layout report has 0 in byte 1 and would show the left stick at -128.

So before you buy many, plug a receiver into a Linux computer, read `lsusb -v` and some raw reports, and compare with the left layout. If you write the firmware yourself, accept whatever your own receiver sends. How to tell the two layouts apart, which button each bit of the second one is, and which request such a receiver does not bear is on
[a receiver with the other layout](control-board-firmware-devices.md#a-receiver-with-the-other-layout). Only the seven bytes below must stay the same.

The gamepad in the manual's pictures has one more button between the sticks, printed `MODE`; on the shop's picture it reads `ANALOG`. The manual does not explain it, and none of the bits below is known to belong to it. It may change what the receiver sends (inferred), so read the reports again after a press of it before you call a pad unfit.

### What must arrive at the computer

Whatever the receiver sends, the computer must get function 0x08 with seven bytes: buttons (2 bytes, low byte first), direction pad, left x, left y, right x, right y. Each of the last five is one signed byte, with right and up positive. The packet is sent about 20 times a second, also without a change, and is all zero at rest (measured).

The first two bytes together are one number, in which each button has a bit. The board driver puts it at this place of the list `Joy.buttons`:

| Bit | Button | Place in `Joy.buttons` |
|---|---|---|
| `0x0100` | A (cross) | 0 |
| `0x0200` | B (circle) | 1 |
| `0x0800` | X (square) | 3 |
| `0x1000` | Y (triangle) | 4 |
| `0x4000` | L1 | 6 |
| `0x8000` | R1 | 7 |
| `0x0004` | SELECT | 10 |
| `0x0008` | START | 11 |
| `0x0002` | R2 | none; axis 4 = 1 |
| `0x0001` | L2 | none; axis 5 = 1 |
| `0x0020`, `0x0040` | left, right stick pressed | not passed on |

The direction pad has a byte with these values, which become axes 6 and 7 of the list `Joy.axes`:

| Direction pad byte | Meaning | `Joy.axes` |
|---|---|---|
| 0 | at rest | 6 and 7 are 0 |
| 15 | up | 7 = 1 |
| 13 | right | 6 = -1 |
| 11 | down | 7 = -1 |
| 9 | left | 6 = 1 |
| 8, 10, 12, 14 | between two | both 0 |

The sticks fill the other axes: 0 is left x, 1 left y, 2 right x, 3 right y. Stick bytes `s` become axes in the board driver: `s / 127` for positive and `s / 128` for negative values, with the sign turned round for the sideways ones. So full left gives `80`, which is -128, and axis 0 = +1.

The board driver applies no dead zone; the gamepad program ignores everything up to 0.1. The message has 8 axes and 16 buttons, a time and an empty frame name.

How this is known: the maker's code (`ros_robot_controller_sdk.py`, function `get_gamepad`); the first layout from the firmware file (address 0x0800AB3C); the second from [descriptors that somebody published](../overview/references.md#hbiyik-hid-shanwan-source). The robot's own receiver was never read.

## Expansion board

The devices so far reach the computer through the control board. Two buttons, a light and the lidar go to the computer itself, which has no sockets for them, so a small board on its 40-pin header brings them. No schematic of the maker's board was found. What follows is what the board must do, a circuit of this spec's own, and the board's shape as far as a photograph tells it.

### What it must join

Your board must carry the first four signals of the table and their supply, because the robot's programs use them. The rest is for added parts and may be left out. The header's numbers are those of the Jetson Nano; a BCM number is the name that the Python library [Jetson.GPIO](../overview/references.md#nvidia-jetson-gpio-source) gives a pin.

| Header pin | BCM number, kernel line | Goes to | Needed by |
|---|---|---|---|
| 22 | 25, gpio13 | `KEY1`, low while pressed, high otherwise | `button_scan` |
| 7 | 4, gpio216 | `KEY2`, low while pressed, high otherwise | `button_scan` |
| 18 | 24, gpio15 | `LED1`, blue, lit while low | `wifi` |
| 10 | `/dev/ttyTHS1`, receive | the lidar's data output | the lidar driver |
| 8 | `/dev/ttyTHS1`, send | contact `TX` of the lidar socket; the lidar does not need it | nobody |
| 2 or 4, 6 | 5 V, ground | the lidar's supply, and the other sockets | the lidar |
| 1 or 17 | 3.3 V | light, pull-ups, `J1` | the board |
| 38, 37 | 20 and 26 | socket 1: `IO20`, `IO26`, ground, 5 V | added parts |
| 31, 19 | 6 and 10 | socket 2: `IO6`, `IO10`, ground, 5 V | added parts |
| 5, 3 (or 28, 27) | I2C bus 1 (or 0) | sockets 3 and 4: `SCL`, `SDA`, ground, 5 V | added parts |

Which of the two I2C buses the maker's sockets use is not known, so choose bus 1. The other signal pins need no setting: [NVIDIA's device tree](../overview/references.md#oe4t-linux-tegra-source), the description of the hardware that Linux reads at start, gives them no function of their own. A program can use them as plain pins, as the robot's do. The maker's board has two small resistors, `R1` and `R2`, beside `J1`, which may pull these two wires up (inferred). Your board needs none, because the computer's module already has [2.2 kiloohm to 3.3 V](../hardware/computer.md#wire-a-part-to-the-header) on them.

The pressing times and the two beeps of the keys (pitch and length) stand on the pages named below. No other program waits for them, so a key program of your own needs nothing finer than those times. Let each key act once for each press. What keys and light mean to the robot's programs is on [expansion board](../hardware/expansion-board.md#buttons-and-lights) and [start-up scripts](../software/scripts.md#what-each-script-does), and the module that reads them on [maker's libraries](maker-libraries.md#light-and-buttons-of-the-computer-sdkled-and-sdkbutton). The exchange with the maker's phone app is outside what this spec describes.

### A circuit that does this

The maker's board has two transistors and three resistors beside light and keys, and what each does is not known. So this circuit is this spec's own, not the maker's, and nobody has built it:

1. **Each key:** from the line to ground. A pull-up from the line to 3.3 V; begin with 4.7 kiloohm.
2. **Light:** a small P-channel MOSFET for logic levels, source at 3.3 V, gate at the line, 10 kiloohm from gate to source; from its drain a resistor, then the blue light, then ground. Begin with 100 ohm and choose by brightness.
3. **Lidar socket:** 5 V and ground wide enough for the lidar, and the contact that you name `RX` straight to pin 10; the lidar's own Tx wire goes there. On the maker's board, first measure which contact leads to pin 10 ([lidar and camera integration](lidar-and-camera-integration.md#wire-the-lidar)).
4. **All signals:** none may be pulled up to 5 V, because the module tolerates at most 3.63 V.

The light has a transistor because without it the pin itself would carry the light's current, more than the 1 mA that the module's pins are made for. The transistor must stand above the light, because below it the light's own voltage of about 3 V would keep it shut. That voltage also leaves little for the resistor.

Choose the pull-up by a test. Measure the line with the key open and the computer running: it must be above 2.5 V. If it is not, the converter on your computer's carrier board pulls harder than your resistor. Then take a smaller one, down to 1 kiloohm.

### Shape

With these sizes your board can take the place of the maker's. They were worked out from the maker's photograph, with the header's contacts, 2.54 mm apart, as the ruler. Distances are in millimeters, within about 0.5, from the end away from the keys and from the edge that carries the white sockets.

| Item (photograph) | From the far end | From the socket edge | Size |
|---|---|---|---|
| Board | 0 to 78.5 | 0 to 21.5; behind 49.5 only to 14.5 | corners rounded |
| Two holes for M2.5 screws | 4.1 and 62.1 | 10.1 | 2.8 in diameter |
| 2 x 20 socket on the underside, for the header: **odd pins** 1, 3 to 39 | 57.3 (pin 1) down to 9.0 (pin 39) | 8.8 | 2.54 pitch |
| The same socket: **even pins** 2, 4 to 40 | 57.3 (pin 2) down to 9.0 (pin 40) | 11.3 | 2.54 pitch |
| White sockets 1 to 4 | first contact at 9.5, 22.7, 35.9, 49.0 | 4.7 | four contacts each, 2.5 pitch, looks like Molex 5264 (inferred) |
| Lidar socket, cream-colored | first contact at 10.6 | 19.2 | four contacts, 1.5 pitch, looks like JST ZH |
| Holes `P1` for a larger lidar socket | first contact, 5 V, at 9.5 | 16.2 | four holes, 2.54 pitch |
| Pins `J1`, 2 x 2 | 25.1 and 27.9 | 18.5 and 16.1 | 2.54 pitch |
| Light `LED1` | 65.1 | 5.8 | small chip light, between the keys and socket 4 |
| `KEY1`, `KEY2` | 72.8 (middle) | 11.0 and 3.1 | push buttons of 6 x 6 |

**The odd pins are the row nearer the white sockets, and pin 1 is at the keys.** All distances are for the board seen from above, with its parts up. The socket hangs below, so a layout program that shows the underside shows the two rows changed over. A board made that way puts 5 V on signal pins. The order follows from the computer: its header stands at the edge of the carrier board, NVIDIA's carrier prints the odd numbers along that edge, and the white sockets of the fitted board lie over it. Whether the examined robot's carrier has the same order has not been looked at, so [measure pins 1 and 2](#test-the-expansion-board) before you plug the board on.

The holes are 58 mm apart, like those beside the header of NVIDIA's own carrier board, so the board stands on the same spacers as the computer.

Its height over the carrier follows from the socket and from how far you push it on. The common socket with a body of 8.5 mm fits the maker's side view, where 6 mm of it show below the board's edge. On a header with a base of 2.5 mm, pushed home, it puts the underside of your board 11 mm above the carrier (inferred), so take two spacers of that length. In the maker's side view the board stands higher, at about 14 mm, because some 3 mm of the header's contacts show between socket and base. Whether it is pushed home on the examined robot is not known. Both heights join all contacts, and the 13 mm on [wiring harness](wiring-harness.md#where-the-sockets-are) are an estimate from another drawing. At socket 1 the contacts are, from the far end, `IO20`, `IO26`, ground, 5 V; the order at the others is on [expansion board](../hardware/expansion-board.md#sockets-and-pins).

How this is known: the lines used, from the maker's code and the computer's own list ([reading](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt)). In it, on 2026-12-29 with nobody touching the keys and the robot joined to a network, both key lines read high and the light's line low. Header numbers from Jetson.GPIO; socket names, shape and sizes from the [photograph](../overview/references.md#maker-jetson-orin-nano-hardware-course) section 5.2 (all inferred for the examined robot). The side of the odd pins: the print of NVIDIA's carrier in the maker's [Nano lesson](../overview/references.md#maker-jetson-nano-basic-lesson), picture of the ports, together with the photograph of the fitted board.

## Voice devices

The voice device is the last one, and the robot does without it. Two kinds exist, and they share the work differently: the WonderEcho Pro recognizes the orders itself and sends numbers, while the array sends sound, in which the computer recognizes the words. The [voice programs](voice-programs.md) take it from there.

What to buy, the name of the port, every message, the box's firmware, the mounting holes and the tests are on [voice devices](voice-devices.md).

## Check your copy

These tests find a wrong sign, scale or byte order, which no program reports. Do them with the robot on a stand and its walking programs stopped. Everything was worked out from the formulas on this page, with the [checksum](../api/control-board-serial-protocol.md#checksum) of the serial protocol; none of the packets was sent to a robot.

Some tests talk to the control board without its driver. Take care how you open its port:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

### Test the display

Send `AA 55 0A 07 01 05 48 45 4C 4C 4F E7`: `HELLO` stands on the first line within half a second, upright, fully inside the window. A text of 18 characters shows in full.

### Test the motion sensor

The first two rows check the arithmetic with given numbers, the middle ones the axes on a real robot, the last two the correction program:

| Test | Expected |
|---|---|
| Counts ax, ay, az = -90, 467, 8200; gx, gy, gz = -2637, 1669, -169 | `AA 55 07 18 00 00 34 BC 00 80 69 3D 00 20 80 3F 00 D0 A4 C0 00 A0 50 40 00 00 A9 BE 0F` |
| The same on `/ros_robot_controller/imu_raw` | acceleration -0.1077, 0.5590, 9.8162 m/s2; turning rate -0.08989, 0.05689, -0.00576 rad/s |
| Level robot | about 9.8 on z |
| Nose lifted | y of the acceleration becomes positive |
| Right side lifted | x of the acceleration becomes positive |
| Turned to the left by hand | z of the turning rate positive |
| `SM` = 1.02, 0.01, -0.03, 0, 0.98, 0.02, 0.01, 0, 1.01; `bias` = 0.1, -0.2, 0.3; raw 0.5, -1.0, 9.8 | corrected 0.106, -0.584, 9.603 |
| Start `/imu_calib` with 150 resting readings | 50 messages on `/imu_corrected`, their turning rate around 0 |

### Test the gamepad

Feed the control board's conversion a report of 27 bytes, all zero except those named. "At rest" means bytes 1 to 5 = `80 7F 80 7F 0F`:

| Report | Packet to the computer | On the topic |
|---|---|---|
| At rest | `AA 55 08 07 00 00 00 00 00 00 00 8D` | all zero |
| At rest, byte 1 = `00` | `AA 55 08 07 00 00 00 80 00 00 00 54` | axis 0 = 1.0 (left) |
| At rest, byte 2 = `00` | `AA 55 08 07 00 00 00 00 7F 00 00 3D` | axis 1 = 1.0 (up) |
| At rest, byte 3 = `FF` | `AA 55 08 07 00 00 00 00 00 7F 00 23` | axis 2 = -1.0 (right) |
| At rest, byte 5 = `06` | `AA 55 08 07 00 00 09 00 00 00 00 7E` | axis 6 = 1.0 (left) |
| At rest, byte 6 = `01` | `AA 55 08 07 00 01 00 00 00 00 00 BA` | button 0 (A) |
| At rest, byte 7 = `08` | `AA 55 08 07 08 00 00 00 00 00 00 7C` | button 11 (START) |
| At rest, byte 20 = `02` | nothing | nothing |

### Test the expansion board

A wrong joint here can put 5 V on a pin of the computer, so begin with the meter. Leave the robot on its stand, because the test switches it off and on again. After it is switched on, the robot's programs start and move the legs and the arm.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

HAZARD: stopping `wifi` can end your connection to the robot, and with `button_scan` running a press of `KEY1` ends the network choice and `KEY2` halts the computer. How to stop both services and start them again is on [expansion board](../hardware/expansion-board.md#use-them-from-your-own-program).

1. Before you plug the board on, check that no 5 V contact is joined to a signal or to 3.3 V, and that the contact for the lidar's Tx leads to pin 10 and not to pin 8.
2. Check the rows with the computer running and the board still off. Do it with the computer outside the robot, on a supply of its own, or at least with the walking programs stopped and your hands clear of the arm. At the end of the header where the keys will be, the pin next to the carrier's edge must have 3.3 V against ground and the pin beside it 5 V. In your board's socket, the contact that comes over the first must lead to your 3.3 V, the one over the second to your 5 V. Let the probe touch one pin at a time, because a slip can join 5 V to a signal.
3. Plug it on only while the robot is [switched off](../software/operations.md#shut-down-and-switch-off), because the header's supply pins are live whenever the computer has power.
4. With the computer running, stop the walking programs again and the services `button_scan` and `wifi`.
5. Read BCM 25 and 4: 1, and 0 while pressed.
6. Set BCM 24 to 0: the light is on; to 1: it is dark.
7. Start both services again.

## What to copy and what not

A copy that passes these tests keeps some oddities of the original on purpose, because the other programs count on them:

- x of the motion sensor points to the right;
- the offset is subtracted after the matrix;
- left is positive on the topic, but right is positive on the serial line;
- the light is lit by a low pin.

Do better than the original in these points:

- **A dead motion sensor is not noticed.** No program reports that `/imu` is silent, which happened once on [USB power](../hardware/imu.md#known-limits). Let your copy log it.
- **The gamepad's last state stays** when the receiver is pulled out; see [the firmware page](control-board-firmware-devices.md#gamepad).
- **Two pads can connect crosswise.** This can happen when two pads of this kind are in one room ([manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.5.1). Keep the reports of another robot's pad out.

**Next:** [wiring harness](wiring-harness.md), for the cables between these parts, or first [voice devices](voice-devices.md), if your robot shall obey spoken orders.

## Open questions

A rebuilt robot can work without these answers, but it will not fit the maker's parts everywhere: the display's cable, the sockets of the expansion board and the delivered receiver need a look at the original.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Gamepad:** plug the delivered receiver into a Linux computer and save `lsusb -v` and raw reports: at rest, each stick at each end, each direction, each button, after a press of `MODE`, and while the gamepad is switched off or carried out of range with a stick held. This settles its USB number, its layout, what byte 20 holds, and whether a lost pad sends its last state, zeros or nothing.
- TODO(teardown-photo): **Gamepad:** the labels of gamepad and receiver.
- TODO(teardown-measure): **Display:** the window, the two screws, the way up and the cable (length, plugs, which pin goes where), compared with the sizes from the model on this page.
- TODO(teardown-photo): **Motion sensor:** the marking of the chip `U3`, which tells the A from the C type, and its place on the board with the printed axes.
- TODO(teardown-measure): **Expansion board:** outline, holes, height over the header and pitch of each socket, to check the sizes from the photograph.
- TODO(teardown-measure): **Expansion board:** with the supply off, the resistance from each key line to 3.3 V, from the light's line to the light, and every joint of `Q1`, `Q2` and `R1` to `R5`. This gives the maker's circuit.
- TODO(robot-on): **Expansion board:** the voltage on header pins 7 and 22 with the keys open and pressed.
- TODO(teardown-photo): **Expansion board:** the print beside the 40-pin header of the examined robot's carrier board, which tells the row of the odd pins.
- TODO(robot-on): **What you need:** the current at 5 V of the display with all dots lit and of the gamepad's receiver.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - pages 24 to 27 and 56
  - section 1.3.5.1
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): pages 5 and 71
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](../overview/references.md#maker-oled-module-manual))
- [Hiwonder's display module schematic](https://drive.google.com/drive/folders/1f4Pgdm6XijGD6d7hDXVE1p-5W8wsKSsq#OLED%20sensor%20schematic.pdf) ([details](../overview/references.md#maker-oled-module-schematic))
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([details](../overview/references.md#maker-jetson-orin-nano-hardware-course)): section 5.2
- [Hiwonder's Jetson Nano lesson](https://github.com/Hiwonder-docs/Jetson-Nano-Development-Board/blob/main/source/docs/1_Jetson_Nano_Basic_Lesson.md) ([details](../overview/references.md#maker-jetson-nano-basic-lesson))
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source))
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([details](../overview/references.md#oe4t-linux-tegra-source))
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet))
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source))
- [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([details](../overview/references.md#maker-ps2-gamepad-product-page))
- [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([details](../overview/references.md#maker-oled-module-product-page))
- [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([details](../overview/references.md#hbiyik-hid-shanwan-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
