<!--
title: Wiring
description: "Every cable of the robot and where its two ends go -- drawing, table of all cables, servo chains, wires, colors, lengths and plugs."
part: hardware
status: draft
order: 4
group: Power and wiring
-->
# Wiring

The robot's cables carry the battery's current and the computer's orders to every part, and bring back what the sensors see. Eight
cables join the boards and devices, and 24 more feed the servos, the motors in the joints, one to each. The battery, the servos and the display hang on the
[control board](control-board.md), the maker's board that drives the servos. The depth camera and the lidar hang on the [computer](computer.md) instead. Two cables
join these two boards, one to feed the computer and one for data. Remember one thing before you touch a plug: the control board has two sources of power, the battery
and that data cable. The power switch cuts neither off completely, so pull both. What each supply feeds and what limits it is on [power](power.md);
this page follows the cables.

This page rests on the maker's manual, schematic, installation guide and assembly videos. The examined robot has not been opened. One photograph of its left
side, taken on 2026-12-27 and not published yet, shows some of its cables; none was measured or traced from end to end. The maker's pictures show other robots, some with another computer. The order of the servos inside a leg is inferred.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

The drawing shows every cable with the socket at each end. Look first at the two lines between the computer and the control board: their sockets, `5V5A-OUT` and `UART`, are both
USB-C and look alike, but one supplies the computer and the other carries its data.

![Every cable of the robot, with the socket at each end, the voltage on each supply line and the eight servo chains](../images/wiring/cables-and-sockets.svg)

## How the battery's current reaches every part

Follow the current from the battery. It enters the control board through the battery cable, at the screw terminal `J8`, and passes the power switch. Behind the switch it
divides.

The first part goes on at battery voltage, 11.1 V by name and up to 12.6 V when the battery is full, to the ten servo sockets, `P1` to `P10`. A cable takes it from there to the first servo of a leg, a second cable from that
servo to the next, and a third to the last one. Such a row of servos is a chain. Each of these cables has three wires: ground, supply and the servo bus, the single line on which all servos hear their orders.

The second part is turned into 5 V for the computer. It leaves through the socket `5V5A-OUT`, and the computer supply cable brings it to the round supply socket of the computer. From
the computer it goes on with the data: over USB to the depth camera, through the [expansion board](expansion-board.md) to the lidar, and over the control
board data cable back into the control board, at the socket `UART`. The computer's orders to the servos take that last cable too.

A third part becomes a second 5 V, for the control board itself. The display and the gamepad's receiver live on it. The data cable can feed this supply as well ([power tree](power.md#power-tree)).

This has three consequences:

