<!--
title: Board driver library
description: "How to write the Python library that speaks to the control board -- opening the port, receive thread, packet reader, decoding of reports, sending commands, servo reads, and all constants."
part: rebuild
status: draft
order: 52
group: The robot programs
-->
# Board driver library

The board driver library lets a Python program talk to the robot's [control board](../hardware/control-board.md), which drives the servos.
It opens the serial port, turns a call such as "move these servos" into a packet of bytes, and takes apart the packets
that the board sends back. The [board driver program](board-driver-program.md) (`/ros_robot_controller`), which joins the board to ROS, is built on
it, so the steps of the legs and the arm pass through it. The library itself uses no ROS. You write all of it except the access to the port, which the
ready-made pySerial gives. Remember that it hardly checks anything: a number that does not fit raises an error, and any other
position goes to the servos as it is.

This page rests on the maker's code, `ros_robot_controller_sdk.py`, read completely. The copy on the examined robot is the same
file as in [Hiwonder's code](../overview/references.md#maker-code). The expected results in the
[tests](board-driver-tests.md) come from running its functions with a stand-in for the serial port, not from the robot. How fast the real board
answers was [measured](../api/control-board-serial-protocol.md#timing) on 2026-12-30; the limit of 0.1 s for a servo read on this page is a choice of this spec. Read first:
[control board serial protocol](../api/control-board-serial-protocol.md) for the packet layout and the checksum.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The drawing shows the round trip through the library. Above the control board is the way of a call, below it the way of what the board sends back.

```mermaid
flowchart TB
  C[Your program or the board driver]
  P[Pack the call into one packet]
  D[Decode the payload]
  Q[Seven stores,<br/>room for one payload each]
  R[Packet reader<br/>in the receive thread]
  B[Control board]
  C -->|a command or a question| P
  P -->|the whole packet, in one write| B
  B -->|one byte at a time| R
  R -->|a payload, if its store is empty| Q
  Q -->|a report, or the answer to a question| D
  D -->|numbers, or None| C
```

## How it works

Follow one question, "where is servo 1?", because it passes every part. A program makes one object of the class `Board`. This opens the port and starts the
receive thread, a second line of work inside the program that does nothing but read the port. Then the program calls `bus_servo_read_position(1)`. The
library packs the question into the packet `AA 55 05 02 05 01 6F`, writes it to the port and waits.

The board answers `AA 55 05 05 01 05 00 F4 01 92`. The receive thread hands these bytes one by one to the packet reader, which recognizes the start, collects the packet and compares the checksum. If it is right, the
reader takes out the payload, the content of the packet without its frame. It puts the payload into a store, a place in memory with room for one payload;
each kind of packet that the library reads has its own. The waiting call takes it from there, decodes it and returns `[500]`, the position.

Everything else is a part of this way. A command ends after the write, because the board does not answer it. A report, such as a reading of
the motion sensor, begins at the board, because the board sends it unasked. It then lies in its store until the program asks for it.

This has three consequences:

- **A program that asks seldom gets an old reading first.** While a report waits in its store, newer ones of the same kind are thrown away.
- **A lost answer stops the caller for ever.** The original waits without a time limit. This page gives [rules for a read that cannot hang](#a-servo-read-that-cannot-hang).
- **The caller must check what it sends.** The library knows nothing of joints or safe positions.

How this is known: Hiwonder's code; the packets are those of the [serial protocol](../api/control-board-serial-protocol.md#reading-a-servo).

## What you need

To write and test the library you need only a computer with Python and pySerial, because a stand-in can take the place of the port. The robot's container has
Python 3.10.12 and pySerial 3.5, a library for serial ports. On the robot the port has the name `/dev/rrc`, which comes from a
[device rule](../software/configuration.md#stable-device-names).

Three tables on other pages complete this one:

- the signature and the return value of every public call: [Python libraries](../api/python-libraries.md#control-board-library);
- the bytes of each command and its reply: [control board serial protocol](../api/control-board-serial-protocol.md#request-and-reply-of-each-command);
- the exact bytes of every test: [board driver: tests](board-driver-tests.md).

How this is known: the versions are listed with their source under [what you need](board-driver-program.md#what-you-need) for the board driver program.

## Names that other programs import

Other programs reach the library by its names, so begin with these. The main one is the class `Board`; its calls follow in the sections below.
The table lists what else the file offers.

| Name | What it is |
|---|---|
| `checksum_crc8(data)` | the checksum of a sequence of bytes, as a number |
| `crc8_table` | the 256 checksums of the single bytes 0 to 255, as a list |
| `PacketFunction` | numbers 0 to 11: `PACKET_FUNC_SYS`, `_LED`, `_BUZZER`, `_MOTOR`, `_PWM_SERVO`, `_BUS_SERVO`, `_KEY`, `_IMU`, `_GAMEPAD`, `_SBUS`, `_OLED`, `_NONE`; each name begins with `PACKET_FUNC` |
| `PacketReportKeyEvents` | the button events: `KEY_EVENT_PRESSED` 0x01, `KEY_EVENT_LONGPRESS` 0x02, `KEY_EVENT_LONGPRESS_REPEAT` 0x04, `KEY_EVENT_RELEASE_FROM_LP` 0x08, `KEY_EVENT_RELEASE_FROM_SP` 0x10, `KEY_EVENT_CLICK` 0x20, `KEY_EVENT_DOUBLE_CLICK` 0x40, `KEY_EVENT_TRIPLE_CLICK` 0x80 |
| `PacketControllerState` | the states of the packet reader; each name begins with `PACKET_CONTROLLER_STATE_`: `STARTBYTE1` 0, `STARTBYTE2` 1, `LENGTH` 2, `FUNCTION` 3, `ID` 4, `DATA` 5, `CHECKSUM` 6 |
| `SBusStatus` | a holder for one report of a radio receiver, made without arguments: `channels` (16 zeros), `channel_17`, `channel_18` and `fail_safe` (`False`), `signal_loss` (`True`) |
| `port`, on an object of `Board` | the pySerial port object; a caller closes the link with `board.port.close()`, 0.1 s after [switching receiving off](#the-receive-thread) |
| `Board.buttons_map` | a dictionary from name to bit with 12 entries; each name is `GAMEPAD_BUTTON_MASK_` and one of `L2`, `R2`, `SELECT`, `START`, `L3`, `R3`, `CROSS`, `CIRCLE`, `SQUARE`, `TRIANGLE`, `L1`, `R1`; the bits are on the [reports page](../api/control-board-reports.md#gamepad-0x08) |

The three sets of numbers are of Python's type `IntEnum`, so their members compare equal to plain numbers. Do not read the packet layout from
`PacketControllerState`: in a packet the function (3) comes before the length (2), and `ID` (4) is never used.

The maker's own programs use only `Board` and its calls. They touch no other attribute of the object, so name the inner ones as you like. In the container only the board driver program imports the library. The maker's two
[desktop programs](desktop-tools.md#reaching-the-servos) and the button program on the computer carry copies of their own, which build the same packets.
These copies differ from the library in two behaviors:

- They go on receiving after the board was silent for a while, but the library [stops for good](#the-receive-thread).
- The copies of the two desktop programs do not wait 0.5 s after opening the port.

How this is known: Hiwonder's code; who imports the library was found by a search of the maker's programs.

## Opening the port

Making a `Board` opens the port, and the order of the steps matters. By the schematic, two extra lines of the port, RTS and DTR, lead to the
reset circuit of the board's processor. Both must be set to off in the port object before it opens the port; the hazard at the top of this page links to what can happen otherwise.

`Board(device="/dev/rrc", baudrate=1000000, timeout=5)` does this:

1. It marks receiving as off.
2. It makes a pySerial port object with the speed (bit/s) and the read timeout (seconds), but without a device name, so that
   nothing opens yet. The rest is pySerial's default: 8 data bits, no parity, 1 stop bit, no flow control. Writing has no
   time limit, and no exclusive lock is asked for.
3. It sets RTS and DTR to off. Then it sets the device name and opens the port. pySerial throws away what was waiting in
   the port. An error of pySerial at this point goes to the caller.
4. It sets the packet reader to its first state. It makes the seven stores, each with room for one payload: system (the battery), bus servo, pulse-width servo, button, motion sensor, gamepad, radio.
   A rebuild needs more room, 16 payloads, in the two servo stores, for the reason given under [a servo read that cannot hang](#a-servo-read-that-cannot-hang).
5. It waits 0.5 s.
6. It starts the receive thread as a daemon thread, one that does not keep the program alive.

Receiving is still off after these steps. A caller switches it on with `enable_reception(enable=True)` before it expects any reading. That call only sets
the mark; it neither empties a store nor touches the port.

### The moment after the port opens

Step 3 does not keep the lines off from the first moment. Linux itself switches both on when it opens a port. pySerial then switches them off one after the
other, first DTR and then RTS. So for a moment RTS is on and DTR is off, the state that by the schematic
[holds the processor in reset](control-board-circuit.md#reset-and-loader).

The examined board came through this. Its port was opened in the same way twice on 2026-12-28, and each time motion reports arrived at their full rate
in the 3.5 s that followed. One of the two readings held four battery reports in that time. By the published firmware file a board that has just started sends its first one
after 1.05 s, and so could not send four before 4.2 s. So that opening did not restart the board (inferred).

It follows that a copy needs no guard: make the same pySerial calls in the same order. If you open the port without pySerial, switch both lines off in one request,
and the moment does not arise. This was tried: on 2026-12-30 another program opened the port of the examined board 100 times in this way while all servos held. It used one system call directly after each opening (`TIOCMBIC` with `TIOCM_RTS | TIOCM_DTR`) and let closing leave the lines alone (`HUPCL` cleared).
After each opening the board answered a question to a servo within about 4 ms, and it was never silent for more than 0.3 s, so it had not restarted. No servo let go, and no joint moved more than 0.5 degrees. (The first report came after 0.67 to 1.21 ms, but it can have waited in the USB chip or the computer since before the opening.)

Why the maker waits 0.5 s in step 5 is not known; keep it, because the two readings waited as long.

How this is known: Hiwonder's code, class `Board`; Hiwonder's schematic for the two lines; the port object from the [pySerial manual](../overview/references.md#pyserial-documentation) and the
[pySerial source](../overview/references.md#pyserial-source); Linux from its [source](../overview/references.md#linux-tty-source), version 4.9; the reports measured on 2026-12-28, the [100 openings](../evidence/2026-12-30-control-board-timing/opening-the-port.txt) on 2026-12-30.

## The receive thread

From now on the receive thread alone reads the port. In a rebuild it should repeat this for ever:

1. If receiving is off, sleep 10 ms and look again. Bytes that arrive meanwhile wait in the operating system.
2. If it is on, read one byte, waiting at most the 5 s of the timeout.
3. If a byte came, give it to the packet reader below.
4. If none came, go back to step 1.

Switching receiving off does not break off a read that has begun. The byte that ends this read still goes to the packet reader, in the original too, so the thread can
take one more byte from the port. While the board sends its motion readings, every 8.8 ms, this happens within milliseconds.

A caller that wants to close the port must therefore switch receiving off, wait 0.1 s and close it then. The thread then sleeps and never notices. If a read is still running at the close,
it fails and the thread ends with an error text (inferred). A rebuild may do the same, because the port is closed only at the end of a program.

The original does the same as these four steps but for a fault in step 4. After 5 s without a byte its thread ends by accident, and then no report and no answer arrives any more. What
exactly happens is under [failures](board-driver-program.md#what-happens-on-a-failure).

How often does that strike? Not while the robot runs: in about an hour of recordings with the power switch on, the longest gap between two motion reports was 40 ms, most likely because the script that read them was late. A fast program saw at most 14.5 ms in 52 minutes. No packet was damaged ([more](../api/control-board-serial-protocol.md#behavior-on-errors)). But with the switch off the board
[can be silent](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all) for hours. A driver that is started then, or that runs while the robot is switched off and on again, must wait and go on, so repair step 4.

How this is known: Hiwonder's code for the library; the gaps and checksums [counted](../evidence/2026-12-30-control-board-timing/line-faults.csv) on 2026-12-30 and 2026-12-31, when another program than the maker's held the port under [another system than the maker's](../overview/as-examined.md#readings-under-another-system).

### The packet reader

The packet reader finds packets in the stream of bytes. It takes one byte at a time and remembers which part of a packet must come next. The drawing shows
these states for a good packet; after the checksum, and at any byte that does not fit, the reader goes back to the first one.

```mermaid
flowchart TB
  A[first start byte] -->|0xAA| B[second start byte]
  B -->|0x55| F[function]
  F -->|0 to 10| L[length]
  L -->|1 to 255| P[payload]
  P -->|last byte| K[checksum]
  L -->|0| K
```

The table gives every case. Find the state on the left, then the byte that arrives.

| State: waiting for | Byte | What the reader does | Next state |
|---|---|---|---|
| first start byte | 0xAA | nothing | second start byte |
| first start byte | anything else | drops it | first start byte |
| second start byte | 0x55 | nothing | function |
| second start byte | anything else, also 0xAA | drops both | first start byte |
| function | 0 to 10 | remembers it | length |
| function | 11 or more | drops the packet | first start byte |
| length | 0 | remembers it | checksum |
| length | 1 to 255 | remembers it | payload |
| payload | any | adds it | payload, or checksum when the length is reached |
| checksum | right | hands the payload to the store of its function | first start byte |
| checksum | wrong | drops the packet and prints one line, in Chinese, that the check failed | first start byte |

Four details can be seen from outside:

- After `AA AA 55` the reader has lost the start of that packet, because the second 0xAA sent it back.
- There is no time limit inside a packet, and the state is kept while receiving is off.
- Functions 1, 2, 3 and 10 have no store, so a packet with one of these numbers is dropped in silence.
- A payload enters its store only if there is room, which in the original means that the store is empty. Otherwise the new payload is lost and the old one stays.

How this is known: Hiwonder's code, function `recv_task`. The silent port was not provoked on the examined robot.

## Reading a report

What the receive thread has stored, a program collects with one of five calls: `get_battery`, `get_button`, `get_imu` (the motion sensor), `get_gamepad` and `get_sbus` (a radio
receiver). They work alike and never wait:

1. If receiving is off, print the name of the call with a request to enable reception first, and return `None`. A payload in the store stays there.
2. If the store is empty, return `None`.
3. Otherwise take the payload out, decode it and return the result.

No program reads the printed lines of this library, so their wording is free.

The table gives the payload of each report. uint8 and uint16 are whole numbers of 8 and 16 bits without a sign, int8 and int16 the same with a sign, and
float32 is a 32-bit floating-point number. All are little-endian: the lowest byte comes first.

| Call | Payload | Result |
|---|---|---|
| `get_battery` | uint8 kind, uint16 v | v in mV if kind is 4; for any other kind `None`, and the report is gone |
| `get_button` | uint8 button, uint8 event | (button, 1) for event 0x01, (button, 0) for 0x20, `None` for the other six events |
| `get_imu` | 6 x float32 | the six numbers as they are: acceleration x, y, z in g, then turning rate x, y, z in degrees per second |
| `get_gamepad` | uint16 bits, uint8 pad, int8 lx, ly, rx, ry | two lists, [below](#the-two-lists-of-the-gamepad) |
| `get_sbus` | 16 x int16, 4 x uint8 (channel 17, channel 18, `signal_loss`, `fail_safe`) | 16 numbers, [below](#the-radio-receiver) |

A rebuild should return `None` for a payload that does not fit. The original raises an error for a payload of another length and for a button event that is not one
of the eight, and that error [stops all topics of the board driver program](board-driver-program.md#what-happens-on-a-failure). Two cases pass in the original: a button payload
may be longer than 2 bytes, and a battery payload of another kind than 4 gives `None` whatever its length.

### The two lists of the gamepad

The gamepad report packs its buttons into bits and its two sticks into small numbers. The library turns them into the two lists of the ROS message `Joy`: `axes`, the first
list, for sticks and direction pad, and `buttons`, the second.

For a stick value v it first makes s(v) = v / 127 if v is above 0, v / 128 if v is below 0, and 0.0 if v is 0. The values lx and ly belong to the left stick, rx and ry to the right one.

| Place in the first list (8 numbers) | Value |
|---|---|
| 0, 1 | -s(lx), s(ly) |
| 2, 3 | -s(rx), s(ry) |
| 4, 5 | place 4 is 1.0 if R2 (0x0002) is down, place 5 is 1.0 if L2 (0x0001) is down, else 0.0 |
| 6 | 1.0 if the pad is 9 (left), -1.0 if 13 (right), else 0.0 |
| 7 | 1.0 if the pad is 15 (up), -1.0 if 11 (down), else 0.0 |

The direction left to right is turned round, and the scale is chosen before the turn. So the stick fully to the left (-128) gives exactly 1.0, and fully to the right (127)
exactly -1.0. A stick at rest must give 0.0 and not the negative zero that Python makes of `-0.0`. The two are equal in every
comparison, but the bytes of the message on `joy` differ. Diagonals of the pad (any other number) count as at rest.

The second list has 16 places of 0 or 1, of which eight are used:

| Place | Button | Bit |
|---|---|---|
| 0 | cross | 0x0100 |
| 1 | circle | 0x0200 |
| 3 | square | 0x0800 |
| 4 | triangle | 0x1000 |
| 6 | L1 | 0x4000 |
| 7 | R1 | 0x8000 |
| 10 | select | 0x0004 |
| 11 | start | 0x0008 |

All other places stay 0. L3 and R3 are known to the library but appear in neither list.

### The radio receiver

The last report comes from a receiver for model aircraft. The robot's board has no socket for one, so this call matters only if you want the whole library.
A channel with the raw value c becomes 2 x (c - 192) / 1600 - 1. If the flag `signal_loss` is not 0, the result is
instead 0.5 for all channels except 4 to 7, counted from 0, which are 0. The flag `fail_safe` and channels 17 and
18 change nothing.

Return this 0 as `0.0`, a number with a decimal point. The original returns the whole number 0, which the ROS message `Sbus` refuses, so there a lost signal
[ends all topics](board-driver-program.md#what-happens-on-a-failure). With `0.0` the node can publish the list like any other.

How this is known, for all reports: Hiwonder's code, the five functions named above.

## Sending a command

Commands go the other way, and the receive thread has no part in them: the caller's own thread packs and writes. Every command is put together in memory and
written with one call, in the order start bytes, function, length, payload, checksum. No command is answered. Nothing keeps two threads from writing at the same
time, so let one thread do all the writing, as the board driver program does.

Three rules cover all commands, and a rebuild must follow them to produce the same bytes.

1. **Time is cut, not rounded.** Seconds times 1000 becomes a whole number by dropping what is behind the point. This shows
   in ROS, because the times of light and buzzer are float32 there: 0.01 s arrives as 0.00999999978 and is sent as 9 ms, and 0.7 s as
   699 ms. Called from Python with the number 0.01, the library sends 10 ms.
2. **The time of a servo move is reduced to 16 bits**, for bus servos and pulse-width servos alike. So 66 s is sent as 464 ms, without an error, and a slow move
   becomes a [fast, strong one](../api/control-board-serial-protocol.md#moving-servos). In the same way -0.001 s is sent as 65535 ms. The times of light and buzzer are not reduced: outside 0 to 65535 ms they raise an error.
3. **What does not fit raises an error and nothing is sent.** A servo ID, a count or a line number must fit 0 to 255, a position
   0 to 65535, an offset and a temperature limit -128 to 127. A payload above 255 bytes raises an error too, so one move holds at
   most 83 servos, one stop 253 and one motor command 50 motors. A time that is infinite or not a number raises an error as well.

### Commands to the servo bus

The 24 servos of the robot share one line, the servo bus, and all its commands have function 0x05. Two of them need care, also when you only test your copy:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

The table gives the payload in the order of the bytes; "ms" is a time in milliseconds as uint16. Keep the names of the arguments, so that calls by keyword work.

| Call | Payload |
|---|---|
| `bus_servo_set_position(duration, positions)` | 0x01, ms duration, uint8 count, then for each [ID, position]: uint8, uint16 |
| `bus_servo_stop(servo_id)` | 0x03, uint8 count, then uint8 for each ID of the list |
| `bus_servo_enable_torque(servo_id, enable)` | 0x0C if `enable` counts as false in Python (0, `False`, `None`), 0x0B for anything else; then uint8 ID |
| `bus_servo_set_id(servo_id_now, servo_id_new)` | 0x10, uint8 present ID, uint8 new ID |
| `bus_servo_set_offset(servo_id, offset)` | 0x20, uint8 ID, int8 offset |
| `bus_servo_save_offset(servo_id)` | 0x24, uint8 ID |
| `bus_servo_set_angle_limit(servo_id, limit)` | 0x30, uint8 ID, uint16 low, uint16 high |
| `bus_servo_set_vin_limit(servo_id, limit)` | 0x34, uint8 ID, uint16 low, uint16 high |
| `bus_servo_set_temp_limit(servo_id, limit)` | 0x38, uint8 ID, int8 limit |

`bus_servo_set_position` and `bus_servo_stop` return at once, like all commands to the other parts below. The seven others (`bus_servo_set_id`, `_set_offset`, `_save_offset`, `_set_angle_limit`,
`_set_vin_limit`, `_set_temp_limit`, `_enable_torque`) wait 20 ms after the write before the call returns.

0x0B releases the servo and 0x0C makes it hold, so the name `bus_servo_enable_torque` says the reverse of what happens. Keep the reversal in a rebuild, because the callers count on it.

### Commands to the other parts

Light, buzzer and display follow the same pattern. The robot has no motors and no pulse-width servos (hobby servos), so you need the last three rows only
for programs that call them. All of these return at once.

| Call | Function | Payload |
|---|---|---|
| `set_led(on_time, off_time, repeat=1, led_id=1)` | 0x01 | uint8 led_id, ms on, ms off, uint16 repeat |
| `set_buzzer(freq, on_time, off_time, repeat=1)` | 0x02 | uint16 freq, ms on, ms off, uint16 repeat |
| `set_oled_text(line, text)` | 0x0A | uint8 line, uint8 number of characters, the text in UTF-8 |
| `set_motor_speed(speeds)` | 0x03 | 0x01, uint8 count, then for each [motor, speed]: uint8 motor less 1, float32 speed |
| `pwm_servo_set_position(duration, positions)` | 0x04 | 0x01, ms duration, uint8 count, then for each [ID, width]: uint8, uint16 |
| `pwm_servo_set_offset(servo_id, offset)` | 0x04 | 0x07, uint8 ID, int8 offset |

Two rows hide something. `set_motor_speed` sends the motor number less 1, so motor 0 raises an error. `set_oled_text` counts characters in the length byte, but the text goes out as UTF-8, so with a character
outside ASCII the length byte is too small.

### Lists and fractions

A caller can also hand over an empty list, a list that is too long, or a fraction, and the library takes some of them without a word:

- An empty list is not refused. A move, a stop or a motor command without entries goes out with the count 0. That a message with an
  empty list moves nothing is decided in the board driver program.
- Of a list of limits only the first two numbers count, and a third is ignored. The same holds for each pair in a move or a motor command.
- Offsets and limits may be fractions and are cut to whole numbers. Positions, IDs, pulse widths, the tone `freq`, `repeat`, `led_id` and `line` must be whole
  numbers. 1900.0 raises an error too, because Python counts it as a fraction.
- A motor number may be a fraction. First 1 is taken off, then the rest is cut toward 0. So 1.5 counts as motor 1, and 0.5 does too, while 0 raises an error.

How this is known, for all commands: Hiwonder's code; the meaning of 0x0B and 0x0C [measured](../evidence/2026-12-30-servo-holding/README.md) with the packets themselves, as in [Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware).

## Reading a servo

A servo read joins the two ways: it sends a question like a command, then takes the answer from a store like a report. Only one read runs at a time.
The original does this:

1. Take the lock for servo reads, which lets one thread pass and makes the others wait. Servo bus and pulse-width reads share one lock.
2. Write a packet with two payload bytes: subcommand, servo ID.
3. Wait for a payload in the store of that function, **without a time limit**.
4. Take it apart as servo ID, subcommand, status (int8), value. Give the lock back.
5. If the status is 0, return the value or values as a list; otherwise return `None`.

The table gives the subcommand for each call and the type of the value that comes back.

| Call | Subcommand | Value in the reply |
|---|---|---|
| `bus_servo_read_position(servo_id)` | 0x05 | int16 |
| `bus_servo_read_vin(servo_id)` | 0x07 | uint16 |
| `bus_servo_read_temp(servo_id)` | 0x09 | uint8 |
| `bus_servo_read_torque_state(servo_id)` | 0x0D | int8 |
| `bus_servo_read_id(servo_id=254)` | 0x12 | uint8 |
| `bus_servo_read_offset(servo_id)` | 0x22 | int8 |
| `bus_servo_read_angle_limit(servo_id)` | 0x32 | 2 x uint16, low then high |
| `bus_servo_read_vin_limit(servo_id)` | 0x36 | 2 x uint16, low then high |
| `bus_servo_read_temp_limit(servo_id)` | 0x3A | uint8 |
| `pwm_servo_read_position(servo_id)`, function 0x04 | 0x05 | uint16 |
| `pwm_servo_read_offset(servo_id)`, function 0x04 | 0x09 | int8 |

The two reads for pulse-width servos differ from the rest: their reply has no status byte, and they return a bare number, not a list. By the firmware file the board
never answers them, and then the original [never returns](../api/python-libraries.md#control-board-library). The examined board did answer them, so it probably runs another version (inferred).

The ID 254 addresses every servo, and `bus_servo_read_id` uses it to find the ID of a servo that is connected alone. By the firmware file the board repeats the ID of the question, so the
first byte of the reply is 254 again. The servo's own ID is the value field, and that is what the call returns.

The original trusts the board to send one reply for each question. It neither empties the store before step 2 nor compares the ID and the subcommand of the reply
with its question. So if an old reply still lies in the store, the read takes that one as its answer. A reply of a wrong length raises an error.

### A servo read that cannot hang

One lost reply is enough to block the original: the call keeps the lock, so every later servo read waits behind it. The maker's code has no answer to
this, so these five rules are this spec's choice and not the maker's:

1. Empty the store of that function before you write the question, so that a late reply to an older question is not taken.
2. Wait at most 0.1 s in all, and make this limit easy to change. The examined board answered within 4.5 ms, or after 4.8 to 6.7 ms with the status -1, when nothing else waited. It first works off the moves that wait before the question,
   and each move of 24 servos takes about 24 ms ([timing](../api/control-board-serial-protocol.md#timing)). So 0.1 s leaves room for about four such moves. A reading program with a limit of 0.3 s lost
   no answer of the 24 servos on 2026-12-28, with the robot's programs stopped; take 0.3 s if reads fail on your board although the servos are well.
3. Take a reply only if its length is right, its subcommand is that of the question, and its ID is the ID that you asked.
4. For a question to 254, accept every ID. The firmware file repeats the 254, but the examined board probably runs another version (inferred).
5. Drop any other reply and go on waiting for the rest of the time. When the time is over, return `None`, as for a silent servo. Do not ask again by yourself, but tell the callers to do it: a healthy servo [misses a question now and then](../api/control-board-serial-protocol.md#behavior-on-errors), about one in some thousands.

Rule 5 works only if the stores for bus servos and pulse-width servos hold several payloads; 16 are plenty. With room for one, as in the original, the right reply can arrive while the wrong one
still lies in the store. It is then thrown away, and the read returns `None`. The five other stores keep their single place.

How this is known: Hiwonder's code, function `bus_servo_read_and_unpack`; the reply to ID 254 from
[Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware), address 0x08011960; the answers to the pulse-width reads, and those within 0.3 s, were measured on 2026-12-28, the [other times](../evidence/2026-12-30-control-board-timing/README.md) on 2026-12-30. The five rules were run with a stand-in for the port, where
a store with one place lost the right reply in 20 of 20 reads and one with 16 places in none. They were not tried on the robot.

## Constants

The table gathers all fixed numbers of the two files, the library and the [node](board-driver-program.md) around it. Two of them decide what other programs notice: the
pause after a round sets how many readings reach ROS, and the read timeout is the silence after which the original stops receiving.

| What | Value | Where it acts |
|---|---|---|
| Speed of the port | 1000000 bit/s | library |
| Read timeout | 5 s | receive thread |
| Pause after opening | 0.5 s | library, before the receive thread starts |
| Look again while receiving is off | 10 ms | receive thread |
| Pause after a command that sets something in a bus servo | 20 ms | the thread that calls, in the node the main thread |
| Pause after a round | 20 ms | publish thread of the node |
| Room in each store | 1 payload; in a rebuild 16 for the two stores of [servo replies](#a-servo-read-that-cannot-hang) | library |
| ID used by `bus_servo_read_id` without an argument | 254 | library |
| Gravity | 9.80665 m/s2 | motion sensor message of the node |
| Stick scale | 127 above 0, 128 below 0 | gamepad |
| Radio scale | 192 to 1792 becomes -1 to 1 | radio |

How this is known: Hiwonder's code.

## Check your copy

You can test all of this without a robot. Put an object in place of the serial port that records what is written and returns the bytes you give it. All
tests are on [board driver: tests](board-driver-tests.md): for the library alone [commands](board-driver-tests.md#commands), [calls at their edges](board-driver-tests.md#calls-at-their-edges),
[reports](board-driver-tests.md#reports) and [servo reads](board-driver-tests.md#servo-reads). One worked packet for every single call and report stands in a folded table
of the [protocol's page](../api/control-board-serial-protocol.md#request-and-reply-of-each-command). Do not send any of
these packets to the port of a standing robot, because some of them move or release servos.

How this is known: the maker's library was run with a stand-in for the port, on 2026-12-29. A library written from this page alone was run beside it, with thousands of random
calls, reports and replies. It gave the same results, except where this page asks for a repair.

## What to copy and what to repair

If all tests pass, your copy keeps the oddities that others rely on and drops the faults. Copy the first three, because the board driver program and the board count on them, and the fourth, so that your packets equal the original's:

- the order function, then length, in every packet (a comment in the original says the reverse);
- the motor numbers less 1;
- the reversed meaning of `enable_torque`;
- the milliseconds cut and not rounded.

Repair these five:

- **The silent port.** Five seconds without a byte must not end the receive thread.
- **The endless servo read.** Follow [the five rules](#a-servo-read-that-cannot-hang).
- **The report that does not fit.** Return `None` instead of raising an error.
- **The lost radio signal.** Return `0.0` and not the whole number 0 for channels 4 to 7.
- **The display text.** Let the length byte count bytes, and cut a text of more than 23 bytes to the longest run of whole characters that fits in 23. The original sends it whole. The packets are on
  [board driver tests](board-driver-tests.md#display-texts-that-the-original-sends-wrong).

Leave out what the original does when it is started as a program of its own: it blinks the light once (0.1 s), beeps once (1900 Hz, 0.3 s) and prints motion sensor readings until Ctrl+C.
Leave out its two functions `bus_servo_test` and `pwm_servo_test` as well. They move servo 1, and nothing calls them.

The full table of faults, with what to do instead, is on [board driver program](board-driver-program.md#what-happens-on-a-failure).

How this is known: Hiwonder's code; the limit of 23 bytes from Hiwonder's firmware file.

**Next:** [board driver: tests](board-driver-tests.md), for the packets of the commands and for the [node](board-driver-program.md) around this library.

## Open questions

Nothing is open about the library itself. What the board does at the other end is asked on
[the protocol's page](../api/control-board-serial-protocol.md#open-questions). One question there, how long a read takes directly behind three moves of all servos, would test the 0.1 s chosen here.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Reading a servo:** with the robot's programs stopped and one spare servo alone on the servo bus, send the question for the ID to 254 and write down the whole reply. By the published firmware file its first byte is 254; the board's own firmware may be another version.
- TODO(robot-on): **The receive thread:** under the maker's system, with its programs stopped and the power switch on, record the raw bytes of the port for ten minutes without closing it, and count wrong checksums and pauses longer than 5 s. Under another system there were none in an hour, but the longest unbroken recording of bytes lasted 3.2 minutes.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1, serial download circuit and buttons
  - sheet 2, servo sockets
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 31
  - section 4, command 13
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([details](../overview/references.md#pyserial-documentation))
- [pySerial source](https://github.com/pyserial/pyserial/tree/v3.5) ([details](../overview/references.md#pyserial-source))
- [Linux 4.9 serial port source](https://github.com/torvalds/linux/tree/v4.9/drivers/tty) ([details](../overview/references.md#linux-tty-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
