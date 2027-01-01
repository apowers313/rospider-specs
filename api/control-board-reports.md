<!--
title: Control board reports
description: "What the control board tells the computer without being asked -- battery, buttons, motion sensor and gamepad on the serial line, with triggers, rates, bytes and how to read them without losing any."
part: api
status: draft
order: 12
group: Serial protocols and network
-->
# Control board reports

The [control board](../hardware/control-board.md) tells the computer by itself how the battery, the motion sensor, the buttons and the gamepad are doing.
It sends these reports over the serial line without being asked, and no command switches them off. The robot's estimate of its tilt and its battery reading
depend on them. The board driver (`/ros_robot_controller`), the program that joins ROS 2 to the board, turns them into topics, so read
[sensor interfaces](sensor-interfaces.md) first if you use ROS. This page is for a program that reads the line itself. Remember one consequence: about 114
motion reports arrive each second, so a program must read all the time.

This page rests on two direct readings of the line on the examined robot on 2026-12-28, each 3.5 seconds long, and on [Hiwonder's code](../overview/references.md#maker-code).
When and why the board sends comes from the [firmware file](../overview/references.md#maker-control-board-firmware) that the maker publishes; the examined board probably runs another version
(inferred). No button was pressed and no stick was moved in the readings. Whole packets, the rates over minutes and two presses of a button come from 2026-12-30, when [another program than the maker's](../overview/as-examined.md#readings-under-another-system) held the port. Read first: [control board serial protocol](control-board-serial-protocol.md), for the port, the packet layout and the checksum.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The drawing shows the way of a report from its source to a program. Watch the narrow place: the maker's library keeps only one unread report of each kind.

```mermaid
flowchart TB
  battery["Battery voltage"] -- "about 1 a second" --> board["Control board"]
  imu["Motion sensor"] -- "about 114 a second" --> board
  keys["Buttons K1, K2"] -- "at each event" --> board
  pad["Gamepad receiver"] -- "about 20 a second" --> board
  board -- "one packet<br/>per report" --> sorter["Maker's library:<br/>checks the packet, sorts it<br/>by function number"]
  sorter -- "only if<br/>the place is free" --> store["One place<br/>for each kind"]
  store -- "when it asks" --> program["Your program or<br/>the board driver"]
```

## How a motion reading reaches your program

Follow one reading of the motion sensor. The sensor signals that a new sample is ready. The board fetches it, turns it into acceleration and turning rate, and wraps the 24 bytes into a packet with
function number 7. The packet goes out at once if the line is free, and otherwise waits behind the reports made before it.

On the computer the receiving program looks for the start bytes, checks the checksum and sees the 7. The maker's library then puts the payload into the place it keeps for motion reports. If the last one
still lies there unread, the library throws the new one away. Your program asks for the report and empties the place.

This has two consequences:

- **After a pause the first value you read is an old one.** Read often, or read once and throw the first value away. The board driver asks about every 20 ms, so only 36 to 45 of the 114 readings a second reach ROS.
- **Silence is a sign.** The battery report comes about once a second, so if nothing arrives for some seconds, look for the reason. First see whether the power switch is on: on USB power alone the board [can stay silent](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all) without being broken. With the switch on, something is wrong with the line or the board. The maker's library also stops receiving for good after five such
  seconds; see [known problems](control-board-serial-protocol.md#limits-and-known-problems).

How this is known: Hiwonder's firmware file for the board's part, Hiwonder's code for the library's; rates measured on 2026-12-28; the [silence on USB power](../evidence/2026-12-29-control-board-on-usb-power/README.md) from 2026-12-29 on.

## What arrives, and when

Five kinds of report exist, and the function number in the packet tells them apart. The table shows what triggers each and what it holds.

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,function_number,trigger,rate_hz,payload_length_bytes,payload where=direction:board-to-computer notes=no -->
| Command | Function | Sent when | Rate (Hz) | Payload length (bytes) | Payload bytes |
|---|---|---|---|---|---|
| packet_report_sys | 0x00 | by itself at a fixed interval | 0.95 (measured) | 3 | sub_command, voltage |
| packet_report_key | 0x06 | a button is pressed, held or released | does not apply | 2 | key_id, event |
| packet_report_imu | 0x07 | by itself with every sensor sample | 113.9 (measured) | 24 | accel_x, accel_y, accel_z, gyro_x, gyro_y, gyro_z |
| packet_report_gamepad | 0x08 | by itself while a receiver is plugged in | 20 (measured) | 7 | buttons, hat, lx, ly, rx, ry |
| packet_report_sbus | 0x09 | a radio receiver delivers a frame | does not apply | 36 | channels, channel_17, channel_18, signal_loss, fail_safe |
<!-- END GENERATED -->

Four of them matter here. The fifth, `packet_report_sbus`, is for a model aircraft radio, and this board has no socket for its receiver. Type and unit of every field are under
[fields of every packet](control-board-serial-protocol.md#fields-of-every-packet).

<details>
<summary>When the firmware file sends each report, and how many were counted (4 rows)</summary>

| Report | When, by the firmware file | Counted on the examined robot, 2026-12-28 | Rate over 99 and 192 s, 2026-12-30 |
|---|---|---|---|
| Battery (0x00) | every 1.05 s (address 0x0800F0D4) | 3 and 4 packets in 3.5 s | 0.95 a second, one every 1.05 s |
| Button (0x06) | at each event (0x0800F38C) | none; nobody pressed one | does not apply |
| Motion sensor (0x07) | at each "data ready" signal of the sensor (0x0800FAB8) | 401 and 400 packets in 3.5 s | 113.9 a second |
| Gamepad (0x08) | at each report of the USB receiver, which is asked at most every 50 ms (0x0800A944, 0x0800AF66) | 71 and 70 packets in 3.5 s; the topic carries about 21 messages a second | 20.0 a second |

</details>

How this is known: rates measured ([how the later ones were counted](../evidence/2026-12-30-control-board-timing/README.md)); that button reports arrive was seen on 2026-12-30; the radio report from Hiwonder's code, never seen on the robot.

## Battery (0x00)

The battery report is the simplest one, and good for a first test of your reader. `AA 55 00 03 04 17 2B 97` is a supply of 11031 mV: the byte 04, then the voltage in millivolts (2 bytes). A captured one is `AA 55 00 03 04 87 2D 89`, 11655 mV. Watch this number in your own program, because
the board does not act on it beyond a beep:

<!-- BEGIN GENERATED hazards id=low-battery-only-beeps form=short -->
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](../hardware/power.md#voltages-at-which-something-happens))
<!-- END GENERATED -->

With the battery off and only the USB cable connected the value was 3410 to 3484, as long as the board reported at all. A comment in the library calls the unit mAh; that is a mistake.

The report is also a steady sign of life. On the examined robot one came every 1.05 s, never more than 1.09 s after the one before while the port stayed open, just as the published firmware file sets it.
So a reader that has heard none for about 2 s has missed one or has lost the board, and a program that has just started waits up to 1.1 s for its first voltage.

How this is known: measured on 2026-12-28 and, on USB power, on 2026-12-29; the captured bytes from [2026-12-30](../evidence/2026-12-30-control-board-timing/packets.txt), and the distances from [15 minutes of recordings](../evidence/2026-12-30-control-board-timing/battery-and-gamepad-reports.csv) of that evening, on battery.

## Buttons (0x06)

The buttons K1 and K2 of the board send two bytes: the button (1 or 2) and the event. `AA 55 06 02 01 20 A1` is a click of button 1. One press makes several events, and the library passes on only two kinds of them:

| Event | Meaning | Passed on to ROS as |
|---|---|---|
| `0x01` | pressed | `state` 1 |
| `0x02`, `0x04` | held for 1.5 s; then again every 0.4 s | nothing |
| `0x08`, `0x10` | released after a long press; after a short press | nothing |
| `0x20` | click, sent directly after `0x10` | `state` 0 |
| `0x40`, `0x80` | double click, triple click: sent at the press, right after its `0x01`, if less than 0.3 s passed since the press before | nothing |

Build on "pressed", because with the library the click is lost nearly every time (inferred). At the end of a short press the board sends 0x10 and 0x20 directly after each other, but the library keeps only one unread event and drops the second.

On the examined robot both buttons reached the computer: one short press of `K1`, and one press of `K2` held for about 2 seconds, which came as `0x02`, held (inferred). But do not use a long press of `K2` in a program, because the legs moved by themselves after it:

<!-- BEGIN GENERATED hazards id=button-k2-moves-legs form=short -->
- HAZARD: On the examined robot the legs moved for about 7 seconds after button `K2` of the control board was held for about 2 seconds; no program had ordered it. ([full text](../software/control-board-firmware.md#what-the-board-does-by-itself))
<!-- END GENERATED -->

How this is known: the events' names from Hiwonder's code, the times from Hiwonder's firmware file (address 0x0800F694), the lost click from both programs. The two presses were [noted](../evidence/2026-12-30-control-board-after-k2/button-events.txt) on 2026-12-30 by a program that acts on no other report of `K2` than that one;
the bytes were not recorded, and the other events were not seen.

## Motion sensor (0x07)

Each motion report holds six numbers of type float32: acceleration along x, y and z in g (multiples of gravity), then turning rate about x, y and z in degrees per second.
A captured one from the robot at rest is `AA 55 07 18 00 00 26 BD 00 00 E4 3C 00 7C 80 3F 00 60 97 C0 00 40 65 40 00 00 B2 BE 13`. It reads -0.0405, 0.0278 and 1.0038 g, and -4.73, 3.58 and -0.35 degrees per second.

The board corrects nothing. At rest the examined robot reported turning rates of -5.15, 3.26 and -0.33 degrees per second, so subtract the mean at rest in your own program. While the board ran from the USB cable alone, no motion report came at all;
the [IMU page](../hardware/imu.md#known-limits) tells more, and also gives the ranges and filters of the sensor.

How this is known: measured on 2026-12-28, mean of 401 packets, and on 2026-12-29; the captured bytes from [2026-12-30](../evidence/2026-12-30-control-board-timing/packets.txt). The 114 packets a second fit the 112.1 that the sensor's data sheet gives for the setting in the firmware file.

## Gamepad (0x08)

The gamepad reaches the board through a receiver plugged into it, and the board passes on seven bytes. They are the buttons as 16 single bits, the direction pad, then left x, left y, right x and right y as int8, each from -128 to 127.
Stop the robot's programs before you press anything for a test, because they act on the same reports:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

To find a button, test its bit:

| Bit | Button | Bit | Button | Bit | Button |
|---|---|---|---|---|---|
| 0x0001 | L2 | 0x0020 | L3 | 0x0800 | square |
| 0x0002 | R2 | 0x0040 | R3 | 0x1000 | triangle |
| 0x0004 | select | 0x0100 | cross | 0x4000 | L1 |
| 0x0008 | start | 0x0200 | circle | 0x8000 | R1 |

The direction pad sends 0 at rest, 9 for left, 13 for right, 15 for up and 11 for down. By the firmware file its corners are 14 up and right, 12 right and down, 10 down and left, and 8 left and up; the library ignores them. It does not pass L3 and R3 on either.

With nothing touched all seven bytes are 0, which makes the packet `AA 55 08 07 00 00 00 00 00 00 00 8D`. How the library turns the rest into the topic is on [display, buzzer, lights, buttons and gamepad](using-display-and-controls.md#gamepad),
and how the board makes these bytes from the receiver's report is on [control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md#gamepad).

The board sends this packet 20 times a second even if nobody uses the gamepad and nothing changes. In 41 minutes of recordings on the examined robot no other gamepad report came.
So do not take its arrival as a sign that somebody holds the gamepad. Act only when a report differs from the one before, and expect the packet between a question to a servo and its answer.

<details>
<summary>The gamepad report with nothing pressed, field by field (5 rows)</summary>

The whole packet was captured on 2026-12-30. Whether the gamepad itself was switched on was not noted.

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=offset_bytes,field,type,example_bytes,example_value,known_by where=protocol:control-board,packet:frame sort=order notes=no -->
| Offset (bytes) | Field | Type | Example bytes | Example value | Known by |
|---|---|---|---|---|---|
| 0 | start | uint8 x 2 | AA 55 (measured) | start of a packet (measured) | measured |
| 2 | function | uint8 | 08 (measured) | gamepad report (measured) | measured |
| 3 | length | uint8 | 07 (measured) | 7 bytes (measured) | measured |
| 4 | payload | depends on the function | 00 00 00 00 00 00 00 (measured) | no button pressed, both sticks and the direction pad at rest (measured) | measured |
| 4 + length | crc | uint8 | 8D (measured) | checksum (measured) | measured |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code (library, `buttons_map` and `get_gamepad`); the packet at rest was [captured](../evidence/2026-12-30-control-board-timing/packets.txt) on 2026-12-30 (measured), and the zeros were [counted](../evidence/2026-12-30-control-board-timing/battery-and-gamepad-reports.csv) on 2026-12-30 and 2026-12-31, when another program than the maker's held the port. The directions of the sticks and the pad are inferred from the library.

**Next:** [servo bus protocol](servo-bus-protocol.md), for the second line, between the control board and the servos, or [board driver library](../rebuild/board-driver-library.md#reading-a-report), to write a reader of your own.

## Open questions

The gaps do not hinder a program that reads the battery and the motion sensor. Test the buttons, sticks and direction pad on your robot before you build on them, because no report of a stick or the direction pad was seen with anything moved, and of the buttons only two presses. Those tests stand on
[their page](using-display-and-controls.md#open-questions), and those of the motion sensor on [IMU](../hardware/imu.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Buttons (0x06):** save the raw bytes of every report while `K1` is clicked, double-clicked and held for 3 seconds, with the robot on a stand and its programs stopped; the program of 2026-12-30 kept only what it did at a press. Leave `K2` alone, because the legs can move.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>9 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_sbus
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function buf_write
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.3.1.1
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x0800F16E
  - address 0x0801152C, the receiving code, and 0x08011B10, the code that builds a packet
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol))
  - page 26
  - page 27 and 28
  - page 28

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
