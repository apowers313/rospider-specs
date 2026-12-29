<!--
title: "Desktop tools: servo tool"
description: "How to write the window program that sets up one servo again -- its controls, what Read, Setting and Default do step by step, every message, the packets in their order, and tests."
part: rebuild
status: draft
order: 44
group: Settings, files and tools
-->
# Desktop tools: servo tool

The servo tool is the maker's window program for setting up a single servo. It reads and writes what a servo keeps without power: its ID, its offset (a small correction of the zero) and its limits. You need such a tool when you put a new servo into the robot. It leaves no file behind and meets the rest of the robot only in the packets that it sends through the control board. You write it yourself; only the bytes and their order must match. Remember one thing: it is made for one servo connected alone, and its button "Default" gives every connected servo the same ID.

This page rests on the maker's program, which was read completely but not run, so every step is "the maker's code, not tried". Read first: [desktop tools](desktop-tools.md), which has the versions, [what all windows share](desktop-tools.md#behavior-that-all-tools-share) and [the way to the servos](desktop-tools.md#reaching-the-servos) with the packets.

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

**HAZARD:** read [replace a servo](../hardware/servos.md#replace-a-servo) first. "Default" writes ID 1 to every connected servo. Reading also moves the servo if its position slider changes; hold no finger in the horn. A wrong setting stays in the servo; write the right one with the same tool.

## How one servo is set up

Follow one new servo, connected alone. You start the tool in the container, the Docker container in which the robot's programs run. First comes a notice that exactly one servo may be connected, because several would disturb each other, and the tool waits for your OK. Only then does it [silence the board driver](desktop-tools.md#silencing-the-board-driver), and about 5 s later the window opens.

You press "Read". The tool asks the servo for its ID and for all that it keeps, and shows the answers. You change the ID and press "Setting". The tool writes the values one by one and reads each back as a proof. At the end the servo turns to the place of the slider "Servo Test".

This has two consequences. A setting that fails in the middle leaves the values before it written. And while the notice stands on the screen, the board driver still receives, so nothing is lost if you end the tool there.

How this is known: Hiwonder's code (`servo_tool/main.py`, `servo_controller.py`).

## Controls

The window has one line for each value that the servo keeps, a slider to try the servo, and the present readings. It has no control that releases a servo. The notice of the start comes again at each change of language, and a sentence that says the same stands in red in the window.

| Control | Range | At first | Unit shown |
|---|---|---|---|
| Servo ID: slider, field, `-` and `+` | -1 to 255 | slider 1, field -1 | ID; -1 means "ask whoever is there" |
| Servo deviation: slider, field, `-` and `+` | -125 to 125 | 0 | counts |
| Temperature | 50 to 100 | 85 | degrees C |
| Angle, two sliders | 0 to 1000 | 0 and 1000 | counts |
| Voltage, two sliders | 45 to 140 | 45 and 140 | shown as tenths: `4.5V` to `14.0V` |
| Servo Test: slider and button "Middle position" | 0 to 1000 | 500 | counts |
| Current ID, angle, voltage, temperature | shown only | empty | counts, volts with at most two decimals (`11.1V`), degrees C |

### Fields, sliders and the two small buttons

For ID and offset the **field** is what counts: "Read" and "Setting" take the number from it, and the slider only helps to change it. Moving the slider writes its value into the field, and typing moves the slider. But "Read" changes only the two fields and leaves their sliders where they were. So the next touch of such a slider starts from its old place.

A press of `-` or `+` shorter than 0.2 s changes the value by one when you let go; a longer one changes it by one every 20 ms. Both take the number of the field, add or subtract one, and set the slider, which then writes the field. An empty field makes them end the program.

### What can be typed

The checks of the two fields are exchanged: the ID field is meant for -125 to 125, the offset field for 0 to 253. Qt, the library under PyQt5, still lets you type any number of three digits, so an ID above 125 can be typed. The minus sign goes wrong in both fields. The offset field does not take it. The ID field takes it, but the program at once tries to read the lone sign as a number, and ends. The same happens when you delete the 1 of the -1 that stands there at the start. So set a negative offset, and the ID -1, with the slider or with `-`. To type an ID, select the whole field first and type over it.

In yours exchange the checks, wait until a number is complete, and take 0 to 253 as an ID. The protocol allows 0 too, but give it to no servo: the original's [Servo Test slider](#afterwards-the-window-servo-test-and-quit) speaks to ID 0 until the first "Read". The original's slider also reaches the broadcast address 254, which every servo obeys.

How this is known: Hiwonder's code (`servo_tool/main.py`, `ui.py`); what can be typed: [Qt](../overview/references.md#qt-qtbase-source) (`qvalidator.cpp`).

## Read

"Read" comes first, because the other two buttons refuse to work without it. It does this:

1. If the ID field holds -1, ask address 254 for the ID. No answer: `Failed to read ID`, and the field stays at -1. Otherwise take the number of the field unproven; an empty field gives `Read timeout`, and the ID field goes to -1.
2. Read the offset. No answer: `Failed to read deviation`, and the ID field goes back to -1.
3. Read temperature limit, position limits, voltage limits, position, voltage and temperature, in this order. A missing one gives `Read timeout`, and the ID field goes to -1.
4. Show all: ID and offset in their fields, the limits on their sliders. The voltage sliders take the whole part of millivolts / 100. The position slider goes to the present position last, and if that changes it, a move to that position with time 0 goes out.
5. Say `Success`.

**A servo can hold values that the sliders cannot show.** A slider then stops at its nearer end without a word. A temperature limit of 45 shows as 50, a voltage limit of 14500 mV as 14 V, and one of 6050 mV as `6.0V`. The next "Setting" stores what the slider shows, so it changes such a value although you did not touch it. In yours keep the number that was read, say that it lies outside the range, and write only the values that the user changed.

**The two position limits travel in one packet, and so do the two voltage limits.** So if the user changes one of a pair, send it together with the other as it was read. For the voltage hold both to 4500 to 14000 mV before you send them, because [the board cuts them to that range](../api/control-board-serial-protocol.md#settings-that-stay-in-the-servo), and compare the proof with what you sent. For example, a servo holds 4500 and 14500 mV, and the user sets the lower limit to 5000: send 5000 and 14000, and say that the upper one changes too. A copy that sends 14500 reads 14000 back and says `Failed!`, although the servo took the values.

How this is known: Hiwonder's code; that a slider holds a value to its range is Qt's rule; the cutting from Hiwonder's firmware file. The handling of a pair is this spec's own advice, not tried.

## Setting

"Setting" writes the values of the window into the servo. It needs a "Read" before each use, else it says `Read first!`. The permission is given as soon as "Read" has an ID, so also by a reading that fails in step 2 or 3; give it only after step 5 in yours. "Setting" asks for consent with OK and Cancel. OK uses the permission up, whatever comes of it; Cancel keeps it. Then:

1. Check: the ID field is not empty; the offset lies in -125 to 125 (empty counts as 0); neither lower limit is above its upper one. The messages are `Please input id`, `Deviation out of range -125~125`, `Wrong angle range` and `Wrong voltage range`.
2. Write the new ID to the ID that was read. Wait 10 ms and read the offset at the new ID as a proof.
3. Write the offset, wait 10 ms, store it, wait 10 ms, read it back and compare.
4. In the same way, each with a wait of 10 ms, a reading and a comparison: temperature limit, position limits, voltage limits (slider x 100 mV).
5. Move to the position slider's value with time 0, which is full speed.
6. Show the ID beside "Current ID" and say `success`.

A proof that differs, or that gets no answer after [all its questions](desktop-tools.md#asking-a-servo), says `Failed!`. The work ends there, with everything before it already written. `Timeout!` comes only from an error inside the program, for example when the ID field holds -1, which does not fit into a packet.

How this is known: Hiwonder's code (`servo_tool/main.py`).

## Default

"Default" writes fixed values instead of those in the window. It also needs a "Read" and consent, and it proves each value and fails as "Setting" does:

1. Write ID 1 to **address 254**, wait 10 ms, then ask 254 for the ID and compare it with 1.
2. To ID 1: write offset 0 and store it, then 85 degrees C, 0 to 1000 counts, and 4500 to 14000 mV.
3. To ID 1: move to 500 with time 0.
4. Say `Success`.

With several servos connected, all of them take ID 1 in the first step, and from then on every packet to ID 1 reaches all of them. Nothing in the program limits the later settings to one servo; it stops only if the answers of several servos collide so that the ID cannot be read.

In yours count the servos before step 1. Ask each ID from 0 to 253 once for its ID (subcommand `0x12`), with the usual limit of 0.1 s and without asking again. The board gives up on a silent servo after 5 ms, so the round takes a few seconds (inferred). Go on only if exactly one ID answers. Two servos that already share an ID can look like one, or like none, so let the user also confirm that only one is connected.

How this is known: Hiwonder's code (`servo_tool/main.py`); the 5 ms from Hiwonder's firmware file. The count is this spec's own advice, not tried.

## Afterwards: the window, Servo Test and Quit

Neither "Setting" nor "Default" changes a slider or a field, so none of them sends a further move. After "Setting" only "Current ID" shows the new number. After "Default" nothing changes: the fields still show the old values, and the ID field the old ID. Bring it to -1 with the slider before you press "Read" again.

Each new value of the Servo Test slider sends a move with time 0 to the ID of the last "Read". "Middle position" sets the slider to 500 and sends the move once more. "Setting" and "Default" do **not** change that ID. So after a new ID was written the test speaks to a number that no servo has, until you press "Read". In yours let the test follow the new ID.

Before the first "Read" that ID is 0, which no servo has either. After a "Read" that found no ID, the slider and "Middle position" end the program. **Quit** gives the port back as described on [desktop tools](desktop-tools.md#silencing-the-board-driver) and ends the program without a question.

How this is known: Hiwonder's code (`servo_tool/main.py`). A set-up program that does the same without a window is on [servo set-up](servo-setup.md#a-program-that-does-it).

## Check your copy

None of these tests needs a robot, and none should be made on one. Use a serial port made by a program, for example a pair of `socat` terminals. Its other end must answer as the servo would.

The first test is "Default" with one servo. These packets must appear, in this order:

| Step | Packet |
|---|---|
| ID 1 to all, then ask | `AA 55 05 03 10 FE 01 0B`, `AA 55 05 02 12 FE D8` |
| offset 0, store, ask | `AA 55 05 03 20 01 00 0A`, `AA 55 05 02 24 01 6A`, `AA 55 05 02 22 01 C0` |
| 85 degrees C, ask | `AA 55 05 03 38 01 55 81`, `AA 55 05 02 3A 01 5A` |
| 0 to 1000 counts, ask | `AA 55 05 06 30 01 00 00 E8 03 19`, `AA 55 05 02 32 01 2C` |
| 4500 to 14000 mV, ask | `AA 55 05 06 34 01 94 11 B0 36 4B`, `AA 55 05 02 36 01 17` |
| to 500 | `AA 55 05 07 01 00 00 01 01 F4 01 33` |

The second test gives a servo a new ID:

1. Read a servo with ID 3, set the ID to 5 and press "Setting". The first packet is `AA 55 05 03 10 03 05 7A`, the proof after it `AA 55 05 02 22 05 A1`. Press "Setting" again: it says `Read first!`.
2. Move Servo Test from 500 to 501. The original sends `AA 55 05 07 01 00 00 01 03 F5 01 B8`, still to 3; a good copy sends `AA 55 05 07 01 00 00 01 05 F5 01 69`.

The third test follows one whole "Setting". Read a servo with ID 3 that holds the values of "Default" and stands at 500. Set ID 5, offset -7, temperature 80, angle 100 and 900, voltage 90 and 126, and press "Setting":

| Step | Packet |
|---|---|
| ID, ask | `AA 55 05 03 10 03 05 7A`, `AA 55 05 02 22 05 A1` |
| offset -7, store, ask | `AA 55 05 03 20 05 F9 D9`, `AA 55 05 02 24 05 0B`, `AA 55 05 02 22 05 A1` |
| 80 degrees C, ask | `AA 55 05 03 38 05 50 85`, `AA 55 05 02 3A 05 3B` |
| 100 to 900 counts, ask | `AA 55 05 06 30 05 64 00 84 03 8F`, `AA 55 05 02 32 05 4D` |
| 9000 to 12600 mV, ask | `AA 55 05 06 34 05 28 23 38 31 9C`, `AA 55 05 02 36 05 76` |
| to 500 | `AA 55 05 07 01 00 00 01 05 F4 01 AD` |

If only the ID is changed, the original sends all twelve packets all the same, with the old values. A copy that writes only what was changed sends the first row and the last. Both are right, because each packet that is sent has the original's bytes and its place in the order.

The fourth group tries the edges. Where only one result is given, original and good copy agree:

| Do | Expected |
|---|---|
| Start the tool while the board driver runs, and leave the notice open | no message on `/ros_robot_controller/enable_reception` until OK is pressed |
| Read a servo that stands at -20 | "Current angle" shows -20, the slider goes to 0, and a move to 0 with time 0 goes out |
| Read a servo with a temperature limit of 45, press "Setting" | original: 50 is stored. Good copy: 45 stays, and the window says why |
| Read a servo with voltage limits 4500 and 14500, set only the lower one to 50 (5000 mV), press "Setting" | 5000 and 14000 go out: `AA 55 05 06 34 05 88 13 B0 36 31` for a servo with ID 5, then the question; no `Failed!` from a stand-in that cuts as the board does |
| "Default" with two servos, IDs 1 and 7 | original: both take ID 1. Good copy: it finds two and writes nothing |
| Let the servo stop answering after its new offset was stored | 31 questions for the offset, 10 ms apart, then `Failed!`; no packet for the temperature limit |
| Type `-` into the ID field | original: the program ends. Good copy: it waits for the digit |

How this is known: worked out from the maker's code; packets computed on 2026-12-29; the tool was not run.

## What a rebuild should not copy

These faults matter to someone who writes the tool again; the first two can cost a servo its settings:

- "Default" and the ID slider reach address 254 without counting the servos first.
- "Setting" stores the value of a slider that could not show what the servo held.
- The servo test goes on speaking to the old ID.
- A lone minus sign or an empty field ends the program.

## What it must copy to stay compatible

- The bytes of each packet, and the order of those that you send, because an offset that is not stored after it is tried is lost without power.
- The proof after each value, because a servo that does not answer looks like one that obeyed.

**Next:** [the color tool and the picture collector](desktop-tools-camera-programs.md), the two windows that show the camera.

## Open questions

Nothing is open that you need for your own tool. How the original behaves with a servo was not tried.

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, servo sockets
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 13
- [Qt 5.15.3](https://github.com/qt/qtbase/tree/v5.15.3-lts-lgpl) ([details](../overview/references.md#qt-qtbase-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
