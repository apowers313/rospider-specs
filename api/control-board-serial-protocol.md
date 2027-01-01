<!--
title: Control board serial protocol
description: "The packets between the computer and the control board -- link settings, packet layout, checksum with code, every command with worked packets, which of them this robot's board acts on, timing and errors."
part: api
status: draft
order: 11
group: Serial protocols and network
-->
# Control board serial protocol

The serial link between the computer and the [control board](../hardware/control-board.md) carries every order to the servos, the buzzer,
the light and the display. It brings back the readings of the battery, the motion sensor, the buttons and the gamepad. Both sides
speak in short packets of bytes, and this protocol says what each byte means. The maker's
[Python library](python-libraries.md#control-board-library) and the ROS 2 interfaces speak it for you, so most programs never need it. You need it to
write a driver of your own, or to find out why one fails. Remember one consequence: the board confirms no move, so a program learns
where a joint is only by asking.

The packets on this page are those of the maker's library, `ros_robot_controller_sdk.py` in [Hiwonder's code](../overview/references.md#maker-code), and what the board does with them comes from the
[firmware file](../overview/references.md#maker-control-board-firmware) that the maker publishes, the program for the board's own processor. Servo reads, moves and four of the reports were seen on the examined
robot; the light and the display were not tried there, and of the faults only a silent servo was seen. The examined board probably [runs another version](#which-commands-do-something-on-this-robot) than that file (inferred), so test
what you take from it.

<!-- BEGIN GENERATED hazards page=api/control-board-serial-protocol.md form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](#link-settings))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows one question and its answer. Note that the board translates between two serial lines, and that its own reports arrive in between.

```mermaid
sequenceDiagram
  participant P as Your program
  participant B as Control board
  participant S as Servo 1
  P->>B: AA 55 05 02 05 01 6F<br/>Where is servo 1?
  B->>S: 55 55 01 03 1C DF<br/>the same question on the servo bus
  Note over P,B: battery, motion and gamepad reports<br/>can arrive here, unasked
  S-->>B: 55 55 01 05 1C F4 01 E8<br/>500
  B-->>P: AA 55 05 05 01 05 00 F4 01 92<br/>Servo 1 answered: 500
```

## How a question reaches a servo and comes back

Suppose your program wants to know where servo 1 stands. It writes seven bytes, given here in hexadecimal, to the serial port: `AA 55 05 02 05 01 6F`. Read this question to servo 1, byte by byte. The first two
mark the start of a packet. The next, `05`, is the function number, which names the part of the board that is meant; 5 is the servo bus, the single wire
that all 24 servos share. The `02` says that two bytes of content follow, the payload. They are `05 01`: the subcommand "read the position" and the servo's
ID. The last byte is a checksum, by which the board recognizes a damaged packet.

The servo does not understand this packet, because it speaks a language of its own, the [servo bus protocol](servo-bus-protocol.md). So the board asks it again in that
language, `55 55 01 03 1C DF`, and the servo answers `55 55 01 05 1C F4 01 E8`. The two bytes `F4 01` in it are its position, 500, with the lowest byte first.
Positions count from 0 to 1000, and one count is 0.24 degrees.

The board then packs the answer for the computer: `AA 55 05 05 01 05 00 F4 01 92`. The function number is the same as in the question. The payload now holds five bytes: the servo's ID, the
subcommand, a status of 0 for "the servo answered", and the position.

This has three consequences:

- **An answer is not always the next packet.** The board also sends reports that nobody asked for, about 114 a second from the motion sensor alone. A program
  must sort what arrives by its function number.
- **A silent servo still gives an answer.** The board then sends the status -1, and the value behind it means nothing.
- **A move gives no answer at all.** The board takes the order and says nothing, neither at the start of the move nor at its end. Read the position if you must know.

How this is known: Hiwonder's code; reads and reports measured on 2026-12-28; the status -1 on 2026-12-30. The bytes here and in the examples on this page
were calculated, except where one is called captured. [Packets captured](../evidence/2026-12-30-control-board-timing/packets.txt) from the examined board on 2026-12-30 have this form.

## Link settings

Before any byte can flow, the port must be opened in the right way. It is a USB serial port with the name `/dev/rrc`, and it runs at
1000000 bit/s with 8 data bits, no parity and 1 stop bit. The port also has two control lines, RTS and DTR, which a program can switch on and off. By the schematic they lead to the reset
circuit of the board's processor, so a wrong setting can stop the board:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines -->
- HAZARD: **Opening the control board's serial port carelessly can stop the board.** Do not open `/dev/rrc` with the RTS line switched on, and do not read from it while the maker's driver node is running. By the schematic, RTS switched on while DTR is off holds the microcontroller in reset and selects its bootloader, so its firmware may not start again; and two programs that read one port take bytes from each other. Stop the robot's programs first, then set RTS off and DTR off before opening the port, as the maker's library does. After a normal start a second program holds the port too: `button_scan.service` on the computer, which the container's stop script does not end. By its code it only writes (the beep of KEY1 and KEY2), so it does not take replies away; stop it as well if you need the port alone. KEY1 and KEY2 do nothing until it runs again. To recover: Support the body and the arm, then press the button RST on the control board, or switch the robot off, pull the USB cable between computer and control board, and switch on again. Pull the cable too, because it alone can keep the board under power. Look for the board's reports with the switch on, because on USB power alone it can stay silent. Read from the schematic; the failure was not provoked on the robot. On 2026-12-30 another program than the maker's opened the port 100 times while all servos held, and switched both lines off with one call directly after each opening: no reset, and no servo let go. RTS on with DTR off was not tried while the servos had power. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->

So a program of your own needs the port to itself and has to open it with care. The port of the examined robot was read with the robot's programs stopped. Once `button_scan.service` was stopped too, [no program held the port any more](../evidence/2026-12-29-makers-system-after-restarts/README.md).

1. Support the body and the arm, then [stop the robot's programs](../software/operations.md#stop-the-robots-programs), because the board driver (`/ros_robot_controller`)
   holds the port. The same section shows how to stop `button_scan.service`.
2. Set RTS and DTR to off, then open the port with the settings above. The maker's library does both for you; the lines to type are on [control board library](python-libraries.md#control-board-library). Without pySerial, open the port and directly after that switch both lines off in one call, never one after the other, because RTS on with DTR off is the state that stops the board. The examined board came through 100 such openings in a row while all 24 servos held: it did not restart, and no servo let go ([more](../rebuild/board-driver-library.md#the-moment-after-the-port-opens)).
3. Read. A battery report should arrive about once a second without any request; its bytes are on [control board reports](control-board-reports.md#battery-0x00). If nothing arrives,
   first look for another program that still reads the port, because it takes bytes away from yours. Then see whether the power switch is on: on USB power alone the board [can stay silent](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all).
4. Close the port. Rest the body and the arm on a support and keep your hands clear, because the legs and the arm move to the start pose at the next step. Then [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

The rule that gives the port its name is on [configuration](../software/configuration.md#stable-device-names); the cable is on [wiring](../hardware/wiring.md).

<details>
<summary>The record of the link: settings, signal level, who opens it, its two ends (1 row in two tables)</summary>

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,speed_bps,settings,voltage_mv,host_device,opened_by,known_by where=page:api/control-board-serial-protocol.md -->
| Bus | Speed (bit/s) | Settings | Signal level (mV) | Device on the computer | Opened by | Known by |
|---|---|---|---|---|---|---|
| control board serial link | 1000000 (Hiwonder's code) | 8 data bits, no parity, 1 stop bit, both directions; RTS and DTR off (Hiwonder's code) | 3300 (Hiwonder's schematic) | /dev/rrc, a link to /dev/ttyACM0 | the node `/ros_robot_controller` in the container, and the maker's button program on the computer (measured) | measured |

- **control board serial link:** Two programs hold this port after a normal start. The button program (service `button_scan`) opens it only to sound the buzzer; by its code it never reads from it, so it takes no replies away from the node. The maker's firmware file uses the same speed (address 0x08008E2C). By the schematic the lines DTR and RTS also lead to the reset pin and the BOOT0 pin of the microcontroller (sheet 1, Q5 and Q4): a program that holds RTS on while DTR is off stops the board's program, and the chip can start its loader instead. Keep both off, as the maker's library does.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,container_device,controller,controller_port,known_by where=page:api/control-board-serial-protocol.md notes=no -->
| Bus | Device in the container | Run by | Port of that chip | Known by |
|---|---|---|---|---|
| control board serial link | /dev/rrc (inferred) | computer, through the USB serial chip on the control board | USB serial port of the control board, on hub port 3 | measured |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code for the settings; Hiwonder's schematic for RTS and DTR; device and owners of the port measured on 2026-12-29. The port was
read directly on 2026-12-28 with the robot's programs stopped. The [100 openings](../evidence/2026-12-30-control-board-timing/opening-the-port.txt) were measured on 2026-12-30, with the robot on a box and on its battery, under [another system than the maker's](../overview/as-examined.md#readings-under-another-system); RTS on with DTR off was not tried there.

## Packet layout

Once the port is open, everything on it has the same outer form, in both directions: `AA 55`, function number, payload length, payload, checksum. The drawing
takes apart the answer from above, `AA 55 05 05 01 05 00 F4 01 92`. Note that the checksum covers everything between the two start bytes and itself.

![One packet of the control board, byte by byte: start, function, length, payload and checksum, with a bracket over the bytes that the checksum covers](../images/control-board-serial-protocol/packet-bytes.svg)

The table gives the place and size of each part. Offsets count from the first byte of the packet.

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=field,offset_bytes,size_bytes,allowed,meaning where=protocol:control-board,packet:frame sort=order -->
| Field | Offset (bytes) | Size (bytes) | Values | Meaning |
|---|---|---|---|---|
| start | 0 | 2 | 0xAA 0x55 | Marks the beginning of a packet. |
| function | 2 | 1 | 0x00 to 0x0A; the numbers are in the command index | What the packet is about: light, servo, battery and so on. An answer carries the same number as its request. |
| length | 3 | 1 | 0 to 255 | Number of payload bytes. The whole packet is 5 bytes longer, 260 bytes at most. |
| payload | 4 | the number in length | does not apply | The content; its first byte is the subcommand where the function has subcommands (in an answer from a servo command the second byte). |
| crc | 4 + length | 1 | does not apply | CRC-8 over function, length and payload; the start bytes are left out. |

- **function:** By their code both the library and the published firmware file go back to waiting for a start byte when this number is 0x0B or higher.
- **crc:** By its code the published firmware file drops a packet with a wrong checksum without any answer.
<!-- END GENERATED -->

Numbers longer than one byte are sent lowest byte first everywhere in the protocol. The length is a single byte, so a payload has at most 255 bytes
and a packet at most 260. A comment at the top of the library's file misleads here: it lists the length before the function number, but
the code sends and reads the function number first.

How this is known: measured, because the reading program of 2026-12-28 accepted only packets of this form; Hiwonder's code.

### Checksum

The last byte lets the receiver throw away a damaged packet. It is a CRC-8, a remainder calculated bit by bit, over the function number, the length and the payload; the two
start bytes are left out. The polynomial is 0x31, processed lowest bit first (0x8C in the code), with start value 0 and no final inversion.

```python
def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0x8C if crc & 1 else 0)
    return crc

def packet(function, payload):
    body = bytes([function, len(payload)]) + bytes(payload)
    return b"\xAA\x55" + body + bytes([crc8(body)])

assert crc8(b"123456789") == 0xA1
assert packet(5, [0x05, 1]) == bytes.fromhex("AA 55 05 02 05 01 6F")
```

The second check is the question of the example above; its checksum `6F` runs over `05 02 05 01`.

How this is known: Hiwonder's code. The function gives the same result as the library's table for every byte value, and the right checksum for all 16 sample
packets in the maker's description ([Sister board: serial protocol](../overview/references.md#maker-rrc-host-protocol) pages 30 and 31).

## Which commands do something on this robot

The function number decides what a packet is about, but not every function has an effect here. The maker shares the library among its robots, so it also knows wheel motors, hobby servos (small servos steered by pulse width)
and a radio receiver, which the ROSpider does not have. Use functions 0, 1, 2, 5, 6, 7, 8 and 10, and leave 3, 4 and 9 alone.

The published firmware file and the examined board differ, so the table shows both.

| Function | Library | Published firmware file | Seen on the examined board |
|---|---|---|---|
| 0x00 system | reads it | reports the battery voltage | reported every 1.05 s |
| 0x01 light | sends it | acts on light 1 only, and would read its times wrong | not tried |
| 0x02 buzzer | sends it | acts on it | sounds (reported by its owner) |
| 0x03 motors | sends it | ignores it | not tried; the board has no motor circuit |
| 0x04 pulse-width servos | sends and reads it | ignores it, reads are never answered | **answered**: position 1500 and offset 0 for each of the numbers 1 to 4 |
| 0x05 servo bus | sends and reads it | acts on 19 subcommands | nine read subcommands answered for all 24 servos; moves carried out |
| 0x06 buttons | reads it | reports each event | a report came for one short press of `K1` and one long press of `K2` |
| 0x07 motion sensor | reads it | reports each sample | about 114 a second on battery power; none on USB power alone |
| 0x08 gamepad | reads it | reports while a receiver is plugged in | about 20 reports a second; about 21 messages a second were counted on the topic |
| 0x09 radio receiver (SBUS) | reads it | reports only with a receiver on a pin that this board does not lead out | none |
| 0x0A display | sends it | acts on lines 1 and 2 | not tried |

**The examined board probably runs another version than the published file (inferred).** It answered function 0x04, for which the file has no code. It also carries out
the library's move commands, although the file would read their fields from the wrong places:

| Packet | Where the library puts the numbers (payload byte) | Where the file reads them |
|---|---|---|
| move servos | time at 1 and 2, number of servos at 3, then 3 bytes for each servo | time at 2 and 3, number at 4, then 4 bytes for each servo from 6 on |
| light | three times at 1, 3 and 5 | at 2, 4 and 6 |

So with the published file in the board, the robot's own programs could send servos to wrong positions (inferred; not tried on the robot). That is one reason not to load it. No command returns the version, resets the
board or asks for its state. The comparison in full is on [control board firmware](../software/control-board-firmware.md#the-published-file-and-the-examined-board).

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

How this is known: the last column of the first table from two direct readings of the port on 2026-12-28 with the robot on its battery (measured), the topics on 2026-12-29, and for the buttons the [events of 2026-12-30](../evidence/2026-12-30-control-board-after-k2/button-events.txt). The firmware file
registers its commands at address 0x080113C0; its parser at 0x0801152C refuses function numbers above 10; it reads the move at 0x080117DE and the light at 0x0801149E to 0x080114A2. The
[source code for the sister board v1.2](../overview/references.md#maker-rrc-v1-2-firmware-source), a similar board of the maker's, has the library's layout.

## Servo bus (0x05)

Function 5 is the one that makes the robot walk. Its first payload byte is the subcommand, which chooses between reading, moving, releasing and changing what a servo stores. Which command
the board then sends to the servo is on [servo bus protocol](servo-bus-protocol.md#what-the-control-board-passes-on); the payload of every command is under
[request and reply](#request-and-reply-of-each-command).

### Reading a servo

A read changes nothing in the servo, so begin with it. Send the subcommand and the servo's ID, two bytes. The reply repeats both, but in the other order: the servo's ID comes first. Then follow the status and the value.

| Packet | Meaning |
|---|---|
| `AA 55 05 02 05 01 6F` | Where is servo 1? |
| `AA 55 05 05 01 05 00 F4 01 92` | Servo 1, position, answered: 500 |
| `AA 55 05 05 01 05 FF 00 00 BC` | Servo 1, position, no answer: the last two data bytes mean nothing |

Nine things can be read. The table gives the subcommand of each and the payload of its reply:

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,subcommand_number,reply where=function_number:0x05,direction:both notes=no -->
| Command | Subcommand | Reply |
|---|---|---|
| bus_servo_read_position | 0x05 | Function 0x05, 5 bytes: servo ID, 0x05, status, then position as int16. |
| bus_servo_read_vin | 0x07 | Function 0x05, 5 bytes: servo ID, 0x07, status, then voltage as uint16. |
| bus_servo_read_temp | 0x09 | Function 0x05, 4 bytes: servo ID, 0x09, status, then temperature as uint8. |
| bus_servo_read_torque_state | 0x0D | Function 0x05, 4 bytes: servo ID, 0x0D, status, then torque_state as int8. |
| bus_servo_read_id | 0x12 | Function 0x05, 4 bytes: servo ID, 0x12, status, then present_id as uint8. |
| bus_servo_read_offset | 0x22 | Function 0x05, 4 bytes: servo ID, 0x22, status, then offset as int8. |
| bus_servo_read_angle_limit | 0x32 | Function 0x05, 7 bytes: servo ID, 0x32, status, then position_low as uint16 and position_high as uint16. |
| bus_servo_read_vin_limit | 0x36 | Function 0x05, 7 bytes: servo ID, 0x36, status, then voltage_low as uint16 and voltage_high as uint16. |
| bus_servo_read_temp_limit | 0x3A | Function 0x05, 4 bytes: servo ID, 0x3A, status, then temperature_limit as uint8. |
<!-- END GENERATED -->

A position can lie somewhat outside 0 to 1000 and can be negative, so read it as a signed number. It happens in practice: a limp upper leg of the examined robot [stood at about -9](../hardware/servos.md#a-limp-joint-can-stand-outside-the-range). Ask for the ID only with the number of one servo: the library's default, 254, addresses all of them, and
their answers spoil each other.

How this is known: all nine were sent to all 24 servos of the examined robot on 2026-12-28 with its programs stopped, and all were answered (measured). Asked for the position of servo 30, which
does not exist (`AA 55 05 02 05 1E B3`), the board answered `AA 55 05 05 1E 05 FF 00 00 AF` ([captured](../evidence/2026-12-30-control-board-timing/packets.txt) on 2026-12-30); for the other reads the status -1 is from Hiwonder's firmware file (for example address 0x0801392E). The maker's library takes any status but 0 as no answer.

### Moving servos

Once reading works, the same function can move servos, and one packet can hold several. A move uses subcommand 0x01. After it come the time in milliseconds (2 bytes) and the number of servos, then for each servo its ID and its position in counts (2 bytes).

A limp joint can move farther than you ordered:

<!-- BEGIN GENERATED hazards id=limp-joint-beyond-limit-moves form=short -->
- HAZARD: A limp joint that lies beyond the limits stored in its servo turns to the limit by itself as soon as it is ordered to the place where it lies. ([full text](servo-control.md#take-hold-again-without-a-jump))
<!-- END GENERATED -->

Support the arm and keep clear of it before you try this packet, because **it moves the arm at once**. It sends servo 23 to 500 in one second:

`AA 55 05 07 01 E8 03 01 17 F4 01 6E`

To stop a move, send subcommand 0x03 with the number of servos and their IDs (not tried on the robot). Neither packet switches the holding force off. Stopping some legs in the middle of a step can leave the robot badly supported, and a program that still runs may send the next position at once.

The servos of one packet do not start together. The board sends one servo command after the other and needs [1.00 ms for each](#timing), so the last of 24 starts about 23 ms after the first (inferred). The published firmware file turns a position above 1000 into 1000. The library sends the time without a check, so a time of 65536 ms or more starts again from 0 and makes a fast, strong movement. Check the time in your own program, therefore, and stay within the 0 to 30000 ms that the servo's document allows.

How this is known: layout and moves measured, because every walk of 2026-12-28 used this packet; the stop from Hiwonder's code; the order of sending from Hiwonder's firmware file (address 0x08013E6A); the 1.00 ms measured on 2026-12-30.

### Commands that move the robot

The position command is not the only one that can bring the robot down. Six others also move a joint or can let it go limp, some of them only by changing a limit. Support the body and the arm before you try one.

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,subcommand_number,risk,stored_when_off,known_by where=moves_robot:yes notes=no -->
| Command | Subcommand | Risk | Kept when power is off | Known by |
|---|---|---|---|---|
| bus_servo_set_position | 0x01 | The joint moves at once, however far it is; a time of 0 or a short time makes a fast, strong movement. | does not apply | measured |
| bus_servo_enable_torque (true) | 0x0B | The joint goes limp and the robot can fall. Undo with subcommand 0x0C. | no (inferred) | Hiwonder's code |
| bus_servo_enable_torque (false) | 0x0C | A limp joint becomes stiff. One that had hardly moved since its release stayed where it was; whether one that was turned away goes back to an older target is not known. | no (inferred) | Hiwonder's code |
| bus_servo_set_offset | 0x20 | The joint moves at once. Write down the old offset first; it is different for every servo. | no (Hiwonder's document) | Hiwonder's code |
| bus_servo_set_angle_limit | 0x30 | Wrong limits stop a joint short of where the gait needs it; note the old ones first. | yes (Hiwonder's document) | Hiwonder's code |
| bus_servo_set_vin_limit | 0x34 | A servo whose supply is outside the limits goes limp, so a lower limit above the battery voltage drops the robot. An upper limit below it does the same: a full battery gives about 12600 mV, more than the 12000 that the document of the servo bus allows as the highest value. Note the old limits first. | yes (Hiwonder's document) | Hiwonder's code |
| bus_servo_set_temp_limit | 0x38 | A limit below the present temperature makes the servo limp at once; a high one lets it overheat. The four small arm servos were at 70 on the examined robot, all others at 85. | yes (Hiwonder's document) | Hiwonder's code |
<!-- END GENERATED -->

The voltage limits deserve special care. A limit on the wrong side of the battery voltage lets the joint go limp, and the servo keeps the limit when the power is off. Even 12000 mV, the highest value in the servo's document, is too low as
an upper limit for a full battery.

### Releasing and holding: the names are reversed

Two commands in that table switch the holding force, the push with which a servo stays in its position. In the maker's library both are the function `bus_servo_enable_torque`, and its name is misleading, so a program that means to hold the robot can drop it.

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

`bus_servo_enable_torque(id, 1)` of the maker's library sends subcommand 0x0B, and so does the ROS field `enable_torque` with 1. But 0x0B
releases the servo, and 0x0C makes it hold. On the examined robot servos 1 to 19, asked after 0x0B, answered 0, released, and servos 2 and 13, asked after 0x0C, answered 1, holding. A [move](#moving-servos) also makes a released servo hold. Subcommand 0x0D reads the state without changing it.

Do not test this on a standing robot's leg or on servos 19 to 22, because a joint that goes limp drops what it carries. The safe test, on the empty gripper, and the full story are on [holding force](servo-control.md#holding-force).

How this is known: [measured](../evidence/2026-12-30-servo-holding/README.md) on 2026-12-30 with these packets, sent by another program than the maker's, the robot on a box. Four sources agree, against the names in the library. The published firmware file (addresses 0x080118F2 and 0x08011904) and the sister board's source, `packet_handle.c`, pass 0 on to the servo for 0x0B and 1 for 0x0C.
In the maker's [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4, 0 is no holding force and 1 is holding force. The [protocol of the sister board](../overview/references.md#maker-rrc-host-protocol) pages 14, 15 and 31 calls 0x0B
unload, power off, and 0x0C load, power on. What the maker's other programs say, one of them the opposite, is on [holding force](servo-control.md#holding-force). The state was read on 2026-12-28: 1, holding, for all 24 servos (measured).

### Settings that stay in the servo

Some commands change the servo for good. The ID, the saved offset (a correction of the servo's zero point) and the three limits are kept by the servo when the power is off. Read the old value first and write it down, because sending it again is the only undo. An offset that was set but not saved is lost at power-off.

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

The board narrows some values before it passes them on, so what the servo stores can differ from what you sent:

| Setting | What the board does with a value out of range |
|---|---|
| Position limits | each at most 1000; put in rising order |
| Voltage limits | the first number raised to 4500, the second cut to 14000, then put in rising order; so 20000 and 5000 go out as 5000 and 20000 |
| Temperature limit | at most 100 degrees Celsius |
| Offset, ID | passed on as sent |

How this is known: Hiwonder's firmware file for the table; the maker's [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4 for what is kept. No setting was changed on the examined robot.

## Light (0x01)

The commands so far concern the servos. The other three drive small devices of the board, and none of them moves a joint. The first is for the light LED1, which a program can let blink, stay on or go dark.
Keep the times in range, because the board driver passes them on to the library without a check:

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](using-display-and-controls.md#buzzer))
<!-- END GENERATED -->

The payload is the light's number, then time on, time off and number of blinks. These three have 2 bytes each, and the times are in milliseconds. There is no reply.

| Packet (not tried on the robot) | Meaning |
|---|---|
| `AA 55 01 07 01 64 00 84 03 03 00 30` | light 1: three times 0.1 s on, 0.9 s off |
| `AA 55 01 07 01 01 00 00 00 00 00 7E` | light 1 on |
| `AA 55 01 07 01 00 00 00 00 00 00 49` | light 1 off |

The value 0 has a special meaning in each of the three: as time on it switches the light off, as time off it leaves the light on, and as number of blinks it means without end. Times run in steps of 30 ms.

**A board with the published firmware file would read the three numbers one byte late.** The first packet would then light the lamp for about 34 seconds at a time, and the second would switch it
off. The examined board reads the move commands as the library sends them, so it probably reads these correctly too (inferred). What to do if your light misbehaves is on [lights](using-display-and-controls.md#lights); where the lights sit is on
[display and controls](../hardware/display-and-controls.md).

How this is known: Hiwonder's code for the packets; Hiwonder's firmware file for the times (addresses 0x0800FBA4, and 0x0801149E to 0x080114A2 for the late reading).

## Buzzer (0x02)

The buzzer follows the same pattern as the light, with a pitch in place of the light's number. The payload is the frequency in Hz, time on, time off and number of beeps, 2 bytes each, with the times in milliseconds.
There is no reply. The hazard about times out of range, under [light](#light-0x01), holds here too.

| Packet | Meaning |
|---|---|
| `AA 55 02 08 6C 07 C8 00 0A 00 01 00 54` | one beep of 1900 Hz, 0.2 s |
| `AA 55 02 08 00 00 00 00 00 00 00 00 D8` | silence (not tried on the robot) |

Two values make a tone without end: 0 beeps, and a time off of 0, whatever the number of beeps says. Send the second packet to end it. Below 10 Hz the buzzer is silent, and above 20000 Hz it plays 20000 Hz.
The board also beeps by itself, at a click of one of its buttons and when the battery is low. There is no packet for a melody, so send one packet for each tone and the next one when the tone is over. On the examined robot four such packets, of 1047, 1319, 1568 and 2093 Hz, 0.11 s apart, were heard as a start melody (reported by its owner). Give each a time off above 0, or the last tone does not end.

How this is known: Hiwonder's code for the packets; Hiwonder's firmware file for the limits (address 0x0800F7E4). The maker's start-up program sends the first packet at every start; whether it sounded was not recorded. That the buzzer sounds on such packets is the word of the examined robot's owner: a very loud beep on 2026-12-30 and the melody on 2026-12-31, both sent by another program than the maker's, with the robot on its battery. Pitch and length were not measured.

## Display (0x0A)

The display command writes one of two free lines of text. The payload is the line (1 or 2), the number of characters and the characters. There is no reply, also when no display is connected.

| Packet (not tried on the robot) | Meaning |
|---|---|
| `AA 55 0A 07 01 05 48 45 4C 4C 4F E7` | line 1: HELLO |
| `AA 55 0A 02 01 00 90` | line 1 empty |

Send plain ASCII, because the library counts characters but sends UTF-8 bytes, so any other character makes the length wrong. Send at most 23 characters: that is the room for a line, and the published file does not check the length.
A longer text overruns the memory behind the line.

Other line numbers are ignored, and a text stays until it is replaced or the board restarts. The third line belongs to the board, which shows the battery voltage there. How much of a line fits on the display is on
[display and controls](../hardware/display-and-controls.md).

How this is known: Hiwonder's code for the packets; Hiwonder's firmware file for the rest (address 0x080114B0).

## Reports the board sends by itself

So far the computer spoke first. The board also sends packets that nobody asked for, and no command switches them off: the battery voltage about once a second, the motion sensor about 114 times a second, the gamepad about 20 times
a second, and each event of a button. Their triggers, bytes and meaning are on [control board reports](control-board-reports.md). A driver has to expect them even if it only moves servos, because they arrive between a question and its answer.

How this is known: rates measured on 2026-12-28; the button report from Hiwonder's code, its arrival on 2026-12-30.

## Timing

With questions, orders and reports on one line, the next thing to know is how fast you may send. A program that sends moves in quick succession is limited by the servo bus, not by this link. The board carries out one packet at a time and takes the next only when the servo bus is free again. The table shows the waits on both sides.

| Situation | Time | Known by |
|---|---|---|
| After the port is opened, before the library starts to receive | 0.5 s | Hiwonder's code |
| After each command that sets a servo's ID, offset, limit or holding force, or saves its offset | 0.02 s | Hiwonder's code |
| After a position command | no pause | Hiwonder's code |
| Waiting for the board's reply to a servo read | no limit | Hiwonder's code |
| The board waits for a servo's answer | at most 5 ms from the start of the request to the last byte of the answer. Seen from the computer, a servo that does not exist gave the status -1 after 5.0 ms in the middle, 4.8 to 6.7 ms | Hiwonder's firmware file, address 0x0801383A; the second measured, 40 questions |
| From a question to one servo to its answer | 2.1 ms in the middle; 1.77 ms at least, 95 percent within 3.0 ms, 4.49 ms at most. One value of all 24 servos, one after the other: 53 ms | measured, 4800 questions |
| Passing on a move | 1.00 ms for each servo in it, about 24 ms for all 24 | measured |

So a stream of positions for all servos cannot come faster than about every 24 ms. By the bytes alone it would be 20.8 ms; where the rest goes is not known. A question that is sent behind a move has to wait for it: behind a move of all 24 servos the answer came after 26 ms, behind one of 6 after 7.8 ms. The answer therefore also tells you that the moves before it have gone out, but not that a servo has arrived.

You need not wait for one answer before you send the next question: three questions written in one piece were answered in their order, 40 of 40 times, all three within 5.1 to 6.2 ms. That is hardly faster than one after the other (about 6.3 ms, worked out), so the gain is that your program is free meanwhile. More than three were not tried.

For a control loop count about 18 ms for a move of the 18 leg servos and about 2 ms more for each value you read back. How the driver turns seconds into milliseconds, and what it does step by step with each packet, is on [board driver program](../rebuild/board-driver-program.md).

How this is known: measured on [2026-12-30](../evidence/2026-12-30-control-board-timing/README.md), with the robot on a box and on its battery, by another program than the maker's under another system than the maker's. The times hold the way through the USB cable and that program. Whether moves are lost when they come faster was not tried, and how long a read takes through the maker's ROS service was not measured.

## Behavior on errors

When something goes wrong on the line, both sides drop the packet, and neither asks for it again. A program of your own therefore needs its own time limit and its own second try. **Ask again before you call a servo dead, because a healthy one misses a question now and then.** On the examined robot about 1 question in 4,700 brought no value, and up to 1 in 1,200 while the robot lay down. The cause is not known. In the two cases that were followed up, the servo answered the next question, so one repeat is a good start (advice). Far more questions fail while the board [moves the legs by itself](../software/control-board-firmware.md#what-the-board-does-by-itself) after button `K2` was held.

**The line itself was clean.** In about an hour of recordings on the examined robot, with its power switch on, no packet came with a wrong checksum. The longest gap between two motion reports was 14.5 ms in the 52 minutes read by a fast program. A slower test script saw up to 40 ms, most likely because it read late ([motion sensor](../hardware/imu.md#how-far-to-trust-the-numbers)). So on a healthy robot a pause of even half a second means that something is wrong, and a wrong checksum points first to a second program on the port or to a fault of your own reader (inferred). One case is normal: the first bytes after you open the port begin in the middle of a packet. Throw them away up to the next packet whose checksum is right.

The maker's library does this:

- **Wrong checksum:** it drops the packet, prints a message and waits for the next start byte.
- **Unknown function number** (11 or above): it drops the packet at that byte.
- **A silent servo:** the board says so with the status -1, after about 5 ms, and the call returns `None`.
- **A silent board:** a servo read never returns, and after five seconds without any byte the library stops receiving for good. Both are under [known problems](#limits-and-known-problems).

The board does this, by its published firmware file:

- **Wrong checksum, or a function it does not carry out:** it drops the packet without a reply (address 0x08011676).
- **Unknown function number** (11 or above): it goes back to waiting for a start byte (0x080115D4).
- **`AA AA 55`:** the second `AA` ends the search and is not taken as a new start, so the packet is lost (0x080115B6).
- **A payload of the wrong length:** nothing checks it. Bytes too many are ignored, and for bytes too few the board uses the checksum and then zeros.
- **A packet that stops halfway:** it takes the next bytes as the rest of it, so the following packet is lost too (inferred, from the parser, which has no time limit).
- **The computer falls silent, or the cable is pulled:** nothing happens. The board watches no time limit, and the servos keep their last command.

More of the board's inner behavior is on [control board firmware design](../rebuild/control-board-firmware-design.md#the-link-to-the-computer).

How this is known: Hiwonder's code for the library, Hiwonder's firmware file for the board; of these errors only the silent servo was seen on the robot. The missed questions were [counted](../evidence/2026-12-30-control-board-timing/missed-answers.csv) on 2026-12-30 and 2026-12-31 under another system than the maker's: 102 of about 475,600 in 26 minutes of recordings (about 1 in 2,900 while the robot moved), and 2 of 67,629 in tests that only asked. Counted under that system too were the [faults of the line](../evidence/2026-12-30-control-board-timing/line-faults.csv): 192,621 packets in 15.5 minutes checked one by one, and 52 minutes in which the program that ran the robot only counted. The robot was on its battery, on a box and on a floor. The five seconds are also described in
[pull request 2 on Hiwonder's code](../overview/references.md#maker-code-pull-request-2), by the owner of a robot with another computer, who offers a repair.

## Limits and known problems

The worst fault of the maker's library is that a servo read whose reply is lost never returns and holds up every later read. A driver of your own avoids the first three problems below; the last lies in the board.

<!-- BEGIN GENERATED problems page=api/control-board-serial-protocol.md -->
### Reports from the control board can end for good after five quiet seconds

- **Affects:** `/ros_robot_controller` and the control board library
- **What you see:** If the control board sends nothing for 5 seconds, battery, motion sensor, button and gamepad messages stop and do not come back, even when the board sends again. Commands to the servos still go out.
- **Why:** After an empty read the receiving thread tries to start itself again, which Python refuses, and so it ends.
- **What to do:** Start the robot's programs again. A corrected version was offered to the maker.
- **Reported to Hiwonder:** https://github.com/Hiwonder/ROSpider/pull/2
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task; [maker-code-pull-request-2](../overview/references.md#maker-code-pull-request-2)

### The control board library hands out old reports and drops new ones

- **Affects:** motion sensor and button messages
- **What you see:** A program that asks rarely gets a stale value first. The robot published 36 to 45 motion readings a second on 2026-12-28 although about 114 a second arrive from the board.
- **Why:** The library keeps one unread report of each kind and throws newer ones away until it is read. The ROS node asks about every 20 ms.
- **What to do:** Read often, or read once and throw the first value away.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_imu and get_imu; [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback; pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, packets per second; topics.json and the recordings of the three walks, topic /ros_robot_controller/imu_raw

### Reading a servo has no time limit

- **Affects:** the control board library's servo reads
- **What you see:** If the reply to a servo read is lost, or reception is switched off, the call never returns, and every later servo read waits behind it.
- **Why:** The library waits for the reply without a time limit while it holds a lock.
- **What to do:** Do the reads in a separate process that you can end.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack

### The control board does not notice when the computer goes silent

- **Affects:** control board and servos
- **What you see:** When the computer halts, its programs end or the cable is pulled, the servos keep their last position and stay under power. A text on the display and an endless beep stay too.
- **Why:** The published firmware watches no time limit for commands, and none was found that lowers or releases the servos by itself.
- **What to do:** Bring the robot onto a support before you end the programs or halt the computer; switch it off at the power switch afterwards.
- **Known by:** Hiwonder's firmware file
- **Evidence:** [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x0801152C (the receiving task)
<!-- END GENERATED -->

## Other descriptions of this protocol

The maker describes the protocol only for another board of its own, the sister board, which is similar but not the same. Its [description with sample packets](../overview/references.md#maker-rrc-host-protocol) also stands on the web, in
[Sister board: firmware and protocol](../overview/references.md#maker-rrc-program-analysis) section 3.14. The [source code for the sister board v1.2](../overview/references.md#maker-rrc-v1-2-firmware-source) is the maker's source nearest to
this board's program.

Other developers have described the sister board too: there is a [community description of the board protocol](../overview/references.md#jravenelco-rrc-host-protocol) with checksum code, and a
[driver in C++](../overview/references.md#hinoonyaso-ros-robot-controller-source). Neither was checked against this robot.

Do not load firmware made for the sister board, because this robot's board is a different one. Do not carry over drivers of the maker's other robots either: they use function numbers and subcommands that this board does not have, for example 11 for
walking on the [four-legged robot](../overview/references.md#maker-rospug-source).

## Reference

The sections above explain the commands that this robot uses; the complete tables follow here. Look up a command in the index first. The folded tables then give its bytes, its fields and what is known about it.

### Command index

Every function and subcommand, both the commands to the board and its reports. The names are those of the maker's code. The hobby servos and wheel motors in it do not exist on the ROSpider.

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,function_number,subcommand_number,direction,purpose,moves_robot notes=no -->
| Command | Function | Subcommand | Direction | Purpose | Moves the robot |
|---|---|---|---|---|---|
| packet_report_sys | 0x00 | 0x04 | board-to-computer | Reports the supply voltage of the control board. | no |
| set_led | 0x01 | does not apply | computer-to-board | Blinks, lights or darkens the light LED1 of the control board. (Hiwonder's firmware file) | no |
| set_buzzer | 0x02 | does not apply | computer-to-board | Sounds the buzzer with a chosen pitch, length and number of beeps. | no |
| PACKET_FUNC_MOTOR 00 | 0x03 | 0x00 | computer-to-board | Sets the speed of one wheel motor; the ROSpider has none. | no |
| set_motor_speed | 0x03 | 0x01 | computer-to-board | Sets the speed of several wheel motors; the ROSpider has none. | no |
| PACKET_FUNC_MOTOR 02 | 0x03 | 0x02 | computer-to-board | Stops one wheel motor; the ROSpider has none. | no |
| PACKET_FUNC_MOTOR 03 | 0x03 | 0x03 | computer-to-board | Stops several wheel motors at once; the ROSpider has none. | no |
| pwm_servo_set_position | 0x04 | 0x01 | computer-to-board | Moves hobby servos (servos steered by pulse width); the ROSpider has none. | no |
| PACKET_FUNC_PWM_SERVO 03 | 0x04 | 0x03 | computer-to-board | Moves one hobby servo; the ROSpider has none. | no |
| pwm_servo_read_position | 0x04 | 0x05 | both | Reads the pulse width of a hobby servo output; the ROSpider has no such servos. | no |
| pwm_servo_set_offset | 0x04 | 0x07 | computer-to-board | Sets the correction of a hobby servo output; the ROSpider has no such servos. | no |
| pwm_servo_read_offset | 0x04 | 0x09 | both | Reads the offset of a hobby servo output; the ROSpider has no such servos. | no |
| bus_servo_set_position | 0x05 | 0x01 | computer-to-board | Moves one or more servos to a position within a given time. | yes |
| bus_servo_stop | 0x05 | 0x03 | computer-to-board | Stops servos where they are. | no |
| bus_servo_read_position | 0x05 | 0x05 | both | Reads the present position from a servo. | no |
| bus_servo_read_vin | 0x05 | 0x07 | both | Reads the supply voltage from a servo. | no |
| bus_servo_read_temp | 0x05 | 0x09 | both | Reads the inside temperature from a servo. | no |
| bus_servo_enable_torque (true) | 0x05 | 0x0B | computer-to-board | Releases a servo, so that the joint goes limp. (measured) | yes |
| bus_servo_enable_torque (false) | 0x05 | 0x0C | computer-to-board | Makes a servo hold its position again. (measured) | yes |
| bus_servo_read_torque_state | 0x05 | 0x0D | both | Reads the holding state from a servo. | no |
| bus_servo_set_id | 0x05 | 0x10 | computer-to-board | Gives a servo another ID. | no |
| bus_servo_read_id | 0x05 | 0x12 | both | Reads the ID from a servo. | no |
| bus_servo_set_offset | 0x05 | 0x20 | computer-to-board | Shifts the zero point of a servo for trying; the servo turns by the difference at once. (Hiwonder's document) | yes |
| bus_servo_read_offset | 0x05 | 0x22 | both | Reads the offset from a servo. | no |
| bus_servo_save_offset | 0x05 | 0x24 | computer-to-board | Stores the offset that a servo uses at the moment. | no |
| bus_servo_set_angle_limit | 0x05 | 0x30 | computer-to-board | Sets the range of positions within which a servo moves. | yes (inferred) |
| bus_servo_read_angle_limit | 0x05 | 0x32 | both | Reads the position limits from a servo. | no |
| bus_servo_set_vin_limit | 0x05 | 0x34 | computer-to-board | Sets the supply voltages between which a servo works. (Hiwonder's document) | yes |
| bus_servo_read_vin_limit | 0x05 | 0x36 | both | Reads the voltage limits from a servo. | no |
| bus_servo_set_temp_limit | 0x05 | 0x38 | computer-to-board | Sets the inside temperature at which a servo switches itself off. (Hiwonder's document) | yes |
| bus_servo_read_temp_limit | 0x05 | 0x3A | both | Reads the temperature limit from a servo. | no |
| packet_report_key | 0x06 | does not apply | board-to-computer | Reports what happened to one of the buttons K1 and K2 of the control board. | no |
| packet_report_imu | 0x07 | does not apply | board-to-computer | Reports one sample of the motion sensor on the control board. | no |
| packet_report_gamepad | 0x08 | does not apply | board-to-computer | Reports the state of the gamepad whose receiver is plugged into the control board. | no |
| packet_report_sbus | 0x09 | does not apply | board-to-computer | Reports the channels of a model aircraft radio receiver; the ROSpider has no socket for one. | no |
| set_oled_text | 0x0A | does not apply | computer-to-board | Writes one of the two free text lines of the small display. (Hiwonder's firmware file) | no |
<!-- END GENERATED -->

How this is known: each command carries its own mark in the next folded table.

<details>
<summary>Every command: what the firmware file does with it, use on the robot, and remarks (36 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,firmware_file,used_on_robot,known_by -->
| Command | In the published firmware file | Used on the robot | Known by |
|---|---|---|---|
| packet_report_sys | Sent every 1.05 s: every 21st run of a 50 ms timer. (Hiwonder's firmware file) | Received on battery power (11031 to 11296 mV) and on USB power alone (3410, 3453 and 3484 mV on 2026-12-29). Later that day and in every later check on USB power alone, to 2026-12-31, nothing came. (measured) | measured |
| set_led | Handled for light 1 only, but the file looks for the three times one byte later than the library puts them (from payload byte 2 instead of 1), so with this file the library would set wrong times and a wrong number of blinks. (Hiwonder's firmware file) | none | Hiwonder's code |
| set_buzzer | Handled as the library sends it. (Hiwonder's firmware file) | Sent once at every start by the maker's start-up program (1900 Hz, 0.2 s); whether it sounded then was not recorded. Sent by another program, it sounded (reported by its owner). (Hiwonder's code) | Hiwonder's code |
| PACKET_FUNC_MOTOR 00 | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | none | inferred |
| set_motor_speed | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | Sent by the maker's driver node at every start, with speed 0 for motors 1 to 4; no effect is known. (Hiwonder's code) | Hiwonder's code |
| PACKET_FUNC_MOTOR 02 | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | none | inferred |
| PACKET_FUNC_MOTOR 03 | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | none | inferred |
| pwm_servo_set_position | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | none | Hiwonder's code |
| PACKET_FUNC_PWM_SERVO 03 | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | none | inferred |
| pwm_servo_read_position | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | Read for outputs 1 to 4 in two readings; all answered with 1500. (measured) | measured |
| pwm_servo_set_offset | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | Sent by the maker's driver node at every start, offset 0 for output 1. (Hiwonder's code) | Hiwonder's code |
| pwm_servo_read_offset | Ignored: the file has code for functions 1, 2, 5 and 10 only. (Hiwonder's firmware file) | Read for outputs 1 to 4 in two readings; all answered with 0. (measured) | measured |
| bus_servo_set_position | Handled, but the file looks for time, count and servos in other bytes than the library puts them, so with this file the library would move wrong servos to wrong positions. (Hiwonder's firmware file) | Used for every walk of 2026-12-28; the robot walked, so the examined board reads the packet as the library sends it. (measured) | measured |
| bus_servo_stop | Handled as the library sends it. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_position | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_read_vin | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_read_temp | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_enable_torque (true) | Handled: sends servo bus command 31 with 0. (Hiwonder's firmware file) | Sent to servos 1 to 19 on 2026-12-30, with the body on a box: each then answered 0, released. Later sent to all 24 servos, twelve times, with the robot lying. (measured) | Hiwonder's code |
| bus_servo_enable_torque (false) | Handled: sends servo bus command 31 with 1. (Hiwonder's firmware file) | Sent twice each to servos 2 and 13 on 2026-12-30, about 0.9 s after their release: each then answered 1, holding, and had not moved. (measured) | Hiwonder's code |
| bus_servo_read_torque_state | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_set_id | Handled as the library sends it. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_id | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_set_offset | Handled as the library sends it. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_offset | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_save_offset | Handled as the library sends it. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_set_angle_limit | Handled as the library sends it; values above 1000 become 1000 and the smaller one is put first. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_angle_limit | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_set_vin_limit | Handled as the library sends it. The first number is raised to 4500 if it is smaller, the second cut to 14000 if it is larger, and then the smaller of the two is put first. So a first number above 14000 or a second one below 4500 passes unlimited. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_vin_limit | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| bus_servo_set_temp_limit | Handled as the library sends it; a value above 100 becomes 100. (Hiwonder's firmware file) | none | Hiwonder's code |
| bus_servo_read_temp_limit | Handled as the library sends it; answers with status -1 when the servo is silent. (Hiwonder's firmware file) | Read from all 24 servos in two readings. (measured) | measured |
| packet_report_key | Sent at every event of a button. (Hiwonder's firmware file) | A report came for one short press of K1 and for one long press of K2. (measured) | Hiwonder's code |
| packet_report_imu | Sent for each sample that the sensor announces. (Hiwonder's firmware file) | Received with the robot on its battery; on 2026-12-29, with the board on USB power alone, none arrived within 8 seconds. (measured) | measured |
| packet_report_gamepad | Sent for each report of the receiver, from a receiver with the USB numbers 2563:0526 or 2563:0575 only. (Hiwonder's firmware file) | Received with nothing pressed: every byte 0, in each of about 18,500 packets of 2026-12-30 and 31,300 reports of 2026-12-31. (measured) | measured |
| packet_report_sbus | Would be sent for each frame of a receiver. (Hiwonder's firmware file) | None received in the readings of 2026-12-28 and 2026-12-29. (measured) | Hiwonder's code |
| set_oled_text | Handled as the library sends it. (Hiwonder's firmware file) | Sent at every start by the maker's programs (a network name on line 1, a network address on line 2); the display was not looked at. (Hiwonder's code) | Hiwonder's code |

- **packet_report_sys:** A comment in the library calls the unit mAh; the value is the voltage in mV. The sister board's protocol document does not describe function 0.
- **set_led:** Which byte order the examined board expects has not been tried; the packets here follow the library. The published file counts these times in steps of 30 ms.
- **set_buzzer:** By the published firmware file the board also sounds without a command: 2000 Hz for 50 ms at a click of K1 or K2, and five tones of 1900 Hz when the battery stays below 9600 mV for about 10 seconds. On the examined robot packets of another program than the maker's gave a very loud beep on 2026-12-30 (sent: 1900 Hz, one tone) and a melody of four tones on 2026-12-31 (reported by its owner; pitch and length were not measured).
- **PACKET_FUNC_MOTOR 00, PACKET_FUNC_MOTOR 02, PACKET_FUNC_MOTOR 03:** The board has no motor socket; nothing on the ROSpider is driven by it. Reasoning: Listed only in the maker's document for a sister board; the ROSpider's library never sends it and it was not tried.
- **set_motor_speed:** The board has no motor socket; nothing on the ROSpider is driven by it. The library sends the motor number less 1 where the sister board's document shows the number itself.
- **pwm_servo_set_position:** The board has no socket for hobby servos. The sister board's document leaves the servo count out of its list and its length, though the library sends it.
- **PACKET_FUNC_PWM_SERVO 03:** The board has no socket for hobby servos. Reasoning: Listed only in the maker's document for a sister board; the ROSpider's library never sends it and it was not tried.
- **pwm_servo_read_position:** The board has no socket for hobby servos. Another source says: The published firmware file has no code that answers this function; the examined board answered it, so its program is not exactly that file.
- **pwm_servo_set_offset:** The board has no socket for hobby servos.
- **pwm_servo_read_offset:** The board has no socket for hobby servos. The sister board's document prints subcommand 0x05 for this answer; the examined board sent 0x09. Another source says: The published firmware file has no code that answers this function; the examined board answered it, so its program is not exactly that file.
- **bus_servo_set_position:** There is no answer, and the board does not say whether a servo reached the position. By the published firmware file it sends one packet after another on the servo bus, so many servos do not start together. On the examined board each servo in the packet took 1.00 ms, about 24 ms for all 24, and a question sent behind the move was answered only after that (2026-12-30, another program than the maker's, robot on a box). The command also makes a released servo hold: on 2026-12-30 one such packet, sent by another program than the maker's, made all 24 limp servos hold. Another source says: The maker's published firmware file reads this packet with a different layout. The examined robot walks on the library's packets, so its board does not run exactly that file.
- **bus_servo_stop:** The sister board's protocol document does not list this subcommand.
- **bus_servo_read_position:** On the examined board an answer came 2.1 ms after the question (the middle of 4800 tries, half of them with the servos holding; 4.49 ms at most), and for a servo that does not exist one with the status -1 after 5.0 ms (2026-12-30, another program than the maker's). Three questions sent in one piece were answered in their order, 40 of 40 times.
- **bus_servo_read_vin:** The arm servos 21 to 24 reported whole steps of 100 mV only.
- **bus_servo_enable_torque (true), bus_servo_enable_torque (false):** The library's name says the opposite of what the packet does: 0x0B releases the servo and 0x0C makes it hold. Both were measured with another program than the maker's; the published firmware file and the sister board's document agree.
- **bus_servo_read_torque_state:** The sister board's protocol document does not list this subcommand; the examined board answered it.
- **bus_servo_set_vin_limit:** The document of the servo bus gives 12000 mV as the highest value; the servos of the examined robot hold 4500 to 14000.
- **packet_report_key:** The library passes on only pressed (as 1) and click (as 0); its comment gives these two the other way round. The report of K2 on 2026-12-30 was the payload 02 02, held: the program that read the line acted on no other report of K2 (inferred; the bytes were not recorded).
- **packet_report_imu:** The values are raw: at rest the turning rates were about -5.2, 3.3 and -0.3 degrees per second, and they move by up to about 0.4 between days and up to 0.33 within one run. The packet captured at rest on 2026-12-30 says -0.0405, 0.0278 and 1.0038 g and -4.73, 3.58 and -0.35 degrees per second. Why no packets came on USB power is not known; on battery they came again the next day.
- **packet_report_sbus:** The schematic shows no input for such a receiver.
- **set_oled_text:** The sister board's protocol document does not have this function. By the published firmware file the third line shows the battery voltage and cannot be set, and nothing is answered, so a program cannot tell whether a display is there.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Every command: library function, storage, risk and hazards (36 rows)</summary>

The Hazards column gives the ids of records in `data/hazards.yaml`; [hazards](../overview/hazards.md) prints each in full. All of these commands are the maker's own design.

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,library_function,stored_when_off,risk,hazards,known_by notes=no -->
| Command | Library function | Kept when power is off | Risk | Hazards | Known by |
|---|---|---|---|---|---|
| packet_report_sys | get_battery | does not apply | none known | low-battery-only-beeps | measured |
| set_led | set_led | no (Hiwonder's firmware file) | none known | beep-time-out-of-range | Hiwonder's code |
| set_buzzer | set_buzzer | no (Hiwonder's firmware file) | By the published firmware file, with repeat 0 or off_time 0 the tone does not end by itself; send freq 0 and on_time 0 to stop it. | beep-time-out-of-range | Hiwonder's code |
| PACKET_FUNC_MOTOR 00 | none | no (Hiwonder's firmware file) | none known | does not apply | inferred |
| set_motor_speed | set_motor_speed | no (Hiwonder's firmware file) | none known | does not apply | Hiwonder's code |
| PACKET_FUNC_MOTOR 02 | none | no (Hiwonder's firmware file) | none known | does not apply | inferred |
| PACKET_FUNC_MOTOR 03 | none | no (Hiwonder's firmware file) | none known | does not apply | inferred |
| pwm_servo_set_position | pwm_servo_set_position | no (Hiwonder's firmware file) | none known | does not apply | Hiwonder's code |
| PACKET_FUNC_PWM_SERVO 03 | none | no (Hiwonder's firmware file) | none known | does not apply | inferred |
| pwm_servo_read_position | pwm_servo_read_position | does not apply | With a firmware that does not answer, the library waits without end and blocks every later servo read of the same program. | servo-state-request-ends-driver | measured |
| pwm_servo_set_offset | pwm_servo_set_offset | unknown (read it from the robot while it is switched on) | none known | does not apply | Hiwonder's code |
| pwm_servo_read_offset | pwm_servo_read_offset | does not apply | With a firmware that does not answer, the library waits without end and blocks every later servo read of the same program. | servo-state-request-ends-driver | measured |
| bus_servo_set_position | bus_servo_set_position | does not apply | The joint moves at once, however far it is; a time of 0 or a short time makes a fast, strong movement. | does not apply | measured |
| bus_servo_stop | bus_servo_stop | does not apply | Stopping some legs in the middle of a step can leave the robot badly supported; other programs may send the next position at once. | does not apply | Hiwonder's code |
| bus_servo_read_position | bus_servo_read_position | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| bus_servo_read_vin | bus_servo_read_vin | does not apply | none for the robot; the library waits without end if no answer comes | servo-state-request-ends-driver | measured |
| bus_servo_read_temp | bus_servo_read_temp | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| bus_servo_enable_torque (true) | bus_servo_enable_torque with enable true | no (inferred) | The joint goes limp and the robot can fall. Undo with subcommand 0x0C. | servos-go-limp; enable-torque-releases-servo | Hiwonder's code |
| bus_servo_enable_torque (false) | bus_servo_enable_torque with enable false | no (inferred) | A limp joint becomes stiff. One that had hardly moved since its release stayed where it was; whether one that was turned away goes back to an older target is not known. | does not apply | Hiwonder's code |
| bus_servo_read_torque_state | bus_servo_read_torque_state | does not apply | none for the robot; the library waits without end if no answer comes | servo-state-request-ends-driver | measured |
| bus_servo_set_id | bus_servo_set_id | yes (Hiwonder's document) | Two servos with one ID move together and spoil each other's answers; sent to ID 254 it renumbers every servo. Connect only the servo that is to be changed. | servo-id-write-reaches-all | Hiwonder's code |
| bus_servo_read_id | bus_servo_read_id | does not apply | With ID 254, which the library uses if none is given, every servo answers at once and the answers spoil each other; use 254 only with a single servo connected. | does not apply | measured |
| bus_servo_set_offset | bus_servo_set_offset | no (Hiwonder's document) | The joint moves at once. Write down the old offset first; it is different for every servo. | does not apply | Hiwonder's code |
| bus_servo_read_offset | bus_servo_read_offset | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| bus_servo_save_offset | bus_servo_save_offset | yes (Hiwonder's document) | Overwrites the stored offset; the old one is lost unless you wrote it down. | does not apply | Hiwonder's code |
| bus_servo_set_angle_limit | bus_servo_set_angle_limit | yes (Hiwonder's document) | Wrong limits stop a joint short of where the gait needs it; note the old ones first. | does not apply | Hiwonder's code |
| bus_servo_read_angle_limit | bus_servo_read_angle_limit | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| bus_servo_set_vin_limit | bus_servo_set_vin_limit | yes (Hiwonder's document) | A servo whose supply is outside the limits goes limp, so a lower limit above the battery voltage drops the robot. An upper limit below it does the same: a full battery gives about 12600 mV, more than the 12000 that the document of the servo bus allows as the highest value. Note the old limits first. | servos-go-limp; hot-servo-lets-go | Hiwonder's code |
| bus_servo_read_vin_limit | bus_servo_read_vin_limit | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| bus_servo_set_temp_limit | bus_servo_set_temp_limit | yes (Hiwonder's document) | A limit below the present temperature makes the servo limp at once; a high one lets it overheat. The four small arm servos were at 70 on the examined robot, all others at 85. | servos-go-limp; hot-servo-lets-go | Hiwonder's code |
| bus_servo_read_temp_limit | bus_servo_read_temp_limit | does not apply | none for the robot; the library waits without end if no answer comes | does not apply | measured |
| packet_report_key | get_button | does not apply | none from the report; but on the examined robot holding K2 also made the legs move | button-k2-moves-legs | Hiwonder's code |
| packet_report_imu | get_imu | does not apply | none known | does not apply | measured |
| packet_report_gamepad | get_gamepad | does not apply | none on this line; the maker's program /joystick_control turns these reports into movements | gamepad-moves-robot | measured |
| packet_report_sbus | get_sbus | does not apply | none known | does not apply | Hiwonder's code |
| set_oled_text | set_oled_text | no (Hiwonder's firmware file) | More than 23 characters overrun the memory that the published firmware file keeps for a line. | does not apply | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Request and reply of each command

A request to a servo is the subcommand, the servo's ID and then the values, if any. Only read commands are answered, always under the same function number. The replies to servo reads carry a status byte; those of function 4 have none.

<details>
<summary>Payload of every command that gets no reply (20 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,payload_length_bytes,payload,known_by where=direction:computer-to-board notes=no -->
| Command | Payload length (bytes) | Payload bytes | Known by |
|---|---|---|---|
| set_led | 7 | led_id, on_time, off_time, repeat | Hiwonder's code |
| set_buzzer | 8 | freq, on_time, off_time, repeat | Hiwonder's code |
| PACKET_FUNC_MOTOR 00 | 6 | sub_command, motor_id, speed | inferred |
| set_motor_speed | 2 + 5 for each motor | sub_command, motor_count, then motor_id and speed for each motor | Hiwonder's code |
| PACKET_FUNC_MOTOR 02 | 2 | sub_command, motor_id | inferred |
| PACKET_FUNC_MOTOR 03 | 2 | sub_command, motor_mask | inferred |
| pwm_servo_set_position | 4 + 3 for each servo | sub_command, duration, servo_count, then servo_id and pulse_width for each servo | Hiwonder's code |
| PACKET_FUNC_PWM_SERVO 03 | 6 | sub_command, duration, servo_id, pulse_width | inferred |
| pwm_servo_set_offset | 3 | sub_command, servo_id, offset | Hiwonder's code |
| bus_servo_set_position | 4 + 3 for each servo | sub_command, duration, servo_count, then servo_id and position for each servo | measured |
| bus_servo_stop | 2 + number of servos | sub_command, servo_count, then servo_id for each servo | Hiwonder's code |
| bus_servo_enable_torque (true) | 2 | sub_command, servo_id | Hiwonder's code |
| bus_servo_enable_torque (false) | 2 | sub_command, servo_id | Hiwonder's code |
| bus_servo_set_id | 3 | sub_command, servo_id, new_id | Hiwonder's code |
| bus_servo_set_offset | 3 | sub_command, servo_id, offset | Hiwonder's code |
| bus_servo_save_offset | 2 | sub_command, servo_id | Hiwonder's code |
| bus_servo_set_angle_limit | 6 | sub_command, servo_id, position_low, position_high | Hiwonder's code |
| bus_servo_set_vin_limit | 6 | sub_command, servo_id, voltage_low, voltage_high | Hiwonder's code |
| bus_servo_set_temp_limit | 3 | sub_command, servo_id, temperature_limit | Hiwonder's code |
| set_oled_text | 2 + number of characters | line, text_length, text | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Request and reply of every read command (11 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,payload_length_bytes,payload,reply,known_by where=direction:both notes=no -->
| Command | Payload length (bytes) | Payload bytes | Reply | Known by |
|---|---|---|---|---|
| pwm_servo_read_position | 2 | sub_command, servo_id | Function 0x04: servo ID, 0x05, pulse width as uint16; there is no status byte. | measured |
| pwm_servo_read_offset | 2 | sub_command, servo_id | Function 0x04: servo ID, 0x09, offset as int8; there is no status byte. | measured |
| bus_servo_read_position | 2 | sub_command, servo_id | Function 0x05, 5 bytes: servo ID, 0x05, status, then position as int16. | measured |
| bus_servo_read_vin | 2 | sub_command, servo_id | Function 0x05, 5 bytes: servo ID, 0x07, status, then voltage as uint16. | measured |
| bus_servo_read_temp | 2 | sub_command, servo_id | Function 0x05, 4 bytes: servo ID, 0x09, status, then temperature as uint8. | measured |
| bus_servo_read_torque_state | 2 | sub_command, servo_id | Function 0x05, 4 bytes: servo ID, 0x0D, status, then torque_state as int8. | measured |
| bus_servo_read_id | 2 | sub_command, servo_id | Function 0x05, 4 bytes: servo ID, 0x12, status, then present_id as uint8. | measured |
| bus_servo_read_offset | 2 | sub_command, servo_id | Function 0x05, 4 bytes: servo ID, 0x22, status, then offset as int8. | measured |
| bus_servo_read_angle_limit | 2 | sub_command, servo_id | Function 0x05, 7 bytes: servo ID, 0x32, status, then position_low as uint16 and position_high as uint16. | measured |
| bus_servo_read_vin_limit | 2 | sub_command, servo_id | Function 0x05, 7 bytes: servo ID, 0x36, status, then voltage_low as uint16 and voltage_high as uint16. | measured |
| bus_servo_read_temp_limit | 2 | sub_command, servo_id | Function 0x05, 4 bytes: servo ID, 0x3A, status, then temperature_limit as uint8. | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>A worked packet for every command and report (36 rows)</summary>

These packets were calculated with the code under [checksum](#checksum) from the library's layout. Those that would move a joint say so.

<!-- BEGIN GENERATED table file=data/api/control-board-commands.yaml columns=name,example_frame,known_by notes=no -->
| Command | Example packet | Known by |
|---|---|---|
| packet_report_sys | AA 55 00 03 04 17 2B 97 (11031 mV); captured on 2026-12-30: AA 55 00 03 04 87 2D 89 (11655 mV) | measured |
| set_led | AA 55 01 07 01 64 00 84 03 03 00 30 (light 1: three times 100 ms on, 900 ms off) | Hiwonder's code |
| set_buzzer | AA 55 02 08 6C 07 C8 00 0A 00 01 00 54 (one beep of 1900 Hz, 200 ms); AA 55 02 08 00 00 00 00 00 00 00 00 D8 (silence) | Hiwonder's code |
| PACKET_FUNC_MOTOR 00 | AA 55 03 06 00 01 00 00 80 BF DA (motor 1, one revolution per second backward) | inferred |
| set_motor_speed | AA 55 03 07 01 01 00 00 00 00 00 2F (motor 1, speed 0, as the library sends it) | Hiwonder's code |
| PACKET_FUNC_MOTOR 02 | AA 55 03 02 02 01 08 (motor 1) | inferred |
| PACKET_FUNC_MOTOR 03 | AA 55 03 02 03 05 AD (motors 0 and 2) | inferred |
| pwm_servo_set_position | AA 55 04 07 01 E8 03 01 01 DC 05 87 (output 1 to 1500 us in 1000 ms) | Hiwonder's code |
| PACKET_FUNC_PWM_SERVO 03 | AA 55 04 06 03 E8 03 01 DC 05 2F (output 1 to 1500 us in 1000 ms) | inferred |
| pwm_servo_read_position | AA 55 04 02 05 01 E0 (output 1) | measured |
| pwm_servo_set_offset | AA 55 04 03 07 01 00 29 (output 1, offset 0) | Hiwonder's code |
| pwm_servo_read_offset | AA 55 04 02 09 01 AD (output 1) | measured |
| bus_servo_set_position | AA 55 05 07 01 E8 03 01 17 F4 01 6E (servo 23 to 500 in 1000 ms; it moves the arm) | measured |
| bus_servo_stop | AA 55 05 03 03 01 17 64 (servo 23) | Hiwonder's code |
| bus_servo_read_position | AA 55 05 02 05 01 6F (servo 1); an answer: AA 55 05 05 01 05 00 F4 01 92 (position 500); captured on 2026-12-30: AA 55 05 02 05 05 0E (servo 5) and its answer AA 55 05 05 05 05 00 6D 01 FC (position 365) | measured |
| bus_servo_read_vin | AA 55 05 02 07 01 FE (servo 1); an answer: AA 55 05 05 01 07 00 F8 2A DB (11000 mV); captured on 2026-12-30: AA 55 05 02 07 05 9F (servo 5) and its answer AA 55 05 05 05 07 00 92 2D FA (11666 mV) | measured |
| bus_servo_read_temp | AA 55 05 02 09 01 22 (servo 1); an answer: AA 55 05 04 01 09 00 28 14 (40 degrees C); captured on 2026-12-30: AA 55 05 02 09 05 43 (servo 5) and its answer AA 55 05 04 05 09 00 1B 46 (27 degrees C) | measured |
| bus_servo_enable_torque (true) | AA 55 05 02 0B 01 B3 (servo 1; a leg joint goes limp) | Hiwonder's code |
| bus_servo_enable_torque (false) | AA 55 05 02 0C 01 DD (servo 1; a leg joint becomes stiff) | Hiwonder's code |
| bus_servo_read_torque_state | AA 55 05 02 0D 01 19 (servo 1); an answer: AA 55 05 04 01 0D 00 01 35 (holds); captured on 2026-12-30: AA 55 05 02 0D 05 78 (servo 5) and its answer AA 55 05 04 05 0D 00 00 65 (0, released) | measured |
| bus_servo_set_id | AA 55 05 03 10 01 01 8A (servo 1 keeps ID 1) | Hiwonder's code |
| bus_servo_read_id | AA 55 05 02 12 01 ED (servo 1); an answer: AA 55 05 04 01 12 00 01 20 (ID 1) | measured |
| bus_servo_set_offset | AA 55 05 03 20 01 00 0A (servo 1, offset 0; the joint moves if its offset was not 0) | Hiwonder's code |
| bus_servo_read_offset | AA 55 05 02 22 01 C0 (servo 1); an answer: AA 55 05 04 01 22 00 00 A0 (offset 0); captured on 2026-12-30: AA 55 05 02 22 05 A1 (servo 5) and its answer AA 55 05 04 05 22 00 FB FA (-5) | measured |
| bus_servo_save_offset | AA 55 05 02 24 01 6A (servo 1) | Hiwonder's code |
| bus_servo_set_angle_limit | AA 55 05 06 30 01 00 00 E8 03 19 (servo 1, 0 to 1000) | Hiwonder's code |
| bus_servo_read_angle_limit | AA 55 05 02 32 01 2C (servo 1); an answer: AA 55 05 07 01 32 00 00 00 E8 03 89 (0 to 1000) | measured |
| bus_servo_set_vin_limit | AA 55 05 06 34 01 94 11 B0 36 4B (servo 1, 4500 to 14000 mV) | Hiwonder's code |
| bus_servo_read_vin_limit | AA 55 05 02 36 01 17 (servo 1); an answer: AA 55 05 07 01 36 00 94 11 B0 36 DB (4500 to 14000 mV) | measured |
| bus_servo_set_temp_limit | AA 55 05 03 38 01 55 81 (servo 1, 85 degrees C) | Hiwonder's code |
| bus_servo_read_temp_limit | AA 55 05 02 3A 01 5A (servo 1); an answer: AA 55 05 04 01 3A 00 55 2B (85 degrees C); captured on 2026-12-30: AA 55 05 02 3A 05 3B (servo 5) and its answer AA 55 05 04 05 3A 00 55 25 (85 degrees C) | measured |
| packet_report_key | AA 55 06 02 01 01 DC (K1 pressed) | Hiwonder's code |
| packet_report_imu | AA 55 07 18 00 00 00 00 00 00 00 00 00 00 80 3F 00 00 00 00 00 00 00 00 00 00 00 00 90 (1 g along z, no turning); captured on 2026-12-30, robot at rest: AA 55 07 18 00 00 26 BD 00 00 E4 3C 00 7C 80 3F 00 60 97 C0 00 40 65 40 00 00 B2 BE 13 | measured |
| packet_report_gamepad | AA 55 08 07 00 00 00 00 00 00 00 8D (nothing pressed; captured on 2026-12-30); AA 55 08 07 08 00 00 00 00 00 00 7C (START pressed) | measured |
| packet_report_sbus | AA 55 09 24 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 E0 03 00 00 00 00 FF (all channels in the middle) | Hiwonder's code |
| set_oled_text | AA 55 0A 07 01 05 48 45 4C 4C 4F E7 (HELLO on line 1); AA 55 0A 02 01 00 90 (line 1 empty) | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Fields of every packet

These two tables describe every byte of every payload; one says what a field means, the other where it stands. Look for the command's name written with dashes; the answer to a read command has `-reply` at the end of its name.
The rows `frame` are the outer form that all packets share. Every number is used as it is, without a scale factor.

<details>
<summary>Fields of every packet: type, unit, values and meaning (157 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=packet,field,type,unit,allowed,meaning,known_by where=protocol:control-board sort=packet notes=no -->
| Packet | Field | Type | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| bus-servo-enable-torque-false | sub_command | uint8 | none | 0x0C | Selects this command. | Hiwonder's code |
| bus-servo-enable-torque-false | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-enable-torque-true | sub_command | uint8 | none | 0x0B | Selects this command. | Hiwonder's code |
| bus-servo-enable-torque-true | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-read-angle-limit | sub_command | uint8 | none | 0x32 | Selects this command. | measured |
| bus-servo-read-angle-limit | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-angle-limit-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-angle-limit-reply | sub_command | uint8 | none | 0x32 | Repeats the subcommand of the request. | measured |
| bus-servo-read-angle-limit-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-angle-limit-reply | position_low | uint16 | counts | 0 to 1000 (Hiwonder's document) | The lower position limit. | measured |
| bus-servo-read-angle-limit-reply | position_high | uint16 | counts | 0 to 1000 (Hiwonder's document) | The upper position limit. | measured |
| bus-servo-read-id | sub_command | uint8 | none | 0x12 | Selects this command. | measured |
| bus-servo-read-id | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-id-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-id-reply | sub_command | uint8 | none | 0x12 | Repeats the subcommand of the request. | measured |
| bus-servo-read-id-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-id-reply | present_id | uint8 | none | 0 to 253 (Hiwonder's document) | The ID the servo has. | measured |
| bus-servo-read-offset | sub_command | uint8 | none | 0x22 | Selects this command. | measured |
| bus-servo-read-offset | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-offset-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-offset-reply | sub_command | uint8 | none | 0x22 | Repeats the subcommand of the request. | measured |
| bus-servo-read-offset-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-offset-reply | offset | int8 | counts | -125 to 125 (Hiwonder's document) | The offset of the servo; one count is 0.24 degrees. Whether the reply gives an offset that was set but not yet saved is not known. (Hiwonder's document) | measured |
| bus-servo-read-position | sub_command | uint8 | none | 0x05 | Selects this command. | measured |
| bus-servo-read-position | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-position-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-position-reply | sub_command | uint8 | none | 0x05 | Repeats the subcommand of the request. | measured |
| bus-servo-read-position-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-position-reply | position | int16 | counts | 0 to 1000, and somewhat beyond (Hiwonder's document) | Where the servo is; one count is 0.24 degrees. It can be negative. (Hiwonder's document) | measured |
| bus-servo-read-temp | sub_command | uint8 | none | 0x09 | Selects this command. | measured |
| bus-servo-read-temp | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-temp-limit | sub_command | uint8 | none | 0x3A | Selects this command. | measured |
| bus-servo-read-temp-limit | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-temp-limit-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-temp-limit-reply | sub_command | uint8 | none | 0x3A | Repeats the subcommand of the request. | measured |
| bus-servo-read-temp-limit-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-temp-limit-reply | temperature_limit | uint8 | degrees C | does not apply | Inside temperature at which the servo switches itself off. | measured |
| bus-servo-read-temp-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-temp-reply | sub_command | uint8 | none | 0x09 | Repeats the subcommand of the request. | measured |
| bus-servo-read-temp-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-temp-reply | temperature | uint8 | degrees C | does not apply | Temperature inside the servo. | measured |
| bus-servo-read-torque-state | sub_command | uint8 | none | 0x0D | Selects this command. | measured |
| bus-servo-read-torque-state | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-torque-state-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-torque-state-reply | sub_command | uint8 | none | 0x0D | Repeats the subcommand of the request. | measured |
| bus-servo-read-torque-state-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-torque-state-reply | torque_state | int8 | none | 1 = holds, 0 = released (Hiwonder's document) | Whether the motor is on. | measured |
| bus-servo-read-vin | sub_command | uint8 | none | 0x07 | Selects this command. | measured |
| bus-servo-read-vin | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-vin-limit | sub_command | uint8 | none | 0x36 | Selects this command. | measured |
| bus-servo-read-vin-limit | servo_id | uint8 | none | 0 to 253 (Hiwonder's document) | Which servo. | measured |
| bus-servo-read-vin-limit-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-vin-limit-reply | sub_command | uint8 | none | 0x36 | Repeats the subcommand of the request. | measured |
| bus-servo-read-vin-limit-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-vin-limit-reply | voltage_low | uint16 | mV | does not apply | The lower voltage limit. | measured |
| bus-servo-read-vin-limit-reply | voltage_high | uint16 | mV | does not apply | The upper voltage limit. | measured |
| bus-servo-read-vin-reply | servo_id | uint8 | none | as in the request | Repeats the servo ID of the request. | measured |
| bus-servo-read-vin-reply | sub_command | uint8 | none | 0x07 | Repeats the subcommand of the request. | measured |
| bus-servo-read-vin-reply | status | int8 | none | 0 = read, -1 = the servo did not answer | Whether the values that follow mean anything. | measured |
| bus-servo-read-vin-reply | voltage | uint16 | mV | does not apply | Supply voltage at the servo. | measured |
| bus-servo-save-offset | sub_command | uint8 | none | 0x24 | Selects this command. | Hiwonder's code |
| bus-servo-save-offset | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-angle-limit | sub_command | uint8 | none | 0x30 | Selects this command. | Hiwonder's code |
| bus-servo-set-angle-limit | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-angle-limit | position_low | uint16 | counts | 0 to 1000 (Hiwonder's firmware file) | The lower position limit. | Hiwonder's code |
| bus-servo-set-angle-limit | position_high | uint16 | counts | 0 to 1000 (Hiwonder's firmware file) | The upper position limit. | Hiwonder's code |
| bus-servo-set-id | sub_command | uint8 | none | 0x10 | Selects this command. | Hiwonder's code |
| bus-servo-set-id | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-id | new_id | uint8 | none | 0 to 253 (Hiwonder's document) | The new ID. | Hiwonder's code |
| bus-servo-set-offset | sub_command | uint8 | none | 0x20 | Selects this command. | Hiwonder's code |
| bus-servo-set-offset | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-offset | offset | int8 | counts | -125 to 125 (Hiwonder's document) | Correction; one count is 0.24 degrees. (Hiwonder's document) | Hiwonder's code |
| bus-servo-set-position | sub_command | uint8 | none | 0x01 | Selects this command. | measured |
| bus-servo-set-position | duration | uint16 | ms | 0 to 30000 (Hiwonder's document) | Time for the movement. | measured |
| bus-servo-set-position | servo_count | uint8 | servos | 1 to 83 | How many groups follow. | inferred |
| bus-servo-set-position | servo_id | uint8 | none | 1 to 24 on this robot | Which servo. | measured |
| bus-servo-set-position | position | uint16 | counts | 0 to 1000 (Hiwonder's document) | Target position; one count is 0.24 degrees. (Hiwonder's document) | measured |
| bus-servo-set-temp-limit | sub_command | uint8 | none | 0x38 | Selects this command. | Hiwonder's code |
| bus-servo-set-temp-limit | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-temp-limit | temperature_limit | int8 | degrees C | 50 to 100 (Hiwonder's document) | The limit. | Hiwonder's code |
| bus-servo-set-vin-limit | sub_command | uint8 | none | 0x34 | Selects this command. | Hiwonder's code |
| bus-servo-set-vin-limit | servo_id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo (Hiwonder's document) | Which servo. | Hiwonder's code |
| bus-servo-set-vin-limit | voltage_low | uint16 | mV | 4500 to 14000 (Hiwonder's firmware file) | The lower voltage limit. | Hiwonder's code |
| bus-servo-set-vin-limit | voltage_high | uint16 | mV | 4500 to 14000 (Hiwonder's firmware file) | The upper voltage limit. | Hiwonder's code |
| bus-servo-stop | sub_command | uint8 | none | 0x03 | Selects this command. | Hiwonder's code |
| bus-servo-stop | servo_count | uint8 | servos | does not apply | How many IDs follow. | Hiwonder's code |
| bus-servo-stop | servo_id | uint8 | none | 1 to 24 on this robot | Which servo. | Hiwonder's code |
| frame | start | uint8 x 2 | none | 0xAA 0x55 | Marks the beginning of a packet. | measured |
| frame | function | uint8 | none | 0x00 to 0x0A; the numbers are in the command index | What the packet is about: light, servo, battery and so on. An answer carries the same number as its request. | measured |
| frame | length | uint8 | bytes | 0 to 255 | Number of payload bytes. The whole packet is 5 bytes longer, 260 bytes at most. | measured |
| frame | payload | depends on the function | none | does not apply | The content; its first byte is the subcommand where the function has subcommands (in an answer from a servo command the second byte). | measured |
| frame | crc | uint8 | none | does not apply | CRC-8 over function, length and payload; the start bytes are left out. | measured |
| motor-multi-stop | sub_command | uint8 | none | 0x03 | Selects this command. | inferred |
| motor-multi-stop | motor_mask | uint8 | none | one bit for each motor, the lowest for motor 0 | Which motors. | inferred |
| motor-single-speed | sub_command | uint8 | none | 0x00 | Selects this command. | inferred |
| motor-single-speed | motor_id | uint8 | none | does not apply | Which motor. | inferred |
| motor-single-speed | speed | float32 | revolutions per second | does not apply | Speed; negative turns backward. | inferred |
| motor-single-stop | sub_command | uint8 | none | 0x02 | Selects this command. | inferred |
| motor-single-stop | motor_id | uint8 | none | does not apply | Which motor. | inferred |
| packet-report-gamepad | buttons | uint16 | none | sum of: 0x0001 L2, 0x0002 R2, 0x0004 SELECT, 0x0008 START, 0x0020 L3, 0x0040 R3, 0x0100 cross, 0x0200 circle, 0x0800 square, 0x1000 triangle, 0x4000 L1, 0x8000 R1 | Which buttons are down; 0 if none. | Hiwonder's code |
| packet-report-gamepad | hat | uint8 | none | 0 = at rest, 9 = left, 11 = down, 13 = right, 15 = up; by the published firmware file also 8 = left and up, 10 = left and down, 12 = right and down, 14 = right and up | Direction pad. The library ignores every other value. | inferred |
| packet-report-gamepad | lx | int8 | none | -128 to 127, 0 at rest | Left stick, positive to the right. | inferred |
| packet-report-gamepad | ly | int8 | none | -128 to 127, 0 at rest | Left stick, positive upward. | inferred |
| packet-report-gamepad | rx | int8 | none | -128 to 127, 0 at rest | Right stick, positive to the right. | inferred |
| packet-report-gamepad | ry | int8 | none | -128 to 127, 0 at rest | Right stick, positive upward. | inferred |
| packet-report-imu | accel_x | float32 | g | see the range in the sensor settings | Acceleration along x of the sensor, in multiples of gravity. | measured |
| packet-report-imu | accel_y | float32 | g | see the range in the sensor settings | Acceleration along y of the sensor, in multiples of gravity. | measured |
| packet-report-imu | accel_z | float32 | g | see the range in the sensor settings | Acceleration along z of the sensor, in multiples of gravity. | measured |
| packet-report-imu | gyro_x | float32 | degrees per second | see the range in the sensor settings | Turning rate about x of the sensor. | measured |
| packet-report-imu | gyro_y | float32 | degrees per second | see the range in the sensor settings | Turning rate about y of the sensor. | measured |
| packet-report-imu | gyro_z | float32 | degrees per second | see the range in the sensor settings | Turning rate about z of the sensor. | measured |
| packet-report-key | key_id | uint8 | none | 1 = K1, 2 = K2 | Which button. | Hiwonder's code |
| packet-report-key | event | uint8 | none | 0x01 = pressed, 0x02 = held long, 0x04 = still held, 0x08 = released after a long press, 0x10 = released after a short press, 0x20 = click, 0x40 = double click, 0x80 = triple click | What happened. | Hiwonder's code |
| packet-report-sbus | channels | int16 x 16 | none | 192 to 1792, middle 992 | Positions of the sticks and switches. | Hiwonder's code |
| packet-report-sbus | channel_17 | uint8 | none | 0 = off, anything else = on | Switch channel 17. | Hiwonder's code |
| packet-report-sbus | channel_18 | uint8 | none | 0 = off, anything else = on | Switch channel 18. | Hiwonder's code |
| packet-report-sbus | signal_loss | uint8 | none | 0 = off, anything else = on | The receiver lost the signal of the transmitter. | Hiwonder's code |
| packet-report-sbus | fail_safe | uint8 | none | 0 = off, anything else = on | The receiver is in its fail-safe state. | Hiwonder's code |
| packet-report-sys | sub_command | uint8 | none | 0x04 | Says that a voltage follows; other values were not seen. | measured |
| packet-report-sys | voltage | uint16 | mV | does not apply | Supply voltage of the board; smoothed, by the published firmware file. | measured |
| pwm-servo-read-offset | sub_command | uint8 | none | 0x09 | Selects this command. | measured |
| pwm-servo-read-offset | servo_id | uint8 | none | 1 to 4 | Which output. | measured |
| pwm-servo-read-offset-reply | servo_id | uint8 | none | 1 to 4 | Which output answers. | measured |
| pwm-servo-read-offset-reply | sub_command | uint8 | none | 0x09 | Repeats the subcommand of the request. | measured |
| pwm-servo-read-offset-reply | offset | int8 | us (inferred) | -100 to 100 (inferred) | The offset that is set. | measured |
| pwm-servo-read-position | sub_command | uint8 | none | 0x05 | Selects this command. | measured |
| pwm-servo-read-position | servo_id | uint8 | none | 1 to 4 | Which output. | measured |
| pwm-servo-read-position-reply | servo_id | uint8 | none | 1 to 4 | Which output answers. | measured |
| pwm-servo-read-position-reply | sub_command | uint8 | none | 0x05 | Repeats the subcommand of the request. | measured |
| pwm-servo-read-position-reply | pulse_width | uint16 | us | 500 to 2500 (inferred) | The pulse width that is set. | measured |
| pwm-servo-set-offset | sub_command | uint8 | none | 0x07 | Selects this command. | Hiwonder's code |
| pwm-servo-set-offset | servo_id | uint8 | none | 1 to 4 | Which output. | Hiwonder's code |
| pwm-servo-set-offset | offset | int8 | us | -100 to 100 | Correction added to the pulse width. | inferred |
| pwm-servo-set-position | sub_command | uint8 | none | 0x01 | Selects this command. | Hiwonder's code |
| pwm-servo-set-position | duration | uint16 | ms | 0 to 65535 | Time for the movement. | Hiwonder's code |
| pwm-servo-set-position | servo_count | uint8 | servos | does not apply | How many groups follow. | Hiwonder's code |
| pwm-servo-set-position | servo_id | uint8 | none | 1 to 4 | Which output. | Hiwonder's code |
| pwm-servo-set-position | pulse_width | uint16 | us | 500 to 2500 (0 to 180 degrees) (inferred) | Pulse width that sets the angle. | Hiwonder's code |
| pwm-servo-single-position | sub_command | uint8 | none | 0x03 | Selects this command. | inferred |
| pwm-servo-single-position | duration | uint16 | ms | does not apply | Time for the movement. | inferred |
| pwm-servo-single-position | servo_id | uint8 | none | does not apply | Which output. | inferred |
| pwm-servo-single-position | pulse_width | uint16 | us | 500 to 2500 (0 to 180 degrees) | Pulse width that sets the angle. | inferred |
| set-buzzer | freq | uint16 | Hz | 10 to 20000; below 10 is silent, above 20000 counts as 20000 (Hiwonder's firmware file) | Pitch. | Hiwonder's code |
| set-buzzer | on_time | uint16 | ms | 0 to 65535 | How long each tone lasts; by the published firmware file 0 is silence. | Hiwonder's code |
| set-buzzer | off_time | uint16 | ms | 0 to 65535 | Pause after each tone; by the published firmware file 0 makes one tone without end. | Hiwonder's code |
| set-buzzer | repeat | uint16 | tones | 0 to 65535 | Number of tones; by the published firmware file 0 goes on until the next buzzer command. | Hiwonder's code |
| set-led | led_id | uint8 | none | 1 (Hiwonder's firmware file) | Which light. The board has three; the published firmware file acts only on 1. | Hiwonder's code |
| set-led | on_time | uint16 | ms | 0 to 65535 | How long the light is on in each round; by the published firmware file 0 turns it off. | Hiwonder's code |
| set-led | off_time | uint16 | ms | 0 to 65535 | How long it is off in each round; by the published firmware file 0 leaves it on without end. | Hiwonder's code |
| set-led | repeat | uint16 | rounds | 0 to 65535 | Number of rounds; by the published firmware file 0 goes on until the next light command. | Hiwonder's code |
| set-motor-speed | sub_command | uint8 | none | 0x01 | Selects this command. | Hiwonder's code |
| set-motor-speed | motor_count | uint8 | motors | does not apply | How many groups follow. | Hiwonder's code |
| set-motor-speed | motor_id | uint8 | none | motor number less 1 | Which motor. | Hiwonder's code |
| set-motor-speed | speed | float32 | revolutions per second | does not apply | Speed; negative turns backward. | Hiwonder's code |
| set-oled-text | line | uint8 | none | 1 or 2; others are ignored (Hiwonder's firmware file) | Which line. | Hiwonder's code |
| set-oled-text | text_length | uint8 | characters | 0 to 23 (Hiwonder's firmware file) | Number of characters that follow; by the published firmware file 0 empties the line. | Hiwonder's code |
| set-oled-text | text | ASCII text | none | plain ASCII | The text, without an end mark. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields of every packet: place and size (157 rows)</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=packet,order,offset_bytes,field,size_bytes,known_by where=protocol:control-board sort=packet notes=no -->
| Packet | Order | Offset (bytes) | Field | Size (bytes) | Known by |
|---|---|---|---|---|---|
| bus-servo-enable-torque-false | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-enable-torque-false | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-enable-torque-true | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-enable-torque-true | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-read-angle-limit | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-angle-limit | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-angle-limit-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-angle-limit-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-angle-limit-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-angle-limit-reply | 4 | 3 | position_low | 2 | measured |
| bus-servo-read-angle-limit-reply | 5 | 5 | position_high | 2 | measured |
| bus-servo-read-id | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-id | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-id-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-id-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-id-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-id-reply | 4 | 3 | present_id | 1 | measured |
| bus-servo-read-offset | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-offset | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-offset-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-offset-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-offset-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-offset-reply | 4 | 3 | offset | 1 | measured |
| bus-servo-read-position | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-position | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-position-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-position-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-position-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-position-reply | 4 | 3 | position | 2 | measured |
| bus-servo-read-temp | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-temp | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-temp-limit | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-temp-limit | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-temp-limit-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-temp-limit-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-temp-limit-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-temp-limit-reply | 4 | 3 | temperature_limit | 1 | measured |
| bus-servo-read-temp-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-temp-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-temp-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-temp-reply | 4 | 3 | temperature | 1 | measured |
| bus-servo-read-torque-state | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-torque-state | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-torque-state-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-torque-state-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-torque-state-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-torque-state-reply | 4 | 3 | torque_state | 1 | measured |
| bus-servo-read-vin | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-vin | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-vin-limit | 1 | 0 | sub_command | 1 | measured |
| bus-servo-read-vin-limit | 2 | 1 | servo_id | 1 | measured |
| bus-servo-read-vin-limit-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-vin-limit-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-vin-limit-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-vin-limit-reply | 4 | 3 | voltage_low | 2 | measured |
| bus-servo-read-vin-limit-reply | 5 | 5 | voltage_high | 2 | measured |
| bus-servo-read-vin-reply | 1 | 0 | servo_id | 1 | measured |
| bus-servo-read-vin-reply | 2 | 1 | sub_command | 1 | measured |
| bus-servo-read-vin-reply | 3 | 2 | status | 1 | measured |
| bus-servo-read-vin-reply | 4 | 3 | voltage | 2 | measured |
| bus-servo-save-offset | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-save-offset | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-angle-limit | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-set-angle-limit | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-angle-limit | 3 | 2 | position_low | 2 | Hiwonder's code |
| bus-servo-set-angle-limit | 4 | 4 | position_high | 2 | Hiwonder's code |
| bus-servo-set-id | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-set-id | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-id | 3 | 2 | new_id | 1 | Hiwonder's code |
| bus-servo-set-offset | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-set-offset | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-offset | 3 | 2 | offset | 1 | Hiwonder's code |
| bus-servo-set-position | 1 | 0 | sub_command | 1 | measured |
| bus-servo-set-position | 2 | 1 | duration | 2 | measured |
| bus-servo-set-position | 3 | 3 | servo_count | 1 | inferred |
| bus-servo-set-position | 4 | 4 + 3 x n, n from 0 | servo_id | 1 for each servo | measured |
| bus-servo-set-position | 5 | 5 + 3 x n, n from 0 | position | 2 for each servo | measured |
| bus-servo-set-temp-limit | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-set-temp-limit | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-temp-limit | 3 | 2 | temperature_limit | 1 | Hiwonder's code |
| bus-servo-set-vin-limit | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-set-vin-limit | 2 | 1 | servo_id | 1 | Hiwonder's code |
| bus-servo-set-vin-limit | 3 | 2 | voltage_low | 2 | Hiwonder's code |
| bus-servo-set-vin-limit | 4 | 4 | voltage_high | 2 | Hiwonder's code |
| bus-servo-stop | 1 | 0 | sub_command | 1 | Hiwonder's code |
| bus-servo-stop | 2 | 1 | servo_count | 1 | Hiwonder's code |
| bus-servo-stop | 3 | 2 + n, n from 0 | servo_id | 1 for each servo | Hiwonder's code |
| frame | 1 | 0 | start | 2 | measured |
| frame | 2 | 2 | function | 1 | measured |
| frame | 3 | 3 | length | 1 | measured |
| frame | 4 | 4 | payload | the number in length | measured |
| frame | 5 | 4 + length | crc | 1 | measured |
| motor-multi-stop | 1 | 0 | sub_command | 1 | inferred |
| motor-multi-stop | 2 | 1 | motor_mask | 1 | inferred |
| motor-single-speed | 1 | 0 | sub_command | 1 | inferred |
| motor-single-speed | 2 | 1 | motor_id | 1 | inferred |
| motor-single-speed | 3 | 2 | speed | 4 | inferred |
| motor-single-stop | 1 | 0 | sub_command | 1 | inferred |
| motor-single-stop | 2 | 1 | motor_id | 1 | inferred |
| packet-report-gamepad | 1 | 0 | buttons | 2 | Hiwonder's code |
| packet-report-gamepad | 2 | 2 | hat | 1 | inferred |
| packet-report-gamepad | 3 | 3 | lx | 1 | inferred |
| packet-report-gamepad | 4 | 4 | ly | 1 | inferred |
| packet-report-gamepad | 5 | 5 | rx | 1 | inferred |
| packet-report-gamepad | 6 | 6 | ry | 1 | inferred |
| packet-report-imu | 1 | 0 | accel_x | 4 | measured |
| packet-report-imu | 2 | 4 | accel_y | 4 | measured |
| packet-report-imu | 3 | 8 | accel_z | 4 | measured |
| packet-report-imu | 4 | 12 | gyro_x | 4 | measured |
| packet-report-imu | 5 | 16 | gyro_y | 4 | measured |
| packet-report-imu | 6 | 20 | gyro_z | 4 | measured |
| packet-report-key | 1 | 0 | key_id | 1 | Hiwonder's code |
| packet-report-key | 2 | 1 | event | 1 | Hiwonder's code |
| packet-report-sbus | 1 | 0 | channels | 2 for each of 16 channels | Hiwonder's code |
| packet-report-sbus | 2 | 32 | channel_17 | 1 | Hiwonder's code |
| packet-report-sbus | 3 | 33 | channel_18 | 1 | Hiwonder's code |
| packet-report-sbus | 4 | 34 | signal_loss | 1 | Hiwonder's code |
| packet-report-sbus | 5 | 35 | fail_safe | 1 | Hiwonder's code |
| packet-report-sys | 1 | 0 | sub_command | 1 | measured |
| packet-report-sys | 2 | 1 | voltage | 2 | measured |
| pwm-servo-read-offset | 1 | 0 | sub_command | 1 | measured |
| pwm-servo-read-offset | 2 | 1 | servo_id | 1 | measured |
| pwm-servo-read-offset-reply | 1 | 0 | servo_id | 1 | measured |
| pwm-servo-read-offset-reply | 2 | 1 | sub_command | 1 | measured |
| pwm-servo-read-offset-reply | 3 | 2 | offset | 1 | measured |
| pwm-servo-read-position | 1 | 0 | sub_command | 1 | measured |
| pwm-servo-read-position | 2 | 1 | servo_id | 1 | measured |
| pwm-servo-read-position-reply | 1 | 0 | servo_id | 1 | measured |
| pwm-servo-read-position-reply | 2 | 1 | sub_command | 1 | measured |
| pwm-servo-read-position-reply | 3 | 2 | pulse_width | 2 | measured |
| pwm-servo-set-offset | 1 | 0 | sub_command | 1 | Hiwonder's code |
| pwm-servo-set-offset | 2 | 1 | servo_id | 1 | Hiwonder's code |
| pwm-servo-set-offset | 3 | 2 | offset | 1 | inferred |
| pwm-servo-set-position | 1 | 0 | sub_command | 1 | Hiwonder's code |
| pwm-servo-set-position | 2 | 1 | duration | 2 | Hiwonder's code |
| pwm-servo-set-position | 3 | 3 | servo_count | 1 | Hiwonder's code |
| pwm-servo-set-position | 4 | 4 + 3 x n, n from 0 | servo_id | 1 for each servo | Hiwonder's code |
| pwm-servo-set-position | 5 | 5 + 3 x n, n from 0 | pulse_width | 2 for each servo | Hiwonder's code |
| pwm-servo-single-position | 1 | 0 | sub_command | 1 | inferred |
| pwm-servo-single-position | 2 | 1 | duration | 2 | inferred |
| pwm-servo-single-position | 3 | 3 | servo_id | 1 | inferred |
| pwm-servo-single-position | 4 | 4 | pulse_width | 2 | inferred |
| set-buzzer | 1 | 0 | freq | 2 | Hiwonder's code |
| set-buzzer | 2 | 2 | on_time | 2 | Hiwonder's code |
| set-buzzer | 3 | 4 | off_time | 2 | Hiwonder's code |
| set-buzzer | 4 | 6 | repeat | 2 | Hiwonder's code |
| set-led | 1 | 0 | led_id | 1 | Hiwonder's code |
| set-led | 2 | 1 | on_time | 2 | Hiwonder's code |
| set-led | 3 | 3 | off_time | 2 | Hiwonder's code |
| set-led | 4 | 5 | repeat | 2 | Hiwonder's code |
| set-motor-speed | 1 | 0 | sub_command | 1 | Hiwonder's code |
| set-motor-speed | 2 | 1 | motor_count | 1 | Hiwonder's code |
| set-motor-speed | 3 | 2 + 5 x n, n from 0 | motor_id | 1 for each motor | Hiwonder's code |
| set-motor-speed | 4 | 3 + 5 x n, n from 0 | speed | 4 for each motor | Hiwonder's code |
| set-oled-text | 1 | 0 | line | 1 | Hiwonder's code |
| set-oled-text | 2 | 1 | text_length | 1 | Hiwonder's code |
| set-oled-text | 3 | 2 | text | the number in text_length | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Not used on this robot: motors (0x03) and pulse-width servos (0x04)

The library has functions for wheel motors and for hobby servos, which are steered by pulse width, because it fits the maker's sister board. The schematic of this control board shows no circuit for either. The robot's driver still sends one packet of each at its start (offset
of servo 1 to 0, four motors to speed 0), and nothing is known to come of it.

Do not call `pwm_servo_read_position` or `pwm_servo_read_offset` in a program that must go on. The library waits for the answer without a time limit, and the published firmware file never answers. The examined board did answer.

How this is known: [Hiwonder's schematic](../overview/references.md#maker-schematic) sheets 1 and 2; Hiwonder's code and firmware file; the answers measured on 2026-12-28.

**Next:** [control board reports](control-board-reports.md), for the packets that the board sends by itself, or [board driver library](../rebuild/board-driver-library.md), to write a driver of your own.

## Open questions

The gaps do not hinder a program that reads servos and sends moves at the pace of the robot's own programs. They matter if you want to send faster, or if you rely on what the firmware file says, because nobody has read which version is in the board.

The layout of every packet is complete. Tests of light, buzzer and display stand on [their page](using-display-and-controls.md#open-questions), those of the holding force on [servo control](servo-control.md#open-questions),
and the reading of the board's program on [control board firmware](../software/control-board-firmware.md#open-questions).

<!-- BEGIN GENERATED unknowns files=data/api/control-board-commands.yaml -->
**Read it from the robot while it is switched on** (1)

- `data/api/control-board-commands.yaml` pwm-servo-set-offset, stored when off: the outputs have no use on this robot
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Link settings:** measure the signal level at the control board's end of the line, for the record of the serial line.
- TODO(robot-on): **Timing:** with the robot on a stand and its programs stopped, measure the time from request to reply when reading the position of one servo directly after three moves of all 24 servos to the positions they already hold; behind one such move it was 26 ms. The [board driver library](../rebuild/board-driver-library.md#a-servo-read-that-cannot-hang) takes its time limit from this.
- TODO(robot-on): **Timing:** with the robot on a stand and its programs stopped, measure the shortest interval between position commands that the board carries out without losing any. Use the empty gripper alone, servo 24, in steps of 5 counts between 480 and 520, fingers out of it, and count the packets on the servo bus.
- TODO(robot-on): **Behavior on errors:** with the robot on a stand, stop the program that holds the port and enter what the board and the servos do from then on.
- TODO(saved-files): **Link settings:** add the author's tested reader under `examples/`, and show here how to stop the maker's programs, open the port, read one report and close it again.
- TODO(ask-maker): **Which commands do something on this robot:** ask which firmware version the robots are delivered with, how a program can tell, whether its source is available, and whether the published file fits the robot's own library.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>47 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function buf_write
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_vin
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_temp
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_torque_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_angle_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_vin_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_imu and get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_motor_speed
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_stop
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_save_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_oled_text
  - src/bringup/bringup/startup_check.py, function main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController, function __init__
  - src/driver/controller/controller/oled_show.py, function main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class PacketReportKeyEvents
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_imu_data, which converts from degrees
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board, buttons_map

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>7 places cited</summary>

  - sheets 1 and 2
  - sheet 1, serial download circuit and buttons
  - sheet 1, U12, pins 5 and 6 joined by R3
  - sheet 1, buttons BOOT and RST
  - sheet 2, servo sockets
  - sheet 1, LED1
  - sheet 2, servo sockets P1 to P10 and the lack of any other actuator socket

  </details>

- [Pull request 2 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/2) ([details](../overview/references.md#maker-code-pull-request-2))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>51 places cited</summary>

  - address 0x0801152C, the receiving code, and 0x08011B10, the code that builds a packet
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x0801152C (the receiving task)
  - address 0x0801146C, light 1 only, and 0x0800FB80, the pin PD9
  - address 0x0800F3AC, the click, and 0x0800F16E, the battery alarm
  - address 0x080118F2
  - address 0x08011904
  - address 0x080114B0
  - address 0x0800F0D4
  - address 0x0801149E, the loads of the three times
  - address 0x080112A8
  - address 0x080113C0, the list of functions with a handler
  - address 0x080117DE to 0x080117F8, the loads of count, servo ID, position and time
  - address 0x08011808
  - address 0x08011838
  - address 0x08011876
  - address 0x080118B4
  - address 0x08011916
  - address 0x0801194E
  - address 0x08011960
  - address 0x08011998
  - address 0x080119AA
  - address 0x080119E8
  - address 0x080119F8
  - address 0x08011A0C
  - address 0x08011A44
  - address 0x08011A58
  - address 0x08011A90
  - address 0x08011AA2
  - address 0x0800F38C
  - address 0x0800FB40
  - address 0x0800A944
  - address 0x0800AED6 to 0x0800AEFA
  - address 0x0801371E
  - address 0x08000000, the whole file: no code that unlocks the chip's own flash memory for writing
  - address 0x08011478
  - address 0x0800FBA4, what 0 does in each of the three
  - address 0x0800F6C0
  - address 0x0800F7E4, what 0 does in each of the three
  - address 0x080114CC
  - address 0x080114DA and 0x080114F8, two lines of 24 bytes each, an end mark included
  - address 0x08013E6A
  - address 0x08013D34
  - address 0x08013F08
  - address 0x08013EBC
  - address 0x080138E0 to 0x08013BCC, the servo reads
  - address 0x08013A1E
  - address 0x0800F098, the smoothing
  - address 0x0800F694 to 0x0800F6B0

  </details>

- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))

  <details>
  <summary>14 places cited</summary>

  - section 4
  - section 4, command 17
  - section 4, command 20
  - section 4, command 22
  - section 4, command 24
  - section 4, command 31
  - section 4, command 13
  - section 4, command 18
  - section 4, command 1
  - section 3
  - section 4, answer 10
  - section 4, answer 12
  - section 4, answer 4
  - section 4, answer 5

  </details>

- [Sister board: firmware and protocol](https://wiki.hiwonder.com/projects/ROS-Robot-Control-Board/en/latest/docs/3_RosRobot_Controller_Program_Analysis.html) ([details](../overview/references.md#maker-rrc-program-analysis)): section 3.14
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol))

  <details>
  <summary>38 places cited</summary>

  - pages 30 and 31
  - pages 14, 15 and 31
  - page 13
  - page 13 and 14
  - page 14
  - page 16
  - page 16 and 17
  - page 18
  - page 19
  - page 20
  - page 12
  - page 17 and 18
  - page 18 and 19
  - page 19 and 20
  - pages 14, 15 (sister board: 0x0B unload, 0x0C load)
  - page 2
  - page 4
  - page 5
  - page 6
  - page 7
  - page 8 and 9
  - page 9
  - page 11
  - page 14 and 15
  - page 15
  - page 17
  - page 26
  - page 27 and 28
  - page 28
  - page 7 and 8
  - page 29
  - page 21
  - page 22
  - page 23
  - page 23 and 24
  - page 24
  - page 24 and 25
  - page 25 and 26

  </details>

- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Sister board v1.2: firmware source](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar) ([details](../overview/references.md#maker-rrc-v1-2-firmware-source)): file Hiwonder/System/packet_handle.c, where the same structures are declared without gaps
- [ROSPug code](https://github.com/Hiwonder/ROSpug) ([details](../overview/references.md#maker-rospug-source))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([details](../overview/references.md#wch-ch9102-data-sheet)): page 4
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [Community description of the board protocol](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware/blob/main/docs/PROTOCOL.md) ([details](../overview/references.md#jravenelco-rrc-host-protocol))
- [Control board driver in C++](https://github.com/hinoonyaso/AI_secretary_robot/tree/main/src/control/ros_robot_controller_cpp) ([details](../overview/references.md#hinoonyaso-ros-robot-controller-source))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
