<!--
title: "Board driver: tests"
description: "How to check a copy of the board driver without a robot -- the exact packet for each message, the result of each report and servo read, values it must refuse, and ten tests of the running node."
part: rebuild
status: draft
order: 53
group: The robot programs
-->
# Board driver: tests

These tests tell a wrong copy of the [board driver](board-driver-program.md) (`/ros_robot_controller`) from the original. The board driver turns
messages of the robot's ROS programs into packets for the control board, and reports of the board into messages. Every movement of legs
and arm passes through it, so test your copy before it meets a servo. You need no robot: a small object takes the place of the serial
port. Remember that the original has faults, and that a good copy differs from it in four of the ten tests of the running node.

All packets on this page came from the maker's library, run with such an object in place of the port. The tests of the node as a whole
follow from the maker's code and were run only with a stand-in for ROS too. Nothing here was tried on the robot.

Read first: [board driver program](board-driver-program.md), and [board driver library](board-driver-library.md), which hold the rules that
are tested here.

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 most likely makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the test set-up: you see both ends of your copy, and no control board is there.

```mermaid
flowchart LR
  T["your test"] -->|"message or call"| D["your copy of<br/>the board driver"]
  D -->|"packet"| S["object in place<br/>of the serial port"]
  S -->|"bytes of a report"| D
  D -->|"message"| T
  S -->|"record of what was written"| T
```

## How a test works

Put an object in place of the serial port that records what is written and returns the bytes you give it. Then follow one test.
Send your copy a message for servo 1 to go to 500 in 1.001 s. The object should have recorded `AA 55 05 07 01 E8 03 01 01 F4 01 F5`. The
bytes `E8 03` are the time, 1000 ms with the lowest byte first. So the copy cut the time and did not round it, as the original does.

A test of a report runs the other way: the object returns the bytes, and you look at the message that comes out. None of the packets
belongs on the port of a standing robot, because there they move servos and change what they store.

## Commands

