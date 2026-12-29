<!--
title: "Control board: nets and parts"
description: "The complete lists behind the control board's circuit -- every net with its contacts, every resistor, capacitor and coil, pin names of the chips, places, sizes and voltage ratings of parts."
part: rebuild
status: draft
order: 13
group: Hardware
-->
# Control board: nets and parts

The net list says which contacts of the control board copper must join, and with which small parts between them. You need it to draw the board again, or to find with a meter where a broken one
fails. The page also gives the places and sizes of the parts. What each circuit does, and what to change in a copy, is on [control board circuit](control-board-circuit.md); the sections here follow the same order. The net `VIN` carries battery voltage without a fuse, so
check each circuit against its table before you order a board.

The nets and values restate the [maker's schematic](../overview/references.md#maker-schematic) V1.0; places and sizes were worked out from the maker's photograph of the board. No real board was compared with either. Read first: [control board circuit](control-board-circuit.md).

## How to read the tables

A net is a set of contacts that copper joins. Each circuit below has a table of its nets and a table of its parts with two contacts, such as resistors and capacitors. Take the net `VIN` as an example: its row lists `U6.1` and `C59`, so
pin 1 of the chip `U6` and one end of the capacitor `C59` are joined to it. The row of `C59` in the parts table names both its nets, `VIN` and `GND`.

- `U1.35` means pin 35 of `U1`. A resistor or a plain capacitor has two alike ends, so it stands without a pin.
- `.A` is the anode and `.K` the cathode of a diode or light.
- Net names with lowercase letters are this spec's own, because the drawing prints none there.
- A light, a button and the net that drives it can have the same name (`LED1`, `K1`).
- "Bypass" and "store" in the job of a part mean a capacitor that keeps a supply steady.
- The six contacts of the switch `S1` have no numbers in the drawing. Their names are explained under [power input](control-board-circuit.md#power-input).

The contacts of the transistors `Q3`, `Q4` and `Q5` are named by function. The drawing numbers those of `Q5` 1 base, 2 emitter, 3 collector, and prints no numbers for `Q3` and `Q4`. Use the same order for all three. Check it against the part you buy, because makers differ. In the photograph the collector of all three
is the single contact on its side, as this order asks.

Diodes need the same care. The drawing numbers `D3` and `D5` 1 at the anode and 2 at the cathode, but many part libraries number them the other way round. So join diodes by `.A` and `.K`, never by number.

To work with a script instead, take the two data files `data/hardware/control-board-nets.yaml` and `data/hardware/control-board-parts.yaml`. They hold the same list, and in the first every contact of the drawing stands exactly once. A third file, `data/hardware/control-board-copy-changes.yaml`, turns this list into that of the [recommended copy](#the-net-list-of-the-copy).

The USB-C sockets `UART` and `5V5A-OUT` stand in the lists with the 12 contacts that the drawing names. A footprint with 16 names has four more, each on one pad with a contact of the list: `B12` with `A1`, `B9` with `A4`, `B4` with `A9`, and `B1` with `A12`.

How this is known: the maker's schematic, sheets 1 and 2. The net list was checked by script, and every part name printed in the drawing is in it. The drawing has no `U5`, `U9`, `U10`, `Q1` or `D7`, and no test points.

## Supplies and grounds

These nets run through all circuits, so a contact of any chip may stand here and not in the table of its circuit. How they follow from each other is on [control board circuit](control-board-circuit.md#supplies-and-grounds).

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:supplies -->
| Net | Contacts |
|---|---|
| battery | J8.1; DC-IN.1; S1.common A; S1.common B |
| VIN | S1.closed A; S1.closed B; U6.1; U7.7; P1.2; P2.2; P3.2; P4.2; P5.2; P6.2; P7.2; P8.2; P9.2; P10.2; EC2.+; C19; C27; C59; C60; R49; C33; C34; R21; R27; EC1.+; EC3.+; C4; C20 |
| 5V5A | U4.24; U8.5; U8.6; U8.7; U8.8; L3; R52; R51; C58; C24; C1.+; PP1; C36; R17 |
| VBUS | U4.22; U8.1; U8.2; U8.3; 5V5A-OUT.A4; 5V5A-OUT.A9; PP1; C53; C25; R45 |
| 5V | U11.1; U11.3; U12.7; U12.8; D3.K; P01.1; P02.1; USB-1.1; BUZ1.+; L2; C46.+; C30; C31; R31; C39; C50; C49; C28 |
| 3V3 | U1.6; U1.11; U1.28; U1.50; U1.75; U1.100; U3.5; U3.8; F1.2; D8.K; Q4.emitter; D4.A; J1.1; C45.+; C23; CR1; L1; C5; C6; C14; C15; C16; C26; R9; R35; R38; R7; R11; R16; R12; C17; C18; R13; R1; R20; R19; R22; R29; R40; R41 |
| VDDA | U1.22; L1; C13; C21; C8; C7; R33 |
| VREF+ | U1.21; R33; C9 |
| VREF- | U1.20; R4; C9 |
| AGND | CR2; CR5; C22; C13; C21; C8; C7; R4 |
| GND | J8.2; DC-IN.2; DC-IN.3; U1.10; U1.27; U1.74; U1.99; U2.7; U3.6; U3.7; U4.8; U4.9; U4.10; U4.18; U4.25; U6.3; U6.11; U7.6; U7.9; U11.2; U12.2; U12.pad; D6.A; D8.A; Y1.2; Y1.4; RST.2; UART.A1; UART.A12; D1.1; Q2.1; D2.A; P01.2; P02.2; USB-1.4; USB-1.shell; Q3.emitter; K1.2; K2.2; PWR1.K; PWR2.K; J1.2; P1.1; P2.1; P3.1; P4.1; P5.1; P6.1; P7.1; P8.1; P9.1; P10.1; EC2.-; C19; C27; C59; C60; R48; R46; R50; C62; C64; R53; C58; C24; C1.-; C53; C25; C36; C35; R24; RNTC; R37; R47; C33; C34; C46.-; C30; C31; R28; R26; C39; C38; C45.-; C23; CR3; CR4; CR5; C22; C5; C6; C14; C15; C16; C26; R6; R5; C2; C3; C12; R15; R25; C10; C11; C50; C49; EC1.-; EC3.-; C4; C20; C17; C18; C28; R30 |
| GND1 | U4.11; 5V5A-OUT.A1; 5V5A-OUT.A12; R47 |

- **battery:** The drawing gives this net no name. It is live whenever the battery is joined, whatever the switch says.
- **VBUS:** The same copper as 5V5A, through the bridge PP1. Not the supply contact of the socket UART.
- **5V:** Two sources: the coil L2, and the USB cable through D3.
- **AGND:** Meets GND at CR5 only.
- **GND1:** Ground of the socket 5V5A-OUT only. It meets GND at R47 and nowhere else.
<!-- END GENERATED -->

`VREF+` and `VREF-` are the two ends of the reference of the microcontroller's analog converter.

## Power input

The nets of [this circuit](control-board-circuit.md#power-input), `battery` and `VIN`, stand in the table above. Three capacitors stand on `VIN` beside the switch.

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:power-input -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| EC2 | 100 uF, 16 V, polarized | VIN | GND | Store on VIN next to the power switch. |
| C19 | 10 uF | VIN | GND | Store on VIN. |
| C27 | 100 nF | VIN | GND | Bypass on VIN. |
<!-- END GENERATED -->

## Supply for the computer

These are the contacts and parts around the converter `U6` ([explanation](control-board-circuit.md#supply-for-the-computer)). First the nets:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:computer-supply -->
| Net | Contacts |
|---|---|
| u6-switch | U6.2; U6.12; C61; L3 |
| u6-power-good | U6.4; R46 |
| u6-enable | U6.5; R49; R48 |
| u6-current-limit | U6.7; R50 |
| u6-feedback | U6.8; R52; R53; C63; R56 |
| u6-bypass | U6.9; C64 |
| u6-vcc | U6.10; C62 |
| u6-boot | U6.13; C61 |
| u6-feed-forward | R51; C63 |
<!-- END GENERATED -->

Then the parts. Whether `R56` is fitted on a real board is not known; leave it out of a copy.

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,fitted,job where=circuit:computer-supply -->
| Designator | Value | From net | To net | Fitted | Job |
|---|---|---|---|---|---|
| C59 | 22 uF, 25 V | VIN | GND | yes | Input capacitor of U6; place it at pins 1 and 3. |
| C60 | 100 nF, 50 V | VIN | GND | yes | Input bypass of U6. |
| R49 | 10 kohm | VIN | u6-enable | yes | Lifts the enable input of U6, so that it starts by itself. |
| R48 | 100 kohm | u6-enable | GND | yes | With R49 puts 0.91 of VIN on the enable input. |
| R46 | 10 kohm | u6-power-good | GND | yes | Holds the power-good output of U6 low; nothing reads it. |
| R50 | 10 kohm | u6-current-limit | GND | yes | Pulls the ILMT input of U6 low; the level there chooses the current limit of the chip. |
| C61 | 100 nF | u6-boot | u6-switch | yes | Boot capacitor of the high-side switch of U6. |
| C62 | 2.2 uF (printed as the number code 225) | u6-vcc | GND | yes | Capacitor of the internal 3.3 V supply of U6. |
| C64 | 1 uF (printed as the number code 105) | u6-bypass | GND | yes | Capacitor at the unused BYP input of U6. |
| L3 | 1.5 uH | u6-switch | 5V5A | yes | Power coil of U6; it carries the whole current of the computer. |
| R52 | 100 kohm | 5V5A | u6-feedback | yes | Upper resistor of the voltage setting of U6. |
| R53 | 13 kohm | u6-feedback | GND | yes | Lower resistor of the voltage setting of U6. |
| R51 | 1 kohm | 5V5A | u6-feed-forward | yes | With C63 speeds up the regulation of U6. |
| C63 | 2.2 nF (printed as the number code 222) | u6-feed-forward | u6-feedback | yes | With R51 speeds up the regulation of U6. |
| R56 | no value printed | u6-feedback | FB | unknown (photograph it during the teardown) | Would let U4 raise the voltage of 5V5A. |
| C58 | 100 nF | 5V5A | GND | yes | Output bypass of U6. |
| C24 | 10 uF | 5V5A | GND | yes | Output capacitor of U6. |
| C1 | 220 uF, 10 V, polarized | 5V5A | GND | yes | Output store of U6. |
<!-- END GENERATED -->

## Socket 5V5A-OUT

Here stand the socket for the computer and its controller `U4` ([explanation](control-board-circuit.md#socket-5v5a-out)). First the nets:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:usb-c-output -->
| Net | Contacts |
|---|---|
| u4-vcc | U4.1; C35 |
| u4-cmpv | U4.2; R37 |
| u4-cmpi | U4.3; R39 |
| u4-feedback | U4.5; R42 |
| CC2 | U4.14; 5V5A-OUT.B5 |
| u4-dp | U4.15; R54 |
| u4-dm | U4.16; R55 |
| CC1 | U4.17; 5V5A-OUT.A5 |
| u4-ntc | U4.19; R24; RNTC |
| u8-gate | U4.23; U8.4; R45 |
| DP | 5V5A-OUT.A6; 5V5A-OUT.B6; R54 |
| DM | 5V5A-OUT.A7; 5V5A-OUT.B7; R55 |
| FB | R56; C48; R42 |
| u4-compensation | R39; C48 |

- **FB:** Leads from U4 to the feedback of U6, but only if R56 is fitted.
<!-- END GENERATED -->

Then the parts. The three that the drawing marks as left out have "no" under "Fitted".

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,fitted,job where=circuit:usb-c-output -->
| Designator | Value | From net | To net | Fitted | Job |
|---|---|---|---|---|---|
| PP1 | copper bridge on the board, no part | 5V5A | VBUS | yes | Joins the converter to the socket in place of U8. |
| C53 | 1 uF | VBUS | GND | yes | Bypass at the socket. |
| C25 | 100 nF | VBUS | GND | yes | Bypass at the VOUT1 input of U4. |
| C36 | 1 uF | 5V5A | GND | yes | Bypass at the VIN input of U4. |
| C35 | 2.2 uF | u4-vcc | GND | yes | Capacitor of the internal supply of U4. |
| R45 | 100 kohm | u8-gate | VBUS | yes | Holds U8 off; idle while U8 is left out. |
| R24 | 100 kohm | u4-ntc | GND | yes | Stands in for the temperature sensor, so that U4 never reports overheating. |
| RNTC | 100 kohm, B value 3950 | u4-ntc | GND | no | Temperature sensor of U4, in parallel to R24. |
| R37 | 1 kohm | u4-cmpv | GND | yes | Ties the input CMPV of U4 low; it serves another kind of converter than U6. |
| R39 | 100 ohm | u4-cmpi | u4-compensation | yes | With C48 the compensation of the current loop of U4. |
| C48 | 3.3 nF | u4-compensation | FB | yes | With R39 the compensation of the current loop of U4. |
| R42 | 1 kohm | u4-feedback | FB | yes | From the voltage control output of U4 toward the converter. |
| R47 | 0.010 ohm, 2 W | GND1 | GND | yes | Current measurement of U4: the return current of the socket passes it. |
| R54 | 0 ohm assumed; the drawing prints NC and no value | u4-dp | DP | no | Would join the D+ wire of the socket to U4. |
| R55 | 0 ohm assumed; the drawing prints NC and no value | u4-dm | DM | no | Would join the D- wire of the socket to U4. |
<!-- END GENERATED -->

## The board's own 5 V and the battery reading

The converter `U7` and the divider that measures the battery both hang on `VIN` ([explanation](control-board-circuit.md#the-boards-own-5-v-and-the-battery-reading)). The nets and parts of the converter:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:board-5v -->
| Net | Contacts |
|---|---|
| u7-boot | U7.1; C32 |
| FB1 | U7.4; R31; R28 |
| u7-enable | U7.5; R21 |
| u7-switch | U7.8; D6.K; C32; L2 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:board-5v -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| C33 | 22 uF | VIN | GND | Input capacitor of U7. |
| C34 | 4.7 uF | VIN | GND | Input capacitor of U7. |
| R21 | 100 kohm | VIN | u7-enable | Switches U7 on as soon as VIN is there. |
| C32 | 10 nF | u7-boot | u7-switch | Boot capacitor of U7. |
| L2 | 15 uH | u7-switch | 5V | Power coil of U7. |
| C46 | 220 uF, 10 V, polarized | 5V | GND | Output store of U7. |
| C30 | 22 uF, 10 V | 5V | GND | Output capacitor of U7. |
| C31 | 100 nF | 5V | GND | Output bypass of U7. |
| R31 | 10 kohm, 0.1 percent | 5V | FB1 | Upper resistor of the voltage setting of U7. |
| R28 | 3.16 kohm | FB1 | GND | Lower resistor of the voltage setting of U7. |
<!-- END GENERATED -->

The net and parts of the battery reading:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:battery-sense -->
| Net | Contacts |
|---|---|
| VBAT_DAC | U1.35; R27; R26 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:battery-sense -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R27 | 100 kohm, 1 percent | VIN | VBAT_DAC | Upper resistor of the battery divider. |
| R26 | 10 kohm, 1 percent | VBAT_DAC | GND | Lower resistor of the battery divider. |
<!-- END GENERATED -->

## 3.3 V

The regulator `U11` has one net of its own, between its output and the fuse `F1` ([explanation](control-board-circuit.md#33-v)).

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:board-3v3 -->
| Net | Contacts |
|---|---|
| u11-output | U11.5; F1.1; C38 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:board-3v3 -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| C39 | 1 uF | 5V | GND | Input capacitor of U11. |
| C38 | 1 uF | u11-output | GND | Output capacitor of U11, ahead of the fuse. |
| C45 | 10 uF, 10 V, polarized | 3V3 | GND | Store on 3V3. |
| C23 | 100 nF | 3V3 | GND | Bypass on 3V3. |
<!-- END GENERATED -->

## Microcontroller

These parts let `U1` run at all; its signal pins stand with the circuits that they lead to ([explanation](control-board-circuit.md#microcontroller)). `CR2` is not fitted.

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:microcontroller -->
| Net | Contacts |
|---|---|
| u1-pin-19 | U1.19; CR1; CR2 |
| BOOT1 | U1.37; R5 |
| u1-vcap-1 | U1.49; CR4 |
| u1-vcap-2 | U1.73; CR3 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,fitted,job where=circuit:microcontroller -->
| Designator | Value | From net | To net | Fitted | Job |
|---|---|---|---|---|---|
| CR1 | 0 ohm | 3V3 | u1-pin-19 | yes | Feeds pin 19 of U1. |
| CR2 | no value printed | u1-pin-19 | AGND | no | Would ground pin 19 for a chip type that needs it. |
| CR3 | 2.2 uF | u1-vcap-2 | GND | yes | Core supply of U1; a capacitor in spite of its name. |
| CR4 | 2.2 uF | u1-vcap-1 | GND | yes | Core supply of U1; a capacitor in spite of its name. |
| CR5 | 0 ohm | AGND | GND | yes | The single joint of analog and common ground. |
| C22 | 100 nF | AGND | GND | yes | In parallel to CR5. |
| L1 | 120 ohm at 100 MHz | 3V3 | VDDA | yes | Filters the analog supply. |
| C13 | 100 nF | VDDA | AGND | yes | Bypass of the analog supply. |
| C21 | 100 nF | VDDA | AGND | yes | Bypass of the analog supply. |
| C8 | 100 nF | VDDA | AGND | yes | Bypass of the analog supply. |
| C7 | 10 uF | VDDA | AGND | yes | Store of the analog supply. |
| R33 | 0 ohm | VDDA | VREF+ | yes | Makes the analog supply the reference of the converter. |
| R4 | 0 ohm | AGND | VREF- | yes | Ground of the converter. |
| C9 | 100 nF | VREF+ | VREF- | yes | Bypass of the reference. |
| C5 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| C6 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| C14 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| C15 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| C16 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| C26 | 100 nF | 3V3 | GND | yes | Bypass at a supply pin of U1. |
| R6 | 10 kohm | BOOT0 | GND | yes | Keeps BOOT0 low: normal start. |
| R5 | 10 kohm | BOOT1 | GND | yes | Keeps BOOT1 low: with BOOT0 high the built-in loader starts. |
<!-- END GENERATED -->

## Clock, reset and buttons RST and BOOT

The crystal, the reset line and the start-up mode belong together ([explanation](control-board-circuit.md#clock-reset-and-buttons-rst-and-boot)). `R6` stands with the microcontroller, `R2` with the USB link.

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:clock-and-reset -->
| Net | Contacts |
|---|---|
| OSCIN | U1.12; Y1.1; C2 |
| OSCOUT | U1.13; Y1.3; C3 |
| NRST | U1.14; RST.1; D5.A; R9; C12 |
| BOOT0 | U1.94; BOOT.1; R6; R2 |
| boot-button | BOOT.2; R35 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:clock-and-reset -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| C2 | 10 pF | OSCIN | GND | Load capacitor of the crystal. |
| C3 | 10 pF | OSCOUT | GND | Load capacitor of the crystal. |
| R9 | 10 kohm | 3V3 | NRST | Pull-up of the reset line. |
| C12 | 100 nF | NRST | GND | Delays the end of a reset; sits across the button RST. |
| R35 | 10 kohm | 3V3 | boot-button | Pull-up that the button BOOT joins to BOOT0. |
<!-- END GENERATED -->

## USB link

This circuit joins the socket `UART` to `U1` through `U12` ([explanation](control-board-circuit.md#usb-link)). The rows with `Q4` and `Q5` belong to [reset and loader](control-board-circuit.md#reset-and-loader).

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:computer-link -->
| Net | Contacts |
|---|---|
| PA9 | U1.68; U12.20 |
| PA10 | U1.69; U12.21 |
| USB1_D+ | U12.3; UART.A6; UART.B6; D1.3 |
| USB1_D- | U12.4; UART.A7; UART.B7; D1.2 |
| u12-vio | U12.5; C11; R3 |
| u12-3v3 | U12.6; C10; R3 |
| RTS | U12.19; Q5.emitter; R10 |
| u12-dtr | U12.23; R18 |
| uart-vbus | UART.A4; UART.A9; D1.4; D3.A |
| uart-cc1 | UART.A5; R15 |
| uart-cc2 | UART.B5; R25 |
| q5-base | Q5.base; R18 |
| q5-collector | Q5.collector; D5.K; R38 |
| q4-base | Q4.base; R10 |
| q4-collector | Q4.collector; R2 |

- **RTS:** Low while a program on the computer has the RTS line switched on.
- **u12-dtr:** Low while a program on the computer has the DTR line switched on.
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:computer-link -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R15 | 5.1 kohm | uart-cc1 | GND | Marks the socket as a device that takes 5 V. |
| R25 | 5.1 kohm | uart-cc2 | GND | Marks the socket as a device that takes 5 V. |
| C10 | 100 nF | u12-3v3 | GND | Capacitor of the internal 3.3 V supply of U12. |
| C11 | 1 uF | u12-vio | GND | Capacitor of the signal supply of U12. |
| R3 | 0 ohm | u12-3v3 | u12-vio | Feeds the signal supply of U12 from its own 3.3 V. |
| C50 | 100 nF | 5V | GND | Bypass of U12. |
| C49 | 10 uF | 5V | GND | Store of U12. |
| R18 | 10 kohm | u12-dtr | q5-base | Base resistor of Q5. |
| R38 | 10 kohm | 3V3 | q5-collector | Collector resistor of Q5. |
| R10 | 1 kohm | RTS | q4-base | Base resistor of Q4. |
| R2 | 1 kohm | q4-collector | BOOT0 | From Q4 to BOOT0. |
<!-- END GENERATED -->

## Servo bus circuit

The buffer `U2` stands between `U1` and the ten servo sockets ([explanation](control-board-circuit.md#servo-bus-circuit)). Whether `R34` is fitted on a real board is not known; fit it in a copy.

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:servo-bus -->
| Net | Contacts |
|---|---|
| TX_CON | U1.38; U2.1 |
| RX_CON | U1.39; U2.4 |
| TX | U1.63; U2.2 |
| RX | U1.64; U2.6 |
| SERVO_SIGNAL-TO | U2.3; U2.5; Q2.3; R23; R8 |
| u2-supply | U2.14; R34 |
| servo-pull-up | D4.K; R34; R23 |
| servo-clamp | Q2.2; D2.K |
| SERVO_SIGNAL | P1.3; P2.3; P3.3; P4.3; P5.3; P6.3; P7.3; P8.3; P9.3; P10.3; R8 |

- **servo-clamp:** A node of its own between Q2 and D2; it does not touch the supply of U2.
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,fitted,job where=circuit:servo-bus -->
| Designator | Value | From net | To net | Fitted | Job |
|---|---|---|---|---|---|
| R34 | 0 ohm; the drawing prints NC/0R | servo-pull-up | u2-supply | unknown (photograph it during the teardown) | Direct supply of U2. |
| R23 | 1 kohm | servo-pull-up | SERVO_SIGNAL-TO | yes | Pull-up of the servo wire. |
| R8 | 100 ohm | SERVO_SIGNAL-TO | SERVO_SIGNAL | yes | In series between the buffer and the sockets. |
| EC1 | 100 uF, 16 V, polarized | VIN | GND | yes | Store at the servo sockets. |
| EC3 | 100 uF, 16 V, polarized | VIN | GND | yes | Store at the servo sockets. |
| C4 | 100 nF | VIN | GND | yes | Bypass at the servo sockets. |
| C20 | 100 nF | VIN | GND | yes | Bypass at the servo sockets. |
<!-- END GENERATED -->

## Motion sensor and I2C headers

The motion sensor `U3` and the header `P02` share their two wires ([explanation](control-board-circuit.md#motion-sensor-and-i2c-headers)):

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:motion-sensor -->
| Net | Contacts |
|---|---|
| SCL | U1.47; U3.13; P02.4; R11 |
| SDA | U1.48; U3.14; P02.3; R7 |
| INT2 | U1.51; U3.9 |
| u3-address | U3.1; R16 |
| u3-select | U3.12; R12 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:motion-sensor -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R7 | 1 kohm | 3V3 | SDA | Pull-up of the data wire. |
| R11 | 1 kohm | 3V3 | SCL | Pull-up of the clock wire. |
| R16 | 0 ohm | 3V3 | u3-address | Ties the address pin of U3 high: address 0x6A. |
| R12 | 0 ohm | 3V3 | u3-select | Ties the select pin of U3 high: I2C in place of SPI. |
| C17 | 100 nF | 3V3 | GND | Bypass at pin 8 of U3. |
| C18 | 100 nF | 3V3 | GND | Bypass at pin 5 of U3. |
<!-- END GENERATED -->

The header `P01` has two wires of its own:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:i2c-headers -->
| Net | Contacts |
|---|---|
| SCL1 | U1.92; P01.4; R1 |
| SDA1 | U1.93; P01.3; R13 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:i2c-headers -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R13 | 1 kohm | 3V3 | SDA1 | Pull-up of the data wire. |
| R1 | 1 kohm | 3V3 | SCL1 | Pull-up of the clock wire. |
<!-- END GENERATED -->

## USB socket, buzzer, buttons, lights, debug header

The small circuits come last ([explanation](control-board-circuit.md#usb-socket-buzzer-buttons-lights-debug-header)). The socket `USB-1`, for the gamepad's receiver:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:usb-host -->
| Net | Contacts |
|---|---|
| D- | U1.53; RU1 |
| D+ | U1.54; RU2 |
| usb-1-dm | USB-1.2; RU1 |
| usb-1-dp | USB-1.3; RU2 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:usb-host -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| RU1 | 0 ohm | usb-1-dm | D- | In series in the data wire. |
| RU2 | 0 ohm | usb-1-dp | D+ | In series in the data wire. |
| C28 | 22 uF | 5V | GND | Store at the socket USB-1. |
<!-- END GENERATED -->

The buzzer:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:buzzer -->
| Net | Contacts |
|---|---|
| BUZZ | U1.67; R32 |
| q3-collector | BUZ1.-; Q3.collector |
| q3-base | Q3.base; R32; R30 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:buzzer -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R32 | 1 kohm | BUZZ | q3-base | Base resistor of Q3. |
| R30 | 10 kohm | q3-base | GND | Holds Q3 off while the pin floats, as in a reset. |
<!-- END GENERATED -->

The buttons `K1` and `K2`:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:buttons -->
| Net | Contacts |
|---|---|
| K2 | U1.97; K2.1; R19 |
| K1 | U1.98; K1.1; R20 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:buttons -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R20 | 10 kohm | 3V3 | K1 | Pull-up of the button K1. |
| R19 | 10 kohm | 3V3 | K2 | Pull-up of the button K2. |
<!-- END GENERATED -->

The lights:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:lights -->
| Net | Contacts |
|---|---|
| LED1 | U1.56; LED1.K |
| LED2 | U1.57; LED2.K |
| LED3 | U1.58; LED3.K |
| pwr1-anode | PWR1.A; R17 |
| pwr2-anode | PWR2.A; R22 |
| led1-anode | LED1.A; R29 |
| led2-anode | LED2.A; R40 |
| led3-anode | LED3.A; R41 |
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/control-board-parts.yaml columns=designator,value,net_a,net_b,job where=circuit:lights -->
| Designator | Value | From net | To net | Job |
|---|---|---|---|---|
| R17 | 3.3 kohm | 5V5A | pwr1-anode | Current of the light PWR1. |
| R22 | 1 kohm | 3V3 | pwr2-anode | Current of the light PWR2. |
| R29 | 1 kohm | 3V3 | led1-anode | Current of the light LED1. |
| R40 | 1 kohm | 3V3 | led2-anode | Current of the light LED2. |
| R41 | 1 kohm | 3V3 | led3-anode | Current of the light LED3. |
<!-- END GENERATED -->

The debug header `J1` has 3V3 at contact 1, ground at 2, and these two:

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:debug -->
| Net | Contacts |
|---|---|
| SWDIO | U1.72; J1.3 |
| SWDCLK | U1.76; J1.4 |
<!-- END GENERATED -->

## Contacts that are joined to nothing

Every contact that no table above names stands here. Leave these open, except where a data sheet asks for more.

<!-- BEGIN GENERATED table file=data/hardware/control-board-nets.yaml columns=net,contacts where=circuit:open -->
| Net | Contacts |
|---|---|
| open, S1 | S1.open A; S1.open B |
| open, U6 | U6.6 |
| open, U4 | U4.4; U4.6; U4.7; U4.12; U4.13; U4.20; U4.21 |
| open, 5V5A-OUT | 5V5A-OUT.A8; 5V5A-OUT.B8; 5V5A-OUT.shell |
| open, U7 | U7.2; U7.3 |
| open, U11 | U11.4 |
| open, UART | UART.A8; UART.B8; UART.shell |
| open, U12 | U12.1; U12.9; U12.10; U12.11; U12.12; U12.13; U12.14; U12.15; U12.16; U12.17; U12.18; U12.22; U12.24 |
| open, U2 | U2.8; U2.9; U2.10; U2.11; U2.12; U2.13 |
| open, U3 | U3.2; U3.3; U3.4; U3.10; U3.11 |
| open, U1 | U1.1; U1.2; U1.3; U1.4; U1.5; U1.7; U1.8; U1.9; U1.15; U1.16; U1.17; U1.18; U1.23; U1.24; U1.25; U1.26; U1.29; U1.30; U1.31; U1.32; U1.33; U1.34; U1.36; U1.40; U1.41; U1.42; U1.43; U1.44; U1.45; U1.46; U1.52; U1.55; U1.59; U1.60; U1.61; U1.62; U1.65; U1.66; U1.70; U1.71; U1.77; U1.78; U1.79; U1.80; U1.81; U1.82; U1.83; U1.84; U1.85; U1.86; U1.87; U1.88; U1.89; U1.90; U1.91; U1.95; U1.96 |

- **open, S1:** The end contacts that are not used.
- **open, U4:** Pins 4, 6, 7, 12, 13, 20 and 21 have a line but no net in the drawing.
- **open, 5V5A-OUT:** The drawing joins the shell to nothing.
- **open, UART:** The drawing marks the shell as not connected.
- **open, U2:** The inputs of its two unused gates float; see what a rebuild should not copy.
- **open, U1:** All are signal pins of the microcontroller. The published firmware file sets most of them to analog input.
<!-- END GENERATED -->

What to do with the spare inputs of `U2` is under [what not to copy](control-board-circuit.md#what-not-to-copy-and-what-to-keep).

## Nets of the parts that a copy adds

All tables above describe the original. A copy should [differ from it](control-board-circuit.md#what-not-to-copy-and-what-to-keep) in some places, and this table gives the parts and nets that change. None of it was built.

The designators from 101 upward and the net names in lowercase are this spec's. Types named "such as" are examples whose data sheet fits; any part with the same ratings will do.

| Added or changed part | Type | Contacts and nets |
|---|---|---|
| `Q101`, guard against reversed poles | P-channel MOSFET for 30 V or more, gate for 20 V, at most 5 milliohm, such as AON6403 (contacts 1 to 3 source, 4 gate, 5 to 8 drain) | drain at `J8.1` (now a net of its own, `battery-in`), source at `battery`, gate at `q101-gate`. Its built-in diode conducts from the battery to the board, and once it is on the current passes both ways, so charging works |
| `R103` and `D103` | 100 kohm; 12 V zener such as BZT52B12JS | `R103` from `q101-gate` to `GND`; `D103` with its cathode at `battery` and its anode at `q101-gate`, so that a spike cannot break the gate |
| `Q102`, power switch driven by `S1` | as `Q101` | source at `battery`, drain at `VIN`, gate at `q102-gate` |
| `R104`, `R105` and `D105` | 100 kohm; 1 kohm; 12 V zener such as BZT52B12JS | `R104` from `battery` to `q102-gate`; `R105` from `q102-gate` to `s1-common`; `D105` with its cathode at `battery` and its anode at `q102-gate` |
| `S1`, wired anew for `Q102` | as drawn | both common contacts at `s1-common`, both closed ones at `GND`, the open ones free |
| `D102`, clamp on `VIN` | SMBJ15A, one-way | cathode at `VIN`, anode at `GND`; near the servo sockets |
| `C103` | 22 uF, 25 V | from `VIN` to `GND`, beside `C59` |
| `U101`, switch for `USB-1` | a high-side USB power switch for 5 V and 0.5 A that is on when its enable input is high, such as TPS2051C in SOT-23-5 | 1 output at a new net, `usb-1-5v`, with `USB-1.1` and `C28`; 2 at `GND`; 3 (fault output) open; 4 enable and 5 input at `5V` |
| `C102` | 100 nF | from `5V` to `GND`, at the input of `U101` |
| `U2`, spare inputs | as drawn | pins 9, 10, 12 and 13 at `GND` |
| `C101` | 100 nF | from `u2-supply` to `GND`, at `U2.14` |
| `R101`, `R102` | 10 kohm | from `TX_CON` and from `RX_CON` to `GND` |
| `D101`, across the buzzer | 1N4148 | cathode at `5V`, anode at `q3-collector` |
| `D104`, against the leak through `U7`; an option that the recommended copy leaves out | Schottky diode for 30 V and 3 A | anode at `VIN`, cathode at a new net, `u7-input`, with `U7.7`, `C33`, `C34` and `R21` |

Two places change by what is fitted: `R34` gets 0 ohm, and `R56` stays empty. If you take a strong switch for 15 A in place of `Q102`, leave out `Q102`, `R104`, `R105` and `D105` and wire `S1` as in the drawing.

### The net list of the copy

The same changes follow once more, now net by net, so that nobody has to type them in from the table above. Start from the net list of the original, take away the contacts under "Leaves", and add those under "Joins". The rows describe the recommended copy: with `U4` and its parts, and without `D104`.

<!-- BEGIN GENERATED table file=data/hardware/control-board-copy-changes.yaml columns=net,joins,leaves,serves notes=no -->
| Net | Joins | Leaves | Serves |
|---|---|---|---|
| battery-in | J8.1; Q101.5; Q101.6; Q101.7; Q101.8 |  | guard against reversed poles; a new net |
| battery | Q101.1; Q101.2; Q101.3; D103.K; Q102.1; Q102.2; Q102.3; D105.K; R104 | J8.1; S1.common A; S1.common B | guard against reversed poles and power switch; DC-IN.1 stays here |
| q101-gate | Q101.4; D103.A; R103 |  | guard against reversed poles; a new net |
| q102-gate | Q102.4; D105.A; R104; R105 |  | power switch; a new net |
| s1-common | S1.common A; S1.common B; R105 |  | power switch; a new net |
| VIN | Q102.5; Q102.6; Q102.7; Q102.8; D102.K; C103 | S1.closed A; S1.closed B | power switch, clamp and second input capacitor of U6 |
| usb-1-5v | U101.1; USB-1.1; C28 |  | current limit of USB-1; a new net |
| 5V | U101.4; U101.5; C102; D101.K | USB-1.1; C28 | current limit of USB-1, and the diode across the buzzer |
| q3-collector | D101.A |  | diode across the buzzer |
| TX_CON | R101 |  | quiet servo wire during a restart |
| RX_CON | R102 |  | quiet servo wire during a restart |
| u2-supply | C101 |  | steady supply of U2 |
| GND | S1.closed A; S1.closed B; R103; D102.A; C103; U101.2; C102; C101; R101; R102; U2.9; U2.10; U2.12; U2.13 |  | all changes that need ground |
| open | U101.3 | U2.9; U2.10; U2.12; U2.13 | contacts joined to nothing |
<!-- END GENERATED -->

The result has 105 nets, where the original has 100. The five new ones are `battery-in`, `q101-gate`, `q102-gate`, `s1-common` and `usb-1-5v`. As a check, every contact with a point in its name must again stand exactly once, and every plain resistor, capacitor or coil twice.

How this is known: proposals of this spec. The examples are from the data sheets of the [AON6403](../overview/references.md#aos-aon6403-data-sheet) page 1, the [TPS2051C](../overview/references.md#ti-tps2051c-data-sheet) page 4 and the [BZT52B series](../overview/references.md#mcc-bzt52b3v3js-data-sheet).

## Names of the numbered pins

You need these to draw symbols and to check the nets by eye. The pins of `U1` are on [control board microcontroller](../hardware/control-board-microcontroller.md#microcontroller-pins-in-use).

| Part | Pins in order |
|---|---|
| `U2` | 1 enable 1, 2 input 1, 3 output 1, 4 enable 2, 5 input 2, 6 output 2, 7 ground, 8 output 3, 9 input 3, 10 enable 3, 11 output 4, 12 input 4, 13 enable 4, 14 supply. An enable is on when high |
| `U3` | 1 SDO/SA0 (address), 2 SDx, 3 SCx, 4 INT1, 5 VDDIO, 6 and 7 ground, 8 VDD, 9 INT2, 10 and 11 reserved, 12 CS (high for I2C), 13 SCL, 14 SDA |
| `U4` | 1 VCC, 2 CMPV, 3 SDA/CMPI, 4 SCK, 5 FB, 6 PLUG, 7 VOUTD, 8 CSP2, 9 CSN2, 10 CSN1, 11 CSP1, 12 STAT, 13 STAT_N, 14 CC2, 15 DP, 16 DM, 17 CC1, 18 GND, 19 NTC, 20 and 21 not connected, 22 VOUT1, 23 VOUT1G (gate of `U8`), 24 VIN, 25 the pad underneath, ground |
| `U6` | 1 IN, 2 LX (coil), 3 GND, 4 PG (power good), 5 EN, 6 TEST, 7 ILMT, 8 FB, 9 BYP, 10 VCC, 11 GND, 12 LX, 13 BS (boot) |
| `U7` | 1 BOOT, 2 and 3 not connected, 4 FB, 5 EN, 6 GND, 7 VIN, 8 SW (coil), 9 the pad underneath, ground |
| `U8` | 1 to 3 source, 4 gate, 5 to 8 drain |
| `U11` | 1 VIN, 2 GND, 3 EN, 4 not connected, 5 VOUT. The drawing prints names only; the numbers are those of the SOT-23-5 package |
| `U12` | 1 RI, 2 GND, 3 UD+, 4 UD-, 5 VIO, 6 V3, 7 VDD5, 8 VBUS, 9 RST, 10 ACT, 11 WAKEUP, 12 TNOW, 13 RXS, 14 TXS, 15 SUSPEND# (on when low), 16 GPIO4, 17 SUSPEND, 18 CTS, 19 RTS, 20 RXD, 21 TXD, 22 DSR, 23 DTR, 24 DCD, `pad` ground (25 in the drawing, 0 in the data sheet) |
| `D1` | 1 ground, 2 and 3 the two data lines, 4 supply |
| `Q2` | 1 anode of the diode to ground, 2 cathode of the diode to `D2`, 3 the joint of both |

The drawing calls pins 10 and 11 of `U3` CS-AUX and SDO-AUX.

How this is known: the maker's schematic, sheets 1 and 2; compared with the data sheets of [U3](../overview/references.md#qst-qmi8658a-data-sheet) page 8, [U6](../overview/references.md#silergy-sy8370-data-sheet) page 2, [U7](../overview/references.md#richtek-rt8289-data-sheet) page 2,
[U11](../overview/references.md#richtek-rt9013-data-sheet) page 2 and [U12](../overview/references.md#wch-ch9102-data-sheet) section 4.

## Places of chips and small parts

You may place these parts anew, within what [copper](control-board-circuit.md#copper) says, and with the motion sensor `U3` [turned the same way](control-board-circuit.md#motion-sensor-and-i2c-headers). The original's places show one arrangement that fits, and they help to find a part on a real board. Holes, sockets, switch and buttons
must keep their places, so they stand with the [outline](control-board-circuit.md#outline-holes-and-places). The parts that a copy adds have [places of their own](control-board-circuit.md#copper). A small part that no table here names stood in no place that could be read; put it beside the pin that it serves.

The places are in millimeters. The board lies with its chips up and the power switch at the left; x runs from the left end to the right, and y from the upper end, the one toward the robot's rear, down. All of these parts sit on the top, and the lists are not complete. First the chips:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:chip notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| U1 | 48.4 | 17.0 | pin 1 at the lower right corner |
| U2 | 50.2 | 52.7 | pin 1 at the upper right corner |
| U3 | 49.8 | 38.5 | pin 1 at the lower right corner |
| U4 | 80.2 | 6.7 | pin 1 at the upper right corner |
| U6 | 76.4 | 20.3 | pin 1 at the lower right corner, because the end with five contacts (5 to 9) looks up |
| U7 | 26.5 | 15.5 | pin 1 at the lower right corner; read from the broad copper at the two lower left contacts, VIN (7) and the coil (8) |
| U11 | 17.5 | 6.6 | pin 1 at the upper left corner; the side with three contacts looks left |
| U12 | 60.0 | 40.3 | pin 1 at the lower right corner |
| Y1 | 61.3 | 17.9 | 3.2 mm from above to below, 2.5 mm across; a half turn changes nothing |
<!-- END GENERATED -->

<details>
<summary>Places of coils, capacitors, resistors, diodes, transistors, fuse and lights (39 rows)</summary>

The two coils:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:coil notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| L2 | 32.7 | 28.5 | contacts above and below |
| L3 | 83.4 | 25.5 | contacts left and right |
<!-- END GENERATED -->

Capacitors:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:capacitor notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| EC2 | 15.8 | 29.7 | stands upright beside S1, plus above |
| C19 and C27 | 12.0 | 27.7 | middle of two small parts, one above the other, 3.5 mm apart; which is which cannot be told |
| EC1 or EC3, the rear one | 64.5 | 26.6 | lies level, plus at the right; serves the sockets underneath |
| EC1 or EC3, the front one | 65.1 | 49.5 | lies level, plus at the right; serves the sockets on the top; a small capacitor, C4 or C20, lies 4.5 mm below it |
| C1 | 83.7 | 15.5 | lies level, plus at the right |
| C24 and C58 | 84.2 | 19.9 | middle of two small parts, one above the other, 1.9 mm apart; which is which cannot be told |
| C59 | 74.5 | 24.2 | lies level, directly below U6 |
| C46 | 42.9 | 34.8 | stands upright, plus above |
| C30 | 39.1 | 36.0 | stands upright, left of C46; C31 stands 4.9 mm above it |
| C33 | 16.5 | 14.6 | stands upright, the largest of three parts left of U7 |
| C34 | 19.1 | 15.2 | stands upright between C33 and R21 |
| C32 | 19.8 | 18.9 | lies level, between U7 and D6 |
| C39 | 13.4 | 6.4 | stands upright, left of U11 |
| C38 | 21.5 | 6.4 | stands upright, between U11 and F1 |
| C45 | 28.0 | 6.0 | stands upright, plus below |
| C28 | 64.2 | 72.0 | stands upright, between RU1, RU2 and USB-1 |
<!-- END GENERATED -->

Resistors:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:resistor notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| R47 | 74.7 | 7.2 | contacts above and below |
| R21 | 20.9 | 15.4 | stands upright, next to U7 |
| R23 and R34 | 56.9 | 53.1 | middle of two upright places, 3.5 mm apart; the upper one, beside D4, is empty and is most likely R34 |
| R8 | 45.6 | 60.5 | lies level, left of Q2 |
| RU1 and RU2 | 59.6 | 71.4 | middle of two level parts, one above the other, 1.6 mm apart |
<!-- END GENERATED -->

Diodes:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:diode notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| D6 | 21.9 | 21.8 | lies level, cathode (the band) at the right, toward L2 |
| D8 | 30.7 | 6.1 | stands upright; its band cannot be made out; C23 stands 2.2 mm to its right |
| D1 | 86.9 | 32.2 | between D3 and the socket UART |
| D3 | 82.1 | 32.7 | lies level, the larger of two diodes |
| D5 | 82.0 | 35.1 | lies level, the smaller of two diodes |
| D4 | 58.5 | 51.3 | stands upright, right of U2 |
| Q2 | 49.3 | 60.6 | contact 3 looks left, toward R8; D2 stands 3.4 mm to the right of it |
<!-- END GENERATED -->

Transistors, and the empty place of one:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:transistor notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| U8, an empty place | 86.0 | 11.7 | bare pads with solder, 3.3 mm square |
| Q4 and Q5 | 87.8 | 37.3 | middle of two alike parts side by side, 4.5 mm apart, their collectors looking up; which is which cannot be told; R2, R10, R18 and R38 lie in a row 3 mm below |
| Q3 | 57.3 | 63.4 | collector looks down; R30 and R32 lie 3.5 mm above it |
<!-- END GENERATED -->

The fuse:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:fuse notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| F1 | 24.6 | 6.0 | stands upright |
<!-- END GENERATED -->

The lights:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm where=group:light notes=no -->
| Place | x (mm) | y (mm) |
|---|---|---|
| LED1 | 19.9 | 50.6 |
| LED2 | 19.9 | 52.0 |
| LED3 | 19.9 | 53.6 |
| PWR1 | 97.2 | 8.5 |
| PWR2 | 97.4 | 36.2 |
<!-- END GENERATED -->

</details>

How this is known: inferred from the maker's photograph of the board ([manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.2.4), not from the examined one. Parts whose size is known come out right within 0.3 mm. The names of the smaller parts are not printed there. Which is which follows from
package, print, copper and neighbors in the circuit, and their places are right within about 0.5 mm.

## Packages and voltage ratings

To order a part you also need its size, and the drawing names none for the parts with two contacts. The photograph shows these; for all others any size with the right rating will do.

| Parts | Size read off |
|---|---|
| `EC1`, `EC2`, `EC3`, `C1`, `C46` | solid capacitors of 6.0 x 3.2 mm, printed 107C (100 uF, 16 V) and 227A (220 uF, 10 V) |
| `C45` | solid capacitor of 3.2 x 1.6 mm |
| `L2`, `L3` | shielded coils, about 6.6 mm square |
| `R47` | 6.4 x 3.2 mm, printed R010 |
| `F1` | 3.2 x 1.6 mm; the type in the drawing is 1.6 x 0.8 mm |
| `D8` | about 2.7 x 1.8 mm without its leads; a part named SMBJ would have 4.6 x 3.6 mm |
| `RST`, `BOOT`, `K1`, `K2` | push buttons for surface mounting, 6.0 x 3.6 mm, one contact at each short end |
| `R8`, `R23`, `R34` | about 2.0 x 1.2 mm |
| `C28`, `C30`, `C33`, `C59` (all 22 uF) | ceramic capacitors of about 3.2 x 1.6 mm |
| `C19`, `C27`, `C24`, `C58`, `C31`, `C32`, `C34`, `C38`, `C39`, `C23`, `R21`, `RU1`, `RU2` | about 1.6 x 0.8 to 2.0 x 1.2 mm; the photograph is not sharp enough to tell |
| most other resistors and small capacitors | about 1.0 x 0.5 mm |
| the five lights | about 1.6 x 0.8 mm |

Two of these sizes do not go with the ratings below. A part of 100 uF for 25 V is usually larger than 6.0 x 3.2 mm, so plan 7.3 x 4.3 mm for `EC1` to `EC3`, or take 47 uF in the old size (advice). And the photograph does not show how high they are.

The drawing prints a tolerance for three resistors only: 1 percent for `R26` and `R27`, 0.1 percent for `R31`. For the others these will do (advice):

| Parts | Take |
|---|---|
| `R52`, `R53` | 0.1 percent, so that the computer gets [its voltage](control-board-circuit.md#supply-for-the-computer) |
| all other resistors, `R28` and `R47` among them | 1 percent. The range of 4.96 to 5.20 V for the board's 5 V counts on it at `R28` |
| `L1` | any bead of 120 ohm at 100 MHz for 0.1 A or more, because only the analog part of `U1` hangs on it |

Capacitors need a voltage rating as well, and the drawing prints one for only nine of them. For the others take these (advice):

| Net | Bears | Capacitors | Take |
|---|---|---|---|
| `VIN` | 12.6 V and spikes | `C4`, `C19`, `C20`, `C27`, `C33`, `C34`, and in place of the 16 V parts `EC1` to `EC3` | 25 V or more. A small ceramic part loses much of its value under voltage, so take 22 uF no smaller than 3.2 x 1.6 mm |
| `5V5A`, `VBUS`, `5V` | 5.4 V | `C24`, `C25`, `C28`, `C31`, `C36`, `C39`, `C49`, `C50`, `C53`, `C58` | 10 V or more |
| `u7-boot`, `u4-vcc`, `FB` | about 6 V | `C32`, `C35`, `C48`, `C63` | 10 V or more |
| `3V3` and all others | 3.6 V | all others | 6.3 V or more; `CR3`, `CR4`, `C61`, `C62` and `C64` in X5R or X7R |

How this is known: sizes and prints inferred from the same photograph; the printed voltages from the maker's schematic. What to take is this spec's advice.

### Where the land patterns stand

A land pattern is the set of copper pads on which a part is soldered. Most parts of this board have a common package, for which every layout program brings a pattern. This table is for the parts that need a look into a document:

| Part | What to draw by | Where |
|---|---|---|
| `U1` | a full pattern for LQFP100, 0.5 mm from pin to pin | [ST](../overview/references.md#st-stm32f407-data-sheet) page 174 |
| `U3` | the package only: contacts of 0.25 x 0.40 mm, 0.5 mm apart, four along each side of 2.5 mm and three along each side of 3.0 mm. No land pattern is given, so make the pads a little longer than the contacts, outward | [QST](../overview/references.md#qst-qmi8658a-data-sheet) page 77 |
| `U4` | the package only: 4.0 mm square, contacts of 0.25 x 0.40 mm, 0.5 mm apart, a ground pad of 2.5 mm square. The usual pattern for this QFN24 fits | [Injoinic](../overview/references.md#injoinic-ip2723t-data-sheet) page 12 |
| `U6` | package and full pattern. No common pattern fits, because its contacts are of very unequal size | [Silergy](../overview/references.md#silergy-sy8370-data-sheet) page 19 |
| `U12` | no drawing: only 4 x 4 mm and 0.5 mm from pin to pin. Take the usual QFN24 pattern and compare it with the part; ground its middle pad | [WCH](../overview/references.md#wch-ch9102-data-sheet) section 3 |
| `BUZ1` | a full pattern: four pads of 2.3 mm square at the corners of a square, 4.8 mm of free space between them | [MLT-8530](../overview/references.md#huaneng-mlt-8530-data-sheet) page 4 |
| `U101` | a full pattern for SOT-23-5 | [TI](../overview/references.md#ti-tps2051c-data-sheet), drawing DBV0005A |
| `Q101`, `Q102` | no drawing in the sheet, only the name DFN 5x6. Take your program's pattern of that name and compare it with the part before you order the board | [AOS](../overview/references.md#aos-aon6403-data-sheet) page 1 |
| `S1` | places of the holes only. A contact is 0.9 x 0.4 mm, so 1.2 mm holes let it in (advice). The slots for the frame have no size; measure the tabs of your switch, which are 0.4 mm thick | [Kinghelm](../overview/references.md#kinghelm-kh-sk22f12-data-sheet) |

`U8` needs no pattern, because the place stays empty: `PP1` is plain copper there.

How this is known: from the documents that the table names. The advice is this spec's.

## One list to order from

This list gathers every part of the board once, so that you can order without joining the tables above. It describes the copy that [control board circuit](control-board-circuit.md#what-not-to-copy-and-what-to-keep) proposes. Where the copy departs from the drawing, the last column says so. Sizes that only the photograph suggests, or that this spec chose, are free.

<details>
<summary>Order list of the control board, with quantity, type, size and rating</summary>

First the chips, transistors, diodes, coils, fuse and crystal:

| Quantity | Parts | Type and size | Remark |
|---|---|---|---|
| 1 | `U1` | STM32F407VET6, LQFP100 | |
| 1 | `U2` | 74HC126D, 14 pins, narrow SO | |
| 1 | `U3` | QMI8658A, LGA, 14 contacts, 2.5 x 3 mm | the drawing prints no last letter; the A is inferred ([IMU](../hardware/imu.md#at-a-glance)) |
| 1 | `U4` | IP2723T, QFN24 | |
| 1 | `U6` | SY8370TMC, QFN, 13 contacts, 3 x 4 mm | SY8370-CU in the drawing |
| 1 | `U7` | RT8289GSP, SOP-8 with pad | |
| 1 | `U11` | RT9013-33GB, SOT-23-5 | |
| 1 | `U12` | CH9102F, QFN24, 4 x 4 mm | |
| 1 | `U101` | USB power switch for 0.5 A, such as TPS2051C, SOT-23-5 | added |
| 1 | `Q2` | BAT54S, SOT-23 | |
| 2 | `Q3`, `Q5` | S8050, SOT-23 | gain group of 200 or more for `Q3` |
| 1 | `Q4` | S8550, SOT-23 | |
| 2 | `Q101`, `Q102` | P-channel MOSFET, 30 V, gate 20 V, 5 milliohm, such as AON6403, DFN 5 x 6 mm | added |
| 1 | `D1` | TPPRTR5V0U2X, SOT-143 | |
| 1 | `D2` | BZT52B3V3JS, SOD-323 | |
| 1 | `D3` | 1N5819, SOD-123 | |
| 1 | `D4` | 5819, SOD-323 | |
| 2 | `D5`, `D101` | 1N4148, SOD-323 | `D101` added |
| 1 | `D6` | SS54, SMB | |
| 1 | `D8` | one-way clamp for 3.3 V, SMBJ3.3A in the drawing | size after the part you buy |
| 1 | `D102` | SMBJ15A, one-way, SMB | added |
| 2 | `D103`, `D105` | 12 V zener, such as BZT52B12JS, SOD-323 | added |
| 1 | `F1` | self-resetting fuse, holds 0.5 A, trips at 1 A, 6 V or more | 3.2 x 1.6 mm in the photograph |
| 1 | `Y1` | 16 MHz, 10 pF, 20 ppm, 3.2 x 2.5 mm, 4 contacts | |
| 1 | `L1` | bead, 120 ohm at 100 MHz | |
| 1 | `L2` | 15 uH, saturates at 8 A or more, bears 4 A | about 11 x 10 mm; the original's is only about 6.6 mm square ([why larger](#examples-with-part-numbers)) |
| 1 | `L3` | 1.5 uH, saturates at 18 A or more, bears 8 A | about 6.6 mm square |

Then the resistors, 1 percent unless the row says otherwise:

| Quantity | Parts | Value | Remark |
|---|---|---|---|
| 10 | `CR1`, `CR5`, `R3`, `R4`, `R12`, `R16`, `R33`, `R34`, `RU1`, `RU2` | 0 ohm | `R34` perhaps empty in the original |
| 1 | `R47` | 0.010 ohm, 2 W, 6.4 x 3.2 mm | |
| 2 | `R8`, `R39` | 100 ohm | `R8` 2.0 x 1.2 mm |
| 16 | `R1`, `R2`, `R7`, `R10`, `R11`, `R13`, `R22`, `R23`, `R29`, `R32`, `R37`, `R40`, `R41`, `R42`, `R51`, `R105` | 1 kohm | `R23` 2.0 x 1.2 mm; `R105` added |
| 1 | `R28` | 3.16 kohm | |
| 1 | `R17` | 3.3 kohm | |
| 2 | `R15`, `R25` | 5.1 kohm | |
| 15 | `R5`, `R6`, `R9`, `R18`, `R19`, `R20`, `R26`, `R30`, `R35`, `R38`, `R46`, `R49`, `R50`, `R101`, `R102` | 10 kohm | `R101`, `R102` added |
| 1 | `R31` | 10 kohm, 0.1 percent | |
| 1 | `R53` | 13 kohm, 0.1 percent | tolerance not in the drawing |
| 7 | `R21`, `R24`, `R27`, `R45`, `R48`, `R103`, `R104` | 100 kohm | `R103`, `R104` added |
| 1 | `R52` | 100 kohm, 0.1 percent | tolerance not in the drawing |

The capacitors, ceramic unless the row says otherwise:

| Quantity | Parts | Value and voltage | Remark |
|---|---|---|---|
| 2 | `C2`, `C3` | 10 pF, a kind that keeps its value (C0G) | |
| 1 | `C63` | 2.2 nF, 10 V | |
| 1 | `C48` | 3.3 nF, 10 V | |
| 1 | `C32` | 10 nF, 10 V | |
| 17 | `C5`, `C6`, `C8`, `C9`, `C10`, `C12`, `C13`, `C14`, `C15`, `C16`, `C17`, `C18`, `C21`, `C22`, `C23`, `C26`, `C61` | 100 nF, 6.3 V | |
| 6 | `C25`, `C31`, `C50`, `C58`, `C101`, `C102` | 100 nF, 10 V | `C101`, `C102` added |
| 3 | `C4`, `C20`, `C27` | 100 nF, 25 V | |
| 1 | `C60` | 100 nF, 50 V | |
| 3 | `C11`, `C38`, `C64` | 1 uF, 6.3 V | |
| 3 | `C36`, `C39`, `C53` | 1 uF, 10 V | |
| 4 | `C35`, `C62`, `CR3`, `CR4` | 2.2 uF, 10 V, X5R or X7R | |
| 1 | `C34` | 4.7 uF, 25 V | |
| 3 | `C7`, `C24`, `C49` | 10 uF, 10 V, 1.6 x 0.8 mm or larger | |
| 1 | `C19` | 10 uF, 25 V, 2.0 x 1.2 mm or larger | |
| 2 | `C28`, `C30` | 22 uF, 10 V, 3.2 x 1.6 mm | |
| 3 | `C33`, `C59`, `C103` | 22 uF, 25 V, 3.2 x 1.6 mm or larger | `C103` added |
| 1 | `C45` | 10 uF, 10 V, polarized, 3.2 x 1.6 mm | |
| 3 | `EC1`, `EC2`, `EC3` | 100 uF, 25 V, polarized | 16 V in the drawing |
| 2 | `C1`, `C46` | 220 uF, 10 V, polarized, 6.0 x 3.2 mm | `C1` with 40 milliohm or less |

Last the sockets, buttons, lights and the buzzer:

| Quantity | Parts | Type | Remark |
|---|---|---|---|
| 1 | `J8` | two-way screw terminal, 5.08 mm, 15 A | series not known |
| 1 | `DC-IN` | jack for a plug of 5.5 x 2.5 mm, 2 A | series not known |
| 1 | `USB-1` | USB-A socket that stands on its narrow side | series not known |
| 2 | `UART`, `5V5A-OUT` | USB-C socket, 16 contacts, 5 A for `5V5A-OUT` | a sunk one must suit the thickness of your board |
| 6 | `P1` to `P6` | header for a 5264 plug, 3 contacts, 2.5 mm: Molex 5268-03A lies flat, 5267-03A stands upright | inferred; underneath. Take the flat one, because of the [room](control-board-circuit.md#room-above-and-below) |
| 4 | `P7` to `P10` | JST B3B-PH-K-S, 3 contacts, 2.0 mm | inferred; on the top |
| 2 | `P01`, `P02` | header with 4 contacts, 2.5 mm, lying flat; [which kind](control-board-circuit.md#sockets-switch-and-buttons) | series not known; underneath |
| 1 | `S1` | slide switch with two poles, body 17 x 7.5 mm | SK22F12/G5 in the drawing |
| 4 | `RST`, `BOOT`, `K1`, `K2` | push button, 6.0 x 3.6 mm | |
| 1 | `BUZ1` | MLT-8530 | |
| 2 | `PWR1`, `PWR2` | red light, 1.6 x 0.8 mm | |
| 1 | `LED1` | blue light, 1.6 x 0.8 mm | |
| 2 | `LED2`, `LED3` | light of any color, 1.6 x 0.8 mm | color not known |

These places stay empty, or are no part at all:

| Quantity | Parts | What it is |
|---|---|---|
| 1 | `U8` | place for a transistor NCEP3040Q, bridged by `PP1` |
| 1 | `PP1` | copper on the board |
| 5 | `CR2`, `R54`, `R55`, `R56`, `RNTC` | parts to leave out |
| 1 | `J1` | four holes, 2.0 mm apart |
| 1 | `D104` | added diode against the leak through `U7`, Schottky, 30 V, 3 A; fit it only if you want that |

</details>

How this is known: the drawing's parts as in the tables above; types and sizes of chips from [control board](../hardware/control-board.md#chips); the headers for servo plugs from [wiring harness](wiring-harness.md). The added parts and everything the drawing does not print are this spec's choice.

### Examples with part numbers

For some rows the list gives only ratings, because the maker's own parts are not known. You cannot draw a footprint from a rating, so this table names one part for each that can be drawn by its data sheet. None of them is the maker's part, and none was tried here:

| Part | Example | Why it fits, and what to watch |
|---|---|---|
| `J8` | [TB004-508](../overview/references.md#same-sky-tb004-508-data-sheet), two poles | 5.08 mm, 16 A by UL; 10.2 mm deep, as in the photograph |
| `DC-IN` | [PJ-002BH](../overview/references.md#same-sky-pj-002bh-data-sheet) | plug of 5.5 x 2.5 mm, 5 A; its contacts have the same numbers as in the maker's drawing: 1 center, 2 and 3 sleeve |
| `USB-1` | [UJ2-A-HR-G-V-TH](../overview/references.md#same-sky-uj2-a-hr-g-v-th-data-sheet) | stands on its narrow side. At 19.3 mm it is longer than the original, so move `C28`, `RU1` and `RU2` |
| `UART`, `5V5A-OUT` | [USB4105-GF-A](../overview/references.md#gct-usb4105-drawing) | 5 A; it lies on the board, so it needs no cut-out and suits any thickness. The middle of its mouth stands 1.7 mm above the board |
| `S1` | [KH-SK22F12-G5-8](../overview/references.md#kinghelm-kh-sk22f12-data-sheet) | the name in the drawing; good only with `Q102`, because no current is stated |
| `RST`, `BOOT`, `K1`, `K2` | [PTS636 SM43 SMTR LFS](../overview/references.md#ck-pts636-data-sheet) | 6.0 x 3.5 mm, one contact at each short end, 4.3 mm high |
| `L2` | [SRP1038A-150M](../overview/references.md#bourns-srp1038a-data-sheet) | saturates at 10 A, bears 6.25 A; about 11 x 10 mm |
| `L3` | [SRP7028A-1R5M](../overview/references.md#bourns-srp7028a-data-sheet) | saturates at 18 A, bears 9 A; about 7.3 x 6.7 mm |
| `C1`, `C46` | [T520V227M010ATE040](../overview/references.md#kemet-t52x-data-sheet) | 220 uF, 10 V, 40 milliohm, 2.2 A of ripple; 7.3 x 4.3 mm |
| `EC1` to `EC3` | [T521D107M025ATE040](../overview/references.md#kemet-t52x-data-sheet) | 100 uF, 25 V; 7.3 x 4.3 mm |
| `F1` | [MF-NSMF050](../overview/references.md#bourns-mf-nsmf-data-sheet) | holds 0.5 A, trips at 1.0 A, 13.2 V; 3.2 x 1.6 mm, as in the photograph |
| `Y1` | [ABM8](../overview/references.md#abracon-abm8-data-sheet), ordered for 16 MHz, 10 pF, 20 ppm | 3.2 x 2.5 mm, four contacts |
| `D8` | [SMBJ3V3](../overview/references.md#vishay-smbj3v3-data-sheet) | the nearest equal of the type in the drawing |

The coil `L2` needs more room than the original's. A coil of 15 uH in about that size can saturate far below the 6.8 A at which `U7` limits itself: the SRP7028A-150M, 7.3 x 6.7 mm, does so at 4 A. The original's coil may be as weak, because its rating is not known. That is enough as long as the board's own 5 V carries little, but not in a short circuit there (inferred).

How this is known: the ratings and sizes from the data sheets that the table links, the KEMET parts from pages 25 and 29; the choice is this spec's.

**Next:** back to [control board circuit](control-board-circuit.md#check-your-copy) for the bench tests of the finished board, then [control board firmware design](control-board-firmware-design.md) for its program.

## Open questions

The drawing leaves open whether `R34` and `R56` are fitted, and a copy need not know, because [control board circuit](control-board-circuit.md#open-questions) says what to do with each. The steps that would settle it on a real board stand there too.

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>25 documents cited on this page</summary>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>27 places cited</summary>

  - sheet 2, supply and ground symbols
  - sheet 1, supply and ground symbols
  - sheet 2, power input
  - sheet 2, 5V5A supply
  - sheet 1, PD output circuit and 5V5A-OUT
  - sheet 2, PD output circuit and 5V5A-OUT
  - sheet 2, onboard 5 V supply
  - sheet 1, voltage sensing
  - sheet 2, voltage sensing
  - sheet 2, 3.3 V supply
  - sheet 1, U1 and its surrounding parts
  - sheet 1, crystal and buttons
  - sheet 1, UART and serial download circuit
  - sheet 1, servo bus circuit and servo sockets
  - sheet 2, servo bus circuit and servo sockets
  - sheet 1, motion sensor circuit
  - sheet 2, motion sensor circuit
  - sheet 1, I2C headers
  - sheet 2, I2C headers
  - sheet 1, USB host circuit
  - sheet 2, USB host circuit
  - sheet 1, buzzer circuit
  - sheet 2, buzzer circuit
  - sheet 1, buttons
  - sheet 1, lights
  - sheet 1, J1
  - sheet 2, servo bus circuit

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.2.2.4
  - section 1.2.2.4, photograph of the control board
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): page 174
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([details](../overview/references.md#wch-ch9102-data-sheet))
  - section 4
  - section 3
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))
  - page 8
  - page 77
- [SY8370 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf) ([details](../overview/references.md#silergy-sy8370-data-sheet))
  - page 2
  - page 19
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([details](../overview/references.md#richtek-rt8289-data-sheet)): page 2
- [RT9013 data sheet](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf) ([details](../overview/references.md#richtek-rt9013-data-sheet)): page 2
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet)): page 12
- [BZT52B3V3JS data sheet](https://datasheet.lcsc.com/datasheet/pdf/8004cd9b9d8e2ee9283ba07adaa53920.pdf) ([details](../overview/references.md#mcc-bzt52b3v3js-data-sheet))
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet)): page 4
- [SMBJ3V3 data sheet](https://www.vishay.com/docs/88940/smbj3v3.pdf) ([details](../overview/references.md#vishay-smbj3v3-data-sheet))
- [KH-SK22F12 drawing](https://www.kinghelm.net/upload/file/20231220/KH-SK22F12-G5-8.jpg) ([details](../overview/references.md#kinghelm-kh-sk22f12-data-sheet))
- [AON6403 data sheet](https://www.aosmd.com/sites/default/files/res/datasheets/AON6403.pdf) ([details](../overview/references.md#aos-aon6403-data-sheet)): page 1
- [TPS2051C data sheet](https://www.ti.com/lit/ds/symlink/tps2051c.pdf) ([details](../overview/references.md#ti-tps2051c-data-sheet)): page 4
- [TB004-508 data sheet](https://www.sameskydevices.com/product/resource/tb004-508.pdf) ([details](../overview/references.md#same-sky-tb004-508-data-sheet))
- [PJ-002BH data sheet](https://www.sameskydevices.com/product/resource/pj-002bh.pdf) ([details](../overview/references.md#same-sky-pj-002bh-data-sheet))
- [UJ2-A-HR-G-V-TH data sheet](https://www.sameskydevices.com/product/resource/uj2-a-hr-g-v-th.pdf) ([details](../overview/references.md#same-sky-uj2-a-hr-g-v-th-data-sheet))
- [USB4105 drawing](https://gct.co/files/drawings/usb4105.pdf) ([details](../overview/references.md#gct-usb4105-drawing))
- [PTS636 data sheet](https://www.farnell.com/datasheets/3763518.pdf) ([details](../overview/references.md#ck-pts636-data-sheet))
- [KEMET T52X data sheet](https://content.kemet.com/datasheets/KEM_T2076_T52X-530.pdf) ([details](../overview/references.md#kemet-t52x-data-sheet))
- [SRP7028A data sheet](https://www.bourns.com/docs/product-datasheets/srp7028a.pdf) ([details](../overview/references.md#bourns-srp7028a-data-sheet))
- [SRP1038A data sheet](https://www.bourns.com/docs/product-datasheets/srp1038a.pdf) ([details](../overview/references.md#bourns-srp1038a-data-sheet))
- [MF-NSMF data sheet](https://www.bourns.com/docs/product-datasheets/mf-nsmf.pdf) ([details](../overview/references.md#bourns-mf-nsmf-data-sheet))
- [ABM8 data sheet](https://abracon.com/Resonators/abm8.pdf) ([details](../overview/references.md#abracon-abm8-data-sheet))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
