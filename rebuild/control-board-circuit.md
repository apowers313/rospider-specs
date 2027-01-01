<!--
title: Control board circuit
description: "How to make the control board again -- its circuits and what to watch in each, supplies, reset and loader, servo bus, outline and sockets, copper, and bench tests with expected values."
part: rebuild
status: draft
order: 12
group: Hardware
-->
# Control board circuit

The control board takes in the battery, feeds the 24 servos and the computer, and passes the computer's commands to the servos. As far as this spec knows, no shop sells it by
itself, so a rebuild has to make it. All its parts are catalog parts; only the board that carries them is the maker's own. A copy works with the rest of the robot if four things are right:
the USB serial link, the servo sockets, the 5 V for the computer, and the direction in which the motion sensor lies. The board carries battery voltage without a fuse, so one
wrong connection can start a fire. Test your copy on a bench supply before it meets a battery.

This page restates the [maker's schematic](../overview/references.md#maker-schematic) V1.0, and takes sizes and places from the maker's photograph of the board. Nobody has put a meter, an oscilloscope or a ruler to a real board. A few readings from the examined robot, all taken through its computer, are named where they stand. Nobody has built a copy from this page.
Whether the examined robot's board equals the drawing is not known, and the copper layout, the number of copper layers and the underside are in no document. The complete lists are on [control board: nets and parts](control-board-nets-and-parts.md). Read first: [control board](../hardware/control-board.md).

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

## How a command and its power pass through the board

Names such as `U1` are those of the maker's drawing. A net is a set of contacts that copper joins; nets have names too, such as `VIN`.

Follow one command first. The drawing shows its way from the computer at the top to the servos at the bottom, with the names of the nets on the arrows.

```mermaid
flowchart TB
  UART["Socket UART, to the computer"] <-- "USB1_D+, USB1_D-" --> U12["U12, USB serial chip"]
  U12 <-- "PA9, PA10" --> U1["U1, microcontroller"]
  U12 -- "RTS, DTR" --> RL["Q4 and Q5, reset and loader"]
  RL -- "BOOT0, NRST" --> U1
  U3["U3, motion sensor<br/>P02, display"] <-- "SDA, SCL, INT2" --> U1
  U1 <-- "D+, D-" --> USB["USB-1, gamepad's receiver"]
  U1 <-- "TX, RX, TX_CON, RX_CON" --> U2["U2, servo bus buffer"]
  U2 <-- "SERVO_SIGNAL" --> SV["P1 to P10, servo sockets"]
```

The computer sends a packet over the USB cable into the socket `UART`. The USB serial chip `U12` turns it into serial signals and gives them to pin `PA10` of the microcontroller `U1`. The
program in `U1` checks the packet. Then it sets the net `TX_CON` high and sends a servo command out of its pin `PC6`.

All servos share one signal wire, and the buffer `U2` decides who speaks on it. `U2` holds gates, small electronic valves that pass a signal while a control pin is high. `TX_CON` opens the gate that lets the command onto the wire, and the
resistor `R8` carries it to all ten servo sockets at once. When the last bit has left, `U1` sets `TX_CON` low, and for an answer `RX_CON` high. Now the other gate passes the servo's answer from the same wire to pin `PC7`.

The power takes other paths, as the second drawing shows. Each arrow is marked with the net that carries the current.

```mermaid
flowchart TB
  BAT["J8, battery<br/>DC-IN, charger"] == "battery" ==> S1["S1, power switch"]
  S1 == "VIN" ==> SV["P1 to P10, servo sockets"]
  S1 == "VIN" ==> U6["U6, converter"]
  S1 == "VIN" ==> U7["U7, converter"]
  U6 == "5V5A" ==> OUT["5V5A-OUT, to the computer<br/>with its controller U4"]
  U7 == "5V" ==> U11["U11, regulator, and F1, fuse"]
  UART["Socket UART"] == "5V, through D3" ==> U11
  U11 == "3V3" ==> U1["U1, U2, U3 and lights"]
```

The battery's current passes only the switch `S1` before it reaches the servos. Behind the switch the net is called `VIN`, and from it two separate converters make 5 V: `U6` for the computer alone, and `U7` for the board
itself. A third source joins behind `U7`, because the diode `D3` lets the USB cable feed the board's 5 V. From that the regulator `U11` makes 3.3 V for the microcontroller and its neighbors.

This has three consequences. A short circuit at a servo socket meets no fuse. The computer can lose its supply while the board and the servos go on. And a board with only its USB cable plugged in
is under voltage, which is handy for a first test, although the examined board did not always answer in that state ([what the cable keeps alive](../hardware/power.md#what-the-data-cable-keeps-alive)).

How this is known: the maker's schematic, sheets 1 and 2; what the program does with the two gates from the maker's [firmware file](control-board-firmware-design.md#start).

## What you need

You make the bare board and buy everything on it. These are the lists and tools for that:

- **The net list.** Every net with its contacts, and every resistor, capacitor and coil with its value, stands on [nets and parts](control-board-nets-and-parts.md). It lists the original; what the recommended copy changes stands there [net by net](control-board-nets-and-parts.md#the-net-list-of-the-copy). Scripts can read all of it from data files.
- **Chips, transistors, diodes, fuse and crystal** are on [control board](../hardware/control-board.md#chips) with type, package and data sheet. The [sockets](../hardware/control-board.md#connectors) are there too.
- **A program that lays out boards**, to draw circuit and copper.
- **For the first test:** a bench supply for 5 to 13 V whose current can be limited, a meter, a load of 1 ohm that bears 30 W, and an oscilloscope for the clock and the servo wire.
- **To load the program:** a USB-C cable, or a debug probe for the header `J1`. The program itself is on [control board firmware design](control-board-firmware-design.md).

## What must stay exact

Before you draw anything anew, fix the points where the other parts of the robot touch the board. This table lists them all. Everything else may be drawn differently, as long as its function stays.

| Interface | What must be kept | More |
|---|---|---|
| Socket `UART` | a USB serial port with the numbers 1a86:55d4 and the product name `USB Single Serial`, as the examined robot showed | [device names](../software/configuration.md#stable-device-names) |
| RTS and DTR, two control lines of that port | both switched off: the board runs. The four states are [below](#reset-and-loader) | [link settings](../api/control-board-serial-protocol.md#link-settings) |
| Servo sockets | contact 1 ground, 2 battery voltage, 3 signal; one wire for all ten | [pins](../hardware/control-board.md#servo-sockets) |
| Socket `5V5A-OUT` | 5.2 V, 5 A or more, live with the switch, no data | [power](../hardware/power.md) |
| `J8` and `DC-IN` | joined ahead of the switch, so that the battery charges with the robot off | [charging](../hardware/power.md#charge-switch-on-switch-off) |
| `U1` pins | those of the [pin table](../hardware/control-board-microcontroller.md#microcontroller-pins-in-use), if the maker's program or a copy of it is to run | [firmware](control-board-firmware-design.md#start) |
| `U3` | address 0x6A, `INT2` to pin 51, x toward the robot's right, y to the front, z up | [axes](../hardware/imu.md#mounting-and-axes) |
| Holes, edges and sockets | the places [below](#outline-holes-and-places) | [frame and legs](frame-and-legs.md) |

The USB numbers need no work of yours. They are the CH9102's own, because its manufacturer's Linux driver lists this pair as that chip, so a new `U12` needs no setting (inferred; step 4 of the [tests](#check-your-copy) checks it).
They also matter little. The robot takes any port of the kind `ttyACM`; only a rule that is meant to keep the program ModemManager away uses the numbers. No program of the robot was found that asks for the product name.

How this is known: the maker's schematic; the USB numbers and name were read on the examined robot, and their owner from the [CH343 Linux driver](../overview/references.md#wch-ch343ser-linux-source).

## Supplies and grounds

The rest of the circuit follows in the order of the current: supplies first, then the microcontroller and what hangs on it. Each section explains one circuit and says what to watch. Its contacts and parts stand under the same heading on [nets and parts](control-board-nets-and-parts.md).

A few nets run through all circuits, so learn them first. The supplies follow each other: `battery` becomes `VIN` behind the switch, and `VIN` is turned into `5V5A` for the computer and `5V` for the board. From `5V` comes `3V3`, and from that, through the filter coil `L1`,
`VDDA` for the analog part of the microcontroller. `VBUS` is the same copper as `5V5A`, on the side of the computer's socket.

The grounds need more care, because there are three. Each of the other two meets `GND` at one place only, so do not let a copper area join them elsewhere:

- `GND1`, the ground of the computer's socket, meets it at `R47`, because the current through this resistor is what `U4` measures.
- `AGND`, the ground of the analog part, meets it at `CR5`.

How this is known: the maker's schematic, sheets 1 and 2.

## Power input

All current enters here, and nothing in this circuit stops a fault: the original has neither a fuse nor a guard against a battery joined the wrong way round. Add both, the fuse in the battery's lead and the guard on the board ([how](#what-not-to-copy-and-what-to-keep)).

The battery terminal `J8` and the charger jack `DC-IN` are one net, `battery`, and the switch `S1` joins it to `VIN`. `S1` has two poles, two alike switches that one knob moves. The drawing gives their six contacts no numbers, so this spec calls the poles A and B. `common` are the two middle contacts, `closed` the two at the end toward the robot's front, and `open` the two at the rear end. Which row is A does not matter. If your program wants numbers, call them 1 closed, 2 common, 3 open in row A and 4 to 6 the same in row B; these numbers are this spec's. Each common contact goes to `battery`, each closed one to `VIN`, and the open ones stay free. The capacitors `EC2`, `C19` and `C27` stand on `VIN` beside the switch.

### Which end of the switch is ON

ON is the front end, toward `J8` and the charger jack, so wire the front pair of contacts to `VIN` (inferred). A photograph of a running robot shows the knob there, and the maker's installation guide prints ON at that end. In a switch of this kind the common contact is the middle one of three, and it joins the contact at the knob's end.

One picture in the manual seems to say the opposite. Beside the order to switch on, it shows the knob at the rear end. But the manual prints the same picture beside the order to switch off, so it proves nothing.

### What the switch must carry

The switch carries the current of the whole robot, and the type in the maker's drawing, `SK22F12/G5`, comes with no stated current. The battery gives 10 A by the maker's staff ([battery](../hardware/power.md#battery-and-charger)). So let `S1` drive a transistor, because then any small switch in the original's size will do. The other way is a switch made for the 15 A of the [battery lead's fuse](wiring-harness.md#battery-and-its-lead), wired as in the drawing.

The transistor is a proposal of this spec and was not built. Its designators are this spec's too. `Q102` is a P-channel MOSFET for 30 V or more, with a gate for 20 V and at most 5 milliohm, for example an [AON6403](../overview/references.md#aos-aon6403-data-sheet):

1. Join the source of `Q102` to `battery` and its drain to `VIN`.
2. Put `R104`, 100 kiloohm, from its gate to `battery`. It keeps `Q102` off while `S1` is open.
3. Put `D105`, a 12 V zener diode, beside `R104`: cathode at `battery`, anode at the gate. A spike on `battery` could otherwise break the gate.
4. Run `R105`, 1 kiloohm, from the gate to the two common contacts of `S1`.
5. Join the two closed contacts of `S1` to `GND`. `S1` then touches neither `battery` nor `VIN`, and ON stays at the front end.

At 10 A the transistor turns 0.5 W into heat, and `S1` carries about a milliampere at most, when a full battery makes `D105` conduct. `Q102` does not guard against a reversed battery, because its built-in diode then conducts. That is the work of [`Q101`](#what-not-to-copy-and-what-to-keep).

The same diode has a second effect. On USB power alone the 3 to 4 V that leak onto `VIN` also reach `battery`, less about 0.7 V, even with `S1` off. In the original they get there only with `S1` on. With a battery joined nothing flows, because its voltage is higher. `D104` ends this too.

How this is known: the circuit from the maker's schematic, sheet 2. The end that is ON is from the maker's [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 38 (the running robot), its pages 34 and 37 (the picture printed twice) and the
[installation guide](../overview/references.md#maker-control-board-installation-guide) page 3. How such a switch works inside is from [a drawing](../overview/references.md#kinghelm-kh-sk22f12-data-sheet) of a switch of the same name.

## Supply for the computer

Behind the switch the converter `U6` makes 5V5A for the computer from `VIN`. The resistors `R52` and `R53` set its voltage: V = 0.600 V x (1 + R52 / R53) = 0.600 V x (1 + 100 / 13) = **5.22 V**. Other pages call this supply 5 V. At the socket nobody has measured it. Behind cable and plug, [inside the computer](../hardware/computer-supply.md#what-arrives-from-the-battery), up to 5.26 V arrived with little load, which fits.

Take `R52` and `R53` with 0.1 percent. The drawing prints no tolerance for them, and with 1 percent the voltage can lie anywhere between 5.07 and 5.36 V ([what the computer bears](wiring-harness.md#supply-of-the-computer)). Order `U6` as SY8370TMC, the name under which its manufacturer sells it.

Do not be put off by the chip's data sheet, which on its page 10 speaks of an output of at most 2.5 V and a duty cycle of at most 60 percent. The duty cycle is the share of the time in which the chip passes current from its input. The manufacturer's page gives wider limits for the same part: an output of 0.6 to 5.5 V and a duty cycle of up to 80 percent. The original is drawn for 5.22 V, inside those limits.
But the difference matters when the battery is low. With 80 percent the voltage begins to sag below 6.5 V at `VIN`, with 60 percent already below 8.7 V. The board's battery alarm comes before both, at 9.6 V.

Six more points decide whether the converter works and lasts:

1. **Do not swap `R49` and `R48`.** `R49` (10 kohm) goes to `VIN` and `R48` (100 kohm) to ground. The enable input, which starts the chip, then sits at 0.91 of `VIN`. That is 10.1 V on a battery at 11.1 V, and 3.1 V when only 3.4 V leak back from the USB cable.
   The same pin chooses how the chip saves power at a small load, so keep it above 2.2 V.
2. **Buy a coil `L3` that saturates at 18 A or more and bears 8 A of steady current** (advice; [why](#why-the-coil-l3-must-be-so-strong)). The original is about 6.6 mm square in the maker's photograph and printed `1R5`; its rating is not in the drawing.
3. **Read three odd values as number codes.** The drawing prints 225PF, 105PF and 222PF. They mean 2.2 uF, 1 uF and 2.2 nF (inferred from the code and the job of each part).
4. **Leave `R56` out**, and nothing can raise the voltage. In the drawing it links `U4` to the voltage setting of `U6`, without a value.
5. **Fit a second input capacitor like `C59`** beside it (advice; `C103` in the [table of added parts](control-board-nets-and-parts.md#nets-of-the-parts-that-a-copy-adds)). The data sheet asks for at least 20 uF at pin 1, and one ceramic part of 22 uF has much less than that left at 12 V.
6. **Take a part of low resistance for `C1`** (advice): 40 milliohm or less, and made for a ripple current of 1.1 A or more. The coil's ripple passes through it, because `C24` is small. The original's resistance is not in the drawing.

### Why the coil L3 must be so strong

`L3` carries the whole current of the computer, and a ripple on top. At 11.1 V in, the ripple is (11.1 - 5.2) x (5.2 / 11.1) / (1.5 uH x 500 kHz) = 3.7 A from peak to peak, so at 5 A the peak is 6.8 A.

In an overload the peak is much higher, because `U6` limits the lowest point of the coil's current and not the peak. With pin 7 low that limit lies a little above 12 A, so the peak reaches about 16 A.

How this is known: the circuit from the maker's schematic, sheet 2; the 2.2 V and the 20 uF from the [SY8370 data sheet](../overview/references.md#silergy-sy8370-data-sheet) page 2 and the current limit from its page 4; the name to order, the output range and the 80 percent from the
[manufacturer's page](../overview/references.md#silergy-sy8370-product-page) section "Parameters". Which of the two duty cycles holds was not tried. Voltages and currents were worked out here, not measured.

## Socket 5V5A-OUT

The computer's supply leaves the board through a USB-C socket. The controller `U4` marks it as a USB-C supply through the two contacts `CC1` and `CC2`. `U4` switches nothing here, because the drawing leaves its transistor `U8` out, and the copper bridge `PP1` lies across the empty place.

<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](../hardware/power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->

A socket "with 16 contacts" has 12 pads. Each of the four pads for supply and ground joins two contacts, one of each row, so `B1`, `B4`, `B9` and `B12` need no net of their own. The drawing leaves the metal shell of this socket and of `UART` open; do the same. If you must ground the shell of `5V5A-OUT`, join it to `GND1` and not to `GND`, because it would otherwise lead current past `R47`.

Two details are free in a copy. Order `U4` as the plain IP2723T: its maker programs other versions to order, but without `R56` none of them can change the voltage. And lay `PP1` as a copper area at least 3 mm wide, straight across the place of `U8`, because it carries the computer's whole current (advice). Its shape in the original cannot be made out.

The recommended copy keeps `U4` with its parts, as in the drawing, and the order list and the net list of the copy follow that. If you cannot get `U4`, a simpler circuit does the same for the computer (inferred), because its cable is a plain one from USB-C to a round plug:

1. Put one resistor of 10 kohm from each CC contact to 5V5A. This marks the socket as a source of 3 A.
2. Leave out `U4`, `U8`, `R47` and all parts of the [socket's part list](control-board-nets-and-parts.md#socket-5v5a-out) except `PP1` and `C53`. `PP1` must stay, because it is the only path of the current to the socket.
3. Join `GND1` to `GND`, because `R47` no longer does.

How this is known: the maker's schematic, sheets 1 and 2. The simpler circuit is a proposal of this spec and was not built.

## The board's own 5 V and the battery reading

The second converter, `U7`, makes 5 V for the board itself. Its resistors `R31` and `R28` set V = 1.222 V x (1 + R31 / R28) = 1.222 V x (1 + 10 / 3.16) = **5.09 V**. The circuit is the one that its data sheet proposes, with a larger coil. Two parts need care:

- Keep `R21` at 100 kohm or more. It joins the enable input to `VIN`, and that input itself bears only 5.5 V.
- Take a coil for `L2` that saturates at 8 A or more and bears 4 A of steady current (advice), because `U7` limits its own current only at about 6.8 A. Such a coil is [larger than the original's](control-board-nets-and-parts.md#examples-with-part-numbers), so leave room for it.

The battery reading hangs on `VIN` too. The resistors `R27` and `R26` divide the voltage by eleven and lead it to pin 35 of `U1`, on the net `VBAT_DAC`. No capacitor stands at this pin. The microcontroller's converter sees 9.1 kohm and samples for 480 steps of 10.5 MHz, 46 microseconds, which is long enough ([settings](control-board-firmware-design.md#start)). A capacitor of up to 100 nF does no harm, because the program smooths over about a second anyway (inferred).

How this is known: the maker's schematic, sheets 1 and 2; the proposed circuit from the [RT8289 data sheet](../overview/references.md#richtek-rt8289-data-sheet) page 1, the current limit from its page 3 and the 5.5 V from its page 8. The voltage was worked out here.

## 3.3 V

The regulator `U11` makes 3.3 V from the board's 5 V for the microcontroller, the motion sensor, the servo bus buffer and the lights. The fuse `F1` stands behind the regulator, so the net between the two has a name of its own, `u11-output`. The diode `D8` clamps voltage spikes on 3V3.

In the maker's photograph `F1` and `D8` have other sizes than the types in the drawing ([packages](control-board-nets-and-parts.md#packages-and-voltage-ratings)). Either size will do in a copy, because only the ratings matter:

- For `F1` take a self-resetting fuse that holds 0.5 A, trips at about 1 A and bears 6 V or more. It has 0.1 to 0.8 ohm, so at 0.1 A 3V3 may lie up to 0.08 V lower than the output of `U11`.
- For `D8` take a one-way clamp diode for a supply of 3.3 V, with its cathode at 3V3.

How this is known: the maker's schematic, sheet 2; the resistance of the fuse from its [data sheet](../overview/references.md#bhfuse-bsmd0603-data-sheet) page 2.

## Microcontroller

The 3.3 V feeds above all the microcontroller `U1`. Its signals are explained with the circuits that they lead to; here are only the parts that it needs to run at all:

- **Bypass capacitors**, which steady the supply. Put one of the six of 100 nF (`C5`, `C6`, `C14`, `C15`, `C16`, `C26`) at each of the pins 11, 19, 28, 50, 75 and 100.
- **Pins 49 and 73** are the chip's own core supply. They must have their 2.2 uF and nothing else. The drawing calls these capacitors `CR3` and `CR4`.
- **Pin 19** goes to 3V3 with an STM32F407VET6. The places `CR1` and `CR2` only matter for another chip type.
- **Pin 6**, the backup supply, lies on 3V3, because there is no backup cell.
- **Pin 21**, the reference of the analog converter, lies on `VDDA` through `R33`.

How the program sets each pin (drive, pull-up, level at start) is on [firmware design](control-board-firmware-design.md#start). One of these settings concerns the board. The program drives the two wires `SCL` and `SDA` of the motion sensor hard high and low, not as open drain, which would only pull them low. So a module on `P02` that holds the clock wire low would fight the microcontroller.

How this is known: the maker's schematic, sheet 1; how the program drives the two wires from the maker's firmware file.

## Clock, reset and buttons RST and BOOT

To start, `U1` needs a clock, a reset line that rises, and a level on `BOOT0` that says which program to start: low for the board's own, high for the loader that the chip's manufacturer built in to receive new firmware.

The clock is the crystal `Y1` with 16 MHz, 10 pF load and 20 ppm. Its case is on ground through two of its four contacts. Its load is the two 10 pF capacitors in series, which make 5 pF, and the copper's own few pF.

The reset line `NRST` is held high by `R9`, and the button `RST` pulls it to ground. `BOOT0` is held low by `R6`. With the button `BOOT` pressed it sits at 3.3 V x 10 / (10 + 10) = 1.65 V, and that is enough ([control board](../hardware/control-board.md#firmware-start-up-mode-and-recovery)).

How this is known: the maker's schematic, sheet 1; the 1.65 V was worked out here.

## USB link

Commands reach the microcontroller through `U12`, the USB serial chip behind the socket `UART`. The transmit pin of one chip is the receive pin of the other: `U1.68` (PA9, sends) meets `U12.20`, and `U1.69` (PA10, receives) meets `U12.21`. Three things need care:

- `D3` must face from the socket to the board. Turned round, the battery would feed the computer's USB port. Do not go by contact numbers: the drawing numbers the anode of `D3` and `D5` 1 and the cathode 2, and many part libraries have it the other way round.
- No resistor may stand in the two USB data wires.
- `U12` takes its supply and its "is the cable there?" input (pin 8) both from the board's 5V, not from the socket. So on battery power it believes in a cable even when none is plugged in. The chip's data sheet wants pin 8 at the socket's supply.

How this is known: the maker's schematic, sheet 1; the demands of the chip from its [data sheet](../overview/references.md#wch-ch9102-data-sheet) section 3 (the data wires) and section 5.2 (pin 8).

### Reset and loader

The same USB link can restart the board and start the chip's loader without a button. A serial port has two extra control lines, RTS and DTR, that a program on the computer switches on and off. `U12` puts them out on two pins, which are **low while a program has the line switched on**.
The transistors `Q5` and `Q4` turn them into levels on `NRST` and `BOOT0`:

| RTS line | DTR line | `NRST` | `BOOT0` | The board |
|---|---|---|---|---|
| off (pin high) | off (pin high) | high | low | runs; this is how the maker's library opens the port |
| off | on (pin low) | high | low | runs |
| on (pin low) | on | high | about 2.9 V | runs on, but the next restart leads into the loader |
| on | off | about 0.7 V, low | about 2.9 V | is held in reset, and the servos get no commands |

`Q5` conducts only when its base (DTR) is high and its emitter (RTS) is low. `Q4` conducts whenever RTS is low and gives (3.3 - 0.1) V x R6 / (R6 + R2) = 2.9 V. `NRST` ends at the sum of the low RTS pin, `Q5` and `D5`, about 0.7 V.
That is close to the limit, because the chip takes only up to 0.8 V as low. So use a small-signal transistor and diode, and measure this level on your copy.

HAZARD: while the board is in reset or in its loader, nothing commands the servos. Support the robot first. The two sequences were not tried while the servos had power. On 2026-12-29 both were sent to the examined board while it was [silent on USB power](../hardware/power.md#what-the-data-cable-keeps-alive), and neither brought an answer.

- **To restart:** RTS on with DTR off; wait 10 ms; RTS off. `BOOT0` falls at once, `NRST` rises within about 1 ms (`R9` x `C12`), so the board's own program starts.
- **To enter the loader:** RTS on with DTR off; wait 10 ms; DTR on; wait 10 ms; RTS off. `NRST` rises while `BOOT0` is still high. The loader then speaks on the same two pins, 8 data bits with even parity. To come back, use the first sequence.

How this is known: the maker's schematic, sheet 1; the levels were worked out here. That the board runs on through both lines on, and then both off in one call, was [measured](../evidence/2026-12-30-control-board-timing/opening-the-port.txt) on 2026-12-30, in 100 openings of the port. The 0.8 V is from the [STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet) table 51, the loader's settings from [ST's protocol](../overview/references.md#st-stm32-usart-bootloader-application-note).

## Servo bus circuit

Once a command has reached `U1`, the buffer `U2` brings it to the servos by turning two one-way lines into one wire. The two gates of `U2` have these states:

| `TX_CON` (PE7) | `RX_CON` (PE8) | Wire | `RX` (PC7) |
|---|---|---|---|
| low | low | idle, pulled to about 3.1 V by `R23` | open; the chip's own pull-up holds it high |
| high | low | follows `TX` | open, high |
| low | high | belongs to the servo | follows the wire |

The microcontroller must never switch both gates on for a listening servo; the maker's program always opens one at a time.

The order of the parts on the wire matters. The pull-up `R23` and the clamp, the diodes `Q2` with `D2`, sit on the side of `U2`, and `R8` stands between them and the sockets. The clamp has a node of its own, `servo-clamp`. It holds the wire between about -0.3 V and 3.6 V.
A servo that pulls the wire low gives 3.1 V x 100 / (1000 + 100) = 0.3 V at `U2`, well below what it takes as low. At which level a servo drives the wire high has not been measured.

A copy should do three things better than the drawing:

1. **Fit `R34` with 0 ohm**, because it is the direct supply of `U2`. The drawing prints `NC/0R`, and beside `D4` the maker's photograph shows a place without a part, so the original most likely has none (inferred). Without `R34` the chip lives only on what leaks in through its inputs. The original may run like that; a copy should not.
2. **Add 100 nF** from `U2.14` to ground; the drawing has none.
3. **Add 10 kohm from `TX_CON` and from `RX_CON` to ground.** Nothing in the drawing holds the two nets while the microcontroller is in reset, so a restart could disturb the wire.

How this is known: the maker's schematic, sheets 1 and 2; the order in which the gates open from the maker's firmware file. The voltages were worked out here, not measured.

## Motion sensor and I2C headers

Besides the servos, `U1` serves the motion sensor `U3`. It does so over I2C, a bus of two wires, clock and data. The header `P02` for the display shares these two wires. The header `P01` has two of its own, which the maker's program does not use.

**Turn `U3` so that its mark for pin 1 lies toward the robot's front left.** That gives the axes of the [IMU page](../hardware/imu.md#mounting-and-axes), which a copy must keep.

Two more things can go wrong. The pull-ups, the resistors that hold the wires high, have only 1 kohm, so each device must sink 3.3 mA. They lead to 3.3 V, so a display module with pull-ups to 5 V must not be plugged in. And pin 10 of `U3` must not be grounded.

How this is known: the maker's schematic, sheets 1 and 2; pin 10 from the [QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet) page 8. The chip's axes are in figure 10 of the same data sheet, and the mark for pin 1 stands at the front left in the maker's photograph.

## USB socket, buzzer, buttons, lights, debug header

The remaining circuits are small, and only the buzzer has a trap.

**Never hold `BUZZ` high**, because the buzzer would then get more than it is made for. It lies between 5V and the transistor `Q3`, without a resistor and without a diode. Its coil has 16 ohm and is made for at most 4.5 V. It lives because the program switches it on for only a third of each period.

- **Transistor of the buzzer.** `R32` gives the base of `Q3` 2.5 mA, and the coil can take up to 5.1 V / 16 ohm = 0.32 A. Buy an S8050 from a gain group of 200 or more, so that it closes fully. For `Q4` and `Q5` any group will do, because they switch 3 mA or less.
- **Pads of the buzzer.** The part has four, one at each corner. Two are plus and minus, neighbors at the end away from the sound opening. The other two only hold it and stay without a net.
- **Gamepad's receiver.** The socket `USB-1` is joined to `U1` through two resistors of 0 ohm. Its shell is on ground.
- **Buttons `K1` and `K2`.** A pressed button pulls its net to ground. There is no capacitor, so the program filters.
- **Lights.** `LED1` to `LED3` light when `U1` pulls their net low. `PWR1` hangs on 5V5A and `PWR2` on 3V3. These two are red and `LED1` is blue; the color of the other two is not known.
- **Debug header `J1`.** It has 3V3 at contact 1, ground at 2, `SWDIO` at 3 and `SWDCLK` at 4.

How this is known: the maker's schematic, sheets 1 and 2, where two short lines without a net show the free pads of the buzzer; the buzzer's limits from its [data sheet](../overview/references.md#huaneng-mlt-8530-data-sheet) page 2 and its plus and minus from page 4.

## Outline, holes and places

With the circuit drawn, the board must still fit the holes of the body, and its sockets must meet the cables. The picture shows the upper side; dashed sockets sit underneath. The red arrows x and y are the axes of the motion sensor, not those of the tables below.

![Outline of the control board seen from above, with holes, sockets, chips and the axes of the motion sensor](../images/control-board-circuit/board-outline-and-places.svg)

**Do not cut a board from these figures.** They were worked out from one photograph. Flat things are right within about 0.5 mm, tall parts within 1.5 mm. They are good enough to plan with; print the outline on paper and lay it on the body before you order.

All places are in millimeters from the left end and the upper end of the board, as it lies in the picture: x to the right, y down. The upper end is the one toward the robot's rear, and the left side is the robot's right. In these measures the outline is:

1. A wide part, 99.5 mm across and 44.8 mm deep, with corners rounded to 4 mm around the corner holes. Its long side is the rear end.
2. A narrow part in front of it, from x = 17.8 to 81.8, down to y = 77.2.
3. In the front edge a cut from x = 39.3 to 60.2, 3.4 mm deep, with rounded flanks. Its floor, at y = 73.8, runs from about x = 44 to 56; each flank is one smooth curve of about 4 mm from there to the front edge. The cut makes room for the two rear posts of servo 19, which [stand in it](frame-body-parts.md#standoffs-of-the-control-board) with little play, so keep it at least this deep (inferred).
4. At the right inner corner a round cut-out of 7.4 mm around x = 83.0, y = 46.4. It leaves the rear part's front edge at x = 86.4 and meets the narrow part's right edge at y = 49.9. At the left the inner corner is rounded to about 2 mm, and the large hole stands beside it.

The thickness is not known. Take 1.6 mm (advice), and buy USB-C sockets that are made for the thickness you choose. The places of chips and small parts, which you may choose anew, are on [nets and parts](control-board-nets-and-parts.md#places-of-chips-and-small-parts), with their [sizes](control-board-nets-and-parts.md#packages-and-voltage-ratings).

How this is known: worked out from the maker's photograph ([manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.2.4), which shows the maker's board and not the examined one. The contacts of six parts whose pin spacing is standard served as rulers, among them those of `U1`, `U2`, `U7` and both USB-C sockets, and
the corner holes were taken to form a rectangle. As a check, the buzzer came out as 8.5 mm (its data sheet: 8.5), `R47` as 6.6 x 3.1 mm (a part for 2 W: 6.4 x 3.2) and the switch as 16.6 x 7.1 mm (drawing: 17 x 7.5).
The front side is known from the axes print and from the maker's [installation guide](../overview/references.md#maker-control-board-installation-guide).

### Holes

The holes decide whether the board can be screwed down. The table gives the middle of each; all go through the board.

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:hole notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| corner hole, upper left | 4.1 | 4.0 | 3.2 mm in diameter |
| corner hole, upper right | 95.6 | 3.9 | 3.2 mm in diameter |
| corner hole, lower left | 3.8 | 41.0 | 3.2 mm in diameter |
| corner hole, lower right | 95.4 | 41.0 | 3.2 mm in diameter |
| inner hole, left | 35.2 | 59.1 | 3.0 mm in diameter, bare copper rim |
| inner hole, right | 64.2 | 59.0 | 3.0 mm in diameter, bare copper rim |
| large hole | 25.3 | 46.8 | 7.3 mm in diameter, no pad |
| round cut-out | 83.0 | 46.4 | 7.4 mm in diameter; it opens into the right edge |
<!-- END GENERATED -->

For a copy, put the corner holes on a true rectangle of 91.5 x 37.0 mm, as [mechanical](../hardware/mechanical.md) has it, and drill the [deck](frame-body-parts.md#standoffs-of-the-control-board) to the same spacing. The table strays from that by up to 0.3 mm, only because it was read from a photograph.

Around each corner hole and inner hole a ring of about 7 mm is free of copper and parts. No plate of the maker's robot model has holes that fit these six. So take the spacing from the examined body, or drill the [body plate](frame-and-legs.md) to suit your board.

### Sockets, switch and buttons

The cables and your fingers must find these at the right place. "Bottom" in the column "Side" means that the socket sits underneath.

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,side,detail where=group:connector notes=no -->
| Place | x (mm) | y (mm) | Side | Detail |
|---|---|---|---|---|
| J8 | 22.0 | 60.2 | top | between the two screws, 5.1 mm apart; body about 8.5 mm across and 10.4 mm deep; the wires enter from the left edge; plus is the lower screw |
| DC-IN | 20.4 | 70.8 | top | middle of the body, 16 x 9 mm; its mouth looks to the left and stands about 5 mm over the edge |
| USB-1 | 76.2 | 72.2 | top | middle of the shell, 14 mm long and 5.3 mm across, so it stands on its narrow side; its mouth looks to the right and stands about 1.4 mm over the edge |
| 5V5A-OUT | 92.3 | 14.8 | top | middle of the row of contacts; the shell reaches to the right and about 0.7 mm over the edge |
| UART | 91.8 | 29.7 | top | middle of the row of contacts; the shell reaches to the right and about 0.7 mm over the edge |
| P01 | 41.5 | 1.9 | bottom | middle of four joints in a row from left to right, 2.5 mm apart: 4, 3, 2, 1 |
| P02 | 54.9 | 2.0 | bottom | middle of four joints in a row from left to right, 2.5 mm apart: 4, 3, 2, 1 |
| servo socket, upper left | 75.2 | 54.5 | top | middle contact; the three stand in a column, 2.0 mm apart, from above minus, plus, S |
| servo socket, upper right | 80.4 | 54.5 | top | middle contact; the three stand in a column, 2.0 mm apart, from above minus, plus, S |
| servo socket, lower left | 75.2 | 62.9 | top | middle contact; the three stand in a column, 2.0 mm apart, from above minus, plus, S |
| servo socket, lower right | 80.5 | 63.0 | top | middle contact; the three stand in a column, 2.0 mm apart, from above minus, plus, S |
| six servo sockets underneath, left three | 23.8 | 34.8 | bottom | middle of nine joints: three rows 5.05 mm apart, one row for each socket, joints 2.5 mm apart; by the pads the left joint is ground, the middle one VIN, the right one the signal |
| six servo sockets underneath, right three | 75.8 | 35.3 | bottom | middle of nine joints: three rows 5.05 mm apart, one row for each socket, joints 2.5 mm apart; by the pads the left joint is ground, the middle one VIN, the right one the signal |
| J1 | 45.7 | 29.4 | top | middle of four holes in a row from left to right, 2.0 mm apart: 4, 3, 2, 1; the right one has the square pad |
<!-- END GENERATED -->

The switch, the buttons and the buzzer are all on the top:

<!-- BEGIN GENERATED table file=data/hardware/control-board-places.yaml columns=place,x_mm,y_mm,detail where=group:control notes=no -->
| Place | x (mm) | y (mm) | Detail |
|---|---|---|---|
| S1 | 2.5 | 26.2 | middle of the body, 17 x 7 mm; its knob points out over the left edge by about 6 mm. The part is tall, so x may be off by 1.5 mm; its face is about flush with the edge |
| RST and BOOT, upper button | 4.2 | 9.4 | which of the two is which cannot be read |
| RST and BOOT, lower button | 4.4 | 13.5 | which of the two is which cannot be read |
| K1 | 12.3 | 38.5 | does not apply |
| K2 | 12.1 | 42.5 | does not apply |
| BUZ1 | 49.2 | 67.9 | plus at the lower right corner; by its data sheet minus is then at the upper right, and the two left pads have no function |
<!-- END GENERATED -->

`P1` to `P6` are most likely the six servo sockets underneath, and `P7` to `P10` the four on the top (inferred). The drawing uses one symbol for the first six and another for the last four, and the board has six sockets of one kind and four of another. Which socket of each group has which number cannot be read, and neither can which of the two buttons at the rear is `RST`. Nothing depends on it: name them as you like, and print the names.

The print that can be read on the original's top is `SCL` `SDA` `GND` `5V` beside the joints of `P01` and `P02`, `PWR1`, `PWR2`, `5V5A OUT`, `UART`, `LED1` to `LED3`, `K1`, `K2`, minus and plus at `J8`, `DC-IN`, `BUZZER`, `USB-OTG` at `USB-1`, minus, plus and `S` at the servo sockets, and the arrows of the axes X and Y. No name or revision of the board can be made out there.

The sockets with a key must be turned the right way, or an original cable swaps ground and signal. For the ten servo sockets the rule is: look into the mouth, key side up, and contact 1 is at the left. On the four at the top the key side therefore looks to the right edge of the board ([which side is the key](wiring-harness.md#order-of-the-contacts)). For `P01` and `P02` no key side is known, so settle it with your own display cable and a meter.

The original's two USB-C sockets need a cut-out. The background shows through beside their shells, so the board is cut out there and the sockets sink into it (inferred). The drawing calls the type `TYPEC-16P-FSMT`, a name under which no data sheet was found, so the cut-out has no known size.
Any USB-C socket with 16 contacts serves in a copy, if its mouth comes to the same place at the right edge. Draw pads and cut-out from the sheet of the socket you buy, and leave its shell without a net ([why](#socket-5v5a-out)). The easier choice is a socket that lies on the board, because it needs no cut-out and fits any thickness.

For `J8`, `DC-IN`, `USB-1`, `P01` and `P02` no maker or type is known, only the sizes and places in the table. Take the hole patterns from the parts you buy; there are [examples with part numbers](control-board-nets-and-parts.md#examples-with-part-numbers) for these and for the USB-C sockets, the switch and the buttons:

| Socket | A part that fits the picture |
|---|---|
| `J8` | a two-way screw terminal of 5.08 mm, made for the 15 A at which the [lead's fuse](wiring-harness.md#battery-and-its-lead) still holds |
| `DC-IN` | a jack for a plug of 5.5 x 2.5 mm that bears the charger's 2 A |
| `USB-1` | a USB-A socket that stands on its narrow side |
| `P01`, `P02` | any header with four contacts 2.5 mm apart, underneath. The series is not known. JST XH fits the [display's end](small-devices-integration.md#connection) of the cable, but a lying one is 6.1 mm high, too much for the [room below](#room-above-and-below). A lying socket of the 5264 kind, about 5 mm high, fits. The contacts lie only 1.9 mm from the edge, so choose a housing that may reach over it |

A switch like the original's has a body of 17 x 7.5 mm, and its knob moves 3.2 mm. It needs six holes in two rows of three, 4.0 mm apart along the row and 2.6 mm between the rows. Two slots for the tabs of its frame lie on the middle line, 16.6 mm apart. The rows run along the left edge of the board. With the face of the body flush with the edge, as in the original, the middle line lies 3.75 mm from the edge and the rows at 2.45 and 5.05 mm. Holes of 1.2 mm take the contacts, which are 0.9 x 0.4 mm (advice); the size of the slots is not in the drawing.

How this is known: inferred from the photograph, as above; the switch from [a drawing](../overview/references.md#kinghelm-kh-sk22f12-data-sheet) of a switch of the same name. The fitted one was not measured.

### Room above and below

The board lies between two plates, so tall parts and plugs can collide with them. Above, the plate under the computer lies about 11 mm over the board's upper face. It covers the rear part; the arm stands over the front.

Below, the facts do not agree. The rows of joints of the six sockets underneath are only 5.05 mm apart, so a lying socket would have its neighbor in front of its mouth. The sockets therefore stand upright and their plugs come from below (inferred). But a drawing leaves only 6 mm [between board and deck](wiring-harness.md#where-the-sockets-are), and the maker's robot model has no opening in the deck there, only narrow slots. The gap of about 6 mm is real: a photograph of the examined robot (2026-12-27, not published yet) shows it too. An upright socket of this kind is itself about 6 mm high, so not even the bare socket has room to spare. So either its deck is cut open under the sockets, or they do not stand upright.

A copy need not wait for the answer. Lay the six sockets flat along the left and right edges, mouths outward and key sides so that ground is [where the servos have it](wiring-harness.md#order-of-the-contacts). A lying socket needs about 5 mm. Their places are free, because all ten sockets are joined contact by contact. If you keep them upright, measure a socket with its plug in and choose the standoffs after that. Each millimeter added below is lost above the board.

How this is known: the 11 mm and the 6 mm were estimated from one drawing of the maker's, named on [wiring harness](wiring-harness.md#where-the-sockets-are); the height of a socket from the 5264 sockets of the servos drawn in the maker's robot model, 9.5 x 6.1 x 4.6 mm; the rest inferred from the photograph and the robot model.

### Copper

The last piece is the copper between the parts. The number of layers and the thickness of the copper are not known. These are starting points of this spec, not the original's (inferred):

- **Layers.** Four layers, with a whole layer for ground, are a safe choice; nothing shows how many the original has. In the photograph the ground areas on the top are a fine grid of lines, not full copper; a copy may fill them.
- **Battery current.** Lay `battery`, `VIN` and `GND` between `J8`, `S1` and the servo sockets as areas for 15 A, because that is what the fuse in the lead still lets pass. If you put `Q102` in, this path runs through `Q101` and `Q102` in place of `S1`. The photograph shows a wide area for `VIN` that crosses the board from the switch to the sockets.
- **Widths.** On an outer layer of 35 um copper, the 15 A of the battery path need about 13 mm (10 A would need 7 mm) and the 5 A of 5V5A and `GND1` about 3 mm for a rise of 10 degrees C; with 70 um half of that is enough. An inner layer needs more.
- **Current measurement.** Lead pins 10 and 11 of `U4` to the two ends of `R47` by thin tracks of their own, so that the chip measures only the resistor (advice).
- **Converters.** Put `C59` and `C60` directly at `U6`, `C33` and `C34` at `U7`. Give the pads under `U7` and `U4` and the ground pins of `U6` many holes to a ground area, because they lose their heat there.
- **Fast signals.** Run `USB1_D+` with `USB1_D-`, and `D+` with `D-`, as pairs of 90 ohm. Keep `Y1`, `C2` and `C3` within a few millimeters of `U1`.
- **Motion sensor.** Keep the area under `U3` free of parts and away from the coils and the screws.
- **Added power transistors.** `Q101` and `Q102` have no place in the original. Put them on the underside between the two inner holes, about x = 40 to 60 and y = 45 to 70 (advice). No socket and no hole is there, and it lies between `J8` and the servo sockets. `Q101` goes to the side of `J8`. Give source and drain wide copper, because through it they lose their heat. `R103` to `R105`, `D103` and `D105` go beside them. `S1` then needs two thin tracks only.
- **The other added parts** go to the part that they serve: `U101` and `C102` between `USB-1` and the buzzer, `D101` at `BUZ1`, `D102` at the servo sockets on the top, `C103` at `U6`, `C101`, `R101` and `R102` at `U2`.

How this is known: the widths were worked out with the common formula I = 0.048 x dT^0.44 x A^0.725 (I in ampere, dT the rise in degrees C, A the cross-section in square mil); the wide area from the maker's photograph.

## Check your copy

Test the finished board on a bench supply, because that limits the current that a wrong net can draw, and a battery does not. Do the steps in the order given, without robot, battery or computer supply cable. Lay the board on a surface that neither conducts nor burns, wear eye protection the first time it gets current, because a capacitor fitted the wrong way round can burst, and prove the polarity of the supply with the meter before you join it.
Set the bench supply to a current limit of 0.3 A for steps 1 to 6. The limit may be reached for a moment while the capacitors fill. If it lasts longer than a second, or a part smells or gets hot, switch the supply off. Switch it off too before you join or part any wire. If a step does not give what the table expects, find the cause before you go on. Nobody has run these tests on an original; the values follow from the circuit. A board with the added transistors `Q101` and `Q102` cannot pass current from `J8` to `VIN` without a supply, so step 2 has a value of its own for it.

| Step | Do | Expect |
|---|---|---|
| 1 | No supply. Measure resistance from `J8.1` to ground, then `VIN`, `5V5A`, `5V`, `3V3` to ground | no short. `VIN` shows at most about 55 kohm (`R26` and `R27`, 110 kohm, beside `R48` and `R49`, 110 kohm) once the capacitors are charged |
| 2 | No supply. `S1` off, then on: resistance from `J8.1` to the middle contact of a servo socket | wired as in the drawing: open, then below 0.1 ohm. With `Q102`: open both times; instead the gate of `Q102` shows about 1 kohm to ground with `S1` on, and 100 kohm or more with it off |
| 3 | 5.0 V at the socket `UART` only, from the bench supply and not yet from a computer, whose port a fault could damage | `5V` 4.5 to 4.8 V, `3V3` 3.15 to 3.37 V behind `F1`, `PWR2` lit, `PWR1` dark. `VIN` floats at 3 to 4 V, or stays near 0 V if you fitted the diode ahead of `U7` |
| 4 | Plug `UART` into a computer | a device 1a86:55d4 named `USB Single Serial` appears. If the numbers differ, the chip maker's settings program changes them |
| 5 | Unplug `UART`. 11.1 V at `J8`, `S1` off: `VIN` must fall to near 0 V within two minutes, with both supply lights dark. Then `S1` on | `VIN` as at `J8` within 0.05 V, `5V` 4.96 to 5.20 V, `5V5A` 5.07 to 5.36 V (5.15 to 5.28 V if `R52` and `R53` have 0.1 percent), `3V3` as before, both supply lights lit, `NRST` 3.3 V, `BOOT0` 0 V, `U1.35` 1.01 V |
| 6 | Hold `BOOT`; press and release `RST` | `BOOT0` 1.65 V while held; `NRST` 0 V while `RST` is pressed |
| 7 | Raise the limit to 4 A. Load 5V5A with 1 ohm for a few seconds. The resistor takes 27 W and gets hot enough to burn you, so lay it on a tile, join it with the supply off, and do not touch it | above 5.0 V at the socket; about 50 mV across `R47`; the bench supply gives about 2.7 A; less than 0.1 V lost from `J8.1` to a servo socket. With the supply off again, no part of the board is hotter than you can touch for a second |
| 8 | Load the program. Look at `U1.13` and the packets | 16 MHz; a battery packet each 1.05 s that says 11100 within 5 percent, and about 114 motion packets a second |
| 9 | Lay the board flat with its chips up, then raise the end with `S1`, then the front end | motion packet z = +1 g; raised at `S1`, x turns positive; raised in front, y turns positive |
| 10 | One free servo at a servo socket, plugged in with the supply off, nothing on its shaft and your fingers away from it; ask for its position | an answer. On the wire: idle 3.0 to 3.3 V, low below 0.4 V, 115200 bit/s |
| 11 | A click on `K1`, a gamepad's receiver in `USB-1`, a display in `P02` | a short beep and a button packet; gamepad packets; three lines on the display |

Five more tests find mistakes that the steps above let pass. The last two are only for a board with the added parts:

- **Key sides.** No supply. Plug a finished cable that you know to be right, or an original one, into each servo socket and into `P02`, with nothing at its other end. By the meter, contact 1 at the free end must have 0 ohm to ground at a servo socket, and contact 2 at `P02`. A socket turned by half a turn passes every step above but fails here.
- **Charging path.** `S1` off, board empty, current limit 0.3 A: put 11.1 V on `DC-IN` (plus in the center). It must appear at `J8.1`, and not at `VIN`. If you added a guard against reversed poles, it must pass this current too.
- **Reset and loader lines.** With the board on USB alone, open the port from the computer and set RTS and DTR to each of the [four states](#reset-and-loader). `NRST` must fall below 0.8 V only with RTS on and DTR off, and `BOOT0` must be about 2.9 V whenever RTS is on.
- **Reversed poles.** Charger jack empty, current limit 0.05 A, `S1` off and then on: put 5 V the wrong way round on `J8`. No current may flow, and `battery` must stay at 0 V. Never try this with a battery, or on a board without `Q101`.
- **Limit of `USB-1`.** 11.1 V at `J8`, current limit 1 A, `S1` on: load contact 1 of `USB-1` with 47 ohm, then with 2.2 ohm for a second. The first leaves about 5 V there. With the second it collapses there, while `5V` at `P02` stays above 4.9 V and the board does not restart.

The voltage of 5V5A in step 5 is without a load, so it may lie above the 5.25 V that later tests allow. Those tests measure at the computer's plug with the computer running. If yours is above 5.25 V there too, take [13.3 kohm for `R53`](wiring-harness.md#the-voltage-that-must-arrive). At other battery voltages the divider must give these values at `U1.35`: 12.6 V gives 1.145 V, 9.6 V gives 0.873 V, 3.4 V gives 0.31 V. How to test the robot as a whole is on [acceptance tests](acceptance-tests.md).

How this is known: worked out from the values of the parts and the limits in the data sheets; step 9 from the direction in which a sensor at rest measures 1 g upward. The settings program of step 4 is named in the [CH9102 data sheet](../overview/references.md#wch-ch9102-data-sheet) section 5.5.

## What not to copy, and what to keep

The sections above named weak points of the original. This table gathers them with a remedy for each. The remedies are proposals of this spec and were not built.

| In the original | In a copy |
|---|---|
| no fuse at the battery, no guard against reversed poles | one fuse of 15 A in the battery lead, close to the pack ([wiring harness](wiring-harness.md#battery-and-its-lead)), none on the board; and a transistor between `J8` and the net `battery` against reversed poles. **Not a diode**, because it would block the charging current that comes from `DC-IN` |
| a switch without a stated current | the transistor `Q102`, driven by the switch ([circuit](#what-the-switch-must-carry)), or a switch for 15 A |
| one input capacitor of 22 uF at `U6` | a second one beside it |
| capacitors of 16 V on a net that reaches 12.6 V | 25 V, and a clamp diode for 15 V on `VIN` |
| no protection at `USB-1` | a power switch chip with a limit of 0.5 A in its 5 V |
| `R56` can let a device raise the computer's supply | leave it out |
| `U2` perhaps without supply, its spare inputs open | fit `R34`; tie pins 9, 10, 12 and 13 to ground |
| no diode across the buzzer | a 1N4148 with its cathode at 5V |
| current leaks back through `U7` to `VIN` on USB power | leave it as it is. The diode `D104` between `U7` and `VIN` would end it, but the function does not need it, so the recommended copy has none |

Of all these, only `D104` could be seen from the computer: with it the battery report on USB power is near 0 instead of about 3400 mV.

The added parts, with type and nets, stand on [nets and parts](control-board-nets-and-parts.md#nets-of-the-parts-that-a-copy-adds). Their designators from 101 upward are this spec's, because the drawing uses none of them.

With `Q101` the charger jack still stands on the net `battery`, so the jack stays live. **Never join a battery the wrong way round while the charger is plugged in.** The charger then holds `Q101` on, and only the fuse in the lead ends the short.
`Q102` does not take the place of `Q101`: a copy needs both, because each of the two blocks only one direction. With `D104` fitted, the leak through `U7` no longer reaches `VIN`, the supply contacts of the servo sockets or the charger jack.

Three oddities of the original are no mistakes, so keep them:

- `D3` feeds the board from the USB cable, because the maker's programs can then talk to the board with the battery off.
- The two USB-C sockets look alike. Print their names large.
- The buttons are called `K1` and `K2`. `KEY1` and `KEY2` are on another board, the [expansion board](../hardware/expansion-board.md#buttons-and-lights).

The program of the maker's general board does not fit a copy. It drives the gates of the servo bus the other way round and uses another port for the computer
([differences](../hardware/control-board.md#how-this-board-differs-from-the-makers-general-board)).

How this is known: the weak points from the maker's schematic; the 3400 mV from what the examined board reported on USB power on 2026-12-29 ([power](../hardware/power.md#what-the-data-cable-keeps-alive)). What each remedy does is inferred.

**Next:** [Control board: nets and parts](control-board-nets-and-parts.md) for the complete lists, then [control board firmware design](control-board-firmware-design.md) for the program that this board needs.

## Open questions

A rebuild works without these answers, but only they make it equal to the original. The most useful single step is a photograph of both sides of a real board with a ruler beside it.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-measure): **Outline, holes and places:** measure the board's length, width and thickness, the diameter and spacing of its six holes, and the height of its tallest part on each side.
- TODO(teardown-measure): **Outline, holes and places:** measure from two board edges to the middle of each socket, of `S1` and of `U3`, and the height of the board above the body plate.
- TODO(teardown-photo): **Outline, holes and places:** photograph the underside straight on with a ruler; name the sockets `P1` to `P10`, `P01` and `P02` by their print, and enter any part that sits there.
- TODO(teardown-photo): **Outline, holes and places:** take a close picture of the two buttons at the rear end and read which is `RST` and which is `BOOT`.
- TODO(teardown-measure): **Outline, holes and places:** measure the room between board and deck under the six sockets, the height of a socket there with its plug, and note which way the mouths look.
- TODO(teardown-measure): **Outline, holes and places:** measure the cut-outs of the board at both USB-C sockets, their width along the edge and their depth.
- TODO(teardown-photo): **Outline, holes and places:** photograph `J8`, `DC-IN`, `USB-1`, `S1` and one USB-C socket from the side and read any type name on them.
- TODO(teardown-photo): **Copper:** look at a cut edge or an unfilled hole of the board against the light and count the copper layers.
- TODO(teardown-photo): **Supply for the computer:** photograph the seven small places between `U4` and `U6`, so close that a part can be told from an empty place, and find `R56`.
- TODO(teardown-photo): **Servo bus circuit:** photograph the two resistor places at the end of `U2` with their neighbor diode; which one is empty?
- TODO(teardown-measure): **Servo bus circuit:** battery and data cable off: measure the resistance from pin 14 of `U2` to the cathode of `D4`. 0 ohm means that `R34` is fitted.
- TODO(teardown-measure): **Power input:** battery and data cable off: with the knob at its front end, measure from the plus screw of `J8` to the middle contact of a servo socket. Near 0 ohm confirms that the front end is ON.
- TODO(robot-on): **Supply for the computer:** measure the voltage at the plus end of `C1` with the computer running, and its lowest value while the computer starts.
- TODO(robot-on): **Servo bus circuit:** measure the level of the servo wire while a servo answers.
- TODO(robot-on): **Reset and loader:** body and arm on a support, the robot's programs and `button_scan.service` stopped: measure `NRST` while RTS is on and DTR is off. The board stands still meanwhile and obeys nothing. To go back, set both lines off, close the port and press `RST`.
- TODO(ask-maker): **Outline, holes and places:** ask for the board outline, the list of parts and the layer count of the board V1.0.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 38
  - section 1.2.2.4
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.2.2.4, photograph of the control board
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): page 3
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet)): table 51
- [STM32 serial loader note (AN3155)](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-usart-bootloader-application-note))
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([details](../overview/references.md#wch-ch9102-data-sheet))
  - section 3
  - section 5.5
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet)): page 8
- [SY8370 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20220608/B389CA32428F9CEBE4B8F771CB04F503.pdf) ([details](../overview/references.md#silergy-sy8370-data-sheet)): page 2
- [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) ([details](../overview/references.md#silergy-sy8370-product-page)): section "Parameters"
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([details](../overview/references.md#richtek-rt8289-data-sheet)): page 1
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet))
- [BSMD0603 data sheet](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf) ([details](../overview/references.md#bhfuse-bsmd0603-data-sheet)): page 2
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet)): page 2
- [KH-SK22F12 drawing](https://www.kinghelm.net/upload/file/20231220/KH-SK22F12-G5-8.jpg) ([details](../overview/references.md#kinghelm-kh-sk22f12-data-sheet))
- [CH343 Linux driver](https://github.com/WCHSoftGroup/ch343ser_linux) ([details](../overview/references.md#wch-ch343ser-linux-source))
- [AON6403 data sheet](https://www.aosmd.com/sites/default/files/res/datasheets/AON6403.pdf) ([details](../overview/references.md#aos-aon6403-data-sheet))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
