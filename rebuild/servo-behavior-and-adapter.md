<!--
title: Servo behavior and bus adapter
description: "How a servo acts on commands, limits and faults, and how to reach it alone -- rules of behavior, delays and errors for a simulation, two adapter circuits without the control board, tests of a packet library."
part: rebuild
status: draft
order: 17
group: Hardware
-->
# Servo behavior and bus adapter

A bus servo decides for itself how it carries out a command: when it starts, where it stops, and when it lets go. Every program that moves the robot counts on these habits, and so does any
library, simulation or other servo model that takes the original's place. This page describes them, and two small circuits that reach a servo with the control board left out. The servos are bought; the circuit is what
you may make. Remember two things: no write is ever answered, and a servo goes on pushing toward its last target until it is told otherwise.

The rules come from the maker's documents and examples, from tests by other owners, and, for work without faults, from readings on the examined robot. No fault was provoked there on purpose, and neither circuit was built for this page. What a blocked servo does
is [not known](#open-questions), and how soon a servo answers was timed only through the control board, not on the wire.

Read first: [servo bus protocol](../api/servo-bus-protocol.md) for the packets, and [servo set-up](servo-setup.md) for the settings that these rules speak of.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the two ways to a servo. On the robot the control board does what the adapter does here: it joins the two wires of a serial port to the one wire of the servo bus.

```mermaid
flowchart TB
  pc["Your computer"] -->|"USB cable"| board["Control board"]
  pc -->|"send wire and<br/>receive wire"| adapter["Adapter"]
  board -->|"one wire"| servo["Servo"]
  adapter -->|"one wire"| servo
```

## How a question reaches a servo and comes back

Follow one question through an adapter: where does servo 1 stand? Your program opens the gate toward the bus and writes six bytes, `55 55 01 03 1C DF`. Each byte takes 87 microseconds, so the packet is on the wire for 0.52 ms.

Then the program must turn round at once. It closes the gate that sends and opens the one that listens, because the answer comes on the same wire. The servo with ID 1 replies `55 55 01 05 1C F4 01 E8`: position 500, the middle of its range. These positions are counts, 0 to 1000 over 240 degrees.

A command to move would have ended earlier. The servo carries it out and says nothing.

This has two consequences. A program learns whether a joint arrived only by asking. And an adapter that turns round too late can miss the answer.

How this is known: the exchange from the [servo bus protocol](../api/servo-bus-protocol.md#how-a-servo-is-asked-and-answers); the bytes and times are worked out.

## How a servo behaves

Behind the wire the servo follows a few rules of its own.

### Moving and holding

These six rules cover normal work, from power-on to standing still:

1. **At power-on** the servo waits without holding force until it gets a command. It answers reads at once.
2. **On a move command** (0x01) it starts at once and turns at even speed, so that it arrives after the given time. With time 0, or a time too short, it goes as fast as it can. The command also makes a released servo
   hold again, and a servo that has not held since power-on takes hold in the same way.
3. **On a second move command** it drops the first and goes to the new target. The robot relies on this: while it walks, a new target comes about every 22 ms with a move time of 20 ms.
4. **Outside its position limits** it goes to the nearer limit and stays there. The limits bind commands, not readings: a shaft turned beyond the range by hand is still reported. A limp leg servo of the examined robot read about -9, and one HX-12H elsewhere read -190. A limp servo that lies beyond a limit turns to that limit as soon as it gets a move command, even one to the place where it lies.
5. **Without further commands** it keeps its last target and pushes toward it. With all programs stopped, 23 of the 24 servos of the examined robot stood within 10 counts of the start pose, in each of two readings. The odd one was an arm servo some 120 counts away, 22 in the first reading and 20 in the second; why is not known. All 24 were holding.
6. **On a stop** (0x0C) it halts at once and stays at the angle where it is. So a stopped servo holds; only 0x1F with 0 lets it go.

How this is known, beside the [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4 and the [HX-35H manual](../overview/references.md#maker-hx-35h-user-manual) pages 18, 23 and 24:

- Rule 1: [measured](../evidence/2026-12-30-servo-holding/README.md) on all 24 servos of the examined robot about a minute after power-on; the first seconds were not watched. The protocol gives 0 as the default of the holding state, and the maker's examples in the [servo folder](../overview/references.md#maker-servo-folder) print 0 for a servo that has not moved yet. Its guide for STM32 boards shows a servo with 1, and does not say whether it had moved.
- Rule 2: that the command makes a limp servo hold is [measured](../evidence/2026-12-30-servo-holding/README.md) on all 24 servos. The maker's teaching examples count on it too: they release a servo, let you turn it, and then only send positions.
- Rules 3 and 5: measured on the examined robot.
- Rule 4: [measured](../evidence/2026-12-31-servo-limits/README.md) on servos 21 to 24 of the examined robot, most likely HX-12H. They got to within 3 counts of the limit, except two that stopped 14 and 9 counts before the upper one ([farthest positions](../evidence/2026-12-31-arm-joint-ranges/motor-test.csv)). Another owner saw an HX-12H with the limits 380 and 800 turn every lower command into 380 ([servo map](../overview/references.md#rospider-2nd-servo-map)). In a picture of the HX-35H manual a servo with the upper limit 750 stands at 742 after the command 1000.
- Rule 6: the protocol, command 12, says that it stops at the angle it has reached; that it goes on holding there is inferred.

### Faults and reads

The next rules say what happens when something goes wrong, and when a servo speaks:

- **Too hot, or outside its voltage limits,** it switches its motor off, flashes its light if that alarm is chosen, and works again when it is back inside. The protocol states the return for heat only; for the voltage it is inferred.
- **Blocked,** it flashes its light if that alarm is chosen. Whether it lowers its force is not known; count on 3 A and heat.
- **On a read** it answers itself, never to address 254, which reaches all servos, except for the ID. No write is ever answered.

In six cases it is not known what the servo does, so go around them in your own program:

| Case | What to do |
|---|---|
| a wrong checksum, an unknown command, or a value out of its range | expect silence, and never send such a value: refuse it before it goes out |
| the bare hold command (0x1F with 1) after a release and a turn by hand: the servo may stay or turn back. Two servos that had moved by at most 2 counts stayed | [take hold](#take-hold-without-a-jump) by a move instead |
| new limits that leave out the place where the servo stands: it may stay or turn | set limits only while the servo is off the robot |
| an offset together with position limits and readings: both may count before or after the offset | keep offsets within 30 counts, and look at the end stops of servos 19 and 21 to 24 again after trimming |
| the offset that a read (0x13) returns while a new one is tried but not yet saved: the one in use or the stored one | prove a saving by switching the servo off and on, not by a read alone |
| a prepared move (0x07) after a stop, a release, another move or power-off: it may still wait | send the start (0x0B) directly after the prepared moves, and none without them |

How this is known: the same protocol and manual pages as for the six rules above. The advice in the table is this spec's own.

### Take hold without a jump

After a release the joint may stand anywhere, and a target far away would make it jump. So read the position, then send exactly that position with a time of 1000 ms, and only then other targets. On the examined robot all 24 limp servos took hold this way and stood within 1 count of their place about a second later ([measured](../evidence/2026-12-30-servo-holding/README.md)).

<!-- BEGIN GENERATED hazards id=limp-joint-beyond-limit-moves form=short -->
- HAZARD: A limp joint that lies beyond the limits stored in its servo turns to the limit by itself as soon as it is ordered to the place where it lies. ([full text](../api/servo-control.md#take-hold-again-without-a-jump))
<!-- END GENERATED -->

So compare the position with the stored limits before you send it, and keep hands clear of a joint that lies beyond one. In two trials servo 21 went from count 4 to 45 and 48 within a quarter of a second; its limit is 50.

If you use the maker's library for releasing and holding, beware of its names:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

### Figures for a simulation

A simulated servo that follows the rules also needs delays and errors. On the examined robot these were measured, with commands sent straight to the control board:

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:position notes=no -->
| What was measured | Robot | Result |
|---|---|---|
| from a position command to the first movement seen, empty gripper (servo 24) | feet in the air | 41 to 59 ms, middle 49 |
| the same, 20 other joints, one at a time | feet in the air | 17 to 261 ms, mean 110 |
| distance from the target after a single move, 20 joints | feet in the air | 0 to 1.2 degrees (0 to 5 counts), mean 0.4 |
| distance from the target at rest, 18 leg servos | feet in the air | median of each servo 0 to 0.6 degrees, largest 1.6 |
| distance from the target at rest, the six upper leg servos | standing | median of each servo 0 to 2.3 degrees, largest 3.5 |
| distance from the target at rest, hips and lower legs | standing | median of each servo 0 to 0.6 degrees, largest 2.8 |
| how much nearer to the body the feet are than ordered | standing | median of each leg 0 to 3.9 mm, largest 5.6 |
| delay behind a stream of targets, 18 leg servos, feet in the air | feet in the air | 80 to 100 ms; 0.4 to 0.8 degrees (root mean square) remain |
| delay behind a stream of targets, 18 leg servos, walking | walking | 80 to 110 ms; 0.6 to 1.6 degrees (root mean square) remain |
| lasting distance of the upper leg servos from their targets | walking | median of each servo 0.3 to 1.6 degrees, toward a lower body |
| largest distance of a leg servo from its target in motion | walking | 4.1 degrees on tiles, 5.3 once on carpet; 95 percent below 2.1 |
| farthest past the last target when a stream of targets stops, leg servos, feet in the air | feet in the air | 2.0 degrees (8 counts); 95 percent below 0.9 |
| farthest past the last target when a stream of targets stops, leg servos, standing and walking | standing and walking | 1.1 degrees (5 counts); mostly the joint stops short |
<!-- END GENERATED -->

Let a simulated servo lag by 0.1 s, rest up to 6 counts beside its target, and give way by 1 to 2 degrees in a loaded upper leg. That comes close to the figures above (proposal). How each figure was measured is on [servos at work](../hardware/servos-at-work.md#how-closely-a-joint-follows-its-target).

Another team measured single steps on its own robot, with the legs in the air:

| Quantity | Value |
|---|---|
| from command to first movement | 20 to 30 ms |
| 80 counts at full speed, 90 percent reached after | 113 to 123 ms |
| mean speed in that step | 3.0 to 3.6 rad/s; the manual says 5.8 |
| overshoot | 6 to 13 counts |
| smallest step that moves it | about 3 counts; longer moves stop 2 to 4 counts short |
| one read through the control board | 2.7 ms on average; the packets themselves take 1.2 ms on the servo wire |
| reading 17 servos | 46 ms; with a move command to all in each round 62 ms |

On the examined robot one read through the control board took 2.1 ms in the middle, 1.8 to 4.5 ms in all, and each servo in a move 1.00 ms. About one question in 4,700 brought no value although the servo was healthy. Let a simulation do the same, because a program that never
meets a lost answer there fails on the robot; [all the figures](../api/control-board-serial-protocol.md#timing) are with the serial protocol.

The stop short of the target matters on a standing robot too: a servo that rests a few counts away keeps pushing and grows hot. In that team's robot servo 19 rose from 64 to 67 degrees C while standing still, and cooled to 45 after its present position was sent as the new target.
On the examined robot the same servo rose from 40 to 61 in three minutes, 3 counts short, and stayed below 30 in later stands in which it was sent its present position ([figures](../hardware/servos-at-work.md#how-warm-a-servo-gets)).

The two lists do not contradict each other. The other team counted 6 to 13 counts of overshoot in steps of 80 counts at full speed; the 8 counts at most of the examined robot belong to a stream of small steps that stops.
The first movement took 20 to 30 ms there and 41 to 59 ms here. What counted as first movement there, and with which move time, can explain this (inferred).

How this is known: [measurements of a student team](../overview/references.md#rospider-2nd-robot-measurements) section 14; the 1.2 ms computed; on the examined robot measured on 2026-12-30 and
2026-12-31 with [another program than the maker's](../overview/as-examined.md#readings-under-another-system), the times of reads and moves and the lost answers in [this capture](../evidence/2026-12-30-control-board-timing/README.md).

### How much of a step the legs make

In a walk these small errors add up, so a simulated leg should not make the whole step either. On the examined robot the joints made about 95 percent of an ordered step while the feet hung in the air. On tiles the
weight hardly changed that. On carpet they made less, and least to the side.

<!-- BEGIN GENERATED table file=data/hardware/servo-measurements.yaml columns=name,state,result where=group:step -->
| What was measured | Robot | Result |
|---|---|---|
| share of an ordered step that the leg joints make | feet in the air | 94 to 95 percent |
| the same, on tiles | walking | 93 to 96 percent |
| the same, on carpet | walking | 87 to 90 percent; 78 percent sideways |
| height to which the feet are lifted, by the angles read | walking | 17 to 24 mm where 25 were ordered; 6 to 10 mm where 12 were ordered |
| fastest turn of a lower leg servo, mean over 0.1 to 0.17 s | walking | 2.0 to 2.8 rad/s, depending on servo and floor |
| distance of the leg servos from a target that moves at 2 to 3.2 rad/s | walking | 3.4 degrees at most; 95 percent below 2.5 |

- **the same, on tiles:** Uncertain by about 3 percent. At 0.11 and 0.15 m/s the joints were read too seldom for the quick steps: between 88 and 98 percent. The robot itself covered less of the ordered way, because more is lost between foot and floor (hardware/specifications.md, section "The floor decides too").
- **the same, on carpet:** Uncertain by about 3 percent. The robot itself covered less of the ordered way, because more is lost between foot and floor (hardware/specifications.md, section "The floor decides too").
- **height to which the feet are lifted, by the angles read:** Calculated from the servos' readings and the lengths of the maker's robot model, above the floor on which the other feet stand. With the feet in the air 21 to 24 and 11 mm.
- **fastest turn of a lower leg servo, mean over 0.1 to 0.17 s:** Not the limit of the servo, which was not tried. Each joint was read only about 6 times a second, so a shorter peak does not show.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Two things follow. A model that lets each joint reach its target walks too far, already before a foot slips. And a foot clears less than ordered: at 12 mm some feet rose only 6, so order more where the floor is uneven or soft.

The speeds say what a replacement servo must at least reach: 2.8 rad/s in a lower leg on a battery of 11 to 12 V. That is below the 3.0 to 3.6 rad/s that the other team measured, and the targets were followed.

How this is known: worked out from the positions that the servos reported on 2026-12-31, while the computer ran another system than the maker's and another program than the maker's held the serial port
([tables](../evidence/2026-12-31-servos-under-weight/README.md)). The gait was that program's own, so take the shares as figures for the servos and not for the maker's walk. That carpet holds the feet back is likely but not proven.

## Talking to a servo without the control board

An adapter also reaches the commands that the control board never sends, such as those for the servo's light, its alarms and motor mode, in which it turns without end. The bus runs at 115200 baud, 8 data bits, no parity, one stop bit, with one wire for both directions. A plain serial port has two wires, so a small circuit must switch between sending and receiving.
Its core is a 74HC126, a chip with several gates, each of which passes a signal only while its enable pin is high:

```mermaid
flowchart LR
  tx["Serial output"] --> g1["Gate 1"]
  g1 --> wire["Bus wire"]
  up["3.3 V"] ---|"1 kiloohm"| wire
  wire --> g2["Gate 2"]
  g2 --> rx["Serial input"]
  wire <-->|"100 ohm"| pin["Servo, pin 3"]
```

A swapped wire here can put 11 V on the port of your computer. So build it with everything unplugged, and prove it with the meter before a computer hangs on it: servo and computer unplugged, supply at 11.1 V with its current limit at 0.3 A, no contact on the computer's side and no point of the bus wire may show more than the logic voltage, 3.3 V in this circuit and 5 V in the second. Then switch off, plug the servo in, raise the limit to 3.5 A, and join the computer last (not tried).

Build it like this:

- Supply the 74HC126 with 3.3 V. Lead the serial output through one gate onto the bus wire, and the bus wire through a second gate to the serial input.
- Put 100 ohm between the gates and the servo socket, and pull the wire up to 3.3 V through 1 kiloohm.
- Join the grounds. The servo's supply comes straight from the 11.1 V source, never from the 3.3 V side.
- Pin 1 of a servo is ground, 2 the supply, 3 the bus. **Go by the key of the plug, never by left or right,** because the sockets of the models are mirrored ([servo sockets](../hardware/servos.md#sockets-of-the-servos)).

To send, raise the enable pin of gate 1, the output enable, and lower that of gate 2, the input enable. Write the packet and wait until its last bit has left (87 microseconds for each byte). After a read command swap the two enables at once, and wait for the answer. The
control board waits 5 ms, as does the maker's example for the Raspberry Pi. Its example for the Jetson Nano waits 10 ms, the one for the ESP32 50 ms.

**In a library of your own allow 50 ms** through a USB adapter, because the USB link adds a delay of its own to that of the servo (advice, not measured). Go on as soon as the whole answer is there. Take a servo as silent after three misses; the maker's Jetson example tries ten times and more. With an adapter whose input always listens you receive your own bytes first and must drop them.

How this is known: the circuit is that of the control board ([servo bus circuit](../hardware/control-board.md#servo-bus-circuit)), and the maker's
[driving circuit guide](../overview/references.md#maker-servo-driving-circuit-guide) pages 2 to 6 recommends the same buffer at 3.3 V; waiting times from the firmware file and the maker's examples in its
[servo folder](../overview/references.md#maker-servo-folder). How soon a servo begins to answer was not measured; the 2.1 ms for a whole read leave it about
0.9 ms or less in the middle case (inferred).

### Two output pins switch the gates

Something must work the two enable pins, and a serial port has no line that does this by itself. The first of the maker's two ways uses two output pins of the computer:

| Maker's example for | Serial port | Output enable | Input enable |
|---|---|---|---|
| Jetson Nano | `/dev/ttyTHS1` on the header | GPIO 27 (header pin 13) | GPIO 17 (header pin 11), both by their Broadcom numbers |
| ESP32 | pin 12 to send, 35 to receive | pin 14 | pin 13 |
| Raspberry Pi | `/dev/ttyS0` on the header | header pin 13 | header pin 7 |

On this robot the port `/dev/ttyTHS1` belongs to the lidar, so do it on another computer. Swap the pins only after the port reports that everything is sent (`flush()` in pySerial). Do not copy the timing of the maker's examples for the Jetson and the Raspberry Pi. They sleep 0.34 ms after handing over a read command that needs 0.52 ms on the wire, and work only through the delays of the computer. That for the Raspberry Pi also takes what came in without testing its checksum or ID.

How this is known: pins and times from the maker's examples in its [servo folder](../overview/references.md#maker-servo-folder), read and not run.

### The data itself switches the gates

The second way is that of the maker's debugging board. The computer then needs only the two data lines, and any USB serial adapter with 5 V levels will do. A CH340C makes the serial port, at 115200 baud, 8 data bits, no parity. The rest is one 74HC126 at 5 V and one transistor:

| Part of the debugging board | Connection |
|---|---|
| third gate used, always open | in: send line of the CH340C; out: `S`, the buffered send line |
| transistor 8050 | base through 10 kiloohm on `S`, emitter to ground, collector to `E` with 1 kiloohm up to 5 V: `E` is `S` turned over |
| output gate | in: `S`; enable: `E`; out: servo wire, with 1 kiloohm up to 5 V |
| input gate | in: servo wire; enable: `S`; out: receive line of the CH340C |

Follow one bit. A 0 opens the output gate and pulls the wire low. A 1 closes it, and the resistor lifts the wire. So the board lets go of the wire by itself in every 1 and whenever it rests, and a servo can answer at any moment. The input gate is shut during each 0 that you send, so your own bytes do not come back. Therefore do not throw away a fixed number of bytes after each question, because you would lose the head of the answer. Look for `55 55` and a right checksum instead; a stray byte before it then does no harm.

Feed the 5 V from the servo's supply through a regulator (the maker uses an AMS1117-5.0) and join the grounds.

How this is known: the maker's [drawing of the debugging board](../overview/references.md#maker-servo-debug-board-schematic). That nothing comes back is inferred from it, and it explains the [lost bytes](../api/servo-bus-protocol.md#documents-and-libraries) that another developer met with this board, version 2.5.

### Do not mix the two levels

The two circuits lift the wire to different levels, 5 V here and 3.3 V on the robot's control board. The maker sells both for these servos, so a servo listens to either (inferred). But how high a servo drives the wire in its answer is not known. **Give a circuit with 3.3 V inputs the 100 ohm resistor and the
[clamping diodes](../hardware/control-board.md#servo-bus-circuit) of the control board,** and put no resistor to 5 V on the robot's own bus.

How this is known: the two drawings named above.

## Check your copy

Test your library before a servo hangs on it. Give it these jobs, for servo 22 unless the row says otherwise, and compare the bytes on the servo wire:

| Test | Expected result |
|---|---|
| Read the position limits | `55 55 16 03 15 D1`; the answer `55 55 16 07 15 50 00 D4 03 A6` means 80 and 980 |
| Read the voltage limits | `55 55 16 03 17 CF`; the answer `55 55 16 07 17 94 11 B0 36 40` means 4500 and 14000 |
| Read the temperature limit | `55 55 16 03 19 CD`; the answer `55 55 16 04 19 46 86` means 70 |
| Set the offset to -5 | `55 55 16 04 11 FB D9` |
| Decode the position `55 55 01 05 1C FB FF E3` | -5, not 65531 |
| Your library asked to send position 1001, offset 126, temperature limit 40, limits 500 and 400, or an ID to address 254 | it refuses, and nothing goes out |
| Read the position of servo 1; the port delivers `55 55 01 03 1C DF`, your own question, and then `55 55 01 05 1C F4 01 E8` | 500 |
| The same, but the port delivers the answer alone | 500 again; a library that always drops six bytes fails here |
| The same, but the answer comes from servo 2: `55 55 02 05 1C F4 01 E7` | no value for servo 1 |
| An old answer, `55 55 01 05 1C 58 02 83`, waits in the port before you ask; after the question comes `55 55 01 05 1C F4 01 E8` | 500, not 600: empty the input before each question |
| Give the servo the ID 253, then 0 | `55 55 16 04 0D FD DB` and `55 55 16 04 0D 00 D8`: both are legal, though this robot uses 1 to 24 only |

How this is known: the bytes are computed.

**Next:** [small devices](small-devices-integration.md), the last parts to prepare, or [control board firmware design](control-board-firmware-design.md#the-servo-bus) for the same exchange inside the control board. Through an adapter you can also
[give a servo its settings](servo-setup.md#set-up-one-servo).

## Open questions

You can drive a servo without these answers. They matter if you want to imitate a servo in every detail or to run it in motor mode.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How a servo behaves:** with a logic analyzer on the bus wire and one servo of each model, note the time from the last bit of a read command to the first bit of the answer, and the voltage of the wire at rest and while the servo answers.
- TODO(robot-on): **How a servo behaves:** send one spare servo a read command with a wrong checksum, one with the unknown command 0x30, and a move to 1200; note whether it answers or moves.
- TODO(robot-on): **How a servo behaves:** with one spare servo off the robot: release it, turn the horn by 100 counts, send the bare hold command, and note whether it stays or turns back; then set position limits that leave out its present place, and note whether it turns.
- TODO(robot-on): **How a servo behaves:** with one spare servo on a debugging board: read the last move (0x02) before any move; prepare a move (0x07), then send a stop, a release or another move before the start (0x0B), and note whether the prepared move still runs; send a start with none prepared.
- TODO(robot-on): **How a servo behaves:** with one spare servo of each model on a debugging board, fixed to the bench and with nothing on its shaft: motor mode at speeds 100, 500 and 1000, in this order, for ten seconds each (to end it in any case, switch its supply off), counting turns and noting the sense of rotation seen from the driven side; whether position limits still hold; and what it does when it goes back to position mode.
- TODO(ask-maker): **How a servo behaves:** what each model does when its shaft is blocked: whether it lowers its force or switches off, after how long, and how it recovers.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4
  - section 4, command 31
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual)): pages 18, 23 and 24
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](../overview/references.md#maker-servo-folder))
- [Servo debugging board schematic](https://drive.google.com/drive/folders/1QYqTrM3dYajJ5f5t7PsK_riE_VOobWUt#Schematic%20Diagram%20for%20Debugging%20Board.JPG) ([details](../overview/references.md#maker-servo-debug-board-schematic))
- [Servo driving circuit guide](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf) ([details](../overview/references.md#maker-servo-driving-circuit-guide)): pages 2 to 6
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) ([details](../overview/references.md#rospider-2nd-servo-map))
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements)): section 14

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
