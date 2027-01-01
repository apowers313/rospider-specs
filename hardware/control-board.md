<!--
title: Control board
description: "The board that drives the servos -- its connectors with their pins, chips, power stage, buttons and lights, servo bus circuit, restart and loader, limits, and how it differs from the maker's general board."
part: hardware
status: draft
order: 5
group: Boards and buses
-->
# Control board

The control board stands between the battery, the servos and the computer. It feeds the robot's 24 servos and the computer, and a
small processor on it, the microcontroller, passes the computer's commands on to the servos. Everything that moves depends on it,
because the servos get both their power and their commands through this board. It also holds the motion sensor and the buzzer,
serves the display and the gamepad, and measures the battery. The servo sockets carry the battery's voltage, and the maker's
drawing shows no fuse in front of them. So take the battery off and pull the data cable before you touch a contact.

The circuit on this page restates the [maker's schematic](../overview/references.md#maker-schematic), revision V1.0, and the places of
the parts come from a photograph in the maker's manual. The examined board has not been taken out and compared with either, so the
board as built can differ. What the program in the board, its firmware, does was read from the
[firmware file that the maker publishes](../overview/references.md#maker-control-board-firmware). The examined board probably runs another version
(inferred; [comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)).

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards page=hardware/control-board.md form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

With both supplies gone, prove with a meter that no voltage is left before you touch a contact; the
[teardown plan](../teardown/teardown-plan.md#layer-2-the-battery-and-power-gate) says how.

The drawing shows the main parts of the board and what is joined to it. Thick arrows carry power, thin ones carry signals. Note that the
computer is joined to the board twice, once to be fed and once to talk, and that the data cable also brings 5 V into the board.

```mermaid
flowchart TB
  battery["Battery"] == "11.1 V, terminal J8" ==> switch
  subgraph board [Control board]
    switch["Power switch S1"]
    convA["Converter U6"]
    convB["Converter U7,<br/>regulator U11"]
    usb["Socket UART,<br/>USB serial chip U12"]
    mcu["Microcontroller U1"]
    buffer["Servo bus buffer U2"]
    sockets["Servo sockets<br/>P1 to P10"]
    imu["Motion sensor U3"]
    switch == "battery voltage" ==> sockets
    switch ==> convA
    switch ==> convB
    convB == "3.3 V" ==> mcu
    usb <--> mcu
    mcu <--> buffer
    buffer <-- "servo bus" --> sockets
    imu --> mcu
  end
  computer["Computer"] <-- "data cable" --> usb
  usb == "5 V" ==> convB
  convA == "5 V, socket 5V5A-OUT" ==> computer
  sockets ==> servos["24 servos"]
  mcu --> display["Display"]
  gamepad["Gamepad receiver"] --> mcu
```

## How a command reaches a servo

Follow one move command. The computer sends it over the USB data cable into the socket `UART`. Behind the socket a USB serial chip, `U12`, turns
it into the plain serial signal that the microcontroller, `U1`, understands. (Names such as `U1` are those of the maker's drawing.)
The program in `U1` works out which servos are meant and writes a command for each. It opens one gate of the buffer chip
`U2`, which puts the command on the servo bus, the single wire that all servos share. The wire leads to all ten servo sockets, `P1` to `P10`, so
every servo hears the command, but only the one addressed moves. If the servo has to answer, `U1` closes that gate and opens the other, which
leads the wire back to it. The answer then goes to the computer over the same data cable.

The power for the movement takes a shorter way. It enters at the battery terminal, `J8`, passes the power switch, `S1`, and goes straight to the servo sockets. Behind the switch this supply is
called `VIN`. Two converters also take from it: `U6` makes the 5 V for the computer, and `U7` makes a separate 5 V for the board.
From the board's 5 V the regulator `U11` makes the 3.3 V on which the microcontroller runs. The data cable can feed the board's 5 V too.

This has three consequences:

- A short circuit at a servo socket meets no fuse, because the drawing shows none between the battery and the sockets.
- The power switch does not silence the board if the computer runs from a supply of its own, because the data cable then feeds the board.
- The board goes on without the computer. By the published firmware file nothing on it watches for a silent computer, so the servos keep
  their [last command](../software/control-board-firmware.md#what-the-board-does-by-itself).

How this is known: Hiwonder's schematic, sheets 1 and 2; the steps inside the microcontroller from Hiwonder's firmware file.

## At a glance

That path passes most of the board, but not all of it. If you came for one part, find it here; the last column leads to the page or section that explains it.

| What you may look for | On this board | More |
|---|---|---|
| Microcontroller | `U1`, STM32F407VET6 | [pins](control-board-microcontroller.md#microcontroller-pins-in-use), [base addresses](control-board-microcontroller.md#units-of-the-microcontroller-in-use), [debug header](control-board-microcontroller.md#debug-access), [data sheet](../overview/references.md#st-stm32f407-data-sheet), [reference manual](../overview/references.md#st-stm32f407-reference-manual) |
| Motion sensor | `U3`, QMI8658 | [IMU](imu.md), [data sheet of the A version](../overview/references.md#qst-qmi8658a-data-sheet) |
| Link to the computer | USB-C socket `UART`, then the USB serial chip `U12`, CH9102F | [serial protocol](../api/control-board-serial-protocol.md), [data sheet](../overview/references.md#wch-ch9102-data-sheet) |
| Servos | ten sockets, all on one line, behind the buffer `U2`, 74HC126D | [servo bus circuit](#servo-bus-circuit) |
| Supplies | battery in; 5 V out for the computer; 5 V and 3.3 V for the board itself | [power](power.md#power-tree) |
| Display | plugs into the header `P02`, a socket of I2C, a bus of two wires for small devices (inferred) | [display and controls](display-and-controls.md) |
| Gamepad | its receiver sits in the USB socket `USB-1` | [display and controls](display-and-controls.md) |
| The program in it | the maker's, on a small real-time system | [the control board's firmware](../software/control-board-firmware.md) |

How this is known: Hiwonder's schematic for the parts, Hiwonder's firmware file for the program, except where a cell says otherwise.

## Connectors

All power and all signals enter and leave the board through nine kinds of connector. Find yours by its purpose; the name in the first column is
the one in the maker's drawing. The notes below the table say what each connector can do to you or to what you plug in.

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,plugged_in,pin_count where=board:control-board -->
| Designator | Purpose | What plugs in | Pins |
|---|---|---|---|
| J8 | Battery input. | the battery (Hiwonder's document) | 2 |
| DC-IN | Charger jack, joined to the battery input ahead of the power switch. | the 12.6 V charger, only while charging (Hiwonder's document) | 3 |
| P1 to P10 | Ten servo sockets, all wired in parallel: battery voltage and the servo bus. | unknown (photograph it during the teardown) | 3 |
| 5V5A-OUT | Supply of the computer, 5 V. | unknown (photograph it during the teardown) | 16 |
| UART | Data link to the computer, a USB serial port. It also feeds the board's logic from the computer's USB port. | the data cable to the computer (inferred) | 16 |
| USB-1 | Socket for the receiver of the gamepad. The microcontroller is the USB host. | the receiver of the gamepad (inferred) | 4 |
| P01 | Second I2C bus, with 5 V. Not used by the maker's firmware file. | unknown (photograph it during the teardown) | 4 |
| P02 | I2C bus shared with the motion sensor, with 5 V; the bus on which the firmware writes to the display. | the display (inferred) | 4 |
| J1 | Debug header of the microcontroller (SWD). | nothing; four empty holes (inferred) | 4 |

- **J8:** The drawing shows no fuse and no protection against a battery connected the wrong way round. The contacts carry battery voltage at all times, also with the power switch off.
- **DC-IN:** Nothing is drawn between this jack and the battery: no fuse, diode or charging chip. So the jack carries battery voltage at all times, also with nothing plugged in and the power switch off. Keep metal out of it.
- **P1 to P10:** The manual also names two of these sockets as the supply of a Jetson Orin computer. They carry the full battery voltage; a Jetson Nano takes 5 V and must never be connected to them. P1 to P6 are most likely the six underneath and P7 to P10 the four on the top, because the drawing uses one symbol for the first six and another for the last four (inferred).
- **5V5A-OUT:** Live whenever the power switch is on, also with nothing plugged in; no program can switch it. It looks like the data socket beside it, so read the print. By the drawing the control chip U4 could raise the voltage above 5 V if a device asks for it over USB Power Delivery (only if the resistor R56, drawn without a value, is fitted); whether it does has not been tried. Plug in nothing but the cable of the computer.
- **UART:** In the robot it is the front one of the two USB-C sockets, by the manual.
- **USB-1:** The maker's firmware file serves only receivers with the USB numbers 2563:0526 and 2563:0575 (address 0x0800AED6). Its 5 V has no fuse and no current limit of its own in the drawing.
- **P01:** A display or sensor plugged in here is not served: the firmware file sets up neither PB6 nor PB7.
- **J1:** It has no reset contact; the button RST does that.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The mistake to avoid is a wrong plug at the supply sockets. `J8`, `DC-IN` and the servo sockets carry battery voltage, and only the socket `5V5A-OUT` is made to feed the computer.

The drawing shows each connector from the side on which you plug in; red contacts carry the battery's or the charger's voltage, so look for them before you connect anything.

![The connectors of the control board as seen when plugging in, with number, signal and voltage of each contact](../images/control-board/connector-pins.svg)

The sections below take the connectors one by one. In their pin tables, direction is as seen from this board, and a voltage is nominal unless its
row says it was measured. The cables are on [wiring](wiring.md); side, print, family and fitting plug of each connector are under [reference](#connectors-places-and-plugs).

How this is known: Hiwonder's schematic, except where a cell says otherwise.

### Finding your way on the board

The drawing shows single connectors, not where they sit. To find one, hold the board with the slide switch at the left and the microcontroller toward you; you then see it
as in the photograph on page 32 of the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1).

| Edge or place | What is there |
|---|---|
| top edge | the solder joints of the two I2C headers, both printed `SCL` `SDA` `GND` `5V` from left to right, so pin 1 is at the right. `P02`, for the display, is the right one, because its copper tracks lead to pins 47 and 48 of the microcontroller; the headers themselves sit underneath (inferred) |
| left edge, from the top | two push buttons without a readable name, the power switch, the buttons `K1` and `K2` |
| lower left | three small lights in a row, the blue battery terminal with plus at the lower screw, the charger jack `DC-IN` |
| bottom | the buzzer |
| lower right | four servo sockets, printed `-` `+` `S`, and the USB socket `USB-OTG` |
| right edge | `5V5A OUT` above, `UART` below, with the lights `PWR1` and `PWR2` beside them |
| below the microcontroller | four empty holes in a row, by their place the debug header `J1` (inferred) |

Only four of the ten servo sockets are on this side. The other six are on the underside, by the solder joints that show (inferred).
The outline, the holes and the place of each part in millimeters are on [control board circuit](../rebuild/control-board-circuit.md#outline-holes-and-places).

How this is known: that photograph, which shows the maker's board and not the examined one. The larger photograph on page 96 has garbled labels; do not read names from it.

### Battery input and charger jack

The current enters here. The battery's lead is screwed to `J8`, and the charger's round plug goes into `DC-IN`. The two are simply joined, ahead of the power
switch: the drawing shows no fuse, no diode and no charge control between them. So the jack carries battery voltage at all times, and a charger
that is plugged in feeds everything that the switch turns on.

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](power.md#charge))
<!-- END GENERATED -->

<details>
<summary>Pins of the battery input J8 and the charger jack DC-IN (5 contacts)</summary>

First `J8`, then `DC-IN`.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-battery-input -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| 1 | battery plus | power-in | 11100 | power switch S1 and pin 1 of DC-IN | battery | Hiwonder's schematic |
| 2 | ground | ground | not recorded | ground | not recorded | Hiwonder's schematic |

- **1:** Follows the battery; 11.1 V is the nominal voltage of the pack and about 12.6 V the voltage of a full one.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-charger-jack -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| 1 | charger plus | power-in | 12600 (Hiwonder's document) | J8 pin 1, the battery, with nothing between | charger | Hiwonder's schematic |
| 2 | ground (sleeve) | ground | not recorded | ground | not recorded | Hiwonder's schematic |
| 3 | ground (switched contact of the sleeve) | ground | not recorded | ground | not recorded | Hiwonder's schematic |

- **1:** The voltage is that of the charger. Without the charger the pin carries the battery voltage, at all times.
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic, sheet 2.

### Servo sockets

Behind the switch the battery's voltage goes to the servo sockets, `P1` to `P10`. They are wired in parallel: the same supply and the same signal
wire reach all ten, so for the circuit it does not matter which socket a servo cable uses. The plugs do matter. The four sockets on the top seem to take
another plug than the six underneath ([families](#connectors-places-and-plugs), inferred).

<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage form=short -->
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

All ten sockets have these three contacts. The middle one is the dangerous one, because it carries the full battery voltage:

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to where=connector:control-board-servo-sockets -->
| Pin | Signal | Direction | Voltage (mV) | Goes to |
|---|---|---|---|---|
| 1 | ground | ground | not recorded | ground |
| 2 | VIN | power-out | 11100 | VIN, the battery behind the power switch |
| 3 | SERVO_SIGNAL | both | 3300 (inferred) | through R8 (100 ohm) to U2 pins 3 and 5 |

- **2:** Follows the battery; 11.1 V is the nominal voltage of the pack and about 12.6 V the voltage of a full one. No fuse or current limit is drawn. With only the data cable plugged in, about 3.4 V was reported on this supply.
<!-- END GENERATED -->

How this is known: Hiwonder's schematic, sheet 2; the level of the signal is inferred.

### Supply and data sockets to the computer

The computer is joined to two USB-C sockets. **They lie side by side and look the same.** The one printed `5V5A OUT` only gives out 5 V for the
computer ([more](power.md#the-computers-supply-can-rise-above-5-v)), and the one printed `UART` is the data link. If the
robot's programs do not reach the board, check these two plugs first; [wiring](wiring.md#do-not-mix-up-the-two-usb-c-sockets) says how to tell the cables apart.

<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->

The supply socket carries no data, because the resistors that would join its data wires to the chip `U4` are marked as left out. In the data socket the two data
wires lead to `U12`, and the 5 V comes in from the computer.

<details>
<summary>Pins of the supply socket 5V5A-OUT (12 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-computer-supply -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| A1 | GND1 | ground | not recorded | ground through R47 (0.01 ohm) | not recorded | Hiwonder's schematic |
| A4 | VBUS | power-out | 5000 | 5V5A, through the link PP1 | computer | Hiwonder's schematic |
| A9 | VBUS | power-out | 5000 | 5V5A, through the link PP1 | computer | Hiwonder's schematic |
| A5 | CC1 | both | not recorded | U4 pin 17 | not recorded | Hiwonder's schematic |
| A6 | DP | not-connected | not recorded | R54, not fitted | not recorded | Hiwonder's schematic |
| A7 | DM | not-connected | not recorded | R55, not fitted | not recorded | Hiwonder's schematic |
| A8 | SBU1 | not-connected | not recorded | not recorded | not recorded | Hiwonder's schematic |
| A12 | GND1 | ground | not recorded | ground through R47 (0.01 ohm) | not recorded | Hiwonder's schematic |
| B5 | CC2 | both | not recorded | U4 pin 14 | not recorded | Hiwonder's schematic |
| B6 | DP | not-connected | not recorded | R54, not fitted | not recorded | Hiwonder's schematic |
| B7 | DM | not-connected | not recorded | R55, not fitted | not recorded | Hiwonder's schematic |
| B8 | SBU2 | not-connected | not recorded | not recorded | not recorded | Hiwonder's schematic |

- **A4, A9:** By its resistors the converter gives about 5.2 V.
<!-- END GENERATED -->

</details>

<details>
<summary>Pins of the data socket UART (12 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-computer-data -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| A1 | ground | ground | not recorded | ground | not recorded | Hiwonder's schematic |
| A4 | VBUS | power-in | 5000 | 5V, through the diode D3 | computer's USB port | Hiwonder's schematic |
| A9 | VBUS | power-in | 5000 | 5V, through the diode D3 | computer's USB port | Hiwonder's schematic |
| A5 | CC1 | in | not recorded | ground through R15 (5.1 kohm) | not recorded | Hiwonder's schematic |
| A6 | USB1_D+ | both | not recorded | U12 pin 3 | control board serial link | Hiwonder's schematic |
| A7 | USB1_D- | both | not recorded | U12 pin 4 | control board serial link | Hiwonder's schematic |
| A8 | SBU1 | not-connected | not recorded | not recorded | not recorded | Hiwonder's schematic |
| A12 | ground | ground | not recorded | ground | not recorded | Hiwonder's schematic |
| B5 | CC2 | in | not recorded | ground through R25 (5.1 kohm) | not recorded | Hiwonder's schematic |
| B6 | USB1_D+ | both | not recorded | U12 pin 3 | control board serial link | Hiwonder's schematic |
| B7 | USB1_D- | both | not recorded | U12 pin 4 | control board serial link | Hiwonder's schematic |
| B8 | SBU2 | not-connected | not recorded | not recorded | not recorded | Hiwonder's schematic |

- **A5, B5:** Marks the board as a device that takes 5 V.
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic, sheet 1; the two sockets side by side from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 32.

### Display and I2C headers

Small devices such as the display use I2C, a bus of two wires, clock and data. The board has two four-pin headers for it. Both carry 5 V, but the maker's
firmware file talks only to `P02`.

| Header | Microcontroller pins | What else is on the bus | Use |
|---|---|---|---|
| `P02` | PB10 (clock), PB11 (data) | the motion sensor | The display (inferred: the firmware file drives a display on exactly these pins, and only `P02` carries them) |
| `P01` | PB6 (clock), PB7 (data) | nothing | None: the firmware file sets these pins up nowhere, so a device here is served only by firmware of your own |

Both headers have the same order of contacts: 5 V, ground, data, clock. The signal wires of each are pulled up to 3.3 V by 1 kiloohm, so do not join a module that pulls them up to
its 5 V supply. On `P02` this matters twice, because the motion sensor hangs on the same wires.

A program on the computer cannot reach other I2C devices here, because the board has no command for it
([commands](../software/control-board-firmware.md#which-commands-it-carries-out)). A device of your own belongs on
[a bus of the computer](buses-and-registers.md#where-you-can-add-a-device).

<details>
<summary>Pins of the I2C headers P02 and P01 (8 contacts)</summary>

First `P02`, then `P01`.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-i2c-p02 -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| 1 | 5V | power-out | 5000 | 5V | not recorded | Hiwonder's schematic |
| 2 | ground | ground | not recorded | ground | not recorded | Hiwonder's schematic |
| 3 | SDA | both | 3300 | PB11 | display and motion sensor (Hiwonder's firmware file) | Hiwonder's schematic |
| 4 | SCL | both | 3300 | PB10 | display and motion sensor (Hiwonder's firmware file) | Hiwonder's schematic |

- **1:** The signals of this header are 3.3 V. A module that pulls them up to its 5 V supply does not fit: the motion sensor hangs on the same two wires.
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-i2c-p01 -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| 1 | 5V | power-out | 5000 | 5V | not recorded | Hiwonder's schematic |
| 2 | ground | ground | not recorded | ground | not recorded | Hiwonder's schematic |
| 3 | SDA1 | both | 3300 | PB7 | nothing in the maker's firmware file (Hiwonder's firmware file) | Hiwonder's schematic |
| 4 | SCL1 | both | 3300 | PB6 | nothing in the maker's firmware file (Hiwonder's firmware file) | Hiwonder's schematic |

- **1:** The signals of this header are 3.3 V.
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic, sheet 2, which draws the two headers and no display. The [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 91
connects a display to the board's I2C. The pins that the display uses are from Hiwonder's firmware file, address 0x08007F0C.

### USB socket for the gamepad

The last socket, `USB-1`, printed `USB-OTG`, takes the gamepad's receiver. Here the microcontroller is the USB host, the side that a computer usually has. The socket's 5 V comes straight from the board's own 5 V,
with no fuse and no current limit drawn. So a short circuit in this socket pulls the microcontroller down with it, and nothing commands the servos then.

<details>
<summary>Pins of the USB socket USB-1 (4 contacts)</summary>

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,goes_to,used_by,known_by where=connector:control-board-usb-host -->
| Pin | Signal | Direction | Voltage (mV) | Goes to | Used by | Known by |
|---|---|---|---|---|---|---|
| 1 | VCC | power-out | 5000 | 5V | receiver of the gamepad | Hiwonder's schematic |
| 2 | D- | both | not recorded | PB14 through RU1 (0 ohm) | receiver of the gamepad | Hiwonder's schematic |
| 3 | D+ | both | not recorded | PB15 through RU2 (0 ohm) | receiver of the gamepad | Hiwonder's schematic |
| 4 | GND | ground | not recorded | ground | not recorded | Hiwonder's schematic |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic, sheet 2; the use from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 28 and 32.

## Power stage

The servo sockets pass on the battery's voltage as it is, but the other sockets and the chips need less. Three parts behind the power switch make it: the converter `U6` for the
computer ([SY8370 product page](../overview/references.md#silergy-sy8370-product-page)), the converter `U7` for the board's own 5 V
([RT8289 data sheet](../overview/references.md#richtek-rt8289-data-sheet)), and the regulator `U11` for the 3.3 V
([RT9013 data sheet](../overview/references.md#richtek-rt9013-data-sheet)). Because the two converters are separate, the computer can lose its supply while the board
and the servos go on.

No program can switch any supply on this board; only the switch can. The only fuse in the drawing is `F1`, behind the 3.3 V regulator. It protects the 3.3 V supply and nothing else
([data sheet](../overview/references.md#bhfuse-bsmd0603-data-sheet)). So a short circuit anywhere ahead of it is not cut off by a fuse on this board.

[What is protected](power.md#what-is-protected-and-what-is-not), what stays live when, the voltages and limits of each supply, and how the battery is measured are on [power](power.md); its [table of supplies](power.md#power-tree)
also says where to put a meter.

How this is known: Hiwonder's schematic, sheet 2.

## Servo bus circuit

Besides the supply, a servo socket carries the signal. All servos share one wire, on which commands and answers take turns, so the board must be able to
speak and to fall silent. That is what the buffer `U2` is for, a 74HC126 ([data sheet](../overview/references.md#ti-cd74hc126-data-sheet)). It stands between the
microcontroller and the wire, and two of its gates are used. One puts the microcontroller's transmit pin on the wire, the other passes the wire to its receive pin, and
each gate has a control pin of its own:

| State | PE7 (`TX_CON`) | PE8 (`RX_CON`) |
|---|---|---|
| the board sends | high | low |
| the board listens | low | high |

While nothing is sent or awaited, both are low. The levels matter if you write firmware. This buffer opens its gates on a high level, but the one on the maker's general board opens them on a low level, so
firmware for that board would drive this bus the wrong way round (inferred).

Between the buffer and the sockets, a 1 kiloohm resistor pulls the wire up toward 3.3 V, diodes clamp it, and a 100 ohm resistor leads to the sockets. The first
resistor and the diodes sit on the buffer's side of the 100 ohm. The board can stop sending on this wire, but it cannot cut the servos' supply, because the drawing shows no part for that.

What travels on the wire is on [servo bus protocol](../api/servo-bus-protocol.md). Every net of
this and of all other circuits, with each resistor and capacitor, is on [control board: nets and parts](../rebuild/control-board-nets-and-parts.md).

How this is known: Hiwonder's schematic, sheet 2. The levels are from Hiwonder's firmware file (sending: address 0x08013FE8), those of the general board from
[its schematic](../overview/references.md#maker-rrc-schematic) sheet 3.

## Buttons, lights, buzzer and display

Besides the servos, the microcontroller serves the parts that you see, hear and press. What each one does is on [display and controls](display-and-controls.md); how to use it from a program is on
[using display and controls](../api/using-display-and-controls.md). The table says how each is marked on the board and what it is wired to.

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,printed_label,connected_to where=board:control-board notes=no -->
| Name | Printed on the board | Connected to |
|---|---|---|
| Power switch S1 of the control board | ON at the end toward the robot's front, OFF at the end toward the rear (inferred) | between J8 pin 1 and VIN |
| Button RST of the control board | unknown (photograph it during the teardown) | reset pin of U1, to ground |
| Button BOOT of the control board | unknown (photograph it during the teardown) | BOOT0 pin of U1, to 3V3 through R35 (10 kohm) |
| Button K1 of the control board | K1 (Hiwonder's document) | between PE1 of U1 and ground; R20 (10 kohm) pulls the pin up to 3V3 |
| Button K2 of the control board | K2 (Hiwonder's document) | between PE0 of U1 and ground; R19 (10 kohm) pulls the pin up to 3V3 |
| Light PWR1 of the control board | PWR1 (Hiwonder's document) | 5V5A through R17 (3.3 kohm) |
| Light PWR2 of the control board | PWR2 (Hiwonder's document) | 3V3 through R22 (1 kohm) |
| Light LED1 of the control board | LED1 (Hiwonder's document) | between 3V3 (through R29, 1 kohm) and PD9 of U1 |
| Light LED2 of the control board | LED2 (Hiwonder's document) | between 3V3 (through R40, 1 kohm) and PD10 of U1 |
| Light LED3 of the control board | LED3 (Hiwonder's document) | between 3V3 (through R41, 1 kohm) and PD11 of U1 |
| Buzzer of the control board | BUZZER (Hiwonder's document) | PA8 of U1 through the transistor Q3; supplied from 5V |
| Display of the robot (OLED) | does not apply | P02 of the control board (inferred) |
<!-- END GENERATED -->

The buttons `K1`, `K2` and `RST` pull their pin low when pressed, `BOOT` lifts its pin high, and the lights `LED1` to `LED3` shine when their pin is low. The lights `PWR1` and `PWR2` hang on supplies and not on
a pin, so they tell you which supply is up: `PWR1` the computer's 5 V, `PWR2` the board's 3.3 V. Of the three others, the published
firmware file serves only `LED1`; it does not set up the [pins](control-board-microcontroller.md#microcontroller-pins-in-use) of `LED2` and `LED3`.

**Do not mix up like names.** `K1` and `K2` are on this board; `KEY1` and `KEY2` are on the
[expansion board](expansion-board.md#buttons-and-lights) and do other things: `KEY1` can cost you the Wi-Fi connection, and `KEY2` halts the computer. Each of
the two boards also has a light named `LED1`.

How this is known: Hiwonder's schematic, sheets 1 and 2; the printed names from the photograph in Hiwonder's manual, except where a cell says otherwise. The use of the lights is from Hiwonder's firmware file.

## Firmware, start-up mode and recovery

The servo bus, the buttons, the light and the buzzer all depend on one program in the microcontroller, the maker's firmware. You do not need to change it to program the robot, and you should not:

<!-- BEGIN GENERATED hazards id=flashing-control-board -->
- HAZARD: **Writing firmware to the control board can leave the robot without servo control.** Do not write any firmware file to the ROSpider's control board, neither the published ROSpiderControllerM4.hex nor a file from the maker's control board tutorial or for another of its robots. The published file is probably not the version that the examined board runs. It reads the fields of a move command in other places than the maker's library on the robot writes them, so with that file the robot's own programs could send servos to wrong positions. The files for the sister boards use another serial port to the computer. A write replaces what the board holds now, and while the board restarts, or if writing fails, nothing commands the servos. Leave the firmware as it is. If it must be written, support the body and the arm, read out the chip's present content, keep that copy, and write back only that. The chip may be protected against reading, and taking the protection off erases its content; if it cannot be read out, write nothing and ask Hiwonder which file fits your board. To recover: The microcontroller's own bootloader should stay usable after a failed write (hold BOOT, press and release RST); write back the copy that you saved. Without a copy ask Hiwonder for the file that fits your board; the published file is no safe substitute. How sure this is: that the examined board runs another version is inferred from its answers on 2026-12-28. Reading out and writing back were not tried on it, and whether it is protected against reading is not known. (Known by: inferred.)
<!-- END GENERATED -->

Why a file for the maker's general board does not fit is in the [next section](#how-this-board-differs-from-the-makers-general-board). What the board's program does by itself, how it is written to the board
and where source code for related boards is published is on [the control board's firmware](../software/control-board-firmware.md).

You may still meet the two ways to restart the chip. While the board is in reset or in its loader, nothing commands the servos, so support the robot first:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The button `RST` pulls the reset line low, and the firmware starts again (not tried on the robot). The button `BOOT`, held during a reset, starts the chip's built-in loader in place of the
firmware (not tried on the robot). The loader is a small program that the chip's manufacturer put into it to receive new firmware. `BOOT` lifts the start-up mode pin only to half of 3.3 V, 1.65 V, because
of the two equal resistors on it. That is enough: at 3.3 V the chip takes 1.26 V as high.

The computer can do both without a button, through RTS and DTR, two control lines of the USB serial chip. That is why a program must open
the port with care ([link settings](../api/control-board-serial-protocol.md#link-settings)).

How this is known: Hiwonder's schematic, sheet 1; the 1.26 V from the [STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet) page 116. The loader and
its commands are in ST's application notes on the [start-up mode](../overview/references.md#st-stm32-boot-mode-application-note) and the
[serial loader](../overview/references.md#st-stm32-usart-bootloader-application-note). Neither `RST` nor `BOOT` was tried on the examined robot. A restart and a start of the loader through RTS and DTR
were tried on 2026-12-29 while the board was [silent on USB power](power.md#what-the-data-cable-keeps-alive); it stayed silent.

## How this board differs from the maker's general board

A search for this board's documents soon leads to another one. The maker sells a general "ROS Robot Controller" for wheeled robots and publishes
[courses, schematics and source code](../overview/references.md#maker-rrc-tutorial-folder) for it. This board is a relative, not the same board. The table
shows where they part; the general board exists in versions 1.1 and 1.2.

| | ROSpider board | General board |
|---|---|---|
| Microcontroller | STM32F407VET6 | the same |
| Crystal | 16 MHz | 8 MHz in version 1.1, 16 MHz in version 1.2 |
| Motion sensor | QMI8658 | MPU-6050 in version 1.1, QMI8658 in version 1.2 |
| Link to the computer | the same USB serial chip that loads the firmware, on PA9 and PA10 | a second one of its own, on PD8 and PD9 |
| Servo sockets and buffer | ten; 74HC126D, opened by a high level | two; SN74LVC2G125, opened by a low level |
| I2C headers | two | one |
| Lights for programs | PD9, PD10, PD11 | PE10 |
| Motors, hobby servos, SBUS, CAN, Bluetooth, color screen | none | a circuit or socket for each |
| Supply for the computer | SY8370 with the USB-C controller IP2723T | RT8289, no controller |

You may take from the general board's documents how the packets, the servo bus, the buttons and the battery measurement work, because the
circuits for these are alike. Do not take pin numbers of lights and the computer link, or anything about motors or hobby servos.

Above all, do not take its firmware. A file for version 1.1 expects another crystal, and every version uses another port for the computer and
the opposite levels on the servo bus (inferred; not tried on the robot). The same holds for
[firmware that others publish](../overview/references.md#jravenelco-rrc-extended-firmware-source) for it.

How this is known: the [ROSpider schematic](../overview/references.md#maker-schematic) compared with the [general board's schematic](../overview/references.md#maker-rrc-schematic), version 1.1. No drawing
of version 1.2 was found; what the table says of it is from the maker's [hardware introduction](../overview/references.md#maker-rrc-v1-2-hardware-introduction) (page 2) and
[circuit explanation](../overview/references.md#maker-rrc-v1-2-schematic-explanation) (page 5). What follows for firmware is inferred from the drawings and the source.

## Known limits

The limit to worry about most is the power switch: it carries the current of the whole robot, and what current it bears is not known. The type name in the drawing, `SK22F12/G5`, matches a switch whose
[drawing](../overview/references.md#kinghelm-kh-sk22f12-data-sheet) states no current. A series with like names is rated 0.3 A per contact. Which switch is fitted, and for what current, is open.

The supply voltage may be 9 V to 12 V, says the maker's manual. That upper figure cannot be exact, because the maker's own battery reaches
12.6 V when full. The lowest voltage rating printed on a part of the battery side is the 16 V of three capacitors, so do not feed the board from a supply higher than its battery. A limit of a single chip is in its [data sheet](#chips).

The board also lacks some functions that its software offers. The board driver (`/ros_robot_controller`), the program on the computer that talks to this board, has topics (named channels of messages) for motors, for hobby (PWM)
servos and for an SBUS remote control receiver, but the schematic shows no circuit and no socket for any of them. The published firmware file takes commands only for the light, the buzzer, the bus servos and the display.
The examined board did answer requests about hobby servos, though it has no socket for one ([details](../software/control-board-firmware.md#the-published-file-and-the-examined-board)).

<!-- BEGIN GENERATED problems page=hardware/control-board.md -->
### The driver offers motors, hobby servos and a radio receiver that the board does not have

- **Affects:** `/ros_robot_controller/set_motor`, `/ros_robot_controller/pwm_servo/set_state`, `/ros_robot_controller/sbus`
- **What you see:** Commands to motors and hobby (PWM) servos move nothing, and nothing ever comes from the radio receiver topic. The board that was examined answered requests for hobby servos 1 to 4 with position 1500 and offset 0, although it has no such servos. The published firmware does not answer them; with it such a call of the maker's library never returns and also blocks every later read of a bus servo. The manual names PWM servo drivers on the board.
- **Why:** The library is shared with the maker's other robots. The schematic shows no circuit for these parts, and the published firmware ignores the commands for motors and hobby servos. The examined board probably runs another version than the published file (inferred).
- **What to do:** Do not use them; only the 24 bus servos exist.
- **Known by:** Hiwonder's schematic
- **Evidence:** [maker-schematic](../overview/references.md#maker-schematic) sheets 1 and 2 (no such circuit); [maker-control-board-firmware](../overview/references.md#maker-control-board-firmware) address 0x080113C0 (only functions 1, 2, 5 and 10 are handled); [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_and_unpack; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.2; pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, pwm_servo_outputs
<!-- END GENERATED -->

Other defects of the robot are on [known problems](../overview/known-problems.md).

How this is known: the voltage range from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.6.1. Its section 1.8.2.2 names PWM servo drivers, which the schematic does not show. The full battery is from
[forum topic 348](../overview/references.md#maker-forum-topic-348), and the capacitors from Hiwonder's schematic, sheet 2. The rating of the series is from a [catalog](../overview/references.md#ck-slide-switches-data-sheet) page 61, the
accepted commands from Hiwonder's firmware file, address 0x080113C0.

## Identity and photographs

To tell whether yours is the same board, compare its print with this section. What is printed on the examined board has not been read yet, so only the names in the maker's drawing stand here. The maker calls the board ROSpider Controller and publishes its schematic, but neither the board
layout nor the source of the firmware. Its size, weight and mounting holes are on [mechanical](mechanical.md). There are no photographs of the examined board yet.

How this is known: the name from Hiwonder's schematic.

<details>
<summary>The board's entry in the list of components, with its documents</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,contains,public_design,known_by where=page:hardware/control-board.md -->
| Name | Made by | Model | What is in it | Source or design public | Known by |
|---|---|---|---|---|---|
| Control board | Hiwonder | ROSpider Controller, schematic revision V1.0 | The maker's own board; the chips on it are catalog parts, among them an STM32F407VET6 microcontroller; its firmware is the maker's. | partly | Hiwonder's schematic |

- **Control board:** The schematic is public; the board layout and firmware source are not. The revision printed on the examined board has not been read yet. The maker's general-purpose control board (RRC) is a relative, not the same board: its documents and programs do not hold for this one.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,references,origin where=page:hardware/control-board.md notes=no -->
| Name | Role | Documents | Origin |
|---|---|---|---|
| Control board | Drives the 24 bus servos, holds the IMU, measures the battery, and makes the 5 V supply for the computer. | [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([entry](../overview/references.md#maker-schematic)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([entry](../overview/references.md#maker-control-board-installation-guide)); [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([entry](../overview/references.md#st-stm32f407-data-sheet)) | custom (Hiwonder) |
<!-- END GENERATED -->

</details>

## Reference

The complete tables of the board's parts stand here, for repair and for ordering. The pins of the microcontroller have
[a page of their own](control-board-microcontroller.md), for those who write firmware.

### Chips

To identify a part or order a new one, find its designator, the name printed in the drawing. `U` is a chip, `Q` a transistor (but `Q2` is a pair of diodes), `D` a diode, `F` a
fuse and `Y` a crystal. Every part is off the shelf; only the board itself is the maker's own. The place `U8` is empty.

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,part_number,function where=board:control-board notes=no -->
| Designator | Part number | Function |
|---|---|---|
| U1 | STM32F407VET6 | Runs the board: carries out the computer's commands, talks to the servos, reads the motion sensor, the battery voltage, the buttons and the gamepad, and drives the display, the buzzer and a light. |
| U2 | 74HC126D | Joins the microcontroller's separate send and receive lines to the one wire of the servo bus. Two of its four gates are used; each passes a signal while its enable input is high. |
| U3 | QMI8658 | Motion sensor: measures acceleration and turning rate along three axes each. |
| U4 | IP2723T | Control chip of the USB-C socket that supplies the computer. It answers a plugged-in device over the two CC lines, measures the output current across R47, and is drawn with a link to the voltage setting of the converter U6. |
| U6 | SY8370-CU | Step-down converter that makes the supply of the computer (5V5A) from the switched battery voltage. |
| U7 | RT8289GSP | Step-down converter that makes the board's own 5 V from the switched battery voltage. |
| U8 | none; the drawing names NCEP3040Q (Hiwonder's schematic) | Empty place for a transistor (NCEP3040Q) with which U4 could switch the computer's supply. A copper link (PP1) bridges it. |
| U11 | RT9013-33GB | Makes 3.3 V for the microcontroller, the motion sensor and the lights from the board's 5 V. |
| U12 | CH9102F | Turns the serial port of the microcontroller into a USB serial port for the computer. |
| Q2 | BAT54S | Two diodes that keep voltage spikes on the servo bus wire away from U2: one leads to ground, the other to the 3.3 V zener diode D2. |
| Q3 | S8050 | Switches the buzzer on and off for pin PA8 of the microcontroller. |
| Q4 | S8550 | Pulls the BOOT0 pin of the microcontroller up when the RTS output of U12 is low. |
| Q5 | S8050 | Pulls the reset pin of the microcontroller low, through D5, when the DTR output of U12 is high and its RTS output is low. |
| D1 | TPPRTR5V0U2X | Protects the data socket against static discharge: clamps its two data lines and its supply contact. |
| D2 | BZT52B3V3JS | 3.3 V zener diode; with Q2 it sets the upper limit of the servo bus wire. |
| D3 | 1N5819 (printed IN5819) | Lets the computer's USB supply feed the board's 5 V, and keeps the board from feeding the computer's USB port. |
| D4 | 5819 | Feeds the servo bus buffer and the pull-up of the bus wire from 3V3, with no way back. |
| D5 | 1N4148 (printed IN4148) | Lets Q5 pull the reset line low but not up. |
| D6 | SS54 | Diode of the converter U7. |
| D8 | SMBJ3.3A | Clamps short voltage spikes on 3V3. |
| F1 | BSMD0603-050-6V | Fuse that resets itself, between the regulator U11 and 3V3. It is the only fuse in the drawing. |
| Y1 | 16 MHz, 10 pF, 20 ppm | 16 MHz crystal, the clock of the microcontroller. |
<!-- END GENERATED -->

Open the first list below before you replace a part: for several of them the type in the drawing, the data sheet and the maker's photograph do not agree fully. The second helps to find a part on the board.
Addresses on a bus are on [buses and registers](buses-and-registers.md).

<details>
<summary>Data sheets of the 22 parts, and what to know about each</summary>

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,references,origin,known_by where=board:control-board -->
| Designator | Documents | Origin | Known by |
|---|---|---|---|
| U1 | [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([entry](../overview/references.md#st-stm32f407-data-sheet)); [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) ([entry](../overview/references.md#st-stm32f407-reference-manual)); [STM32F407 errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf) ([entry](../overview/references.md#st-stm32f407-errata)); [Cortex-M4 programming manual](https://www.st.com/resource/en/programming_manual/pm0214-stm32-cortexm4-mcus-and-mpus-programming-manual-stmicroelectronics.pdf) ([entry](../overview/references.md#st-cortex-m4-programming-manual)); [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([entry](../overview/references.md#maker-control-board-firmware)) | off the shelf | Hiwonder's schematic |
| U2 | [CD74HC126 data sheet](https://www.ti.com/lit/ds/symlink/cd74hc126.pdf) ([entry](../overview/references.md#ti-cd74hc126-data-sheet)) | off the shelf | Hiwonder's schematic |
| U3 | [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([entry](../overview/references.md#qst-qmi8658a-data-sheet)); [Sister board v1.2: IMU lesson](https://drive.google.com/drive/folders/1KHyzFXYtwhziyLUGY2UJh47ooNYSlke-#Lesson%205%20RRC%20QMI8658%20Accelerometer%20and%20Gyroscope%20Source%20Code%20Analysis.pdf) ([entry](../overview/references.md#maker-rrc-qmi8658-lesson)); [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([entry](../overview/references.md#lewisxhe-sensorlib-source)) | off the shelf | Hiwonder's schematic |
| U4 | [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([entry](../overview/references.md#injoinic-ip2723t-data-sheet)) | off the shelf | Hiwonder's schematic |
| U6 | [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) ([entry](../overview/references.md#silergy-sy8370-product-page)); [SY8370 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf) ([entry](../overview/references.md#silergy-sy8370-data-sheet)) | off the shelf | Hiwonder's schematic |
| U7 | [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([entry](../overview/references.md#richtek-rt8289-data-sheet)) | off the shelf | Hiwonder's schematic |
| U8 | [NCEP3040Q data sheet](https://www.ncepower.com/upload/cn/propdf/NCEP3040Q.pdf) ([entry](../overview/references.md#nce-ncep3040q-data-sheet)) | off the shelf | Hiwonder's schematic |
| U11 | [RT9013 data sheet](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf) ([entry](../overview/references.md#richtek-rt9013-data-sheet)) | off the shelf | Hiwonder's schematic |
| U12 | [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([entry](../overview/references.md#wch-ch9102-data-sheet)); [CH343 Linux driver](https://github.com/WCHSoftGroup/ch343ser_linux) ([entry](../overview/references.md#wch-ch343ser-linux-source)) | off the shelf | Hiwonder's schematic |
| Q2 | [BAT54S data sheet](https://www.onsemi.com/download/data-sheet/pdf/bat54slt1-d.pdf) ([entry](../overview/references.md#onsemi-bat54s-data-sheet)) | off the shelf | Hiwonder's schematic |
| Q3 | unknown (look it up in the part maker's documents) | off the shelf | Hiwonder's schematic |
| Q4 | unknown (look it up in the part maker's documents) | off the shelf | Hiwonder's schematic |
| Q5 | unknown (look it up in the part maker's documents) | off the shelf | Hiwonder's schematic |
| D1 | [TPPRTR5V0U2X data sheet](https://datasheet.lcsc.com/datasheet/pdf/27ac79c1e80769f3413a08a3d61a3be6.pdf) ([entry](../overview/references.md#tech-public-tpprtr5v0u2x-data-sheet)) | off the shelf | Hiwonder's schematic |
| D2 | [BZT52B3V3JS data sheet](https://datasheet.lcsc.com/datasheet/pdf/8004cd9b9d8e2ee9283ba07adaa53920.pdf) ([entry](../overview/references.md#mcc-bzt52b3v3js-data-sheet)) | off the shelf | Hiwonder's schematic |
| D3 | [1N5819 data sheet](https://www.vishay.com/docs/88525/1n5817.pdf) ([entry](../overview/references.md#vishay-1n5819-data-sheet)) | off the shelf | Hiwonder's schematic |
| D4 | [1N5819 data sheet](https://www.vishay.com/docs/88525/1n5817.pdf) ([entry](../overview/references.md#vishay-1n5819-data-sheet)) | off the shelf | Hiwonder's schematic |
| D5 | [1N4148 data sheet](https://www.vishay.com/docs/81857/1n4148.pdf) ([entry](../overview/references.md#vishay-1n4148-data-sheet)) | off the shelf | Hiwonder's schematic |
| D6 | unknown (look it up in the part maker's documents) | off the shelf | Hiwonder's schematic |
| D8 | [SMBJ3V3 data sheet](https://www.vishay.com/docs/88940/smbj3v3.pdf) ([entry](../overview/references.md#vishay-smbj3v3-data-sheet)) | off the shelf | Hiwonder's schematic |
| F1 | [BSMD0603 data sheet](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf) ([entry](../overview/references.md#bhfuse-bsmd0603-data-sheet)) | off the shelf | Hiwonder's schematic |
| Y1 | unknown (look it up in the part maker's documents) | off the shelf | Hiwonder's schematic |

- **U1:** It runs at 168 MHz, made from the 16 MHz crystal Y1 by the settings in the maker's firmware file (address 0x0800918C). The program for the maker's general-purpose board version 1.1 expects an 8 MHz crystal and does not fit this board.
- **U2:** Its supply comes from 3V3 through the diode D4 and the resistor R34. The drawing marks R34 "NC/0R", which leaves open whether it is fitted; without it the chip has no direct supply. The linked data sheet is one maker's for the same type.
- **U3:** The schematic prints no letter after the number. There is an A and a C type with different data rates for the same setting; which one is fitted is not known. This spec cites the data sheet of the A type.
- **U4:** The output is live without its help: the transistor U8, with which the chip would switch the output, is left out and bridged by the copper link PP1. The two USB data lines are not connected to it, because R54 and R55 are marked as not fitted.
- **U6:** By its manufacturer's page it switches itself off and stays off after a short circuit, too high an output voltage or overheating. The page lists it as SY8370TMC, the only type of this name there, so order that one; the ending CU in the drawing is not explained there, but by the chip's data sheet (page 2) the print on top of it begins with these two letters. Its enable input hangs on VIN, so the power switch turned off and on again starts it. Pull the data cable too: with it plugged in, about 3.4 V stay on VIN after the switch is off, which can keep the converter's enable input high and the shut-off in force (inferred, not tried).
- **U8:** The drawing marks the part "NC", which means not fitted. The maker's photograph shows bare pads near the computer's supply socket.
- **U12:** Its DTR and RTS outputs also lead, through Q5 and Q4, to the reset pin and the BOOT0 pin of the microcontroller.
- **Q2:** It is a pair of diodes although its name begins with Q. The linked data sheet is one maker's for the same type.
- **D3:** Because of it the board's logic has voltage as soon as the data cable is plugged in, also with the power switch off; the board may still send nothing then. The linked data sheet is one maker's for the same type.
- **D8:** The linked data sheet is of the nearest type found, SMBJ3V3. A part of that name has the larger SMB package, so the part in the maker's photograph may be another type.
- **F1:** By its data sheet (page 2) it holds 0.5 A and trips at 1 A. The part in the maker's photograph is larger than the 0603 size of the type in the drawing.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Packages, makers, buses and supplies of the 22 parts</summary>

No marking has been read off a chip yet, so the makers here are those of the type in the drawing. The maker's photograph shows `U1`, `U2`, `U4`, `U6`, `U7`, the empty place `U8` and `D6` on the top side; the others are taken to be there too (inferred).

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,package,fitted,made_by,bus,supply,known_by where=board:control-board notes=no -->
| Designator | Package | Fitted | Made by | On bus | Fed by | Known by |
|---|---|---|---|---|---|---|
| U1 | LQFP100, 100 pins (part maker's document) | yes | STMicroelectronics (part maker's document) | servo bus; control board I2C bus; control board second I2C bus; control board serial link; control board USB host | 3V3; VDDA | Hiwonder's schematic |
| U2 | 14 pins; the letter D stands for the narrow SO package (inferred) | yes | unknown (photograph it during the teardown) | servo bus | 3V3 | Hiwonder's schematic |
| U3 | LGA, 14 contacts, 2.5 mm x 3 mm (part maker's document) | yes | QST (inferred) | control board I2C bus | 3V3 | Hiwonder's schematic |
| U4 | QFN24 (part maker's document) | yes | Injoinic (part maker's document) | does not apply | 5V5A | Hiwonder's schematic |
| U6 | QFN 3 mm x 4 mm, 13 contacts (part maker's document) | yes | Silergy (part maker's document) | does not apply | VIN | Hiwonder's schematic |
| U7 | SOP-8 with exposed pad (part maker's document) | yes | Richtek (part maker's document) | does not apply | VIN | Hiwonder's schematic |
| U8 | DFN 3.3 mm x 3.3 mm, 8 contacts (part maker's document) | no | does not apply | does not apply | does not apply | Hiwonder's schematic |
| U11 | SOT-23-5 (part maker's document) | yes | Richtek (part maker's document) | does not apply | 5V | Hiwonder's schematic |
| U12 | QFN24, 4 mm x 4 mm (part maker's document) | yes | WCH (part maker's document) | control board serial link; computer USB 2.0 bus | 5V | Hiwonder's schematic |
| Q2 | SOT-23 (part maker's document) | yes | unknown (photograph it during the teardown) | servo bus | does not apply | Hiwonder's schematic |
| Q3 | SOT-23 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| Q4 | SOT-23 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| Q5 | SOT-23 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| D1 | SOT-143, 4 contacts (part maker's document) | yes | TECH PUBLIC (part maker's document) | does not apply | does not apply | Hiwonder's schematic |
| D2 | SOD-323 (part maker's document) | yes | MCC (inferred) | does not apply | does not apply | Hiwonder's schematic |
| D3 | SOD-123 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| D4 | SOD-323 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| D5 | SOD-323 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| D6 | SMB (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| D8 | SOD-123 (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
| F1 | 1206, 3.2 mm x 1.6 mm (inferred) | yes | BHFUSE (part maker's document) | does not apply | does not apply | Hiwonder's schematic |
| Y1 | 3.2 mm x 2.5 mm, 4 contacts (inferred) | yes | unknown (photograph it during the teardown) | does not apply | does not apply | Hiwonder's schematic |
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's schematic; what a data sheet or a photograph adds is marked in the notes and cells.

### Connectors: places and plugs

To make a cable, you need the family and the fitting plug; to plug it in the right way round, the place of pin 1. The families are inferred from a photograph, so measure
before you order.

<details>
<summary>Side, print and pin 1 of the 9 kinds of connector</summary>

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,side,printed_label,pin_1_mark,pin_table,origin,known_by where=board:control-board notes=no -->
| Designator | Side | Printed label | Where pin 1 is | Pin table | Origin | Known by |
|---|---|---|---|---|---|---|
| J8 | top (Hiwonder's document) | - / + (Hiwonder's document) | The terminal marked +, the one next to the charger jack. (inferred) | control-board-battery-input | custom (Hiwonder) | Hiwonder's schematic |
| DC-IN | top (Hiwonder's document) | DC-IN (Hiwonder's document) | The center pin of the jack. (inferred) | control-board-charger-jack | custom (Hiwonder) | Hiwonder's schematic |
| P1 to P10 | unknown (photograph it during the teardown) | - / + / S (at the four sockets on the top) (Hiwonder's document) | The contact at the printed minus sign. At the four on the top it is the left one, looking into the socket with the wide gap of its wall up. (inferred) | control-board-servo-sockets | custom (Hiwonder) | Hiwonder's schematic |
| 5V5A-OUT | top (Hiwonder's document) | 5V5A OUT (Hiwonder's document) | does not apply | control-board-computer-supply | custom (Hiwonder) | Hiwonder's schematic |
| UART | top (Hiwonder's document) | UART (Hiwonder's document) | does not apply | control-board-computer-data | custom (Hiwonder) | Hiwonder's schematic |
| USB-1 | top (Hiwonder's document) | USB-OTG (Hiwonder's document) | does not apply | control-board-usb-host | custom (Hiwonder) | Hiwonder's schematic |
| P01 | bottom (inferred) | SCL / SDA / GND / 5V (Hiwonder's document) | The contact marked 5V. (inferred) | control-board-i2c-p01 | custom (Hiwonder) | Hiwonder's schematic |
| P02 | bottom (inferred) | SCL / SDA / GND / 5V (Hiwonder's document) | The contact marked 5V. (inferred) | control-board-i2c-p02 | custom (Hiwonder) | Hiwonder's schematic |
| J1 | not recorded | not recorded | The hole with the square pad, at the right end with the power switch at the left. (inferred) | control-board-debug-header | custom (Hiwonder) | Hiwonder's schematic |
<!-- END GENERATED -->

"Pin table" is the name under which the connector's pins stand in the file `data/hardware/pins.yaml`.

</details>

<details>
<summary>Family, pitch and fitting plug of the 9 kinds of connector</summary>

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,family,pitch_mm,latch,mates_with,known_by where=board:control-board notes=no -->
| Designator | Family | Pitch (mm) | Held by | Plug that fits | Known by |
|---|---|---|---|---|---|
| J8 | screw terminal, series not established | 5.08 (inferred) | screw | not recorded | Hiwonder's schematic |
| DC-IN | round jack, series not established | not recorded | unknown (photograph it during the teardown) | plug of 5.5 mm outer and 2.5 mm inner diameter (Hiwonder's document) | Hiwonder's schematic |
| P1 to P10 | PH, 2.0 mm (JST) or compatible, upright, for the four on the top; 5264, 2.5 mm (Molex) or compatible for the six underneath (inferred) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | not recorded | Hiwonder's schematic |
| 5V5A-OUT | USB-C socket, 16 contacts | not recorded | unknown (photograph it during the teardown) | USB-C plug | Hiwonder's schematic |
| UART | USB-C socket, 16 contacts | not recorded | unknown (photograph it during the teardown) | USB-C plug | Hiwonder's schematic |
| USB-1 | USB-A socket | not recorded | unknown (photograph it during the teardown) | USB-A plug | Hiwonder's schematic |
| P01 | four contacts in a row, series not established (Hiwonder's document) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | not recorded | Hiwonder's schematic |
| P02 | four contacts in a row, series not established (Hiwonder's document) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | not recorded | Hiwonder's schematic |
| J1 | row of holes, no connector fitted (inferred) | 2.0 (inferred) | not recorded | not recorded | Hiwonder's schematic |
<!-- END GENERATED -->

</details>

**Next:** [computer](computer.md), the board at the other end of the USB cable. If you write firmware, read [control board microcontroller](control-board-microcontroller.md) first; if you write a program that
talks to this board, [control board serial protocol](../api/control-board-serial-protocol.md).

## Open questions

Nobody has looked at the examined board itself yet, so markings, plugs and the print on it are open. For you this means: check the size of a plug and the marking of a chip on your own board before you order. The gap that
matters most is the rating of the power switch.

<details>
<summary>Values still unknown in the tables above</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/chips.yaml,data/hardware/connectors.yaml,data/hardware/pins.yaml where=board:control-board -->
**Photograph it during the teardown** (44)

- `data/hardware/chips.yaml` control-board-microcontroller, control-board-servo-bus-buffer, control-board-imu, control-board-usb-pd-controller, control-board-computer-supply-converter, control-board-5v-converter, control-board-output-switch-place, control-board-3v3-regulator, control-board-usb-serial, control-board-servo-bus-clamp, control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-usb-protection, control-board-servo-bus-zener, control-board-usb-supply-diode, control-board-servo-bus-supply-diode, control-board-reset-diode, control-board-5v-converter-diode, control-board-3v3-surge-protector, control-board-3v3-fuse, control-board-crystal, marking as read
- `data/hardware/chips.yaml` control-board-servo-bus-buffer, made by: several companies make this type
- `data/hardware/chips.yaml` control-board-servo-bus-clamp, control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-usb-supply-diode, control-board-servo-bus-supply-diode, control-board-reset-diode, control-board-5v-converter-diode, control-board-3v3-surge-protector, control-board-crystal, made by
- `data/hardware/connectors.yaml` control-board-dc-in, control-board-servo-sockets, control-board-5v5a-out, control-board-uart, control-board-usb-host, control-board-p01, control-board-p02, latch
- `data/hardware/connectors.yaml` control-board-servo-sockets, side: four on the top, and the other six on the bottom, by the solder joints in the maker's photograph
- `data/hardware/connectors.yaml` control-board-servo-sockets, plugged in: one on the top takes the cable of the arm, by the manual
- `data/hardware/connectors.yaml` control-board-5v5a-out, plugged in: by the manual, the cable to the supply socket of the Jetson Nano; on 2026-12-29 a wall supply fed the computer instead
- `data/hardware/connectors.yaml` control-board-p01, plugged in

**Measure it during the teardown** (3)

- `data/hardware/connectors.yaml` control-board-servo-sockets, pitch mm: by the maker's photograph 2.0 at the four on the top and 2.5 at the six underneath
- `data/hardware/connectors.yaml` control-board-p01, control-board-p02, pitch mm: 2.5 or 2.54, by the maker's photograph

**Look it up in the part maker's documents** (5)

- `data/hardware/chips.yaml` control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-5v-converter-diode, control-board-crystal, references
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Identity and photographs:** enter the board's name, revision and date exactly as printed on it, and which side they are on.
- TODO(teardown-photo): **Identity and photographs:** compare the board with the maker's schematic: is the printed revision the same, and is every chip in the drawing on the board? Enter each difference as a known problem.
- TODO(teardown-photo): **Identity and photographs:** both sides, clean, as `images/control-board/control-board-top-full-01.jpg` and `images/control-board/control-board-bottom-full-01.jpg`, with alt text that says over which edge the board was turned.
- TODO(teardown-photo): **Identity and photographs:** annotated copies of both sides, one set with the chips numbered and one with the connectors, buttons and lights numbered.
- TODO(teardown-photo): **Identity and photographs:** the board in the robot with every cable still plugged in; one close-up of each chip marking, readable at full size; one of each connector with pin 1 marked.
- TODO(teardown-photo): **Chips:** enter the marking as read, the side and the package of every chip, and whether each place in the schematic is fitted. Three places matter most: `R56` beside `U6` (can the computer's supply be raised?), `R34` beside `U2` (what feeds the servo bus buffer? the drawing marks it "NC/0R") and the fuse `F1`.
- TODO(teardown-photo): **Connectors:** enter the side, the printed text, the family, the latch, the pin 1 mark and what is plugged in for every connector, including any on the underside.
- TODO(teardown-measure): **Connectors:** measure the pitch of every connector and name the plug housing that fits.
- TODO(teardown-measure): **Servo sockets:** with the battery out and the data cable pulled, check pin by pin that the same pins of all servo sockets are joined.
- TODO(teardown-photo): **Battery input and charger jack:** enter which battery terminal is positive, as printed on the examined board.
- TODO(teardown-measure): **Battery input and charger jack:** measure the inner and outer size of the jack and check which contact is positive; the drawing makes the center contact positive.
- TODO(teardown-photo): **Finding your way on the board:** read the names of the two buttons above the power switch without glare; by the schematic they are `RST` and `BOOT`. Do not press them.
- TODO(teardown-photo): **Finding your way on the board:** enter any connector, unfitted header or row of test points that is not in the schematic.
- TODO(robot-on): **Servo bus circuit:** measure the voltage levels on the servo line when it is idle and when a servo answers, with leads clipped to signal and ground while battery and data cable were out, because the battery's voltage stands on the contact beside them.
- TODO(teardown-photo): **Known limits:** photograph the print on the side of the power switch `S1`; it settles which switch it is and its rating.
- TODO(robot-on): **Known limits:** measure the voltage from the plus screw of `J8` to the middle pin of a servo socket, holding a pose and stepping. Robot on a stand with the feet clear; clip both leads on with the battery out, insulated and clear of the joints, because nothing fuses these two contacts; step by a counted walk. With the battery's current, which is an open point of [power](power.md), it gives the loss in the switch.
- TODO(ask-maker): **Known limits:** ask for the highest current of the power switch, the servo sockets and the supply output, together and each.
- TODO(ask-maker): ask whether the board layout or an updated schematic can be had, and whether the schematic may be republished.
- TODO(ask-maker): ask which board revisions have been shipped and how they differ.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>42 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_and_unpack
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>57 places cited</summary>

  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 1, buttons BOOT and RST
  - sheet 2, J8
  - sheet 2, DC-IN
  - sheet 2, P1 to P10
  - sheet 1, 5V5A-OUT
  - sheet 1, UART
  - sheet 1, UART and U12
  - sheet 2, USB-1
  - sheet 2, P01
  - sheet 2, P02
  - sheet 1, J1
  - sheet 2, power input
  - sheet 2, servo sockets (net VIN)
  - sheet 2, R23, D4, Q2 and D2
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
  - sheet 1, UART, D3 and U12
  - sheet 2, S1
  - sheet 1, RST
  - sheet 1, BOOT, R35 and R6
  - sheet 1, K1
  - sheet 1, K2
  - sheet 1, PWR1
  - sheet 1, PWR2
  - sheet 1, LED1
  - sheet 1, LED2
  - sheet 1, LED3
  - sheet 2, BUZ1 and Q3
  - sheet 1, serial download circuit and buttons
  - sheets 1 and 2 (no such circuit)
  - title block
  - sheet 1, U1
  - sheet 2, U2
  - sheet 2, U3
  - sheet 1, U4
  - sheet 2, U6
  - sheet 2, U7
  - sheet 1, U8 and PP1
  - sheet 1, U8
  - sheet 2, U11
  - sheet 1, U12
  - sheet 2, Q2
  - sheet 2, Q3
  - sheet 1, Q4
  - sheet 1, Q5
  - sheet 1, D1
  - sheet 2, D2
  - sheet 1, D3
  - sheet 2, D4
  - sheet 1, D5
  - sheet 2, D6
  - sheet 2, D8
  - sheet 2, F1
  - sheet 1, Y1

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>13 places cited</summary>

  - page 32
  - page 91
  - pages 28 and 32
  - section 1.6.1
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.2.2.4
  - section 1.3.1.2
  - section 1.8.1
  - section 1.2.2.4, photograph of the control board
  - section 1.3.1
  - section 1.1.2
  - page 38, photograph of a Jetson robot switched on
  - section 1.8.2.2

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.10
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
  - address 0x08007F10
  - address 0x080087F8, PB10 and PB11 set up; PB6 and PB7 are not
  - address 0x080113C0 (only functions 1, 2, 5 and 10 are handled)
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): page 3
- [Sister board: download folder](https://drive.google.com/drive/folders/1XBL2pdDXOVoiNNGgitFoBGrAt86nP8Ex) ([details](../overview/references.md#maker-rrc-tutorial-folder))
- [Sister board: schematic](https://drive.google.com/drive/folders/1TqwfYaTUUbAR0qwMXtI8T3rz0LooR8t5#Ros%20Robot%20ControllerV1.1.pdf) ([details](../overview/references.md#maker-rrc-schematic)): sheet 3
- [Sister board v1.2: hardware introduction](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#1.%20ROS%20Robot%20Controller%20Hardware%20Introduction.pdf) ([details](../overview/references.md#maker-rrc-v1-2-hardware-introduction)): page 2
- [Sister board v1.2: circuits explained](https://drive.google.com/drive/folders/1veQpjctcZdG6AKbEzQzA222D5pS6ygZm#2.%20ROS%20Robot%20Controller%20Schematic%20Explanation.pdf) ([details](../overview/references.md#maker-rrc-v1-2-schematic-explanation)): page 5
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Sister board v1.2: IMU lesson](https://drive.google.com/drive/folders/1KHyzFXYtwhziyLUGY2UJh47ooNYSlke-#Lesson%205%20RRC%20QMI8658%20Accelerometer%20and%20Gyroscope%20Source%20Code%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-qmi8658-lesson))
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet))
  - page 116
  - section 8
  - figure 13
- [STM32F407 reference manual](https://www.st.com/resource/en/reference_manual/dm00031020-stm32f405-415-stm32f407-417-stm32f427-437-and-stm32f429-439-advanced-arm-based-32-bit-mcus-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32f407-reference-manual))
- [Cortex-M4 programming manual](https://www.st.com/resource/en/programming_manual/pm0214-stm32-cortexm4-mcus-and-mpus-programming-manual-stmicroelectronics.pdf) ([details](../overview/references.md#st-cortex-m4-programming-manual))
- [STM32F407 errata](https://www.st.com/resource/en/errata_sheet/es0182-stm32f405407xx-and-stm32f415417xx-device-errata-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32f407-errata))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [STM32 serial loader note (AN3155)](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-usart-bootloader-application-note))
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([details](../overview/references.md#wch-ch9102-data-sheet))
  - page 1
  - page 2
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet)): page 1
- [CD74HC126 data sheet](https://www.ti.com/lit/ds/symlink/cd74hc126.pdf) ([details](../overview/references.md#ti-cd74hc126-data-sheet))
- [SY8370 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf) ([details](../overview/references.md#silergy-sy8370-data-sheet))
- [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) ([details](../overview/references.md#silergy-sy8370-product-page))
  - section "Parameters"
  - section "Features"
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([details](../overview/references.md#richtek-rt8289-data-sheet)): page 1
- [RT9013 data sheet](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf) ([details](../overview/references.md#richtek-rt9013-data-sheet)): page 1
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet)): page 1
- [TPPRTR5V0U2X data sheet](https://datasheet.lcsc.com/datasheet/pdf/27ac79c1e80769f3413a08a3d61a3be6.pdf) ([details](../overview/references.md#tech-public-tpprtr5v0u2x-data-sheet)): page 1
- [BAT54S data sheet](https://www.onsemi.com/download/data-sheet/pdf/bat54slt1-d.pdf) ([details](../overview/references.md#onsemi-bat54s-data-sheet)): page 1
- [BZT52B3V3JS data sheet](https://datasheet.lcsc.com/datasheet/pdf/8004cd9b9d8e2ee9283ba07adaa53920.pdf) ([details](../overview/references.md#mcc-bzt52b3v3js-data-sheet)): page 1
- [1N5819 data sheet](https://www.vishay.com/docs/88525/1n5817.pdf) ([details](../overview/references.md#vishay-1n5819-data-sheet))
- [1N4148 data sheet](https://www.vishay.com/docs/81857/1n4148.pdf) ([details](../overview/references.md#vishay-1n4148-data-sheet))
- [BSMD0603 data sheet](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf) ([details](../overview/references.md#bhfuse-bsmd0603-data-sheet)): page 2
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet)): page 2
- [SMBJ3V3 data sheet](https://www.vishay.com/docs/88940/smbj3v3.pdf) ([details](../overview/references.md#vishay-smbj3v3-data-sheet))
- [NCEP3040Q data sheet](https://www.ncepower.com/upload/cn/propdf/NCEP3040Q.pdf) ([details](../overview/references.md#nce-ncep3040q-data-sheet)): page 1
- [KH-SK22F12 drawing](https://www.kinghelm.net/upload/file/20231220/KH-SK22F12-G5-8.jpg) ([details](../overview/references.md#kinghelm-kh-sk22f12-data-sheet))
- [C&K slide switch catalog](https://www.farnell.com/datasheets/1851186.pdf) ([details](../overview/references.md#ck-slide-switches-data-sheet)): page 61
- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([details](../overview/references.md#lewisxhe-sensorlib-source))
- [CH343 Linux driver](https://github.com/WCHSoftGroup/ch343ser_linux) ([details](../overview/references.md#wch-ch343ser-linux-source))
- [Community firmware for the sister board](https://github.com/JRavenelco/hiwonder-rrc-extended-firmware) ([details](../overview/references.md#jravenelco-rrc-extended-firmware-source))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
