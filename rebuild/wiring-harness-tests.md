<!--
title: "Wiring harness: proofs and tests"
description: "Prove each doubtful contact, then test the whole harness -- eleven measurements before a cable is joined and nine steps after it, with the value that each must show."
part: rebuild
status: draft
order: 25
group: Hardware
-->
# Wiring harness: proofs and tests

These tests tell a wrong cable from a right one before it can do harm. A wrong contact in the [wiring harness](wiring-harness.md) can start a fire, destroy the computer, or put 12 V on the signal wire of all 24 servos, and nothing on the original control board stops it. So you first prove each doubtful contact with a meter, and only then join the cables and test them as a whole. You need a multimeter, a USB-C charger that can give more than 5 V, and later the battery. Remember one thing: the first six steps of the second part need no battery, so finish them before you plug it in.

The tests follow from the circuit and from data sheets. Nobody has run them on an original robot; where a reading of the examined robot exists, the step says so. Read first: [wiring harness](wiring-harness.md), which describes every cable that is tested here.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

## Prove before you join

Before the cables are joined, some values on the harness page need a proof. Several contacts are inferred, and the rules of this spec forbid wiring from an inferred value. The way out is one measurement each; afterwards the value is measured, and you may wire by it.

The rule guards original and bought parts. As soon as one end is such a part (servo, lidar, camera, display, carrier board, charger, pack), measure that end first. Where you make both ends yourself, an inferred value is a design that you may choose, and the test only proves that you built what you chose. That holds for straight servo cables, for the kinds of the servo sockets and which leg hangs on which, for the kind of `P02` and its order of contacts, and for the lidar contacts of an expansion board of your own.

Do the tests with the pack unplugged and in its box, the charger out and no part under supply, unless the line says otherwise. A meter that measures resistance must never touch a live contact. `J8` is the battery terminal of the control board, `S1` its power switch and `P02` the socket of the display:

| Question | Test | Right |
|---|---|---|
| Which screw of `J8` is plus? | pack and data cable off, `S1` toward the front: resistance from each screw to the middle contact of a servo socket | the plus screw: below 1 ohm. The other one: 0 ohm to the outer contact marked minus |
| Which end of the switch is ON? | the same test with the knob at the rear | no connection between plus screw and middle contact |
| Is the charger's center plus? | charger in the wall, nothing else joined: voltage from the center to the sleeve | +12.5 to +12.7 V |
| Which contact of the computer's round socket is ground? | computer without any supply: resistance from the sleeve contact to the shell of a USB socket | 0 ohm; if the center has it instead, your carrier is the other way round |
| Is the supply cable plain? | on a USB-C charger that can give more than 5 V: voltage at the round plug | 5 V with the polarity you want, or 0 V; never 9 V or more |
| Which contact of a loose servo is ground? | no meter reading at a servo alone proves it. Take the cable that came with the servo and a control board socket of the same kind, whose ground you proved with the first test. Plug the cable into the board only and find ground at its open end | with the key sides of the open plug and of the servo's socket matched, ground arrives where the [key rule](wiring-harness.md#order-of-the-contacts) puts it: on the left, looking into the socket with its key side up |
| Which header is `P02`? | from each header's `SCL` to pin 47 of the microcontroller (PB10) | 0 ohm at `P02` |
| Which contact of the lidar socket is pin 10? | expansion board alone: from pin 10 of its header socket to each contact | 0 ohm at one of `RX` and `TX` |
| Is a servo cable right? | both plugs side by side, contacts toward you and key sides up: left to left, middle to middle, right to right, and between neighbors. Do not count from the end where the wires happen to begin, because a cable crimped in mirror image then looks right | three connections, no fourth |
| Is the lidar cable right? | from end to end by name: `5V` to P5V, `GND` to GND, the contact of pin 10 to Tx; then from `5V` to every other contact | the three connections, and none from `5V` to another contact |
| Is the body ground? | everything unplugged from the pack: resistance from the minus screw of `J8` to bare metal of the body, for example a screw head | not known; at 0 ohm every pinched supply wire is a short |