- The first cable of a servo chain carries the current of every servo behind it.
- A computer that runs from a wall supply keeps the control board under voltage through the data cable, even with the battery out, although the board may not answer then ([why](power.md#what-the-data-cable-keeps-alive)).
- A servo cable works in any servo socket that its plug fits, because all ten sockets are joined.

How this is known: the circuit from the [maker's schematic](../overview/references.md#maker-schematic) sheets 1 and 2; the cables from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1.2, section 1.2.2 and section 1.8.2.1. A chain's order inside the leg is inferred.

## Before you pull a plug

Because current comes in from two sides, switching off is not enough. Take both sources away, in this order, before you unplug or replace any cable inside the robot. The steps come from the teardown plan and have not
been carried out on the examined robot.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

1. Unplug the charger. Set the robot on a stand and support the arm.
2. Shut the computer down and switch the robot off, as [operations](../software/operations.md#shut-down-and-switch-off) describes. If the computer runs from a wall supply, unplug that too.
3. Take the battery off as layer 2 of the [teardown plan](../teardown/teardown-plan.md#layer-2-the-battery-and-power-gate) describes in its steps 4 to 8.
4. Pull the data cable between the computer and the control board, because a running computer [keeps the board under voltage](power.md#what-the-data-cable-keeps-alive) through it.
5. Prove with a meter that no voltage is left. Steps 9 to 11 of the same layer say where to measure and how the power switch must stand. Every reading must be below 0.5 V. If one is not, wait a minute and measure again.

Now you may pull the plug you came for. Mark it first, because the wires of the servo cables are all black and do not tell you what went where.

To undo the steps, put every plug back into its own socket, but do not join the battery before you have looked for a short circuit. The order is in
[layer 10](../teardown/refitting-and-first-power-on.md#layer-10-refitting-and-first-power-on-body-still-open) of the teardown plan, which applies also if you opened the robot for one part only.

How this is known: the limit of 0.5 V is that of the teardown plan. The color of the servo cables is from the photographs in Hiwonder's manual, chapter 1, section 1.2.1.2 and section 1.3.2.2.

## All cables

With the power gone, you need to know where each plug belongs. The first table below holds the cables that only bring a supply, the second those that carry data. The servo
cables have [a section of their own](#servo-cables). Two parts need no cable: the expansion board sits on the computer's 40-pin header, and the gamepad's receiver plugs straight into the control board.

Both tables use short names. `computer-carrier` is the computer's carrier board, the one that holds the USB sockets; `radio-card` is its Wi-Fi and Bluetooth radio; `sound-device` is the [voice device](sound.md), through which the robot hears, and which only some kits have.

### Supply cables

Two cables bring nothing but a supply. The first feeds the computer, the second the whole robot:

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,from_board,from_connector,to_board,to_connector where=group:power -->
| Cable | From | Connector | To | Connector there |
|---|---|---|---|---|
| computer supply cable | control-board | 5V5A-OUT | computer-carrier | round supply socket (barrel jack) |
| battery cable | battery | plug between the battery and the robot | control-board | J8 |

- **computer supply cable:** A cable from USB-C to a round plug. Not the socket that the manual lists for Jetson Orin computers. At the reading of 2026-12-29 the control board did not feed the computer; a wall supply did, through a cable that is not recorded. On 2026-12-28 the USB-C end of this cable was moved to an outside supply. A USB-C source gave nothing, a USB-A socket with an adapter started the computer (reported by its owner).
- **battery cable:** The manual's photographs show the red wire at the screw next to the charger jack and the black one at the other screw. The pictures are of the maker's robots, not of the examined one.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

If you replace the battery cable, find plus with a meter before you join it, because the schematic shows nothing that protects the board from a reversed battery.

The charger is not part of the robot's wiring, but it joins the board at the same two contacts as the battery. Its round plug goes into the round jack `DC-IN` of the control board, and only while the robot is off:

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](power.md#charge))
<!-- END GENERATED -->

How this is known: Hiwonder's manual, chapter 1, section 1.2.2.4 and section 1.3.1.2. The missing protection is read from the schematic, sheet 2.

### Do not mix up the two USB-C sockets

The computer supply cable starts right beside the data cable, and this is where a mistake is easiest. **The control board has two USB-C sockets that look the same.** The print on the board
names them `5V5A OUT` (`5V5A-OUT` in the schematic) and `UART`; in the robot `UART` is the front one. If the data cable is in the wrong one, the computer does not find the control board, and the robot's driver does not start.

You can tell the two cables apart at the computer's end: the data cable ends in an ordinary USB plug, the supply cable in a round one. No other cable belongs in the supply socket:

<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->

A robot with a Jetson Orin computer has another supply cable. It starts at a servo socket and carries battery voltage. **Never use that cable on a Jetson Nano**, which takes 5 V:

<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage form=short -->
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

All other sockets of the board are under [its connectors](control-board.md#connectors).

How this is known: both cables of a robot with a Jetson Nano from the [computer installation guide](../overview/references.md#maker-control-board-installation-guide) page 3, and the Orin's cable from page 1 of the same guide. An owner of the Orin Nano version
reported the mix-up and what follows from it ([forum topic 244](../overview/references.md#maker-forum-topic-244)).

### Data cables

The data cables start at the computer, at the expansion board on top of it, or at the control board. All but the antenna lead bring their device its supply as well.

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,from_board,from_connector,to_board,to_connector where=group:data notes=no -->
| Cable | From | Connector | To | Connector there |
|---|---|---|---|---|
| control board data cable | computer-carrier | USB socket, upper right | control-board | UART |
| depth camera cable | computer-carrier | USB socket, upper left | depth-camera | USB socket of the camera |
| lidar cable | expansion-board | lidar socket | lidar | lidar socket |
| display cable | control-board | P02 (inferred) | display | unknown (photograph it during the teardown) |
| voice device cable | computer-carrier | USB, lower right socket | sound-device | USB-C (Hiwonder's document) |
| antenna lead of the radio card | radio-card | antenna socket | antenna plate | unknown (photograph it during the teardown) |
<!-- END GENERATED -->

Put each USB plug back into the socket where it was. The computer's sockets hang on one USB hub, a splitter on its carrier board, and there the depth camera answers on port 1 and the control board on port 3. The computer names some devices by such a
port ([USB tree](../rebuild/wiring-harness.md#data-cable-and-the-usb-tree)). The voice device is one of them: it gets its name only on port 3 or 4, so elsewhere its programs do not find it (inferred). The control board's name, `/dev/rrc`, does not depend on the socket
([device names](../software/configuration.md#stable-device-names)).

The lidar does not send its data over USB. The data reaches the computer on the serial port `ttyTHS1`, a plain data line on the header under the expansion board. The lidar's own socket has four contacts, and they stand in another order at the
expansion board (inferred). So do not replace this cable by a straight one, because that would put 5 V on a signal contact ([lidar](lidar.md#connector-and-cable)).

The display hangs on the control board. The manual's block diagram joins the two by I2C, a bus of two signal wires for small parts. The cable itself has not been seen, and the socket `P02` is inferred.

The voice device needs one cable, in the Advanced and in the Ultimate kit alike. The housing of the microphone array has one USB-C socket underneath, although its bare boards have two USB connections. On the examined robot the device was not plugged in.

The antenna lead is a conclusion, not something seen. The maker mounts an antenna plate beside the computer, and the only radio of the robot is the card in the carrier board, so a lead must join the two (inferred). There are most likely two, because the radio [received and sent two streams at once](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/wifi-link-and-delay.txt), and that takes two antenna paths (inferred).

How each cable runs through the body, and how to make it, is on [wiring harness](../rebuild/wiring-harness.md).

How this is known: Hiwonder's manual, chapter 1, section 1.2.1.2, section 1.8.1, section 1.8.2.1 and pages 10, 24 and 27. The hub's ports, the rules for names and the lidar's serial port were read on the examined robot on 2026-12-29; which socket is
which port was not traced. `P02` and the antenna lead are inferred.

## Servo cables

The remaining 24 cables feed the servos. There is one for each servo, because each gets its supply and its orders through exactly one cable. The board has only ten sockets, so at
least some servos must pass both on to the next.

Each leg most likely has a chain of its own: board, hip, upper leg, lower leg. Counted from the body outward, leg 1 (left front) holds servos 5, 3 and 1. Each leg farther back adds 6 to these numbers, and the right side adds 1.
So the right rear leg holds 18, 16 and 14; the drawing at the top shows all six. The legs most likely take the six sockets under the board, each on its own side of the robot.

The arm and the turntable use the sockets on the top, and here robots differ. By the maker's manual servo 20, the first of the arm, is fed from the front one of the outer two sockets, and servos 21, 22, 23 and 24 most likely hang behind it in that order. Servo 19, under the turntable, then has a cable of its own.
On the examined robot servo 19 hangs on the board and servo 20 on servo 19, so that all six are one chain. Two loose cables come from under its turntable for this: one with a PH2.0 plug for the board, one with a 5264 plug for servo 20. Either way works, because all sockets are one bus. Never join both ways at once.
The cable from servo 23 to servo 24 passes the wrist, which turns, so it needs the longest loop.

If a servo cable ends up in another socket of the same kind, the same servo still answers, because all sockets of the board are joined. A servo knows its orders by its ID, the number stored in it ([servos](servos.md)). The full list of [every servo cable](#every-servo-cable) is under Reference.

How this is known: the joined sockets from the [maker's schematic](../overview/references.md#maker-schematic) sheet 2. The chains are inferred from the number of sockets and from the loops at the joints in the maker's pictures. Only the arm's first cable is shown plugged in, in Hiwonder's manual, chapter 1, section 1.2.1.2. The two cables of the examined robot were seen on its photograph of 2026-12-27; that they lead from servo 19 was reported by its owner.

## Wires, colors and lengths

If you have to replace a cable, these are the facts you can order by, and there are few. Only the servo cables and the battery cable are known well enough to describe.

A servo cable is flat, has three black wires and joins equal contacts (inferred). Because the wires look alike, check a cable of your own with a meter: turned round at one end it [joins ground to signal](servos.md#sockets-of-the-servos).
The lengths fitted are not known. The maker's spare cables are 160 and 200 mm long.

The battery cable has two wires, red and black. Red meets red and black meets black at its plug, but check the polarity with a meter all the same.

Three lengths can be given for the others, all inferred: about 220 mm for the control board data cable, 550 mm for the depth camera's and 280 mm for the voice device's. The display cable most
likely has four wires that join equal contacts. The lidar's cable has four black wires at the expansion board, seen on the examined robot. Wire colors are known for no other cable, and the wire gauge for none. The [full table](#wires-of-every-cable) is under Reference.

How this is known: the servo and battery cables from Hiwonder's manual, chapter 1, section 1.2.1.2 and section 1.3.2.2, and the maker's videos. That the servo cables join equal contacts is inferred.
The length of 220 mm was read off a cutting mat in a video, and those of 550 and 280 mm come from the kit list.

## Plugs

A new cable must also fit at both ends. These are the kinds of plug that the maker or an owner names; the family and spacing of each socket are on the page of its board.

| Plug | Where it is used |
|---|---|
| PH2.0, 3 pins, 2.0 mm apart | servos with that socket; three spare cables of 200 mm come with every kit |
| 5264, 3 pins, 2.5 mm apart | servos with that socket; six spare cables of 160 and 200 mm come with every kit |
| round plug, 5.5 x 2.5 mm | charger to control board |
| USB-C to a round plug | control board to computer, supply |
| USB-C to USB-A | control board to computer, data; an owner of the Orin Nano version names the same |
| two-way in-line plug, black, with a clip | battery pack to the lead of the robot; the kind is not known |
| ZH1.5, 4 pins | the lidar's cable, by the same owner of the Orin Nano version |

The two servo plugs are the ones to look at twice, because they do not fit each other. By the maker's photograph the four servo sockets on the top of the control board take PH2.0
and the six underneath 5264 (inferred). Whether the HX-12H servos of the arm have PH2.0 or 5264 sockets is not settled. If they are PH2.0, the cable from servo 20 to servo 21 has two different plugs. Which servo takes which plug is on
[servos](servos.md#wiring).

A plug also limits the current. A PH contact is made for 2 A with AWG 24 wire; AWG is the American measure of wire thickness, in which a smaller number means a thicker wire. A 5264 contact is made
for 3.0 A with AWG 22, 2.5 A with AWG 24 and 2.0 A with AWG 26. Take these figures as a guide only, because they are those of JST and Molex, and whether the maker's plugs come from these companies is not known.

How this is known: servo plugs from the [maker's list of servo cables](../overview/references.md#maker-servo-wire-specification) pages 1 and 2; spare cables and the charger's plug from [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; the two USB-C cables from the
[installation guide](../overview/references.md#maker-control-board-installation-guide) page 3; the battery's plug from the [maker's videos](../overview/references.md#maker-assembly-videos), video 3 at 2:38; the owner's
report from [forum topic 244](../overview/references.md#maker-forum-topic-244); currents from the data sheets [JST PH](../overview/references.md#jst-ph-connector-data-sheet) page 1 and
[Molex 5264](../overview/references.md#molex-5264-product-specification) page 2. The plugs of the examined robot have not been compared with this list.

## Limits

The weakest point is the first plug of the arm's chain. By the maker's rule of 1 A for each servo this cable carries 5 A for its five servos, but a PH contact is made for 2 A. On the examined robot it is 6 A, because servo 19 hangs in the same chain. Expect warm plugs there.

The first cable of a leg carries the current of three servos. A single blocked servo of a leg draws 3 A, as much as the best 5264 contact is made for, so a leg that is held fast overloads its first plug. Never hold a joint against a stop
([current of each cable](../rebuild/wiring-harness.md#wire-thickness)).

<!-- BEGIN GENERATED hazards id=held-joint-overheats-plug -->
- HAZARD: **A joint that is held fast can overheat its cable.** Do not hold a joint against its command, and do not let a leg, the arm or the gripper go on pressing against a stop. By the maker's figures a blocked HX-35H or HTS-20H servo draws 3 A and a blocked leg about 9 A, while the first plug of a leg is made for about 3 A and that of the arm for about 2 A. Plug and wire get hot long before the fuse of 15 A that this spec advises would open, and the original shows no fuse at all. Move new or refitted joints one at a time and slowly, and send a joint back as soon as it no longer follows. To recover: Send the joint to a position that it can reach. If you cannot, support the body and the arm and switch the robot off. Let the plug cool, and look at it before you go on. (Known by: inferred.)
<!-- END GENERATED -->

Which cables are tight at the ends of a joint's travel is not known. For the turntable one trial is known: with all cables fitted and the arm near its carrying pose, servo 19 of the examined robot turned to both its limits, 20 and 980 counts, and nothing held it back. Nobody looked at the cables there, and another pose of the arm may pull more. So after any work on a cable, move the joint slowly by hand through its whole travel, with the battery out, before you switch on.

How this is known: the currents were worked out from the maker's documents; none was measured. The turn of servo 19 was measured on 2026-12-31, robot standing, under [another program than the maker's](../overview/as-examined.md#readings-under-another-system) ([turntable-and-gripper.csv](../evidence/2026-12-31-arm-joint-ranges/turntable-and-gripper.csv)). That the arm's cable has a PH plug at the board, and that the chains run in this order, is inferred.

## Reference

Go to the first list for the two ends of a servo cable, and to the second for the wires inside any cable. The plugs and the route of each cable are on [wiring harness](../rebuild/wiring-harness.md#the-cables-one-by-one).

### Every servo cable

One row stands for one cable, from a socket of the control board to a servo or from one servo to the next. Read in order, the rows show each chain. At the far end every cable goes into a servo socket. The notes give the reason for each inferred row.

<details>
<summary>The 24 servo cables with both ends</summary>

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,from_board,from_connector,to_board,known_by where=group:servo-bus,covers:cable -->
| Cable | From | Connector | To | Known by |
|---|---|---|---|---|
| arm servo cable | control-board | P1 to P10: of the four on the top, the front one of the outer two (Hiwonder's document) | servo-20 (inferred) | Hiwonder's document |
| leg 1 (left front), board to hip | control-board | P1 to P10: one of the three underneath on the robot's left | servo-5 | inferred |
| leg 1 (left front), hip to upper leg | servo-5 | servo socket | servo-3 | inferred |
| leg 1 (left front), upper to lower leg | servo-3 | servo socket | servo-1 | inferred |
| leg 2 (left middle), board to hip | control-board | P1 to P10: one of the three underneath on the robot's left | servo-11 | inferred |
| leg 2 (left middle), hip to upper leg | servo-11 | servo socket | servo-9 | inferred |
| leg 2 (left middle), upper to lower leg | servo-9 | servo socket | servo-7 | inferred |
| leg 3 (left rear), board to hip | control-board | P1 to P10: one of the three underneath on the robot's left | servo-17 | inferred |
| leg 3 (left rear), hip to upper leg | servo-17 | servo socket | servo-15 | inferred |
| leg 3 (left rear), upper to lower leg | servo-15 | servo socket | servo-13 | inferred |
| leg 4 (right rear), board to hip | control-board | P1 to P10: one of the three underneath on the robot's right | servo-18 | inferred |
| leg 4 (right rear), hip to upper leg | servo-18 | servo socket | servo-16 | inferred |
| leg 4 (right rear), upper to lower leg | servo-16 | servo socket | servo-14 | inferred |
| leg 5 (right middle), board to hip | control-board | P1 to P10: one of the three underneath on the robot's right | servo-12 | inferred |
| leg 5 (right middle), hip to upper leg | servo-12 | servo socket | servo-10 | inferred |
| leg 5 (right middle), upper to lower leg | servo-10 | servo socket | servo-8 | inferred |
| leg 6 (right front), board to hip | control-board | P1 to P10: one of the three underneath on the robot's right | servo-6 | inferred |
| leg 6 (right front), hip to upper leg | servo-6 | servo socket | servo-4 | inferred |
| leg 6 (right front), upper to lower leg | servo-4 | servo socket | servo-2 | inferred |
| turntable servo cable | control-board | P1 to P10: one of the four on the top | servo-19 | inferred |
| arm, servo 20 to servo 21 | servo-20 | servo socket | servo-21 | inferred |
| arm, servo 21 to servo 22 | servo-21 | servo socket | servo-22 | inferred |
| arm, servo 22 to servo 23 | servo-22 | servo socket | servo-23 | inferred |
| arm, servo 23 to servo 24 | servo-23 | servo socket | servo-24 | inferred |

- **arm servo cable:** Carries battery voltage, ground and the servo bus to the whole arm. Another source says: This row follows the manual's figure. On the examined robot servo 20 is fed from servo 19 instead: two loose cables come from under the turntable, one with a PH2.0 plug for the board and one with a 5264 plug for servo 20. Joined in this way the robot works. So board, servo 19, servo 20 and the rest of the arm are one chain there, and the first cable carries the current of six servos.
- **leg 1 (left front), board to hip; leg 2 (left middle), board to hip; leg 3 (left rear), board to hip; leg 4 (right rear), board to hip; leg 5 (right middle), board to hip; leg 6 (right front), board to hip:** Reasoning: The board has six sockets underneath, three on each side, and the robot six legs with three servos each; every servo has two sockets, one in and one on. The maker's photographs show flat black cables that run from the body to each hip and from joint to joint. No picture shows a plug in the board.
- **leg 1 (left front), hip to upper leg; leg 1 (left front), upper to lower leg; leg 2 (left middle), upper to lower leg; leg 3 (left rear), hip to upper leg; leg 3 (left rear), upper to lower leg; leg 4 (right rear), hip to upper leg; leg 4 (right rear), upper to lower leg; leg 5 (right middle), hip to upper leg; leg 5 (right middle), upper to lower leg; leg 6 (right front), hip to upper leg; leg 6 (right front), upper to lower leg:** Reasoning: Each servo has two sockets, and the maker's photographs show a loop of flat black cable at each joint. The order follows the leg outward; it was not seen plug by plug.
- **leg 2 (left middle), hip to upper leg:** Seen on the examined robot (photograph of 2026-12-27): both sockets of this hip servo hold a white plug with three black wires, and one of the two cables leads over the edge of the deck to the leg. Reasoning: Each servo has two sockets, and the maker's photographs show a loop of flat black cable at each joint. The order follows the leg outward; it was not seen plug by plug.
- **turntable servo cable:** On the examined robot a second cable leads from servo 19 on to servo 20, so this one feeds the whole arm there. Reasoning: Servo 19 sits in the body and does not turn with the arm; it is an HTS-20H, whose sockets are PH2.0 like those on the top of the board. The maker's documents do not show its cable; on the examined robot a cable with a PH2.0 plug comes from under the turntable.
- **arm, servo 20 to servo 21:** Whether the HX-12H has PH2.0 or 5264 sockets is not settled; if they are PH2.0, this is a cable with two different plugs. Reasoning: Each servo has two sockets, and the maker's videos show a loop of flat black cable at each joint of the arm, all on the arm's left side. The order follows the arm outward; it was not seen plug by plug.
- **arm, servo 21 to servo 22; arm, servo 22 to servo 23:** Reasoning: Each servo has two sockets, and the maker's videos show a loop of flat black cable at each joint of the arm, all on the arm's left side. The order follows the arm outward; it was not seen plug by plug.
- **arm, servo 23 to servo 24:** This cable passes the wrist, which turns; it needs the longest loop. Reasoning: Each servo has two sockets, and the maker's videos show a loop of flat black cable at each joint of the arm, all on the arm's left side. The order follows the arm outward; it was not seen plug by plug.
<!-- END GENERATED -->

</details>

### Wires of every cable

"Straight" means that pin 1 goes to pin 1 and so on, "crossed" that pin 1 goes to the last pin. Colors are in the order of the pins at the end that the tables above name first. The number in the picture is that of the
tag on the cable in the teardown photographs, which have not been taken yet.

<details>
<summary>Wires, pin order, colors, length, gauge and picture number of all 32 cables</summary>

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,wires,pin_order,wire_colors,length_mm,wire_gauge_awg,callout where=covers:cable notes=no -->
| Cable | Wires | Pin order | Wire colors | Length (mm) | Wire gauge (AWG) | No. in picture |
|---|---|---|---|---|---|---|
| computer supply cable | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | not recorded | not recorded |
| control board data cable | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | 220 (inferred) | not recorded | not recorded |
| depth camera cable | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | 550 (inferred) | not recorded | not recorded |
| lidar cable | 4 (seen) | unknown (measure it during the teardown) | black; black; black; black (seen) | unknown (measure it during the teardown) | not recorded | not recorded |
| battery cable | 2 (Hiwonder's document) | straight (Hiwonder's document) | red; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| arm servo cable | 3 (Hiwonder's document) | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| display cable | 4 (inferred) | straight (inferred) | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | not recorded | not recorded |
| voice device cable | unknown (photograph it during the teardown) | straight | unknown (photograph it during the teardown) | 280 (inferred) | not recorded | not recorded |
| leg 1 (left front), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 1 (left front), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 1 (left front), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 2 (left middle), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 2 (left middle), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 2 (left middle), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 3 (left rear), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 3 (left rear), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 3 (left rear), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 4 (right rear), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 4 (right rear), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 4 (right rear), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 5 (right middle), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 5 (right middle), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 5 (right middle), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 6 (right front), board to hip | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 6 (right front), hip to upper leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| leg 6 (right front), upper to lower leg | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| turntable servo cable | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| arm, servo 20 to servo 21 | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| arm, servo 21 to servo 22 | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| arm, servo 22 to servo 23 | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| arm, servo 23 to servo 24 | 3 | straight (inferred) | black; black; black (Hiwonder's document) | unknown (measure it during the teardown) | not recorded | not recorded |
| antenna lead of the radio card | 2 (inferred) | does not apply | unknown (photograph it during the teardown) | unknown (measure it during the teardown) | not recorded | not recorded |
<!-- END GENERATED -->

</details>

**Next:** [control board](control-board.md), where most of these cables end, for the signal and voltage of each pin, or [wiring harness](../rebuild/wiring-harness.md), to make a cable or lay it through the body.

## Open questions

Until a robot is opened, you can tell which parts a cable joins, but not order an exact copy of it: most lengths, colors and wire gauges are missing. The order of the servo chains is also unconfirmed, so look at your own
robot before you unplug one.

<details>
<summary>Values still unknown in the tables above</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/connections.yaml -->
**Photograph it during the teardown** (15)

- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, voice-device-cable, wires
- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, display-cable, voice-device-cable, antenna-cable, wire colors
- `data/hardware/connections.yaml` lidar-cable, route: from the left end of the expansion board forward to the lidar behind the front of the body
- `data/hardware/connections.yaml` display-cable, antenna-cable, to connector
- `data/hardware/connections.yaml` display-cable, route: from the rear edge of the control board down through the deck and forward to the front plate; the display's socket is at its end on the robot's right
- `data/hardware/connections.yaml` antenna-cable, plug shapes

**Measure it during the teardown** (33)

- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, lidar-cable, pin order
- `data/hardware/connections.yaml` computer-supply-cable, length mm: no document states it; the two sockets are about 100 mm apart in a straight line
- `data/hardware/connections.yaml` lidar-cable, length mm: the two sockets are about 120 mm apart in a straight line, by the robot model and the maker's pictures
- `data/hardware/connections.yaml` battery-cable, length mm: in the maker's video the plug can be drawn out of the battery bay by about 80 mm
- `data/hardware/connections.yaml` arm-servo-cable, length mm: about 100 mm of it hang out of the body in the maker's video while the arm is off
- `data/hardware/connections.yaml` display-cable, length mm: the two sockets are about 160 mm apart in a straight line, by the robot model and the maker's pictures
- `data/hardware/connections.yaml` leg-1-cable-1, leg-1-cable-2, leg-1-cable-3, leg-2-cable-1, leg-2-cable-2, leg-2-cable-3, leg-3-cable-1, leg-3-cable-2, leg-3-cable-3, leg-4-cable-1, leg-4-cable-2, leg-4-cable-3, leg-5-cable-1, leg-5-cable-2, leg-5-cable-3, leg-6-cable-1, leg-6-cable-2, leg-6-cable-3, turntable-servo-cable, arm-cable-21, arm-cable-22, arm-cable-23, arm-cable-24, length mm: the maker's spare cables are 160 and 200 mm long
- `data/hardware/connections.yaml` antenna-cable, length mm
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **All cables:** every cable as routed in the closed robot, from each side, before anything is unplugged.
- TODO(teardown-photo): **All cables:** a close-up of both plugs of every cable, with its numbered tag, the wire colors and pin 1 visible.
- TODO(teardown-measure): **All cables:** check with the meter which contact of each supply plug is joined to which at its other end, and enter the wire gauge.
- TODO(robot-on): **All cables:** confirm the polarity and the voltage of each supply cable with a meter at its open plug, with the robot on a stand and by the rules of [layer 11](../teardown/refitting-and-first-power-on.md#layer-11-powered-measurements-body-open). Unplug and plug only with battery and data cable out.
- TODO(teardown-photo): **All cables:** show which socket the depth camera's cable ends in, and its route along the arm.
- TODO(teardown-measure): **All cables:** trace each wire of the lidar's cable from pin to pin, and note any pin without a wire.
- TODO(teardown-photo): **Servo cables:** show which socket of the control board feeds which leg, with a tag naming the leg on every plug, on both sides of the board.
- TODO(teardown-photo): **Servo cables:** show the chain order inside each leg and any splice or adapter in it.
- TODO(teardown-photo): **Servo cables:** show how the servos of the arm are chained; if a drawing or video of the maker shows it differently, enter that under "conflict".
- TODO(teardown-photo): **Servo cables:** draw a top view of the robot with every servo as a circle with its ID and every chain as a line to its socket.
- TODO(teardown-measure): **Wires, colors and lengths:** enter for every cable its length between the plugs, number of wires, printed gauge, and which pin joins which from end to end.
- TODO(teardown-photo): **Wires, colors and lengths:** enter the wire colors of every cable from the close-ups of its plugs.
- TODO(teardown-photo): **Wires, colors and lengths:** enter the wire color on each pin of the servo sockets, the battery input and the supply cable to the computer.
- TODO(teardown-measure): **Plugs:** for each kind of plug, measure the spacing of the pins, count them and note what holds the plug; name a series only if all three agree with it.
- TODO(teardown-photo): **Limits:** before the robot is opened, with the battery out, move each joint slowly by hand to both ends of its travel, and photograph and note every cable that is tight or pinched there.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>12 places cited</summary>

  - sheets 1 and 2
  - sheet 2
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 2, power input
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
  - sheet 2, servo sockets (net VIN)
  - sheet 2, P02
  - sheet 2, servo sockets
  - sheet 2, P1 to P10

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>17 places cited</summary>

  - section 1.2.1.2, section 1.2.2 and section 1.8.2.1
  - section 1.1.2
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.2.2.4
  - section 1.2.2.1, figure of the Jetson Nano
  - section 1.3.1.2
  - section 1.3.1
  - section 1.2.1.2
  - section 1.8.2.1
  - section 1.8.1
  - page 27
  - page 24
  - page 10
  - section 1.2.1.2, figure of the arm's cable
  - section 1.2.2.4, photograph of the control board
  - section 1.3.2.2, photograph of the standing robot
  - section 1.3.2.2, photograph of the lights

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x08007F10
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide))
  - page 3
  - page 3, cables for the Jetson Nano
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](../overview/references.md#maker-assembly-videos))
  - video 1, 0:07 to 0:46
  - video 3, 1:11
  - video 1, 0:07
  - video 3, 2:34 to 2:38
- [WonderEcho Pro: writing its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf) ([details](../overview/references.md#maker-wonderecho-pro-flashing-guide)): page 1
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual)): page 3
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual)): page 4
- [Servo cable types](https://drive.google.com/drive/folders/1D73JTO6mecfFVXBRFmzTqvqdP-nhZKh3#Wire%20Specification.pdf) ([details](../overview/references.md#maker-servo-wire-specification)): pages 1 and 2
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) ([details](../overview/references.md#jst-ph-connector-data-sheet)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification)): page 2
- [Hiwonder's display module schematic](https://drive.google.com/drive/folders/1f4Pgdm6XijGD6d7hDXVE1p-5W8wsKSsq#OLED%20sensor%20schematic.pdf) ([details](../overview/references.md#maker-oled-module-schematic))
- [Forum topic 244: cables](https://forum.hiwonder.com/t/rospider-jetson-orin-nano-cable-connector-guide-things-the-written-manual-leaves-out/244) ([details](../overview/references.md#maker-forum-topic-244))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
