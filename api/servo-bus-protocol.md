<!--
title: Servo bus protocol
description: "The packets between the control board and the serial bus servos -- link settings, packet layout, checksum with code, every servo command with its reply, fault codes, and which commands the control board passes on."
part: api
status: draft
order: 13
group: Serial protocols and network
-->
# Servo bus protocol

The servo bus protocol carries every order from the [control board](../hardware/control-board.md) to the robot's 24 [servos](../hardware/servos.md),
and brings their answers back. Each servo is a motor with electronics of its own and drives one joint. All of them hang on one shared wire, the servo bus, so each
packet of bytes names the servo that it is meant for. Most programs never see these packets, because the control board writes them; to move
joints from a program, use [servo control](servo-control.md). You need the bytes to work with a servo without the control board, or to know what a
servo can do. Remember one consequence: a servo confirms no order, so you learn where it stands only by asking.

This page rests on the maker's document [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol), which does not say for which servo models it holds, and, for the control board's part, on the
[firmware file](../overview/references.md#maker-control-board-firmware) that the maker publishes, the program for the board's own processor. On the examined robot only the move command, the command that releases a servo or makes it hold (inferred), and nine read commands were used, always through the control board, and no packet was captured from the wire.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows one whole packet, `55 55 01 05 1C F4 01 E8`, with which servo 1 answers that it is at position 500. Note that the checksum covers the five bytes from the ID to the last parameter, but not the two header bytes.

![One packet of the servo bus, byte by byte: header, ID, length, command, parameters and checksum, with a bracket over the bytes that the checksum covers](../images/servo-bus-protocol/packet-bytes.svg)

## How a servo is asked and answers

Follow the question that led to this answer. The control board wants to know where servo 1 stands. It switches the wire to sending and writes six bytes, here in hexadecimal: `55 55 01 03 1C DF`.
The two bytes `55 55` mark the beginning of a packet. The `01` is the ID, the number by which a servo knows that it is meant. The `03` is the length, which counts the bytes from itself to the end.

The `1C` is the command: "read your position". This question needs no further values, so the checksum `DF` follows directly. It is worked out from the bytes before it, so the receiver can recognize a damaged packet.

All 24 servos hear the question, but only the one with ID 1 answers. Its answer comes on the same wire. The control board must therefore switch from sending to listening as soon as its last bit has left.

The answer begins like the question and repeats its command, `1C`. Now the length is `05`, because two more bytes follow: the parameters `F4 01`. A number of two bytes is sent lowest byte first, so this is
0x01F4, or 500. Positions are counted from 0 to 1000, and one count is 0.24 degrees, so servo 1 stands in the middle of its range. The board checks the checksum and hands the 500 to the computer.

This has four consequences:

- **Only one side may send at a time.** There is one wire for both directions, so two senders spoil each other's bytes.
- **Nobody speaks unasked.** The control board asks and the servos answer. A servo that is hot or blocked does not report it.
- **An order gets no answer.** Only a read command does, so read the position if you must know whether a joint arrived.
- **Every ID may exist only once.** Two servos with the same ID both obey, and they answer at the same time (inferred).

How this is known: Hiwonder's document sections 2 to 4 for the packets; the switching from Hiwonder's firmware file, told step by step on
[control board firmware design](../rebuild/control-board-firmware-design.md#the-servo-bus). The bytes, also those in the drawing, are worked out and not captured on the robot.

## Link settings

To join in this exchange, a sender must use the same speed and signal level as the servos. On the robot the sender is the control board, or more exactly its microcontroller U1 (STM32F407VET6), a small processor. The table gives the settings with which it runs the bus:

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,speed_bps,settings,voltage_mv,controller_port where=page:api/servo-bus-protocol.md -->
| Bus | Speed (bit/s) | Settings | Signal level (mV) | Port of that chip |
|---|---|---|---|---|
| servo bus | 115200 (Hiwonder's firmware file) | 8 data bits, no parity, 1 stop bit; one wire, one direction at a time (Hiwonder's firmware file) | 3300 (inferred) | USART6 |

- **servo bus:** One wire reaches all ten servo sockets. The chip U2 connects it to the microcontroller: PE7 high lets the board send, PE8 high lets it listen (firmware file, addresses 0x0801400C and 0x0800A268). The enable levels are the opposite of those of the maker's general-purpose control board, so firmware written for that board does not drive this bus correctly.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The setting to remember is "one wire". A normal serial port has two, one for each direction, so it needs a small circuit before it can talk to a servo.
That circuit is on [servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md#talking-to-a-servo-without-the-control-board).

The pins of a servo socket and the board's own circuit are on [control board](../hardware/control-board.md#servo-bus-circuit); the supply range of each servo model is on [servos](../hardware/servos.md#more-about-each-model).

How this is known: the bus from Hiwonder's schematic, other sources beside their values; that the two directions take turns also from [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 2.

## Packet layout

Over this link go packets of one form, whether they hold an order, a question or an answer. The table gives their fields in the order in which the bytes are sent.

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=offset_bytes,field,size_bytes,allowed,meaning where=protocol:servo-bus,packet:frame sort=order -->
| Offset (bytes) | Field | Size (bytes) | Values | Meaning |
|---|---|---|---|---|
| 0 | header | 2 | 0x55 0x55 | Marks the beginning of a packet. |
| 2 | id | 1 | 0 to 253; 254 (0xFE) addresses every servo | Which servo the packet is for, or which one answers. |
| 3 | length | 1 | 3 to 7 in the published commands | Number of parameter bytes plus 3; the whole packet is 3 bytes longer than this number. |
| 4 | command | 1 | 1 to 36 | The command number; an answer repeats the number of the request. |
| 5 | parameters | length - 3 | does not apply | The values of the command; none for a read command. |
| length + 2 | checksum | 1 | does not apply | The sum of all bytes from id to the last parameter, cut to its lowest byte, with every bit inverted. |
<!-- END GENERATED -->

Two fields need care when you write a program. The length is not the length of the packet: it counts itself, the command number, the parameters and the checksum, but not the three bytes before it. And the ID 254 belongs to no servo, because it addresses all of them at once.
Which commands may go there is told [below](#what-a-servo-can-be-told-and-asked).

How this is known: Hiwonder's document, [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) sections 3 and 4.

### Checksum

The last field, the checksum, is worked out from the others. Add up all bytes from the ID to the last parameter, keep the lowest byte of the sum, and invert every bit of it. This function builds a whole packet:

```python
def packet(servo_id, command, parameters=b""):
    body = bytes([servo_id, len(parameters) + 3, command]) + parameters
    return b"\x55\x55" + body + bytes([~sum(body) & 0xFF])

# Ask servo 1 for its position (command 0x1C). This only reads.
assert packet(1, 0x1C) == bytes.fromhex("55 55 01 03 1C DF")
```

By hand, the checksum of that packet is 0x01 + 0x03 + 0x1C = 0x20, and with every bit inverted 0xDF.

To check a function of your own, compare its output with these packets, which the code above gives. Do not send them for that, because the second one moves a joint:

| Packet | Meaning |
|---|---|
| `55 55 01 05 1C F4 01 E8` | servo 1 answers command 0x1C: position 500 |
| `55 55 01 07 01 F4 01 E8 03 16` | servo 1: go to 500 in 1000 ms. **It moves at once** |
| `55 55 01 03 0C EF` | servo 1: stop where you are |
| `55 55 FE 03 0E F0` | tell me your ID; only with a single servo on the bus |

How this is known: Hiwonder's document, [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 3. The code follows it. It has not been compared with a packet captured on the robot.

## What a servo can be told and asked

With the packet understood, what remains is the choice of command. There are 28, and they follow a pattern: most things that can be set can also be read, and the read command has the next higher number.
The numbers beginning with 0x are hexadecimal. The maker's document counts in decimal, so its command 28 is 0x1C here. To find a command, look for what it concerns:

| What it concerns | Tell the servo | Ask the servo |
|---|---|---|
| Move to a position in a given time, at once | 0x01 | 0x02 |
| Prepare such a move, then start it | 0x07, then 0x0B | 0x08 |
| Stop where it is | 0x0C | none |
| Present position | none | 0x1C |
| Holding force | 0x1F | 0x20 |
| ID | 0x0D | 0x0E |
| Offset, a correction of the zero point | 0x11 to try, 0x12 to store | 0x13 |
| Position limits | 0x14 | 0x15 |
| Limits of the supply voltage | 0x16 | 0x17 |
| Present supply voltage | none | 0x1B |
| Temperature limit | 0x18 | 0x19 |
| Present temperature | none | 0x1A |
| Turning like a motor, without end | 0x1D | 0x1E |
| The servo's light | 0x21 | 0x22 |
| Faults that make the light flash | 0x23 | 0x24 |

The right column is the safe one, because a question neither moves a servo nor changes it. Names, parameters and replies of all commands are in the [reference](#every-command-with-its-parameters-and-reply).

The drawing shows the three ways in which these commands are used. Note that a prepared move lets two servos start together, although their packets went out one after the other.

```mermaid
sequenceDiagram
  participant P as Sender on the bus
  participant A as Servo 1
  participant B as Servo 2
  Note over P,B: Tell: no answer
  P->>A: 0x01, position and time
  Note over A: starts at once
  Note over P,B: Ask: one answer
  P->>A: 0x1C
  A-->>P: 0x1C, position
  Note over P,B: Prepare, then start together
  P->>A: 0x07, position and time
  P->>B: 0x07, position and time
  P->>B: 0x0B to ID 254, every servo
  Note over A,B: both start now
```

Every command that tells something can go to all servos at once, with ID 254. Of the questions, a servo answers only the one for its ID (0x0E) when it is sent there. Ask it only with a single servo on the bus, because several would answer at the same time and spoil each other's reply.

A position that you read is a signed number. It can be negative or above 1000, because the stored position limits do not bound where the shaft really stands. A supply voltage comes in millivolts and a temperature in whole degrees C.

How this is known: Hiwonder's document section 4. Measured on 2026-12-28, through the control board: all 24 servos of the examined robot answered the reads 0x0E, 0x13, 0x15, 0x17, 0x19, 0x1A, 0x1B, 0x1C and 0x20. On 2026-12-30, also through the control board, its servos [followed position commands](../evidence/2026-12-30-servos-following-in-the-air/README.md) and [were released and made to hold](../evidence/2026-12-30-servo-holding/README.md). By the published firmware file the board sends 0x01 and 0x1F for these (inferred: no packet of the bus itself was captured). The other commands have not been tried on the robot.

## Commands that move a joint or let it go limp

Eight of the commands that tell something can move the robot or drop it. Support the body and the arm before you try one of them, because a joint may move or go limp at once. The most direct is 0x1F: with the value 0 the servo gives up its holding force, and with 1 it holds.
The table says what each can do, and whether switching off would undo it. The gait that it mentions is the pattern in which the legs step.

<!-- BEGIN GENERATED table file=data/api/servo-bus-commands.yaml columns=name,command_number,risk,stored_when_off where=moves_robot:yes notes=no -->
| Command | Number | Risk | Kept when power is off |
|---|---|---|---|
| SERVO_MOVE_TIME_WRITE | 0x01 | The joint moves at once, however far it is. A new command cuts the running movement short. | does not apply |
| SERVO_MOVE_START | 0x0B | Every servo with a waiting movement starts if it is sent to all. | does not apply |
| SERVO_ANGLE_OFFSET_ADJUST | 0x11 | The joint moves at once. Read and note the old offset first. | no |
| SERVO_ANGLE_LIMIT_WRITE | 0x14 | Wrong limits stop a joint short of where the gait needs it; note the old ones first. A position command beyond the limits takes the servo to the nearer limit and no further (the HX-35H's manual; measured on servos 21 to 24 of the examined robot). | yes |
| SERVO_VIN_LIMIT_WRITE | 0x16 | A servo whose supply is outside the limits goes limp, so a lower limit above the battery voltage drops the robot. An upper limit below it does the same: a full battery gives about 12600 mV, more than the 12000 that the document allows as the highest value. | yes |
| SERVO_TEMP_MAX_LIMIT_WRITE | 0x18 | A limit below the present temperature makes the servo limp at once; a high one lets it overheat. | yes |
| SERVO_OR_MOTOR_MODE_WRITE | 0x1D | A joint of the robot has end stops; turning without end would drive it against them. | no |
| SERVO_LOAD_OR_UNLOAD_WRITE | 0x1F | With 0 the joint goes limp and the robot can fall. Undo with 1. A position command also makes a released servo hold again. | no (inferred) |
<!-- END GENERATED -->

Take most care with the two limits that can make a servo limp, voltage (0x16) and temperature (0x18). A wrong value drops the robot, and the servo keeps that value after switching off. For the position limits, the document does not say what a servo does that already stands outside new ones, so
treat 0x14 as able to move the joint (inferred).

The documents leave gaps about motor mode (0x1D), in which a servo turns without end. They give no unit of the speed and do not say whether position limits hold. The manuals of the HX-35H and the HTS-20H say that a positive speed turns the shaft counterclockwise.
The manual of the maker's debugging board says the opposite for its slider from -50 to 50, which belongs to other servos. So try a small number first, on a servo that is off the robot.

What makes a servo let go, and what brings it back, is told as a whole on [servos](../hardware/servos.md#what-makes-a-servo-let-go).

How this is known: Hiwonder's document section 4; other sources stand in the rows and beside the statements about motor mode. Of these eight, only 0x01 and 0x1F were used on the examined robot, both through the control board. That the board sends 0x1F to [release a servo and to make it hold](../evidence/2026-12-30-servo-holding/README.md) is known from its published firmware file and not from the wire (inferred).

## Commands that change what a servo stores

Some commands outlast switching off, because a servo keeps certain settings without power. These are the ID (0x0D), the saved offset (0x12), the limits of position, voltage and temperature (0x14, 0x16, 0x18) and the state of its light (0x21). A wrong value therefore stays until you write the right one, so read and note
the old value first. The offset that you only try (0x11) and the motor mode (0x1D) are gone after switching off.

A wrong ID is hard to repair when it reaches several servos, because servos with equal IDs cannot be told apart again without unplugging them:

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

So connect only the servo that is to be changed. The steps are on [replace a servo](../hardware/servos.md#replace-a-servo).

For the voltage limits, do not go by the document alone. It allows 4500 to 12000 mV when writing, and speaks of 6500 to 10000 or 12000 mV when reading. But a full battery gives about 12600 mV, so an upper limit of 12000 would make the servos let go.
The servos of the examined robot hold 4500 to 14000 mV, and the maker's `servo_tool` and the control board accept this range for both limits. So let a library of your own do the same, and refuse anything outside it.

After a command that stores something, the maker's programs wait 20 to 30 ms before the next one. No document states how long storing takes, so [servo set-up](../rebuild/servo-setup.md#set-up-one-servo) advises to wait at least 30 ms.

How this is known: Hiwonder's document, [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4; the voltage limits of the examined robot measured on 2026-12-28. None of these commands was tried there. On
[another ROSpider](../overview/references.md#rospider-2nd-servo-map) two were sent through the control board and did what the document says: the ID write (0x0D) to a new HX-35H, and the write of position limits (0x14) to an HX-12H. The waiting times are from the maker's code.

## What the control board passes on

Not every command of this page can be sent from the robot's computer, because a program there does not reach the bus itself. It sends packets of [another protocol](control-board-serial-protocol.md) to the control board, and the board turns them into the servo commands of this page. It can send only 0x01, 0x0C to 0x0E, 0x11 to 0x1C, 0x1F and 0x20,
and the maker's library offers no more either.

The other commands need [an adapter](../rebuild/servo-behavior-and-adapter.md#talking-to-a-servo-without-the-control-board) and a servo taken off the robot's bus. The table shows what you miss without one:

| Command | What cannot be done through the control board |
|---|---|
| 0x02 | read back the last move command |
| 0x07, 0x08, 0x0B | prepare moves and start several servos at the same moment |
| 0x1D, 0x1E | run the servo as a motor, and read that mode |
| 0x21, 0x22 | switch the servo's light, and read it |
| 0x23, 0x24 | choose which faults make the light flash, and read the choice |

For the walking robot the second row matters: its servos cannot start together, because the board sends one move after another.

The library's name for each command that does pass is in a [folded table](#board-command-and-tests-of-every-command); the numbers that the computer sends for them are on
[control board firmware design](../rebuild/control-board-firmware-design.md#the-servo-bus). One name misleads. Called with true, `bus_servo_enable_torque` makes the board send 0x1F with 0, which releases the servo. Called with false, it makes the board send 1, which holds:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

How this is known: Hiwonder's firmware file, the table of subcommands at address 0x0801175E.

### What the board does with a servo command

The board does more than pass bytes along: it changes some values, and it accepts some answers that it should not. You need to know this if you write a library for it.

A write goes out once, and nothing comes back. The board cuts some values to their range without telling: positions above 1000, the two voltage limits at 4500 and 14000 mV, and a temperature limit above 100. If two limits come in the wrong order, it turns them round.
ID, offset and time pass unchecked, so your program must check them.

A read gives exactly one reply, because the board waits 5 ms at most for the servo and does not ask twice. The reply holds these parts in this order:

1. The ID **of your question**. If you asked 254, it is 254, and the servo's own ID is the value at the end.
2. The subcommand of your question, which is the number that the computer sends for a servo command.
3. The status: 0 means that the servo answered, FF that it was silent.
4. The value. After FF its bytes mean nothing.

A status of 0 does not prove that the value is right. The board drops an answer with a wrong checksum and reports silence, but it does not compare the ID and the command number of an answer with what it asked. An answer with fewer bytes than expected counts too, and the missing ones become 0.
So read again if a value is out of its range.

How this is known: Hiwonder's firmware file (subcommands at address 0x08011748, reading the ID at 0x08011960, checking the answer at 0x08013BD0 to 0x08013CFE); the steps with all addresses are on
[control board firmware design](../rebuild/control-board-firmware-design.md#the-servo-bus). The examined board probably runs another version, but its replies to the nine reads had this form.

## Timing

Because all servos share one wire, the time that packets take on it limits how often you can move or ask them. The table gives the figures that decide it.

| Situation | Time |
|---|---|
| One move command, 10 bytes | 0.87 ms; the examined board needed 1.00 ms for each |
| Move commands for all 24 servos | about 24 ms; the bytes alone take 20.8 ms |
| A position read and its answer, 6 and 8 bytes | 1.2 ms and the servo's own delay; 2.1 ms in the middle, seen from the computer |
| The control board waits for an answer | at most 5 ms, counted from the start of its request to the last byte of the answer; a request takes 0.5 ms, so about 3.5 to 4.5 ms are left |
| The control board's pause between two commands | none by the firmware file: the next starts as soon as the last byte of the one before has left. The measured times leave about 0.13 ms (inferred) |

The second row matters most: a new target for all 24 servos keeps the board busy for about 24 ms, so you cannot send them all new targets more often than that. While the robot walks, a new target comes about every 22 ms, each with a time of 20 ms. That fits, because it goes to the 18 leg servos only and keeps the board busy for about 18 ms.

A new move command that arrives while a servo is still moving cuts the first move short. The document advises to let a movement end first, but the robot's own walking does not wait. It [relies on the cut](../rebuild/servo-behavior-and-adapter.md#moving-and-holding).

How long a servo itself takes to answer has not been measured on the wire. Through the control board of the examined robot one read took 2.1 ms in the middle and 4.49 ms at most, and one value of all 24 servos 53 ms. So the servo's own delay is about 0.9 ms or less in the middle case (inferred). A student team needed [2.7 ms on average](../overview/references.md#rospider-2nd-robot-measurements) for one position read through the control
board of its ROSpider, and 46 ms for 17 servos. How often the maker's programs ask again after a missing answer is on
[servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md#talking-to-a-servo-without-the-control-board).

How this is known: the times of bytes are worked out from 10 bits for each byte at 115200 bit/s (inferred). The times of the examined board were [measured](../evidence/2026-12-30-control-board-timing/README.md) on 2026-12-30 at the computer, by [another program than the maker's](../overview/as-examined.md#readings-under-another-system). The waiting time is from Hiwonder's firmware file, addresses 0x0801383A and 0x0801409C, and the missing pause from address 0x0800A25A. The 22 and 20 ms were measured on 2026-12-28. The cut move
is from Hiwonder's document, [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4.

## When something goes wrong

Since no servo reports a fault by itself, a program must look for trouble. Two faults matter most, because they drop a joint:

<!-- BEGIN GENERATED hazards id=hot-servo-lets-go form=short -->
- HAZARD: A servo that gets too hot, or whose supply leaves its limits, drops its holding force without a command. ([full text](../hardware/servos.md#what-makes-a-servo-let-go))
<!-- END GENERATED -->

Such a servo works again by itself once it has cooled below its limit or its supply is back inside. Meanwhile its light flashes, if the light is set to show that fault. Command 0x23 chooses the faults by the sum of these values, so 7 stands for all three:

| Value | Fault |
|---|---|
| 1 | too hot |
| 2 | supply voltage outside the limits |
| 4 | blocked while it tried to turn |

The light is a sign for people only, since the control board does not announce a servo that is hot, blocked or dead. A program notices it only by asking: the position stays off its target, the temperature rises, or no answer comes (inferred).

A target beyond the stored position limits is no fault to a servo. It goes to the nearer limit and stays there. Without further commands a servo keeps its last target. All rules of behavior in one list are on
[servo behavior and bus adapter](../rebuild/servo-behavior-and-adapter.md#how-a-servo-behaves).

Damaged packets are the other kind of trouble. What a servo does with a wrong checksum or an unknown command is not known. When a servo's answer arrives damaged, the control board reports "no answer" and leaves it to your program to ask again
([what the board accepts](#what-the-board-does-with-a-servo-command)). Count on it: on the examined robot [about one question in 4,700](control-board-serial-protocol.md#behavior-on-errors) to a healthy servo brought no value.

How this is known: the servo's faults from Hiwonder's document, [Servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4. The nearer limit is from the
[HX-35H manual](../overview/references.md#maker-hx-35h-user-manual) pages 18, 23 and 24. It was also seen on [another ROSpider](../overview/references.md#rospider-2nd-servo-map) and [measured](../evidence/2026-12-31-servo-limits/README.md) on servos 21 to 24 of the examined robot. The board's side is from Hiwonder's firmware file.

## Limits and known problems

The worst flaw of the maker's document is that it contradicts itself in two places. One is the voltage limits, told [above](#commands-that-change-what-a-servo-stores). The other is reading the offset, where the tables give the number 19 (0x13) and the description 9:

<!-- BEGIN GENERATED problems page=api/servo-bus-protocol.md -->
### The servo protocol document gives two numbers for reading the offset

- **Affects:** servo bus command that reads the offset
- **What you see:** The table of commands says 19, the description says 9.
- **What to do:** Use 19, the number that the control board's published firmware sends.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-servo-bus-protocol](../overview/references.md#maker-servo-bus-protocol) section 4, paragraph 11 (command 9) and the table of commands (command 19); [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x08013954 (command 19)
<!-- END GENERATED -->

The robot bears the 19 out: when the control board was asked for the offsets, for which its published firmware sends 19, all 24 servos of the examined robot answered.

## Reference

The complete tables follow, for looking up one command or one field. The first one stands open because it is needed most.

### Every command with its parameters and reply

To build a packet, take the number and the parameter bytes from the row of your command. "None" means that no byte follows, or that the servo does not answer. What each parameter means is in the next section.

<!-- BEGIN GENERATED table file=data/api/servo-bus-commands.yaml columns=name,command_number,purpose,payload,reply -->
| Command | Number | Purpose | Payload bytes | Reply |
|---|---|---|---|---|
| SERVO_MOVE_TIME_WRITE | 0x01 | Turns the servo to a position within a given time, starting at once. | position, time | none |
| SERVO_MOVE_TIME_READ | 0x02 | Reads the last target position and time that were sent. | none | 4 bytes: position, time |
| SERVO_MOVE_TIME_WAIT_WRITE | 0x07 | Gives the servo a position and a time that it keeps until the start command. | position, time | none |
| SERVO_MOVE_TIME_WAIT_READ | 0x08 | Reads the position and time that wait for the start command. | none | 4 bytes: position, time |
| SERVO_MOVE_START | 0x0B | Starts the movement given before with SERVO_MOVE_TIME_WAIT_WRITE. | none | none |
| SERVO_MOVE_STOP | 0x0C | Stops the servo where it is. | none | none |
| SERVO_ID_WRITE | 0x0D | Gives the servo another ID. | new_id | none |
| SERVO_ID_READ | 0x0E | Reads the ID. | none | 1 byte: id |
| SERVO_ANGLE_OFFSET_ADJUST | 0x11 | Shifts the zero point of the servo for trying; the servo turns by the difference at once. | offset | none |
| SERVO_ANGLE_OFFSET_WRITE | 0x12 | Stores the offset that is in use. | none | none |
| SERVO_ANGLE_OFFSET_READ | 0x13 | Reads the offset. | none | 1 byte: offset |
| SERVO_ANGLE_LIMIT_WRITE | 0x14 | Sets the range of positions within which the servo moves. | position_low, position_high | none |
| SERVO_ANGLE_LIMIT_READ | 0x15 | Reads the position limits. | none | 4 bytes: position_low, position_high |
| SERVO_VIN_LIMIT_WRITE | 0x16 | Sets the supply voltages between which the servo works. | voltage_low, voltage_high | none |
| SERVO_VIN_LIMIT_READ | 0x17 | Reads the voltage limits. | none | 4 bytes: voltage_low, voltage_high |
| SERVO_TEMP_MAX_LIMIT_WRITE | 0x18 | Sets the inside temperature at which the servo switches its motor off. | temperature_limit | none |
| SERVO_TEMP_MAX_LIMIT_READ | 0x19 | Reads the temperature limit. | none | 1 byte: temperature_limit |
| SERVO_TEMP_READ | 0x1A | Reads the inside temperature. | none | 1 byte: temperature |
| SERVO_VIN_READ | 0x1B | Reads the supply voltage. | none | 2 bytes: voltage |
| SERVO_POS_READ | 0x1C | Reads the present position. | none | 2 bytes: position |
| SERVO_OR_MOTOR_MODE_WRITE | 0x1D | Switches between going to positions and turning without end like a motor. | mode, empty, speed | none |
| SERVO_OR_MOTOR_MODE_READ | 0x1E | Reads the mode and the motor speed. | none | 4 bytes: mode, empty, speed |
| SERVO_LOAD_OR_UNLOAD_WRITE | 0x1F | Switches the holding force of the servo on or off. | load | none |
| SERVO_LOAD_OR_UNLOAD_READ | 0x20 | Reads whether the servo holds its position. | none | 1 byte: load |
| SERVO_LED_CTRL_WRITE | 0x21 | Switches the servo's light on or off. | led | none |
| SERVO_LED_CTRL_READ | 0x22 | Reads the state of the servo's light. | none | 1 byte: led |
| SERVO_LED_ERROR_WRITE | 0x23 | Chooses the faults that make the servo's light flash. | faults | none |
| SERVO_LED_ERROR_READ | 0x24 | Reads which faults make the servo's light flash. | none | 1 byte: faults |

- **SERVO_MOVE_TIME_WAIT_WRITE:** With this and the start command several servos can begin at the same moment.
- **SERVO_MOVE_TIME_WAIT_READ:** The document heads the answer to this command with the name of command 2, but with the number 8.
- **SERVO_ID_READ:** The only read command that is answered when it is sent to ID 254.
- **SERVO_ANGLE_OFFSET_READ:** Another source says: One place in the maker's document gives this command the number 9 and the length 7. Its two tables say 19, the published firmware file sends 19, and the examined robot's servos answered the read.
- **SERVO_LOAD_OR_UNLOAD_WRITE:** By the published firmware file the library's bus_servo_enable_torque sends 1 (hold) when it is called with false, and 0 (release) when it is called with true, the opposite of its name. On the examined robot the control board's subcommand 0x0B released servos and 0x0C made them hold again (2026-12-30); which value the board then sent on the servo bus was not recorded.
<!-- END GENERATED -->

### Units and values of every parameter

A parameter has the same name here as in the table above. Most follow three rules: positions are counts of 0.24 degrees, times are milliseconds and voltages millivolts. In the light command, note that 0 is on. In both tables `frame` is the
outer layout that every packet shares, and `-reply` marks the parameters of an answer.

<details>
<summary>All 43 fields: type, unit, values and meaning</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=packet,field,type,unit,allowed,meaning where=protocol:servo-bus sort=packet notes=no -->
| Packet | Field | Type | Unit | Values | Meaning |
|---|---|---|---|---|---|
| frame | header | uint8 x 2 | none | 0x55 0x55 | Marks the beginning of a packet. |
| frame | id | uint8 | none | 0 to 253; 254 (0xFE) addresses every servo | Which servo the packet is for, or which one answers. |
| frame | length | uint8 | bytes | 3 to 7 in the published commands | Number of parameter bytes plus 3; the whole packet is 3 bytes longer than this number. |
| frame | command | uint8 | none | 1 to 36 | The command number; an answer repeats the number of the request. |
| frame | parameters | depends on the command | none | does not apply | The values of the command; none for a read command. |
| frame | checksum | uint8 | none | does not apply | The sum of all bytes from id to the last parameter, cut to its lowest byte, with every bit inverted. |
| servo-angle-limit-read-reply | position_low | uint16 | counts | 0 to 1000; 0 as delivered | The lower position limit; must be below the upper one. |
| servo-angle-limit-read-reply | position_high | uint16 | counts | 0 to 1000; 1000 as delivered | The upper position limit. |
| servo-angle-limit-write | position_low | uint16 | counts | 0 to 1000; 0 as delivered | The lower position limit; must be below the upper one. |
| servo-angle-limit-write | position_high | uint16 | counts | 0 to 1000; 1000 as delivered | The upper position limit. |
| servo-angle-offset-adjust | offset | int8 | counts | -125 to 125 (-30 to 30 degrees) | Correction of the zero point; one count is 0.24 degrees. Which way a positive number turns the shaft is not stated. |
| servo-angle-offset-read-reply | offset | int8 | counts | -125 to 125 (-30 to 30 degrees) | The offset of the servo; one count is 0.24 degrees. Whether the reply gives an offset that was set but not yet saved is not known. |
| servo-id-read-reply | id | uint8 | none | 0 to 253; 1 as delivered | The ID of the servo. |
| servo-id-write | new_id | uint8 | none | 0 to 253; 1 as delivered | The new ID. |
| servo-led-ctrl-read-reply | led | uint8 | none | 0 = on, 1 = off; 0 as delivered | State of the light; note that 0 is on. |
| servo-led-ctrl-write | led | uint8 | none | 0 = on, 1 = off; 0 as delivered | State of the light; note that 0 is on. |
| servo-led-error-read-reply | faults | uint8 | none | 0 to 7, the sum of: 1 = too hot, 2 = supply voltage outside the limits, 4 = blocked | The faults that make the light flash, whether or not the light is switched off. |
| servo-led-error-write | faults | uint8 | none | 0 to 7, the sum of: 1 = too hot, 2 = supply voltage outside the limits, 4 = blocked; 7 in the example of the HX-35H's manual | The faults that make the light flash, whether or not the light is switched off. |
| servo-load-or-unload-read-reply | load | uint8 | none | 0 = released, 1 = holds | Whether the motor holds the joint. |
| servo-load-or-unload-write | load | uint8 | none | 0 = released, 1 = holds | Whether the motor holds the joint. |
| servo-move-time-read-reply | position | uint16 | counts | 0 to 1000 | Target position; one count is 0.24 degrees, 1000 is 240 degrees. |
| servo-move-time-read-reply | time | uint16 | ms | 0 to 30000 | Time for the movement, at even speed. |
| servo-move-time-wait-read-reply | position | uint16 | counts | 0 to 1000 | Target position; one count is 0.24 degrees, 1000 is 240 degrees. |
| servo-move-time-wait-read-reply | time | uint16 | ms | 0 to 30000 | Time for the movement, at even speed. |
| servo-move-time-wait-write | position | uint16 | counts | 0 to 1000 | Target position; one count is 0.24 degrees, 1000 is 240 degrees. |
| servo-move-time-wait-write | time | uint16 | ms | 0 to 30000 | Time for the movement, at even speed. |
| servo-move-time-write | position | uint16 | counts | 0 to 1000 | Target position; one count is 0.24 degrees, 1000 is 240 degrees. |
| servo-move-time-write | time | uint16 | ms | 0 to 30000 | Time for the movement, at even speed. With 0, or a time too short for the way, the servo goes as fast as it can. |
| servo-or-motor-mode-read-reply | mode | uint8 | none | 0 = goes to positions, 1 = turns like a motor; 0 as delivered | How the servo works. |
| servo-or-motor-mode-read-reply | empty | uint8 | none | 0 | Not used. |
| servo-or-motor-mode-read-reply | speed | int16 | none | -1000 to 1000 | Speed when it turns like a motor. By the manuals of the HX-35H and the HTS-20H a positive number turns the shaft counterclockwise and a larger one faster; no unit is stated. |
| servo-or-motor-mode-write | mode | uint8 | none | 0 = goes to positions, 1 = turns like a motor; 0 as delivered | How the servo works. |
| servo-or-motor-mode-write | empty | uint8 | none | 0 | Not used. |
| servo-or-motor-mode-write | speed | int16 | none | -1000 to 1000 | Speed when it turns like a motor. By the manuals of the HX-35H and the HTS-20H a positive number turns the shaft counterclockwise and a larger one faster; no unit is stated. |
| servo-pos-read-reply | position | int16 | counts | 0 to 1000, and beyond on both sides; a limp leg servo of the examined robot read about -9, and a student team read -190 from an HX-12H that had been put together wrongly | Where the servo is; one count is 0.24 degrees. It can be negative. The stored position limits do not bound it. |
| servo-temp-max-limit-read-reply | temperature_limit | uint8 | degrees C | 50 to 100; 85 as delivered | Above it the motor is off until the servo has cooled below it. |
| servo-temp-max-limit-write | temperature_limit | uint8 | degrees C | 50 to 100; 85 as delivered | Above it the motor is off until the servo has cooled below it. |
| servo-temp-read-reply | temperature | uint8 | degrees C | does not apply | Temperature inside the servo. |
| servo-vin-limit-read-reply | voltage_low | uint16 | mV | 6500 as delivered, says the document; 4500 in every servo that the maker's manuals and guides show, and on the examined robot | The lowest supply voltage. |
| servo-vin-limit-read-reply | voltage_high | uint16 | mV | 12000 as delivered, says the document; 14000 in every servo that the maker's manuals and guides show, and on the examined robot | The highest supply voltage. |
| servo-vin-limit-write | voltage_low | uint16 | mV | 4500 to 12000 by the document, 4500 to 13900 in the maker's Windows program, 4500 to 14000 in its servo_tool. Allow 4500 to 14000 in a library of your own | The lowest supply voltage; must be below the highest. What a servo does with a value outside its range is not known. |
| servo-vin-limit-write | voltage_high | uint16 | mV | 4500 to 12000 by the document, 6500 to 14000 in the maker's Windows program, 4500 to 14000 in its servo_tool; 14000 is in use on the examined robot. Allow 4500 to 14000 in a library of your own | The highest supply voltage. What a servo does with a value outside its range is not known. |
| servo-vin-read-reply | voltage | uint16 | mV | does not apply | Supply voltage at the servo. |
<!-- END GENERATED -->

</details>

The second table gives the place of each field. For the parameters of a command the offset counts from the first parameter byte, not from the header. No number needs a scale.

<details>
<summary>All 43 fields: order, offset, size and scale</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=packet,order,offset_bytes,field,size_bytes,scale,known_by where=protocol:servo-bus sort=packet notes=no -->
| Packet | Order | Offset (bytes) | Field | Size (bytes) | Scale | Known by |
|---|---|---|---|---|---|---|
| frame | 1 | 0 | header | 2 | none | Hiwonder's document |
| frame | 2 | 2 | id | 1 | none | Hiwonder's document |
| frame | 3 | 3 | length | 1 | none | Hiwonder's document |
| frame | 4 | 4 | command | 1 | none | Hiwonder's document |
| frame | 5 | 5 | parameters | length - 3 | none | Hiwonder's document |
| frame | 6 | length + 2 | checksum | 1 | none | Hiwonder's document |
| servo-angle-limit-read-reply | 1 | 0 | position_low | 2 | none | Hiwonder's document |
| servo-angle-limit-read-reply | 2 | 2 | position_high | 2 | none | Hiwonder's document |
| servo-angle-limit-write | 1 | 0 | position_low | 2 | none | Hiwonder's document |
| servo-angle-limit-write | 2 | 2 | position_high | 2 | none | Hiwonder's document |
| servo-angle-offset-adjust | 1 | 0 | offset | 1 | none | Hiwonder's document |
| servo-angle-offset-read-reply | 1 | 0 | offset | 1 | none | Hiwonder's document |
| servo-id-read-reply | 1 | 0 | id | 1 | none | Hiwonder's document |
| servo-id-write | 1 | 0 | new_id | 1 | none | Hiwonder's document |
| servo-led-ctrl-read-reply | 1 | 0 | led | 1 | none | Hiwonder's document |
| servo-led-ctrl-write | 1 | 0 | led | 1 | none | Hiwonder's document |
| servo-led-error-read-reply | 1 | 0 | faults | 1 | none | Hiwonder's document |
| servo-led-error-write | 1 | 0 | faults | 1 | none | Hiwonder's document |
| servo-load-or-unload-read-reply | 1 | 0 | load | 1 | none | Hiwonder's document |
| servo-load-or-unload-write | 1 | 0 | load | 1 | none | Hiwonder's document |
| servo-move-time-read-reply | 1 | 0 | position | 2 | none | Hiwonder's document |
| servo-move-time-read-reply | 2 | 2 | time | 2 | none | Hiwonder's document |
| servo-move-time-wait-read-reply | 1 | 0 | position | 2 | none | Hiwonder's document |
| servo-move-time-wait-read-reply | 2 | 2 | time | 2 | none | Hiwonder's document |
| servo-move-time-wait-write | 1 | 0 | position | 2 | none | Hiwonder's document |
| servo-move-time-wait-write | 2 | 2 | time | 2 | none | Hiwonder's document |
| servo-move-time-write | 1 | 0 | position | 2 | none | Hiwonder's document |
| servo-move-time-write | 2 | 2 | time | 2 | none | Hiwonder's document |
| servo-or-motor-mode-read-reply | 1 | 0 | mode | 1 | none | Hiwonder's document |
| servo-or-motor-mode-read-reply | 2 | 1 | empty | 1 | none | Hiwonder's document |
| servo-or-motor-mode-read-reply | 3 | 2 | speed | 2 | none | Hiwonder's document |
| servo-or-motor-mode-write | 1 | 0 | mode | 1 | none | Hiwonder's document |
| servo-or-motor-mode-write | 2 | 1 | empty | 1 | none | Hiwonder's document |
| servo-or-motor-mode-write | 3 | 2 | speed | 2 | none | Hiwonder's document |
| servo-pos-read-reply | 1 | 0 | position | 2 | none | Hiwonder's document |
| servo-temp-max-limit-read-reply | 1 | 0 | temperature_limit | 1 | none | Hiwonder's document |
| servo-temp-max-limit-write | 1 | 0 | temperature_limit | 1 | none | Hiwonder's document |
| servo-temp-read-reply | 1 | 0 | temperature | 1 | none | Hiwonder's document |
| servo-vin-limit-read-reply | 1 | 0 | voltage_low | 2 | none | Hiwonder's document |
| servo-vin-limit-read-reply | 2 | 2 | voltage_high | 2 | none | Hiwonder's document |
| servo-vin-limit-write | 1 | 0 | voltage_low | 2 | none | Hiwonder's document |
| servo-vin-limit-write | 2 | 2 | voltage_high | 2 | none | Hiwonder's document |
| servo-vin-read-reply | 1 | 0 | voltage | 2 | none | Hiwonder's document |
<!-- END GENERATED -->

</details>

<details>
<summary>The 6 fields that every packet shares: which ones the checksum covers</summary>

<!-- BEGIN GENERATED table file=data/api/packet-fields.yaml columns=field,in_checksum,known_by where=protocol:servo-bus,packet:frame sort=order notes=no -->
| Field | Covered by checksum | Known by |
|---|---|---|
| header | no | Hiwonder's document |
| id | yes | Hiwonder's document |
| length | yes | Hiwonder's document |
| command | yes | Hiwonder's document |
| parameters | yes | Hiwonder's document |
| checksum | no | Hiwonder's document |
<!-- END GENERATED -->

</details>

### Effects and risks of every command

Before you send a command, look here for what it can do to the robot and whether it outlasts switching off. The Hazards column gives the ids of records in `data/hazards.yaml`; [hazards](../overview/hazards.md) prints each in full.

<details>
<summary>All 28 commands: direction, reach, movement, storage, risk and hazards</summary>

<!-- BEGIN GENERATED table file=data/api/servo-bus-commands.yaml columns=name,direction,to_all_servos,moves_robot,stored_when_off,risk,hazards notes=no -->
| Command | Direction | Can go to all servos | Moves the robot | Kept when power is off | Risk | Hazards |
|---|---|---|---|---|---|---|
| SERVO_MOVE_TIME_WRITE | to-servo | yes | yes | does not apply | The joint moves at once, however far it is. A new command cuts the running movement short. | does not apply |
| SERVO_MOVE_TIME_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_MOVE_TIME_WAIT_WRITE | to-servo | yes | no | unknown (read it from the robot while it is switched on) | The movement begins with the next start command, whoever sends it. | does not apply |
| SERVO_MOVE_TIME_WAIT_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_MOVE_START | to-servo | yes | yes | does not apply | Every servo with a waiting movement starts if it is sent to all. | does not apply |
| SERVO_MOVE_STOP | to-servo | yes | no | does not apply | Stopping some legs in the middle of a step can leave the robot badly supported. | does not apply |
| SERVO_ID_WRITE | to-servo | yes | no | yes | Sent to all servos it renumbers every one of them; two servos with one ID move together and spoil each other's answers. Connect only the servo that is to be changed. | servo-id-write-reaches-all |
| SERVO_ID_READ | to-servo-and-back | yes | no | does not apply | Sent to all servos it works only with a single servo on the bus; several answers would spoil each other. | does not apply |
| SERVO_ANGLE_OFFSET_ADJUST | to-servo | yes | yes | no | The joint moves at once. Read and note the old offset first. | does not apply |
| SERVO_ANGLE_OFFSET_WRITE | to-servo | yes | no | yes | Overwrites the stored offset; the old one is lost unless you noted it. Sent to all it does so in every servo. | does not apply |
| SERVO_ANGLE_OFFSET_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_ANGLE_LIMIT_WRITE | to-servo | yes | yes (inferred) | yes | Wrong limits stop a joint short of where the gait needs it; note the old ones first. A position command beyond the limits takes the servo to the nearer limit and no further (the HX-35H's manual; measured on servos 21 to 24 of the examined robot). | does not apply |
| SERVO_ANGLE_LIMIT_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_VIN_LIMIT_WRITE | to-servo | yes | yes | yes | A servo whose supply is outside the limits goes limp, so a lower limit above the battery voltage drops the robot. An upper limit below it does the same: a full battery gives about 12600 mV, more than the 12000 that the document allows as the highest value. | servos-go-limp; hot-servo-lets-go |
| SERVO_VIN_LIMIT_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_TEMP_MAX_LIMIT_WRITE | to-servo | yes | yes | yes | A limit below the present temperature makes the servo limp at once; a high one lets it overheat. | servos-go-limp; hot-servo-lets-go |
| SERVO_TEMP_MAX_LIMIT_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_TEMP_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_VIN_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_POS_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_OR_MOTOR_MODE_WRITE | to-servo | yes | yes | no | A joint of the robot has end stops; turning without end would drive it against them. | does not apply |
| SERVO_OR_MOTOR_MODE_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_LOAD_OR_UNLOAD_WRITE | to-servo | yes | yes | no (inferred) | With 0 the joint goes limp and the robot can fall. Undo with 1. A position command also makes a released servo hold again. | servos-go-limp; enable-torque-releases-servo |
| SERVO_LOAD_OR_UNLOAD_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_LED_CTRL_WRITE | to-servo | yes | no | yes | none known | does not apply |
| SERVO_LED_CTRL_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
| SERVO_LED_ERROR_WRITE | to-servo | yes | no | unknown (read it from the robot while it is switched on) | none known | does not apply |
| SERVO_LED_ERROR_READ | to-servo-and-back | no | no | does not apply | none known | does not apply |
<!-- END GENERATED -->

</details>

### Board command and tests of every command

This table answers two questions: which function of the maker's library makes the control board send a command, and on which servo models it was tried. "Does not apply" means that the board cannot send it. The models are inferred, because no label of a servo has been read.

<details>
<summary>All 28 commands: library function, tested models, number of parameter bytes and origin</summary>

<!-- BEGIN GENERATED table file=data/api/servo-bus-commands.yaml columns=name,control_board_command,tested_on_models,payload_length_bytes,origin,known_by notes=no -->
| Command | Sent through | Tested on servo models | Payload length (bytes) | Origin | Known by |
|---|---|---|---|---|---|
| SERVO_MOVE_TIME_WRITE | bus_servo_set_position (Hiwonder's firmware file) | HX-35H (inferred) | 4 | off the shelf | Hiwonder's document |
| SERVO_MOVE_TIME_READ | does not apply | none | 0 | off the shelf | Hiwonder's document |
| SERVO_MOVE_TIME_WAIT_WRITE | does not apply | none | 4 | off the shelf | Hiwonder's document |
| SERVO_MOVE_TIME_WAIT_READ | does not apply | none | 0 | off the shelf | Hiwonder's document |
| SERVO_MOVE_START | does not apply | none | 0 | off the shelf | Hiwonder's document |
| SERVO_MOVE_STOP | bus_servo_stop (Hiwonder's firmware file) | none | 0 | off the shelf | Hiwonder's document |
| SERVO_ID_WRITE | bus_servo_set_id (Hiwonder's firmware file) | none | 1 | off the shelf | Hiwonder's document |
| SERVO_ID_READ | bus_servo_read_id (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_ANGLE_OFFSET_ADJUST | bus_servo_set_offset (Hiwonder's firmware file) | none | 1 | off the shelf | Hiwonder's document |
| SERVO_ANGLE_OFFSET_WRITE | bus_servo_save_offset (Hiwonder's firmware file) | none | 0 | off the shelf | Hiwonder's document |
| SERVO_ANGLE_OFFSET_READ | bus_servo_read_offset (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_ANGLE_LIMIT_WRITE | bus_servo_set_angle_limit (Hiwonder's firmware file) | none | 4 | off the shelf | Hiwonder's document |
| SERVO_ANGLE_LIMIT_READ | bus_servo_read_angle_limit (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_VIN_LIMIT_WRITE | bus_servo_set_vin_limit (Hiwonder's firmware file) | none | 4 | off the shelf | Hiwonder's document |
| SERVO_VIN_LIMIT_READ | bus_servo_read_vin_limit (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_TEMP_MAX_LIMIT_WRITE | bus_servo_set_temp_limit (Hiwonder's firmware file) | none | 1 | off the shelf | Hiwonder's document |
| SERVO_TEMP_MAX_LIMIT_READ | bus_servo_read_temp_limit (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_TEMP_READ | bus_servo_read_temp (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_VIN_READ | bus_servo_read_vin (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_POS_READ | bus_servo_read_position (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_OR_MOTOR_MODE_WRITE | does not apply | none | 4 | off the shelf | Hiwonder's document |
| SERVO_OR_MOTOR_MODE_READ | does not apply | none | 0 | off the shelf | Hiwonder's document |
| SERVO_LOAD_OR_UNLOAD_WRITE | bus_servo_enable_torque (false) (Hiwonder's firmware file) | HX-35H and HTS-20H (inferred) | 1 | off the shelf | Hiwonder's document |
| SERVO_LOAD_OR_UNLOAD_READ | bus_servo_read_torque_state (Hiwonder's firmware file) | HX-35H, HTS-20H and HX-12H (inferred) | 0 | off the shelf | Hiwonder's document |
| SERVO_LED_CTRL_WRITE | does not apply | none | 1 | off the shelf | Hiwonder's document |
| SERVO_LED_CTRL_READ | does not apply | none | 0 | off the shelf | Hiwonder's document |
| SERVO_LED_ERROR_WRITE | does not apply | none | 1 | off the shelf | Hiwonder's document |
| SERVO_LED_ERROR_READ | does not apply | none | 0 | off the shelf | Hiwonder's document |
<!-- END GENERATED -->

</details>

### Documents and libraries

The protocol is a ready-made one, not made for this robot; its row is on [software stack](../software/software-stack.md). Independent developers have written
Python libraries that talk to the bus without this robot's control board. None is stated to be tested with this robot's servo models:

- [lewansoul-servo-bus](../overview/references.md#austin-bowen-servo-bus-source), with a circuit
  for a normal serial port
- [HiWonder-servo-bus](../overview/references.md#etcetfelix-servo-bus-source), for the maker's
  debug board. **Do not copy how it reads replies**, told below
- [LX-16A driver and settings program](../overview/references.md#maximkulkin-servo-bus-source),
  for an older servo of the same family

The second one says that its servo, an HTD-45H, answers otherwise than the maker's document. The servo does not. After each question the library throws away six bytes, as if the board had sent the question back. This board sends nothing back,
so the first six bytes of the answer are lost: header, ID, length, command and the first value byte. For a position only the high byte and the checksum remain, and the library works the low byte out from these two, with a constant that holds for ID 1 alone. So write your reader for whole packets, as above.

How this is known: the library's code, read and not run. Its formula, applied to the last two bytes of normal answers, gives every position from 0 to 1000 back. Its remark that servos 112 and 240 give the same one byte, `0D`, fits too: that is the checksum of both ID answers.

To set a single servo from a Windows computer, the maker sells a debug board; its manual is
[Servo debug board manual](../overview/references.md#maker-servo-debug-board-manual). Do not use the maker's
[library for the HX-30HM](../overview/references.md#maker-servo-sdk-source), because that servo speaks another protocol.

**Next:** [lidar serial protocol](lidar-serial-protocol.md), for the other device whose bytes reach the computer over a serial line, or [servo set-up](../rebuild/servo-setup.md), to connect a servo without the control board and give it its ID and limits.

## Open questions

The gap that matters most is that no packet has been captured from the wire. Until one is, the layout rests on the maker's document and on a control board that gets sensible answers. It is also open what a servo does with a damaged packet, so never send
one on purpose to a servo of a standing robot.

<details>
<summary>Commands of which it is not known whether they outlast switching off</summary>

<!-- BEGIN GENERATED unknowns files=data/api/servo-bus-commands.yaml -->
**Read it from the robot while it is switched on** (2)

- `data/api/servo-bus-commands.yaml` servo-move-time-wait-write, stored when off: the document does not say whether a waiting movement survives switching off
- `data/api/servo-bus-commands.yaml` servo-led-error-write, stored when off: the document does not say whether it is stored
<!-- END GENERATED -->

</details>

<details>
<summary>Packet fields without an example from the robot</summary>

<!-- BEGIN GENERATED unknowns files=data/api/packet-fields.yaml where=protocol:servo-bus -->
**Read it from the robot while it is switched on** (12)

- `data/api/packet-fields.yaml` servo-bus-frame-header, servo-bus-frame-id, servo-bus-frame-length, servo-bus-frame-command, servo-bus-frame-parameters, servo-bus-frame-checksum, example bytes: no packet of the servo bus has been captured
- `data/api/packet-fields.yaml` servo-bus-frame-header, servo-bus-frame-id, servo-bus-frame-length, servo-bus-frame-command, servo-bus-frame-parameters, servo-bus-frame-checksum, example value: no packet of the servo bus has been captured
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Timing:** measure on the wire how long a servo waits before it answers, and the shortest pause between packets; from the computer only the whole read was timed.
- TODO(robot-on): **Timing:** record with a logic analyzer how the control board shares the bus between position commands and reads. Robot on a stand; clip the analyzer to signal and ground only, with battery and data cable out, because the middle contact beside them carries the battery's voltage without a fuse.
- TODO(robot-on): **When something goes wrong:** with one spare servo off the robot, enter what it does with a wrong checksum and an unknown command; the maker's document does not say.
- TODO(robot-on): **Packet layout:** record one request and its reply on the bus with a logic analyzer, clipped on as under Timing, add the capture under `evidence/`, and fill the example fields of their records.
- TODO(robot-on): with the robot on a stand and the analyzer clipped on as under Timing, record on the bus a position read and a position command for each servo model fitted, the command to the position just read, and compare them byte for byte with the tables above.
- TODO(ask-maker): **When something goes wrong:** ask whether a blocked servo lowers its force or switches off by itself, and after what time.
- TODO(ask-maker): ask whether the servo models fitted have commands that the published list lacks, and whether their firmware versions differ.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>17 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, U2, Q2 and P1 to P10
  - sheet 2, R23, D4, Q2 and D2
  - sheet 2, servo sockets
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>23 places cited</summary>

  - address 0x08008EA0
  - address 0x08008EA6
  - address 0x08013FE8
  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x08013954 (command 19)
  - address 0x08013E54
  - address 0x08013FB4
  - address 0x08013E18
  - address 0x0801398C
  - address 0x08013DDC
  - address 0x08013D00
  - address 0x0801393C
  - address 0x08013D34
  - address 0x080138E0
  - address 0x08013F08
  - address 0x08013B74
  - address 0x08013EBC
  - address 0x08013AD0
  - address 0x08013A80
  - address 0x08013B20
  - address 0x08013A2C
  - address 0x08011904, sends 1, and 0x080118F2, sends 0
  - address 0x080139DC

  </details>

- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))

  <details>
  <summary>50 places cited</summary>

  - section 2
  - sections 3 and 4
  - section 3
  - section 4
  - section 4, SERVO_MOVE_TIME_WRITE
  - section 4, SERVO_MOVE_START
  - section 4, SERVO_ANGLE_OFFSET_ADJUST
  - section 4, SERVO_ANGLE_LIMIT_WRITE
  - section 4, SERVO_VIN_LIMIT_WRITE
  - section 4, SERVO_TEMP_MAX_LIMIT_WRITE
  - section 4, SERVO_OR_MOTOR_MODE_WRITE
  - section 4, SERVO_LOAD_OR_UNLOAD_WRITE
  - section 4, command 13
  - section 4, command 31
  - section 4, command 22 (voltage limits) and command 24 (temperature limit)
  - section 4, paragraph 11 (command 9) and the table of commands (command 19)
  - section 4, SERVO_MOVE_TIME_READ
  - section 4, SERVO_MOVE_TIME_WAIT_WRITE
  - section 4, SERVO_MOVE_TIME_WAIT_READ
  - section 4, SERVO_MOVE_STOP
  - section 4, SERVO_ID_WRITE
  - section 4, SERVO_ID_READ
  - section 4, SERVO_ANGLE_OFFSET_WRITE
  - section 4, SERVO_ANGLE_OFFSET_READ
  - section 4, SERVO_ANGLE_LIMIT_READ
  - section 4, SERVO_VIN_LIMIT_READ
  - section 4, SERVO_TEMP_MAX_LIMIT_READ
  - section 4, SERVO_TEMP_READ
  - section 4, SERVO_VIN_READ
  - section 4, SERVO_POS_READ
  - section 4, SERVO_OR_MOTOR_MODE_READ
  - section 4, SERVO_LOAD_OR_UNLOAD_READ
  - section 4, SERVO_LED_CTRL_WRITE
  - section 4, SERVO_LED_CTRL_READ
  - section 4, SERVO_LED_ERROR_WRITE
  - section 4, SERVO_LED_ERROR_READ
  - section 4, SERVO_MOVE_TIME_READ, answer
  - section 4, SERVO_MOVE_TIME_WAIT_READ, answer
  - section 4, SERVO_ID_READ, answer
  - section 4, SERVO_ANGLE_OFFSET_READ, answer
  - section 4, SERVO_ANGLE_LIMIT_READ, answer
  - section 4, SERVO_VIN_LIMIT_READ, answer
  - section 4, SERVO_TEMP_MAX_LIMIT_READ, answer
  - section 4, SERVO_TEMP_READ, answer
  - section 4, SERVO_VIN_READ, answer
  - section 4, SERVO_POS_READ, answer
  - section 4, SERVO_OR_MOTOR_MODE_READ, answer
  - section 4, SERVO_LOAD_OR_UNLOAD_READ, answer
  - section 4, SERVO_LED_CTRL_READ, answer
  - section 4, SERVO_LED_ERROR_READ, answer

  </details>

- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
  - pages 18, 23 and 24
  - pages 18 and 23
  - page 16
  - page 20
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual)): page 17
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](../overview/references.md#maker-servo-folder))
- [Servo debugging board manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf) ([details](../overview/references.md#maker-servo-debug-board-manual)): pages 19 and 20
- [Hiwonder's servo SDK](https://github.com/Hiwonder/hiwonder-servo-sdk) ([details](../overview/references.md#maker-servo-sdk-source))
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [lewansoul-servo-bus](https://github.com/austin-bowen/lewansoul-servo-bus) ([details](../overview/references.md#austin-bowen-servo-bus-source))
- [HiWonder-servo-bus](https://github.com/EtcetFelix/HiWonder-BusLinker-servo-bus) ([details](../overview/references.md#etcetfelix-servo-bus-source))
- [LX-16A driver and settings program](https://github.com/maximkulkin/lewansoul-lx16a) ([details](../overview/references.md#maximkulkin-servo-bus-source))
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) ([details](../overview/references.md#rospider-2nd-servo-map))
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements)): section 14
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](../overview/references.md#cosmo0511-rospider-measurements)): section 4

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