How this is known: each test follows from the [schematic](../overview/references.md#maker-schematic) and the pin tables of the boards; none was done on the original.

## Check your copy

With every contact proved, join the harness and test it as a whole, in this order. How the whole robot is brought to life is on [commissioning](commissioning.md). Before you switch off after a test with the battery, support the body and the arm:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

One warning if you made the control board with the [added power transistors](control-board-circuit.md#what-the-switch-must-carry) `Q101` and `Q102`: without a supply they block. All resistance tests from `J8` to a servo socket, here and in the table above, then read open on a good board. Put the lead on the net `VIN` instead, for example on the cathode of the diode `D102`. There steps 1 and 2 hold as written.

1. **No short.** Plug in everything except the pack, the charger and the computer's supply cable, give the computer no supply of its own, and set `S1` to ON. Put the red lead of the meter on the robot's red battery wire and the black one on the black wire. The resistance climbs as the capacitors fill. If it stays below 100 ohm, take it for a short: unplug the servo chains one by one until it goes.
   What a good robot shows is not known. The resistors drawn on the board alone leave tens of kiloohms, and 24 servos lower that. Write your value down, to compare later.
2. **Every servo is fed.** With the same state, measure at the free socket of each last servo (1, 2, 7, 8, 13, 14, 19, 24). Contact 2 has less than 1 ohm to the plus screw of `J8`, contact 1 less than 1 ohm to the minus screw, and contact 3 less than 1 ohm to the contact marked S of a free socket on the board. The [table below](#what-step-2-should-show) says how much less.
   This passes through all cables of its chain and finds a swapped or missing wire, also in the signal. Then unplug the first cable of the chain: all three connections must go, else the chain is fed twice.
3. **Slack.** Move every joint slowly by hand through its travel. No cable tightens, rubs or gets between two plates.
4. **USB tree.** Leave the pack out and the computer's supply cable unplugged. Feed the computer from [a wall supply of its own](../hardware/power.md#run-the-computer-without-the-battery), whose voltage and polarity you have measured, with data cable and camera plugged in. `lsusb -t` on the computer (not tried on the robot) shows the camera on port 1 and the control board (driver `cdc_acm`, 12M) on port 3 of the four-port hub.
5. **Lidar.** Switch the computer's supply off, plug the lidar in, and switch the supply on again. It begins to turn within a few seconds. That proves supply and ground; whether the data arrives shows only when [its driver runs](lidar-and-camera-lidar-driver.md).
6. **Data cable alone.** Leave the computer on, the switch off and the pack out. On the control board the light `PWR2` (the board's 3.3 V) is on, and `PWR1` (the computer's 5 V) stays dark or flickers. The middle contact of a servo socket shows some 3 to 4 V, not zero. The original reported 3.41 V. This is no fault.
   If your board has the [diode ahead of `U7`](control-board-circuit.md#what-not-to-copy-and-what-to-keep), `D104`, near 0 V is right instead, and 3 V means that the diode is missing or bridged.
7. **First current, then the battery.** Shut the computer down and unplug its wall supply and the data cable. Put the robot on a stand, feet free and arm supported, with the computer's supply cable open at its round plug and clear of all metal. Keep the robot's programs from starting, as in [stage 8 of commissioning](commissioning.md#8-join-everything-with-the-programs-off).
   - **Bench supply first.** Set it to 11.1 V and 2 A, prove its polarity with the meter, and join it in place of the pack, plus to red. Switch on. If the supply stays at its limit for more than a second, or if something smells or gets hot, switch off and go back to step 1.
   - **Then the pack.** Switch off and take the bench supply away. Measure that the pack's plus meets the robot's red wire, because a reversed pack can destroy the board or start a fire. Join it, hands clear, and switch on. At smoke, smell or heat switch off and unplug the pack.

   Both red lights come on. The open round plug shows 5.07 to 5.36 V with the polarity you want, the servo socket the voltage of the pack within 0.1 V. Plug the computer in only when both are right, and only with the robot switched off. Later, with the computer running, 4.75 to 5.25 V must stand at that plug.
8. **All servos answer.** Ask each ID from 1 to 24 for its supply voltage ([how](commissioning.md)). On the original they reported 11.0 to 11.2 V while the board reported 11.03 V. A chain that lies more than 0.3 V below the others has a bad contact (limit is advice). Differences of up to 0.26 V between single servos are [normal](../hardware/sensors.md#how-far-the-servos-agree-on-the-voltage).
9. **Under load.** Do this only after the robot has passed its [first start on the stand](commissioning.md#10-first-start-on-the-stand). Let it stand on the floor for five minutes. Then support the body and the arm, switch it off, and feel all plugs; reach for none while the robot has power. The original's battery reading fell by about 0.1 V while it walked. A fall of more than 0.5 V points to a thin wire, a poor switch or a tired pack (limit is advice).

How this is known: steps 6, 8 and 9 use readings of 2026-12-28 and 2026-12-29 ([measured voltages](../hardware/power.md#measured-voltages-and-currents)); the ports from the [USB list](../evidence/2026-12-29-computer-and-container/usb-devices.txt); all others follow from the circuit.

### What step 2 should show

The limit of 1 ohm finds an open or swapped wire, but not a poor crimp. For that, take the resistance of the meter's own leads off and compare with these values, which hold for a new harness made after the parts list:

| Last servo | Wire alone | With the largest contact resistance that the data sheets allow |
|---|---|---|
| of a leg (three cables, 0.52 m of AWG 22) | 0.03 ohm | 0.18 ohm |
| 24 (five cables of AWG 24: 0.2, three times 0.16 and 0.2 m) | 0.07 ohm | 0.20 ohm |
| 19 (one cable, 0.2 m of AWG 24) | 0.02 ohm | 0.04 ohm |

The switch `S1`, the copper and the inside of the servos add a little more on contact 2. A low value is good, not suspicious. Middle and rear legs lie a few milliohm below a front leg, because their first cable is 160 and not 200 mm long. Compare the six legs with each other: one that lies more than 0.1 ohm above the others has a bad crimp (limit is advice). After long use the contacts may have twice the resistance.

How this is known: worked out from the wire tables and from the contact resistances in the data sheets, 20 milliohm for a 5264 contact and 5 for its crimp ([Molex 5264](../overview/references.md#molex-5264-product-specification) page 3) and 10 for a PH contact ([JST PH](../overview/references.md#jst-ph-connector-data-sheet) page 1). Servos 21 to 24 are counted with PH plugs.

**Next:** [Commissioning](commissioning.md), for the order in which the robot is joined and first switched on.

## Open questions

Two results have no known right value: the resistance of a good robot in step 1, and whether the body is joined to battery minus. Both need one measurement on an original.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Prove before you join:** pack unplugged: resistance from the minus screw of `J8` to bare metal of the body, and to a standoff in one of the two inner holes of the control board.
- TODO(teardown-measure): **Check your copy:** pack unplugged, data cable out, `S1` on: the resistance between the two screws of `J8` after a minute, and the values of step 2 at one leg and at servo 24.
- TODO(robot-on): **Check your copy:** voltage at the round plug of the computer's supply cable under full load, robot on a stand, with insulated leads fitted while everything was off.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, power input
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.3.1.1
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) ([details](../overview/references.md#jst-ph-connector-data-sheet)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification)): page 3

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