The first group checks the bytes that go out. Give your copy the message or call on the left and compare what was written with the
packet on the right. The rows with odd times test one rule:
[milliseconds are cut, not rounded](board-driver-library.md#sending-a-command). The times of light and buzzer are float32 fields, numbers
of 32 bits, and must really pass through float32. 0.01 then becomes a little less than 0.01, and 9 ms are sent.

| Message or call | Packet |
|---|---|
| start, first packet | `AA 55 04 03 07 01 00 29` |
| start, second packet | `AA 55 03 16 01 04 00 00 00 00 00 01 00 00 00 00 02 00 00 00 00 03 00 00 00 00 07` |
| `set_position`, duration 0.5, servo 1 to 500, servo 24 to 1000 | `AA 55 05 0A 01 F4 01 02 01 F4 01 18 E8 03 E6` |
| `set_position`, duration 1.001, servo 1 to 500 | `AA 55 05 07 01 E8 03 01 01 F4 01 F5` (1000 ms) |
| `set_position`, duration 66, servo 23 to 500 | `AA 55 05 07 01 D0 01 01 17 F4 01 A1` (464 ms) |
| `set_position`, duration -0.001, servo 23 to 500 | `AA 55 05 07 01 FF FF 01 17 F4 01 37` (65535 ms) |
| `set_position` with an empty list | nothing |
| `set_buzzer`, 1900, 0.2, 0.01, 1 | `AA 55 02 08 6C 07 C8 00 09 00 01 00 DC` (9 ms, not 10) |
| the library's `set_buzzer(1900, 0.2, 0.01, 1)` called from Python | `AA 55 02 08 6C 07 C8 00 0A 00 01 00 54` |
| `set_led`, id 1, 0.7, 0.9, repeat 3 | `AA 55 01 07 01 BB 02 83 03 03 00 D5` (699 and 899 ms) |
| `set_oled`, index 2, `IP:0.0.0.0` | `AA 55 0A 0C 02 0A 49 50 3A 30 2E 30 2E 30 2E 30 8B` |
| `set_motor`, motor 1 at 0.6, motor 2 at -0.6 | `AA 55 03 0C 01 02 00 9A 99 19 3F 01 9A 99 19 BF B2` |
| `set_motor` with an empty list | `AA 55 03 02 01 00 03` |
| `pwm_servo/set_state`, 0.5, servo 1 to 1500, servo 2 to 1000 | `AA 55 04 0A 01 F4 01 02 01 DC 05 02 E8 03 66` |
| `pwm_servo/set_state`, one entry with `id` [1] and `offset` [0] and no position | `AA 55 04 03 07 01 00 29` and nothing more |

If only the last byte differs, look at your [checksum](../api/control-board-serial-protocol.md#checksum). These rows are those with a trap in them.
A worked packet for every other call, such as releasing a servo or silencing the buzzer, stands in a folded table of the
[protocol's page](../api/control-board-serial-protocol.md#request-and-reply-of-each-command).

How this is known: the maker's library was run in this way.

### Calls at their edges

The rows above came through ROS messages. These tests show what the library does with odd arguments that the messages never bring to it.

| Call from Python | Packet |
|---|---|
| `bus_servo_set_position(0.5, [])` | `AA 55 05 04 01 F4 01 00 AC` |
| `bus_servo_stop([])` | `AA 55 05 02 03 00 9B` |
| `pwm_servo_set_position(66, [[1, 1500]])` | `AA 55 04 07 01 D0 01 01 01 DC 05 48` (464 ms) |
| `bus_servo_set_angle_limit(1, [100.9, 900.9, 5])` | `AA 55 05 06 30 01 64 00 84 03 90` (100 and 900) |
| `bus_servo_set_offset(1, -3.7)` | `AA 55 05 03 20 01 FD 83` (-3) |
| `set_motor_speed([[1.5, 0.5]])`, and the same with 0.5 in place of 1.5 | `AA 55 03 07 01 01 00 00 00 00 3F D0` (motor 1) |
| `bus_servo_set_position(1, [[1, 500, 9]])` | `AA 55 05 07 01 E8 03 01 01 F4 01 F5` (the 9 is ignored) |
| `bus_servo_enable_torque(1, None)` | `AA 55 05 02 0C 01 DD` (hold, as with 0) |
| `bus_servo_set_position(1, [[1, 500.0]])`, `bus_servo_set_angle_limit(1, [100])`, `set_buzzer(1900.0, 0.2, 0.01)`, a stop of 254 servos | an error, nothing written |

How this is known: the maker's library was run in this way.

### Display texts that the original sends wrong

In one command a good copy must differ from the original: a display text with a character outside ASCII, or with more than 23 bytes. Send these texts for line 1.
In the table e-acute is the character U+00E9, which takes the two bytes `C3 A9`.

| Text | Packet of a rebuild | The original |
|---|---|---|
| `caf` and e-acute | `AA 55 0A 07 01 05 63 61 66 C3 A9 EC` | gives the length 4 for 5 bytes |
| 24 times `a` | `AA 55 0A 19 01 17`, 23 times `61`, `4C` | sends all 24 |
| 22 times `a` and e-acute | `AA 55 0A 18 01 16`, 22 times `61`, `1B` | sends 24 bytes with the length 23 |

The third text shows the rule for the cut. Its last character does not fit whole, so it is left out, and 22 bytes go out.

How this is known: the original's side from a run of the maker's library; the rebuild's side calculated from the
[rule](board-driver-library.md#what-to-copy-and-what-to-repair), and reproduced by a rebuild written from this spec.

## Reports

Now the other direction. These tests check the packet reader and the decoding of the library. Switch receiving on, feed the bytes on the left, and make the call once unless the row says otherwise.

| Bytes received | Call and result |
|---|---|
| `AA 55 00 03 04 17 2B 97` | `get_battery`: 11031; a second call: `None` |
| `AA 55 00 03 05 17 2B 3C` | `get_battery`: `None` |
| `AA 55 00 03 04 17 2B 97 AA 55 00 03 04 18 2B 8F` | `get_battery`: 11031, then `None`; the newer 11032 is lost |
| `AA 55 00 03 04 17 2B 98 AA 55 00 03 04 18 2B 8F` | one line about a wrong checksum; `get_battery`: 11032 |
| `AA AA 55 00 03 04 17 2B 97` | `get_battery`: `None` in the original; 11031 if your reader accepts a second 0xAA, which does no harm |
| `AA 55 06 02 01 01 DC` | `get_button`: (1, 1) |
| `AA 55 06 02 01 20 A1` | `get_button`: (1, 0) |
| `AA 55 06 02 01 10 1F` | `get_button`: `None` |
| `AA 55 07 18 00 00 00 3F 00 00 80 BE 00 00 80 3F 00 00 B4 42 00 00 A0 C0 00 00 00 3F F7` | `get_imu`: 0.5, -0.25, 1.0, 90.0, -5.0, 0.5 |
| `AA 55 08 07 67 99 09 7F 80 C0 40 60` | `get_gamepad`: axes -1.0, -1.0, 0.5, 0.503937, 1.0, 1.0, 1.0, 0.0; places 0, 3, 4, 7 and 10 of the buttons are 1 |
| `AA 55 08 07 00 00 0D 80 7F 7F 80 2A` | `get_gamepad`: axes 1.0, 1.0, -1.0, -1.0, 0.0, 0.0, -1.0, 0.0; no button |
| `AA 55 08 07 00 00 00 00 00 00 00 8D` | `get_gamepad`: eight times 0.0 and no button; print the list, and no place may show -0.0 |
| `AA 55 09 24 C0 00 E0 03 00 07 00 00 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 00 00 00 00 6F` | `get_sbus`: -1.0, 0.0, 1.0, -1.24, then twelve times 0.0 |
| `AA 55 09 24 C0 00 E0 03 00 07 00 00 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 00 00 01 00 AB` | `get_sbus`, signal lost: four times 0.5, four times 0 (`0.0` in a rebuild), eight times 0.5 |
| `AA 55 06 03 01 01 09 E7` | `get_button`: (1, 1), although the payload is a byte too long |
| `AA 55 06 02 01 03 60`, `AA 55 08 06 00 00 00 00 00 00 A4` | `get_button`, `get_gamepad`: an error in the original; `None` in a rebuild |

One of these results can be followed into ROS. The [publish thread](board-driver-program.md#the-publish-thread) must turn the motion sensor report above into this message on
`imu_raw`: acceleration 4.903325, -2.4516625, 9.80665 (m/s2) and turning rate
1.570796, -0.087266, 0.008727 (rad/s), with frame `imu_link` and orientation 0, 0, 0, 0.

How this is known: the maker's library was run in this way.

## Servo reads

A servo read joins both directions, so these tests check question and answer together. Give the reply only after the question was written. The third column shows the payload; put it into a packet with function 0x05, or 0x04 for the last row.

| Call | Packet written | Payload of the reply | Result |
|---|---|---|---|
| `bus_servo_read_position(1)` | `AA 55 05 02 05 01 6F` | `01 05 00 F4 01` | [500] |
| the same | the same | `01 05 00 F6 FF` | [-10] |
| the same | the same | `01 05 FF 00 00` | `None` |
| `bus_servo_read_id()` | `AA 55 05 02 12 FE D8` | `FE 12 00 05` | [5] |
| `bus_servo_read_offset(1)` | `AA 55 05 02 22 01 C0` | `01 22 00 F6` | [-10] |
| `bus_servo_read_angle_limit(1)` | `AA 55 05 02 32 01 2C` | `01 32 00 00 00 E8 03` | [0, 1000] |
| `pwm_servo_read_position(1)` | `AA 55 04 02 05 01 E0` | `01 05 DC 05` | 1500, not in a list |

A rebuild with [the five rules](board-driver-library.md#a-servo-read-that-cannot-hang) must also pass these three. The original fails all of them.

| `bus_servo_read_position(1)`, and the board sends | Result |
|---|---|
| nothing | `None` after 0.1 s, and the next read works |
| `AA 55 05 05 02 05 00 58 02 9D` (servo 2 at 600), then `AA 55 05 05 01 05 00 F4 01 92` directly behind it | [500], not [600]; `None` means that the servo stores have room for one payload only |
| `AA 55 05 05 01 07 00 F8 2A DB` (a voltage) before the question, then `AA 55 05 05 01 05 00 F4 01 92` after it | [500], not [11000] |

How this is known: the maker's library was run in this way; the last three results come from a rebuild written from this spec.

## The order of a message with servo settings

One message can cause many packets, and then their order counts too. One entry of `bus_servo/set_state` that uses every field shows it:
`present_id` [1, 24], `target_id` [1, 25], `position` [1, 500], `offset` [1, -10], `position_limit` [1, 100, 900],
`voltage_limit` [1, 4500, 14000], `max_temperature_limit` [1, 85], `enable_torque` [1, 0], `save_offset` [1], `stop` [1], and `duration` 0.5.
This message is for the stand-in only: on a robot it would change the ID of servo 24. Expect nine packets:

| Number | Packet | What |
|---|---|---|
| 1 | `AA 55 05 03 10 18 19 8B` | new ID |
| 2 | `AA 55 05 03 20 18 F6 FD` | offset |
| 3 | `AA 55 05 06 30 18 64 00 84 03 1F` | position limits |
| 4 | `AA 55 05 06 34 18 94 11 B0 36 C4` | voltage limits |
| 5 | `AA 55 05 03 38 18 55 DF` | temperature limit |
| 6 | `AA 55 05 02 0C 18 DC` | hold |
| 7 | `AA 55 05 02 24 18 6B` | save the offset |
| 8 | `AA 55 05 07 01 F4 01 01 18 F4 01 94` | the move |
| 9 | `AA 55 05 03 03 01 18 25` | the stop |

Packets 1 to 7 are at least 20 ms apart. Packet 8 follows 7 after 20 ms, and 9 follows 8 at once. All packets after the first still go to
the old ID 24 (hexadecimal 18), which is a
[known fault](board-driver-program.md#a-message-that-changes-a-servos-id-sends-its-other-settings-to-the-old-id) of the original.

How this is known: the maker's library was run in this way; the waits from Hiwonder's code.

## Values that must be refused

Not every value may become a packet. Each of these must raise an error in the library without a byte sent: servo ID 256, motor 0,
offset 200, temperature limit 128, light time 66 s, a move of 84 servos. In the original such an error goes on to end the node; your
node should [drop the message and go on](board-driver-program.md#what-happens-on-a-failure).

How this is known: the maker's library was run in this way; the end of the node from Hiwonder's code.

## The node as a whole

The last tests need ROS running beside the stand-in port. First see that ROS finds your package after the build. `ros2 pkg executables ros_robot_controller`
must print `ros_robot_controller ros_robot_controller`, and `ros2 launch ros_robot_controller ros_robot_controller.launch.py --show-args` must list the
argument `imu_frame`.

In the tests 4, 7, 8 and 9 a good rebuild differs from the original, because there the original fails.

1. `ros2 service list` shows `init_finish` only after the two start packets were written.
2. Feed 114 motion reports a second: `imu_raw` carries 36 to 50 messages a second, never more than 50.
3. Send false on `enable_reception`: all five topics stop, and a message on `bus_servo/set_position` is still written. Send true: they
   come back.
4. Feed nothing for 10 s, then reports again: a rebuild publishes them. The original does not.
5. End the node with Ctrl+C: the packet with speed 0 for four motors is written, and no servo packet.
6. Feed `AA 55 08 07 00 00 00 00 00 00 00 8D`: the first five numbers of `axes` on `joy` are 0.0. `ros2 topic echo` shows -0.0 if your
   copy turns a resting stick round.
7. Send `bus_servo/set_state` with two entries: servo 1 with `offset` [1, 5], servo 2 with `offset` [1, 200]. A rebuild writes nothing,
   logs the message and serves the next one. The original writes the first offset and ends.
8. Give the reply -10 to a position question of `bus_servo/get_state`: the list `position` is empty, `success` is true, and the node
   lives on. Then ask `pwm_servo/get_state` for the position of servo 1 and feed `AA 55 04 04 01 05 DC 05 53`: `position` is [1500], `offset` and `id` are
   empty, `success` is true. The original ends at either request.
9. Feed the button packet `AA 55 06 02 01 03 60`, whose event number is not a known one, then `AA 55 00 03 04 17 2B 97`: `battery`
   carries 11031. Then feed the radio packet with the lost signal from [the reports above](#reports) and the battery packet once
   more: `channel` on `sbus` holds four times 0.5, four times 0.0 and eight times 0.5, and `battery` carries 11031 again. The original publishes
   nothing any more after the first packet of either kind.
10. Send `bus_servo/set_state` with `duration` not a number (`.nan` on the command line) and two entries: the first with `present_id` [1] and nothing else, the
    second for servo 1 with `offset` [1, 5]. Exactly one packet is written, `AA 55 05 03 20 01 05 35`, by the original too. A copy that writes nothing checks values that
    [enter no packet](board-driver-program.md#what-happens-on-a-failure).

If you left out the two start packets, as this robot allows, test 1 has nothing to wait for and test 5 expects no packet at all.

How this is known: these tests follow from the maker's code. A node written from this spec passed tests 1 to 9 with stand-ins for ROS and for the port. The maker's node gave the
packet of test 10 in the same way. The look at the package was not run, and nothing was run under real ROS 2.

**Next:** [servo program](servo-program.md), which sends the board driver its positions, or the [acceptance tests](acceptance-tests.md), for the checks with the real board and how to hold the robot during them.

## Open questions

Nothing is open about the packets. The tests of the running node still have to be run once with the original, which needs ROS 2 but no
robot. What the original prints when it ends is asked for on [board driver program](board-driver-program.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, servo sockets
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 13
  - section 4, command 31
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
