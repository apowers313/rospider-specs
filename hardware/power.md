<!--
title: Power
description: "Charging, switching on and off, and every supply -- how the current reaches servos and computer, low-battery limits, reading the battery from a program, battery and charger, supply rails, what stays live with the switch off, what is protected, what was measured."
part: hardware
status: draft
order: 3
group: Power and wiring
-->
# Power

One battery pack feeds the whole robot. Its current passes the power switch on the [control board](control-board.md) and
then divides. The servos, the motors in the joints, get the battery's voltage as it is. Two converters make 5 V from it, one
for the computer and one for the board itself. Everything that moves, senses or computes depends on this one pack, but
nothing on the robot is known to protect it: when the battery runs low, the board only beeps. So read the battery voltage
while you work, and stop at 10 V. Support the body and the arm before you cut the power, because without it the joints go
limp and the robot drops.

The circuit on this page is read from the [maker's schematic](../overview/references.md#maker-schematic), and the figures of the battery are the maker's. The measured values are the robot's own readings;
none was compared with a meter, and no current has been measured. What the control board does by itself was read from the
[firmware file that the maker publishes](../overview/references.md#maker-control-board-firmware). The examined board probably runs another version (inferred; [comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)).

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing follows the current from the battery to everything that uses it; every arrow is a supply. Note that the charger joins ahead of
the switch, and that the board's own 5 V has two sources: the converter `U7`, and the computer through the data cable.

```mermaid
flowchart TB
  charger["Charger"] ==> join
  battery["Battery pack"] ==> join
  subgraph board [Control board]
    join["Battery terminal J8<br/>and charger jack DC-IN"] == "no fuse" ==> switch["Power switch S1"]
    switch == "VIN, no fuse" ==> servoSockets["Ten servo sockets,<br/>P1 to P10"]
    switch == "VIN" ==> convA["Converter U6"]
    switch == "VIN" ==> convB["Converter U7"]
    convA ==> out["Socket 5V5A-OUT"]
    convB ==> own["The board's own 5 V"]
    data["Socket UART"] == "diode D3" ==> own
    own ==> small["Gamepad socket, I2C headers,<br/>buzzer, USB serial chip"]
    own ==> convC["Regulator U11,<br/>fuse F1"]
    convC == "3.3 V" ==> logic["Microcontroller, motion sensor,<br/>servo bus buffer"]
  end
  servoSockets == "battery voltage" ==> servos["24 servos"]
  out == "5 V" ==> computer["Computer"]
  computer == "5 V in the data cable" ==> data
```

## How the current gets from the battery to the joints and the computer

Follow the current from the pack to a servo. It enters the control board at the battery terminal, `J8`. The charger jack, `DC-IN`, is joined to the same two contacts, so whatever is plugged in
there meets the battery directly. From the terminal the current passes the power switch, `S1`. Behind the switch this supply is called `VIN`, and it goes straight to the ten servo sockets, `P1` to `P10`.
No converter lies in between. So the servos get about 12.6 V from a full pack, and less as it empties. (Names such as `J8` are those of the maker's drawing.)

The rest of the robot needs lower voltages, and two converters take them from `VIN`. `U6` makes the 5 V for the computer, which leaves the board at the
socket `5V5A-OUT`. `U7` makes a separate 5 V for the board: for the gamepad's socket `USB-1`, the buzzer and the two I2C headers. (I2C is a
shared bus for small parts; the display most likely plugs in there.) From this second 5 V the regulator `U11` makes the 3.3 V on which the microcontroller, the small processor of the board, runs.

The computer is joined to the board once more, by the USB data cable in the socket `UART`. This cable carries 5 V too, and a diode, `D3`, lets it into the board's own 5 V.

This has three consequences:

- The charger jack is live at all times, and a charger that is plugged in feeds everything that the switch turns on.
- The computer can lose its supply while the servos keep theirs. **A dead computer does not mean a dead robot.**
- The switch does not always silence the board. If the computer runs from a supply of its own, the data cable keeps the board alive with the switch off.

How this is known: Hiwonder's schematic, sheets 1 and 2; the voltage of a full pack from Hiwonder's staff ([forum topic 348](../overview/references.md#maker-forum-topic-348)).

## Charge, switch on, switch off

These are the three things every owner does with that circuit, and the charger must be out before the switch goes on. For charging and switching on the steps are the maker's. The manual gives none for switching off, so those are
this spec's own.

### Charge

Charge when the battery is down to 10 V, or when the buzzer beeps again and again. From 10 V to about 12.3 V takes two to three hours.

<!-- BEGIN GENERATED hazards id=charger-while-on -->
- HAZARD: **Never run the robot from its charger.** Do not switch the robot on, or leave it switched on, while the charger is plugged in. By the schematic the charger jack is joined directly to the battery and no charge control is drawn, so with the robot on the charger would also feed the servos and the computer. The maker's manual forbids use while charging. Charge with the robot switched off, unplug the charger when its light turns green, then switch on. (Known by: Hiwonder's document.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket -->
- HAZARD: **The battery charger may fit the computer's supply socket.** Do not plug the battery charger into the round supply socket of the computer, or into any other socket than the charger jack DC-IN of the control board. The charger gives 12.6 V. NVIDIA's data sheet allows the supply of the Jetson Nano module 5.5 V at most, so the charger can destroy the computer. By the maker's manual the charger's round plug is 5.5 mm outside, the size that the supply socket of NVIDIA's own carrier board takes. Charge only through DC-IN on the side of the control board. Feed the computer from the control board's socket 5V5A-OUT, or from a 5 V supply. To recover: If it happened, pull the plug at once and do not use the computer until its supply has been checked. Inferred from the sizes of the plugs; not tried, and the socket of this robot's computer has not been measured. (Known by: inferred.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn -->
- HAZARD: **A lithium battery pack can burn.** Do not charge or use a pack that is swollen, dented, pierced, wet, hot or below 9 V (3.0 V for each cell), do not solder to it or open it, never let its two contacts touch each other or the same piece of metal, and never leave it alone while it charges. The cells hold enough energy to burn, and a fire in them is hard to put out. By the schematic nothing in the robot limits the current of a short circuit or ends a charge, and whether the pack itself holds a protection circuit is not known. Charge it on a surface that cannot burn, away from anything that can, with the charger of the kit or one for three lithium cells in series that gives 12.6 V and ends the charge by itself, and with no more current than the maker of the pack allows. Keep a pack that is not in use in a box that cannot burn, with its contacts covered. Take a spent or damaged pack to a battery collection point, never into the household waste. To recover: If the pack smells, or gets hot while it still looks sound, pull the charger from the wall, switch the robot off with the body supported, and unplug the pack if you can do it without touching anything hot. If it hisses, smokes or swells, do not touch it: leave the room, close the door and call the fire service. (Known by: inferred.)
<!-- END GENERATED -->

1. [Switch the robot off](#switch-off), and set it on a surface that cannot burn.
2. Plug the kit's own charger, 12.6 V and 2 A, into the round jack `DC-IN` on the side of the control board, and into no other socket.
   The light on the charger is red while it charges.
3. Stay in the room, and feel now and then whether the charger or the cover under the battery gets hot. If the light is still red after four hours, unplug the charger and look for the cause (advice).
4. When the light turns green, unplug the charger at once.

The computer's socket is a trap because the plugs are so alike. The charger's plug measures 5.5 mm outside and has a hole of 2.5 mm (5.5 x 2.5 mm). The one for NVIDIA's own
carrier board, the board that holds the computer's sockets, is 5.5 x 2.1 mm. So the charger's plug has the same outside and a wider hole, and it may go in.

### Switch on

Before you touch the switch, make room, because **during the start-up the robot moves by itself,** legs and arm.

1. Unplug the charger, because with the switch on it would feed the servos and the computer too. Before the very first start, check
   that the battery's plug is joined: it is behind the metal cover on the underside, held by two screws.
2. Stand the robot on a flat, smooth floor in its normal posture, and clear the space around the arm.
3. Set the switch on the robot's right side to `ON`, that is, toward the front. Two red lights (`PWR1`, `PWR2`) and a blue one
   (`LED1`) on the control board come on and stay on.
4. Wait until the robot takes its standing posture and then, about a minute later, gives one short beep. What happens until
   then, and how to tell that the robot is ready, is on [start-up](../software/startup.md).

### Switch off

Cutting the power takes the force out of every joint, so the body and the arm come first, then the computer, and the switch last.

1. Lower the body onto a stand or hold it, and hold the arm.
2. Shut the computer down as [operations](../software/operations.md#shut-down-and-switch-off) describes.
3. Set the switch to `OFF`.

The switch does not make everything dead. The battery terminal and the charger jack [stay live](#what-is-live-when), and so does
the board if the computer runs from a supply of its own with the data cable plugged in.

How this is known: [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) sections 1.3.1 and 1.3.2, the charger's figures from its section 1.1.2.
The manual speaks of one red and one blue light, and it puts the beep before the posture. On the examined robot the posture came first (2026-12-28), and the start-up program beeps after a fixed wait.
The order for switching off was not recorded on the robot. The size of the computer's plug is from NVIDIA's [user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3; that the charger fits is inferred and was not tried.

## Voltages at which something happens

Once the robot runs, the battery's voltage falls, and you have to watch it. **Below 10 V, or when the buzzer beeps again and again, stop and charge.** The table goes from a full battery downward and says
what the robot does by itself at each point, which is almost nothing. The beeps are those of the published firmware, and neither they nor the servos' switching off was seen on the robot.

| Battery voltage | What happens |
|---|---|
| 12.6 V | The battery is full. |
| 10 V | Nothing. The maker's manual tells you to stop and charge here. |
| below 9.6 V for about 10 s | The buzzer beeps five times, and again about every ten seconds while the voltage stays low. |
| below 4.9 V | The beeping ends, so that a board that runs from its data cable stays silent. |
| below 4.5 V | The servos switch their motors off, by the lower limit stored in them. |

So between the manual's 10 V and the first beep you get no warning, and after it nothing but more beeps. The servos' limit is no safeguard for the battery
either, because it lies far below what a pack of this voltage may be drained to.

<!-- BEGIN GENERATED hazards id=low-battery-only-beeps -->
- HAZARD: **By the published firmware a low battery only makes the board beep.** Do not go on when the control board beeps again and again, and do not leave the robot on without watching the battery voltage. The published firmware beeps five times when the battery has been below 9.6 V for about 10 seconds and does nothing else. The servos' own lower limit is stored as 4.5 V, far below the 10 V at which the maker's manual says to stop. A lithium battery that is emptied too far is damaged, and a robot whose supply fails drops. Stop at 10 V, as the manual says; the topic `/ros_robot_controller/battery` gives the voltage in millivolts. To recover: Set the robot on a support, switch it off and charge the battery. The alarm was not provoked on the robot. The examined board probably runs another version than the published file (inferred). Do not rely on being warned. (Known by: Hiwonder's firmware file.)
<!-- END GENERATED -->

At the other end there is room: the servos accept up to 14.0 V. The manual gives the control board's supply as 9 to 12 V, but a full battery is above that, so the upper
figure is not exact. The table with its conditions is under [reference](#battery-charger-and-voltage-limits); the limits stored in each servo are on [servos](servos.md).

How this is known: the 10 V from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.1.1. The beeps, at 1900 Hz, and the 4.9 V from the
[published firmware file](../overview/references.md#maker-control-board-firmware) (addresses 0x0800F16E to 0x0800F1FE); the alarm was not heard on the examined robot. The servos' limits were
read from all 24; that a servo switches off outside them is the maker's statement and was not tried.

## Reading the battery from a program

To stop in time, let a program watch the voltage. The control board measures it and sends it to the computer about once a second. It
arrives on the topic (a named stream of messages) `/ros_robot_controller/battery`, of type `std_msgs/msg/UInt16`, in millivolts. You can read one value
in a [shell where ROS 2 works](../api/ros2-basics.md) (this command line was not itself run on the robot):

```sh
ros2 topic echo --once /ros_robot_controller/battery
```

The answer is a whole number; 11261 means 11.261 V. Below 10000, stop and charge.

**A value near 3400 does not mean a flat battery.** It means that the battery is not feeding the robot. The topic gave 3410 on 2026-12-29, when the board ran from its data cable alone; the likely cause is a small voltage that comes
[back from that cable](#what-the-data-cable-keeps-alive). The board measures behind the power switch, so a robot that is switched off does not report its battery.

<details>
<summary>How the board measures: divider, formula, smoothing</summary>

Two resistors, 100 kiloohm above 10 kiloohm, both 1 percent, pass one eleventh of the voltage to the microcontroller's pin PB0.
A full battery of 12.6 V gives 12.6 / 11 = 1.15 V there. The published firmware compares that reading with the chip's internal reference, which it takes to be 1.21 V:

```
millivolts = 1210 / (reading of the reference) * (reading of PB0) * 11
```

- A result above 20000 counts as 0.
- Smoothing: every 50 ms the new value is 95 percent of the old one and 5 percent of the reading. A sudden change
  therefore needs about one second until two thirds of it show, and a short dip hardly shows at all.
- The smoothing starts at the first reading, not at 0. The board sends the value every 21 readings, that is every 1.05 s
  ([all steps](../rebuild/control-board-firmware-devices.md#battery)).
- The reference differs a little from chip to chip and is not corrected for, so expect a fixed error of up to a few percent (inferred). It has not been compared with a meter.

How this is known: the resistors from the [maker's schematic](../overview/references.md#maker-schematic) sheet 2, the formula from the
[firmware file](../overview/references.md#maker-control-board-firmware) (address 0x0800EFE8).

</details>

How this is known: measured. A program that listened to the topic received 11261 on 2026-12-28 with the robot on its battery, and the servos confirm the unit: when the control board
reported 11031, they reported 11.0 to 11.2 V. The 3410 is in the [reading of 2026-12-29](../evidence/2026-12-29-computer-and-container/ros-graph.json); its cause is inferred. The place of the
measurement is from the [maker's schematic](../overview/references.md#maker-schematic) sheet 2.

## Run the computer without the battery

For work on the software you do not need the battery: the computer can run from a wall supply of its own, and the servos then have no usable supply. The examined computer ran this way
on 2026-12-29, with the maker's programs running. Which supply and which socket were used is not recorded, so the following is from documents.

- **Use a 5 V supply.** The computer's module takes 4.75 to 5.25 V and may be damaged above 5.5 V. On NVIDIA's own carrier board the round socket takes a supply of 5 V
  and 4 A with a plug of 5.5 x 2.1 mm, plus in the middle. This robot's carrier board is probably another one, so check its socket before you buy.
- **Measure before you plug in.** Which contact of this robot's socket is plus is not known, and a wrong polarity can destroy the computer. With everything unplugged, find the contact that has 0 ohm to the metal shell of a USB socket: that
  one is ground. Then switch the supply on alone and prove with the meter that its plug gives 4.75 to 5.25 V, plus on the other contact.
- **Unplug the control board's supply cable first,** because nothing may feed power into its other end, the socket [`5V5A-OUT`](#the-computers-supply-can-rise-above-5-v).
- **Do not use a 19 V adapter.** The maker's staff advises one for the computer of the Jetson Orin NX version; on a Jetson Nano it is far too much. For the whole robot the same answer names the battery as the only supply.

The data cable now keeps the control board alive, whatever its switch says ([what that means](#what-the-data-cable-keeps-alive)).

How this is known: the run was seen on the examined robot ([reading](../evidence/2026-12-29-computer-and-container/README.md)); the limits of the module from its
[data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) page 34; plug and supply from NVIDIA's [user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3;
the adapter from [forum topic 348](../overview/references.md#maker-forum-topic-348).

## Care of the battery

Between two uses the battery needs some care of its own. These are the maker's rules for it; what can injure you or destroy a part is on [hazards](../overview/hazards.md):

- Use only the charger of the kit, and never join the battery to a wall outlet or short its contacts.
- Do not hit, drop, open, change or solder the battery or the charger.
- Before a long storage charge the battery fully, unplug all cables, and keep it cool and dry, away from strong magnets, static electricity, heat and liquids.

Two things go beyond the maker's rules and are general practice for lithium packs. For storage of more than a few days, about 3.8 V for each cell (11.4 V for the pack) is easier on the cells than a full charge, and a full pack
holds the most energy if it is ever damaged. And a spent or damaged pack goes to a battery collection point; the manual states no rule for disposal. What to do with a pack that is swollen, smells or gets hot is under
[charge](#charge).

How this is known: [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.1.1, except the two points named as general practice.

## Battery and charger

If you buy a spare or work out a run time, you need the figures of the pack, and here the maker's sources disagree. Shop page and staff state 6000 mAh. The pack that is put into a robot in the maker's wiring
video is labeled 3500 mAh. So two packs seem to exist, and which one the examined robot has is not known. **Read the label of yours first.** The table gives what the maker states for the pack of 6000 mAh and for the charger.

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,unit,conditions where=group:battery,known_by:maker-document -->
| Item | Maker states | Unit | Conditions |
|---|---|---|---|
| Nominal voltage of the battery pack | 11.1 | V | any |
| Voltage of the full battery pack | 12.6 | V | Fully charged. |
| Capacity of the battery pack | 6000 | mAh | any |
| Largest discharge current of the battery pack | 10 | A | any |
| Charging current of the battery pack, rated and largest | 1000 rated, 2500 largest | mA | any |
| Run time on one charge | 60 | min | The maker does not say what the robot does meanwhile. |
| Output of the charger | 12.6 V, 2 A | none | any |
| Time to charge the battery | about 2 to 3 | h | From 10 V to about 12.3 V, robot switched off. |

- **Capacity of the battery pack:** Another source says: The label of the pack in the maker's wiring video of March 2026 (2:38 to 2:44) says 3500 mAh and 5C. 5C of 3500 mAh is 17.5 A.
- **Largest discharge current of the battery pack:** The same answer, and the product page, also give a discharge rate of 3C, which for 6000 mAh is 18 A. The two do not agree; plan with the lower one.
- **Output of the charger:** Its round plug is 5.5 mm outside and 2.5 mm inside.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

For any plan, count on 10 A at most, and on less than 60 minutes if your pack is the smaller one. On the examined robot only the voltage was observed: 10.8 to 11.8 V in three recordings with standing and walking ([readings](#measured-voltages-and-currents)).

The pack in the maker's video has a second lead that ends in a round socket, most likely for charging outside the robot. The robot does not use it. Treat it as live, because by its place it is joined to the cells at all times, and cap it, so that nothing
metal can bridge it in the closed bay.

Size and place of the pack are on [mechanical](mechanical.md#size-and-mounting-of-boards-and-parts); its plug, its two leads and the way they run are on
[wiring harness](../rebuild/wiring-harness.md#battery-and-its-lead). The thickness of the leads is not known.

How this is known: Hiwonder's documents, each named in the [full tables](#battery-charger-and-voltage-limits); the use of the second lead is inferred from its shape.

## Power tree

From the pack, the supply goes to the control board and branches there. Each branch is a rail: all points that are joined to one supply voltage. The table lists the six rails of the control board in the order in which the current
reaches them. Use it to find what goes dark when one of them fails; "Feeds" names sockets and further rails.

<!-- BEGIN GENERATED table file=data/hardware/rails.yaml columns=name,nominal_mv,source_part,feeds,switched where=known_by:maker-schematic -->
| Rail | Nominal (mV) | Made by part | Feeds | Off with the switch |
|---|---|---|---|---|
| battery input | 11100 (Hiwonder's document) | the battery | J8; DC-IN; VIN | no |
| VIN | 11100 (Hiwonder's document) | the battery through the power switch S1 | P1 to P10; 5V5A; 5V | yes |
| 5V5A | 5000 (Hiwonder's document) | U6, SY8370-CU | 5V5A-OUT; light PWR1 | yes |
| 5V | 5000 | U7, RT8289GSP; or the computer's USB port through the diode D3 | USB-1; P01; P02; 3V3; buzzer | no |
| 3V3 | 3300 | U11, RT9013-33GB | J1; VDDA | no |
| VDDA | 3300 | 3V3 through the filter coil L1 | does not apply | no |

- **battery input:** The drawing gives this supply no name. A full battery and the charger are at about 12.6 V. The charger jack is joined to it directly, so it is live at all times.
- **VIN:** The supply of all servos. It follows the battery. With only the data cable plugged in, it is not at zero: the control board reported 3.41 V on 2026-12-29. Pull the data cable as well before you work on the servo wiring.
- **5V5A:** The supply of the computer; also named VBUS in the drawing, because the link PP1 joins the two. The resistors R52 (100 kohm) and R53 (13 kohm) with the converter's reference of 0.6 V give about 5.2 V. No program can switch it.
- **5V:** The board's own 5 V, not the supply of the computer. The resistors R31 (10 kohm) and R28 (3.16 kohm) with the converter's reference of 1.222 V give about 5.1 V. It goes off with the switch only if the data cable is pulled too.
- **3V3:** Supply of the microcontroller, the motion sensor, the servo bus chip and the lights. It goes off with the switch only if the data cable is pulled too.
- **VDDA:** Filtered supply of the analog part of the microcontroller, which measures the battery voltage.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The line that matters most is `5V`. It hangs on two sources, so it is the one that surprises you with the switch off. The computer's `5V5A` is a rail of its own with one source only, so it goes dark whenever `U6` stops. No program can switch any of these supplies, because neither the microcontroller
nor the computer has a line to a switch or a converter.

Where to put a meter, and what limits each rail, is under [reference](#supplies-of-the-control-board), as are the [supplies inside the computer](#supplies-inside-the-computer). Every coil, capacitor and resistor around
the converters, with its value and its two nets, is on [control board: nets and parts](../rebuild/control-board-nets-and-parts.md#supply-for-the-computer).

How this is known: Hiwonder's schematic, sheets 1 and 2. Documents of the converters: [U6](../overview/references.md#silergy-sy8370-product-page),
[U7](../overview/references.md#richtek-rt8289-data-sheet), [U11](../overview/references.md#richtek-rt9013-data-sheet).

### What is live when

Those two sources decide what the power switch really turns off. Before you touch a contact, find your case in this table. Only the middle column is close to safe, and even there the battery's own contacts stay live until you pull its plug.
The last column needs a computer with a supply of its own, because the switch also cuts the supply that the control board gives it.

| | Switch on | Switch off, data cable pulled | Switch off, data cable to a running computer |
|---|---|---|---|
| Battery terminal and charger jack | battery voltage | battery voltage | battery voltage |
| Servo sockets | battery voltage | nothing | a small voltage, see below |
| Socket `5V5A-OUT` for the computer | 5 V | nothing | nothing |
| The board's 5 V and 3.3 V: microcontroller, lights, `USB-1`, I2C headers | on | nothing | on |

How this is known: inferred from the [maker's schematic](../overview/references.md#maker-schematic); not measured.

### What the data cable keeps alive

The last column of that table is the trap. The supply pin of the socket `UART` feeds the board's own 5 V through the diode `D3`. With the power switch off, or without a battery, the board therefore runs as long as the data cable leads to a running computer.

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live -->
- HAZARD: **With the switch off, the USB cable still powers the control board.** Do not work on the wiring of the servos or the control board with the USB cable to the computer plugged in, even with the power switch off. By the schematic the cable supplies the board's 5 V and 3.3 V parts. With the battery not feeding it, the board still reported 3.41 V on the net of the servo sockets. Switch off, unplug the battery and pull the USB cable between computer and control board. (Known by: inferred.)
<!-- END GENERATED -->

The servo sockets are not dead then, most likely because the converter `U7` lets current through backward, from its output to its input, and the input is the
supply of the servo sockets. The battery reading hangs on the same wire and showed 3.41 V. That is below the lowest voltage stored in the servos, 4.5 V, so they should not move (inferred).

Use this state for reading the board, not for days. The cable feeds `U7` from its output side, while its data sheet allows its switching pin to be at most 0.3 V above its input, so that limit may be exceeded (inferred).
Do not count on the motion sensor either: in this state it sent nothing (see [IMU](imu.md)).

How this is known: the diode from the [maker's schematic](../overview/references.md#maker-schematic) sheet 1. The 3.41 V and the silent sensor were measured on 2026-12-29. The way back through `U7` is inferred; the 0.3 V from its
[data sheet](../overview/references.md#richtek-rt8289-data-sheet) page 3.

### The computer's supply can rise above 5 V

The other cable to the computer, the one that feeds it, has a socket with two traps. Its socket, `5V5A-OUT`, is easily mistaken for the data socket `UART` beside it
([how to tell them apart](wiring.md#do-not-mix-up-the-two-usb-c-sockets)). And to another device it may give more than 5 V:

<!-- BEGIN GENERATED hazards id=computer-supply-socket -->
- HAZARD: **The 5 V socket for the computer may give more than 5 V to other devices.** Do not plug a phone, a power bank, a laptop or a USB-C test plug into the socket 5V5A-OUT, and do not feed power into it. By the schematic the socket's chip is one that can agree on higher voltages with a USB-C device, and it is connected to the converter it would need to raise. The socket is joined directly to the supply of the computer, and is live whenever the robot is on. It lies beside the data socket (marked UART) and looks the same. Use it only for the supply cable that came with the robot, and read the print before you plug. (Known by: inferred.)
<!-- END GENERATED -->

Behind the socket sits a USB-C controller, `U4`, that can offer 3 to 20 V to a device that asks for it. In the schematic it can act on the converter `U6` through a resistor, `R56`, that is drawn without a
value. The transistor that would cut the socket off is marked as left out and bridged. So a device that asks for 9 V could get about 9.2 V (5.2 V + 40 microampere x 100 kiloohm), and the computer
hangs on the same supply (inferred). Whether `R56` is fitted, and what this chip offers, is not known.

How this is known: [maker's schematic](../overview/references.md#maker-schematic), sheets 1 and 2; the offers of `U4` from the [IP2723T data sheet](../overview/references.md#injoinic-ip2723t-data-sheet), the 40 microampere from its page 11.

### If the computer goes dark while the servos still hold

The same converter can also do the opposite and give nothing at all. `U6` switches itself off after a short circuit, too high a voltage or overheating, and it stays off. The servos do not notice, because
their supply does not pass it. To bring the computer's supply back (not tried on the robot):

1. Support the body and the arm, because the robot drops when the power goes.
2. Turn the power switch off. If the supply cable or its plugs are hot, damaged or loose, leave it off and find the fault first, because a short circuit may be what stopped the converter.
3. Pull the data cable too. With it plugged in about 3.4 V stay on the converter's input, which may keep the shut-off in force (inferred).
4. Switch on again with your hands clear of the joints.

The computer needs the data cable again before it can command the servos.

How this is known: the shut-off is from the [manufacturer's page](../overview/references.md#silergy-sy8370-product-page) of `U6`, section "Features". The way to end it is inferred from the schematic and the reading of 2026-12-29.

### What is protected, and what is not

The computer's converter guards itself in this way, but the path from the battery to the servos has no converter. By the schematic it has no fuse either, so there the care must be yours.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected -->
- HAZARD: **The schematic shows no fuse and no polarity protection on the battery side.** Do not connect the battery the wrong way round, do not plug anything but the 12.6 V charger of the kit into the charger jack, and keep metal out of the jack and the servo sockets. In the schematic the charger jack is joined straight to the battery input, ahead of the power switch, so it is live even with the switch off. It shows no fuse and no diode between the battery and these connectors; the board's only fuse is in the 3.3 V supply. A short or a reversed battery can destroy the board or start a fire. Leave the battery's own plug as delivered. If you ever connect the leads to the board's terminal yourself, find plus with a meter first. By the schematic pin 1 of the terminal is plus and pin 2 ground; in the maker's photograph the board prints a plus sign beside the screw next to the charger jack. Unplug the battery before you work on the wiring; the power switch does not cut the battery input and the charger jack off. To recover: If something gets hot or smells, unplug the charger, switch off with the body supported, and unplug the battery. Its plug is behind the cover on the underside, held by two screws, so keep the screwdriver at hand when you work on this. Read from the schematic; the board was not opened or measured. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage -->
- HAZARD: **The servo sockets carry battery voltage.** Do not connect a Jetson Nano, a hobby servo or any other part made for 5 V to a servo socket of the control board. By the schematic the middle pin of each servo socket is the switched battery voltage. The maker's manual uses one of these sockets to supply a Jetson Orin computer, so a wiring picture for that robot must not be followed on one with a Jetson Nano. Supply the Jetson Nano from the USB-C socket marked 5V5A-OUT. (Known by: Hiwonder's schematic.)
<!-- END GENERATED -->

The table shows what stands between a mistake and its damage at each place:

| Place | Protection |
|---|---|
| Battery terminal, charger jack, supply of the servo sockets | none: a short circuit is limited only by the battery, the wires and the switch |
| Servo sockets, signal | 100 ohm and clamping diodes; enough for spikes, not for a lasting battery voltage (inferred) |
| Socket `5V5A-OUT` | the current limit of `U6`, a converter made for 11 A; far above the 5 A in the socket's name |
| Socket `USB-1` and the I2C headers | none of their own |
| 3.3 V | the self-resetting fuse `F1`, which holds 0.5 A and trips at 1 A, and the regulator's own limit |

The first row is the one to remember, because it holds the servo sockets, which you touch when you change a servo. Whether the battery pack holds a protection circuit is not known.

How this is known: [maker's schematic](../overview/references.md#maker-schematic); the 11 A from the [manufacturer's page](../overview/references.md#silergy-sy8370-product-page), the fuse from its
[data sheet](../overview/references.md#bhfuse-bsmd0603-data-sheet) page 2.

## Measured voltages and currents

All of the above is design. What a real battery does under this robot was read on 2026-12-28 in three walks, one after the other. All rows are readings of `VIN`, the supply of the servos; compare "walking" with "standing" to see the effect of the load.

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,state,voltage_mv,voltage_low_mv -->
| Reading | State | Voltage (mV) | Lowest voltage (mV) |
|---|---|---|---|
| Supply of the servos with only the data cable plugged in | computer-only | 3410 | does not apply |
| Battery voltage in walk 1 | walking | 11510 | 11451 |
| Battery voltage in walk 2 | walking | 11160 | 11103 |
| Battery voltage in walk 3 | walking | 10876 | 10818 |
| Battery voltage standing, after walk 2 | standing | 11295 | 11294 |
| Battery voltage standing, after walk 3 | standing | 11036 | 11031 |
| Voltage at the servos, standing, after walk 3 | standing | 11069 | 11000 |

- **Supply of the servos with only the data cable plugged in:** Not the battery's voltage. By the schematic, a current can flow backwards from the board's 5 V through the converter U7; that this is the cause has not been shown.
- **Battery voltage in walk 1, Battery voltage in walk 2, Battery voltage in walk 3:** The control board smooths its reading over about a second, so short dips do not show. The typical voltage is the median of about 56 values. Over the whole recordings, with the turn and the way back, the lowest values were 11391 mV (walk 1), 11040 mV (walk 2) and 10753 mV (walk 3).
- **Voltage at the servos, standing, after walk 3:** The typical voltage is the mean of the 24 servos, which gave 11000 mV to 11178 mV.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Allow about 0.4 V for the dip under load.** In each of three recordings of about two and a half minutes, with walking and turning on the
spot, the lowest value lay 0.39 to 0.44 V below the one at the start; part of it came back in standing. So a robot that shows little more than 10 V before a walk can be below the limit
during it. The first row is another case, the board on its data cable alone.

How this is known: measured by the control board, and in the last row by the servos; not compared with a meter. No current has been measured. How each reading was taken is under [reference](#how-each-reading-was-taken).

## Budget

The voltage was measured, the current was not. So how much of the supply is left for a part that you add? The sum of what the parts draw is not known, because no current has been measured. Only the limits are. The battery's comes first, because everything draws on it:

| Supply | Limit |
|---|---|
| Battery | 10 A of discharge, says the maker's staff |
| Power switch `S1` | not known, and possibly low; see [control board](control-board.md#known-limits) |
| The computer's 5 V | 11 A for the converter; the cable and plug are not rated here |
| The board's own 5 V | 5 A for the converter |
| 3.3 V | 0.5 A for the regulator, less when it gets warm |

The servos alone could pass the first limit. The maker's guide to building a supply for its servos allows 1 A for each servo, and says that a blocked one draws up to 3 A. For 24 servos that would be more than the battery's 10 A.

An added part can take the board's own 5 V at `USB-1` and at pin 1 of the I2C headers. Mind that a short circuit there also stops the microcontroller, because it lives on the same 5 V. The
computer's side is on [expansion board](expansion-board.md#power).

How this is known: battery from [forum topic 348](../overview/references.md#maker-forum-topic-348); the converters from the [manufacturer's page](../overview/references.md#silergy-sy8370-product-page) of `U6` and the data sheets of
[`U7`](../overview/references.md#richtek-rt8289-data-sheet) page 1 and [`U11`](../overview/references.md#richtek-rt9013-data-sheet) page 1; the servos from the
[driving circuit guide](../overview/references.md#maker-servo-driving-circuit-guide) page 7.

## Limits and known problems

The worst limits are those told above: no fuse on the battery side, and nothing that stops the robot when the battery runs low. One error in the maker's code can also mislead you when you read the voltage.

<!-- BEGIN GENERATED problems page=hardware/power.md -->
### A comment in the maker's library gives the battery value a wrong unit

- **Affects:** `/ros_robot_controller/battery`
- **What you see:** The comment says mAh, a unit of charge. The value is the voltage in millivolts.
- **What to do:** Read it as millivolts; 11031 means 11.031 V.
- **Known by:** measured
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery (the comment); pending: reading of 2026-12-28, control-board.json, battery_mv beside the voltages that the servos report
<!-- END GENERATED -->

## Reference

Everything below is for looking up: the points for a meter first, then the complete tables behind the sections above.

### Supplies of the control board

This table says where to put a meter for each rail, and how much the rail can give. Before you measure, rest the robot on a stand. The battery terminal and the servo sockets carry battery voltage without a fuse, so a
probe that slips and joins two contacts makes a short circuit. Use insulated probes, clip the ground lead on first, and follow layer 11 of the
[teardown plan](../teardown/refitting-and-first-power-on.md#layer-11-powered-measurements-body-open).

<!-- BEGIN GENERATED table file=data/hardware/rails.yaml columns=name,measure_at,current_limit_ma where=known_by:maker-schematic notes=no -->
| Rail | Measure at | Current limit (mA) |
|---|---|---|
| battery input | the screw of J8 marked +; ground lead on J8 pin 2 | unknown (photograph it during the teardown) |
| VIN | middle contact of a servo socket; ground lead on J8 pin 2 | unknown (photograph it during the teardown) |
| 5V5A | the plus end of the capacitor C1; ground lead on J8 pin 2 | 11000 (part maker's document) |
| 5V | the contact marked 5V of P01 or P02; ground lead on J8 pin 2 | 5000 (part maker's document) |
| 3V3 | hole 1 of J1; ground lead on J8 pin 2 | 500 (part maker's document) |
| VDDA | unknown (photograph it during the teardown) | does not apply |
<!-- END GENERATED -->

<details>
<summary>What limits and protects each of the 6 supplies of the control board</summary>

<!-- BEGIN GENERATED table file=data/hardware/rails.yaml columns=name,fed_from,limit_set_by,protection,known_by where=known_by:maker-schematic notes=no -->
| Rail | Fed from | Limit set by | Protection | Known by |
|---|---|---|---|---|
| battery input | does not apply | unknown (photograph it during the teardown) | none found on the board: no fuse and nothing against reversed polarity | Hiwonder's schematic |
| VIN | battery input | the switch S1 | none found: no fuse, only capacitors | Hiwonder's schematic |
| 5V5A | VIN | the converter U6, by its manufacturer's page; the name 5V5A suggests that the maker plans with 5 A | U6 limits the current; after a short circuit it switches itself off and stays off. To bring it back, support the body and the arm, turn the power switch off, pull the data cable, then switch on again (inferred) | Hiwonder's schematic |
| 5V | VIN | the converter U7, on battery power only; with only the data cable plugged in, the computer's USB port and the diode D3 allow far less | U7 limits the current and stops when too hot; the sockets have no fuse of their own (part maker's document) | Hiwonder's schematic |
| 3V3 | 5V | the regulator U11 | F1 (a fuse that resets itself) and D8 (clamps spikes) | Hiwonder's schematic |
| VDDA | 3V3 | does not apply | does not apply | Hiwonder's schematic |
<!-- END GENERATED -->

</details>

### Supplies inside the computer

The computer makes its own lower voltages from the 5 V it is given. The names are those that its system uses, so you need them only to understand what it reports about its supplies. All voltages are what the
system reported on 2026-12-29, not taken with a meter.

<details>
<summary>The 26 supplies that the computer's system names</summary>

<!-- BEGIN GENERATED table file=data/hardware/rails.yaml columns=name,board,nominal_mv,source_part,fed_from,feeds where=known_by:measured -->
| Rail | Board | Nominal (mV) | Made by part | Fed from | Feeds |
|---|---|---|---|---|---|
| vdd-ac-bat | unknown (measure it during the teardown) | 5000 | the supply plugged into the computer; in normal use the 5 V output of the control board (Hiwonder's document) | 5V5A (Hiwonder's document) | not recorded |
| vdd-5v0-sys | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | not recorded | vdd-5v0-hdmi; vdd-fan; vdd-usb-vbus; vdd-3v3-sys |
| vdd-5v0-hdmi | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | vdd-5v0-sys | not recorded |
| vdd-1v8-sys | unknown (measure it during the teardown) | 1800 | unknown (photograph it during the teardown) | vdd-3v3-sys | not recorded |
| vdd-fan | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | vdd-5v0-sys | not recorded |
| vdd-usb-vbus | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | vdd-5v0-sys | not recorded |
| vdd-usb-vbus2 | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | not recorded | not recorded |
| vdd-core | computer-module | 1075 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-ddr-1v1 | computer-module | 1150 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-pre-reg-1v35 | computer-module | 1350 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-1v8 | computer-module | 1800 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| avdd-sys-1v2 | computer-module | 1200 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-pex-1v0 | computer-module | 1050 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vddio-sdmmc-ap | computer-module | 3300 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| max77620-ldo3 | computer-module | 3100 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-rtc | computer-module | 1000 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| max77620-ldo5 | computer-module | 3100 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vddio-sdmmc3-ap | computer-module | 1800 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| avdd-1v05-pll | computer-module | 1050 | MAX77620, the module's power management chip (inferred) | not recorded | avdd-io-edp-1v05 |
| avdd-io-hdmi-dp | computer-module | 1050 | MAX77620, the module's power management chip (inferred) | not recorded | not recorded |
| vdd-3v3-sys | unknown (measure it during the teardown) | 3300 | unknown (photograph it during the teardown) | vdd-5v0-sys | vdd-1v8-sys; vdd-3v3-sd |
| vdd-3v3-sd | unknown (measure it during the teardown) | 3300 | unknown (photograph it during the teardown) | vdd-3v3-sys | not recorded |
| avdd-io-edp-1v05 | unknown (measure it during the teardown) | 1050 | unknown (photograph it during the teardown) | avdd-1v05-pll | not recorded |
| vdd-usb-hub-en | unknown (measure it during the teardown) | 5000 | unknown (photograph it during the teardown) | not recorded | not recorded |
| vdd-cpu | computer-module | 1168 | unknown (photograph it during the teardown) | not recorded | not recorded |
| vdd-gpu | computer-module | 1068 | unknown (photograph it during the teardown) | not recorded | not recorded |

- **vdd-ac-bat:** The names of the computer's rails are those the system uses. Their voltages are what the system reports; none was taken with a meter.
- **vdd-fan:** Supply of a cooling fan. Whether the examined robot has one has not been seen; the system measured a speed of 0.
- **vdd-usb-vbus2:** Supply of USB devices, by its name. The system names vdd-3v3-sys as its supply. A higher voltage cannot come from a lower one without a converter, so this is probably only the order of switching.
- **vdd-core:** Set by the system between 600 mV and 1162 mV as the load demands; 1075 mV is the system's nominal value. It was 900 mV at the reading.
- **vdd-ddr-1v1:** Supply of the working memory, by its name.
- **vddio-sdmmc-ap:** Can be set from 1800 mV to 3300 mV. Switched off at the reading.
- **vdd-rtc:** Can be set from 850 mV to 1100 mV; 1000 mV was read.
- **vddio-sdmmc3-ap:** Supply of the memory card's signals. Can be set from 1800 mV to 3300 mV; 1800 mV is the value for the fast mode in which the card runs.
- **vdd-3v3-sd:** Supply of a memory card, by its name. The system lists it as switched off although it was running from the card, so this carrier board seems to feed the card in another way.
- **avdd-io-edp-1v05:** Switched off at the reading.
- **vdd-usb-hub-en:** Switches the USB hub on, by its name. The system names vdd-1v8-sys as its supply. A higher voltage cannot come from a lower one without a converter, so this is probably only the order of switching.
- **vdd-cpu:** Supply of the processor cores, set by the system between 708 mV and 1322 mV as the load demands; 1168 mV is the system's nominal value.
- **vdd-gpu:** Supply of the graphics processor, set by the system between 708 mV and 1323 mV as the load demands; 1068 mV is the system's nominal value.
<!-- END GENERATED -->

</details>

### Battery, charger and voltage limits

These are the complete records behind the sections on the battery, with what was measured and how each figure is known.

<details>
<summary>Battery pack and charger: maker, model, documents and all 9 figures</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,references,origin,known_by where=page:hardware/power.md -->
| Name | Made by | Model | Documents | Origin | Known by |
|---|---|---|---|---|---|
| Battery pack | unknown (photograph it during the teardown) | 11.1 V, 6000 mAh (Hiwonder's document) | [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([entry](../overview/references.md#maker-forum-topic-348)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)) | unknown | unknown |
| Battery charger | unknown (photograph it during the teardown) | 12.6 V, 2 A, round plug 5.5 x 2.5 mm (Hiwonder's document) | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)) | unknown | Hiwonder's document |

- **Battery pack:** Another source says: The pack that is put into a robot in the maker's wiring video is labeled 11.1 V, 3500 mAh, 5C, so two packs seem to exist. Which one the examined robot has is not known; read the label before you buy a spare or work out a run time.
- **Battery charger:** By the maker's schematic nothing but wire lies between the jack and the battery, so use no other supply.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Their 9 figures, stated and measured:

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,measured,unit,conditions,known_by where=group:battery -->
| Item | Maker states | Measured | Unit | Conditions | Known by |
|---|---|---|---|---|---|
| Nominal voltage of the battery pack | 11.1 | does not apply | V | any | Hiwonder's document |
| Voltage of the full battery pack | 12.6 | unknown (read it from the robot while it is switched on) | V | Fully charged. | Hiwonder's document |
| Capacity of the battery pack | 6000 | unknown (read it from the robot while it is switched on) | mAh | any | Hiwonder's document |
| Largest discharge current of the battery pack | 10 | does not apply | A | any | Hiwonder's document |
| Charging current of the battery pack, rated and largest | 1000 rated, 2500 largest | does not apply | mA | any | Hiwonder's document |
| Run time on one charge | 60 | unknown (read it from the robot while it is switched on) | min | The maker does not say what the robot does meanwhile. | Hiwonder's document |
| Battery voltage during the recorded walks | none stated | 10.8 to 11.8 | V | Three recordings of about 2.5 minutes each on 2026-12-28 within 35 minutes; standing and walking. | measured |
| Output of the charger | 12.6 V, 2 A | does not apply | none | any | Hiwonder's document |
| Time to charge the battery | about 2 to 3 | unknown (read it from the robot while it is switched on) | h | From 10 V to about 12.3 V, robot switched off. | Hiwonder's document |

- **Capacity of the battery pack:** Another source says: The label of the pack in the maker's wiring video of March 2026 (2:38 to 2:44) says 3500 mAh and 5C. 5C of 3500 mAh is 17.5 A.
- **Largest discharge current of the battery pack:** The same answer, and the product page, also give a discharge rate of 3C, which for 6000 mAh is 18 A. The two do not agree; plan with the lower one.
- **Battery voltage during the recorded walks:** While walking the reading was about 0.1 V lower than a few seconds later at rest.
- **Output of the charger:** Its round plug is 5.5 mm outside and 2.5 mm inside.
<!-- END GENERATED -->

</details>

<details>
<summary>The 4 voltage limits, stated and measured</summary>

<!-- BEGIN GENERATED table file=data/hardware/specifications.yaml columns=item,nominal,measured,unit,conditions,known_by where=group:power-threshold -->
| Item | Maker states | Measured | Unit | Conditions | Known by |
|---|---|---|---|---|---|
| Battery voltage at which to stop and charge | 10 | does not apply | V | Below this, or when the buzzer beeps again and again. | Hiwonder's document |
| Battery voltage at which the buzzer gives its low-battery alarm | 9.6 (Hiwonder's firmware file) | unknown (read it from the robot while it is switched on) | V | Below 9.6 V and above 4.9 V for about 10 s without a break; then five beeps, again about every 10 s. | Hiwonder's firmware file |
| Supply voltage of the control board | 9 to 12 | does not apply | V | any | Hiwonder's document |
| Supply voltage outside which the servos switch their motors off | does not apply | 4.5 to 14.0 | V | The limits stored in all 24 servos. | measured |

- **Battery voltage at which the buzzer gives its low-battery alarm:** The alarm only sounds; nothing is switched off. It comes later than the 10 V at which the maker's manual says to stop. Read from the published firmware file; the alarm was not heard on the examined robot. The examined board probably runs another version than the published file (inferred).
- **Supply voltage of the control board:** A full battery and the charger are at 12.6 V, above the range in this sentence of the manual, so the upper figure is not exact.
- **Supply voltage outside which the servos switch their motors off:** That a servo switches its motor off outside its limits is the maker's statement in its servo bus protocol; it was not tried. The lower limit is far below what a pack of this voltage may be drained to, so the servos do not protect the battery.
<!-- END GENERATED -->

</details>

<details>
<summary>Plugs of the pack and the charger, and the charger's light</summary>

The two plugs of the pack:

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,family,pitch_mm,pin_count,pin_1_mark,known_by where=board:battery -->
| Designator | Purpose | Family | Pitch (mm) | Pins | Where pin 1 is | Known by |
|---|---|---|---|---|---|---|
| plug between the battery and the robot | Joins the battery to the robot's wiring. | unknown (photograph it during the teardown) | not recorded | 2 (Hiwonder's document) | no mark seen; the plus wire is red and the ground wire black on both halves (Hiwonder's document) | Hiwonder's document |
| round socket on the second lead of the pack | Lets a charger be joined to the pack outside the robot (inferred from its shape). The robot does not use it. | unknown (photograph it during the teardown) | not recorded | 2 | unknown (measure it during the teardown) | inferred |

- **plug between the battery and the robot:** Apart for transport; by the manual it must be joined before the first charge, after taking off the cover held by two screws.
- **round socket on the second lead of the pack:** HAZARD: Treat it as live. By its place on the pack it is joined to the cells at all times. Cap it, so that nothing metal can bridge it in the closed bay. Reasoning: Seen on the pack in the maker's wiring video; whether the pack of the examined robot has it is not known.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The plug of the charger, whose size the manual gives in [chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.1.2:

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,family,pitch_mm,pin_count,pin_1_mark,known_by where=board:charger -->
| Designator | Purpose | Family | Pitch (mm) | Pins | Where pin 1 is | Known by |
|---|---|---|---|---|---|---|
| round plug of the charger | Charges the battery through the charger jack of the control board. | round plug, 5.5 mm outer and 2.5 mm inner diameter | not recorded | 2 | not recorded | Hiwonder's document |

- **round plug of the charger:** By the control board's schematic the center contact is plus.
<!-- END GENERATED -->

The light on the charger:

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,kind,color,what_it_does,origin,known_by where=board:charger -->
| Name | Kind | Color | What it does | Origin | Known by |
|---|---|---|---|---|---|
| Light of the charger | light | red or green | Red while charging, green when the battery is full. | unknown | Hiwonder's document |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### How each reading was taken

To repeat a reading of the [measured voltages](#measured-voltages-and-currents), you need the state of the robot and the instrument.

<details>
<summary>The 7 readings: place, instrument, conditions, evidence, ripple and current</summary>

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,measured_at,instrument,conditions,evidence notes=no -->
| Reading | Measured at | Instrument | Conditions | Evidence |
|---|---|---|---|---|
| Supply of the servos with only the data cable plugged in | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | Computer on a wall supply, control board supplied only through its data cable, the maker's programs running; one value. | [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /ros_robot_controller/battery, first_message |
| Battery voltage in walk 1 | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | Walking straight ahead on an indoor floor: tripod gait, 49 steps of 1.0 s, stride 40 mm, step height 15 mm, 58.7 s in all; the maker's programs running and the sensors being recorded. 11672 mV just before the first step. | pending: reading of 2026-12-28, runs/walk-1, topic /ros_robot_controller/battery between the events walk_out_begin and walk_out_end |
| Battery voltage in walk 2 | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | Walking straight ahead on an indoor floor: tripod gait, 49 steps of 1.0 s, stride 40 mm, step height 15 mm, 59.7 s in all; the maker's programs running and the sensors being recorded. 11476 mV just before the first step. | pending: reading of 2026-12-28, runs/walk-2, topic /ros_robot_controller/battery between the events walk_out_begin and walk_out_end |
| Battery voltage in walk 3 | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | Walking straight ahead on an indoor floor: tripod gait, 49 steps of 1.0 s, stride 40 mm, step height 15 mm, 59.6 s in all; the maker's programs running and the sensors being recorded. 11130 mV just before the first step. | pending: reading of 2026-12-28, runs/walk-3, topic /ros_robot_controller/battery between the events walk_out_begin and walk_out_end |
| Battery voltage standing, after walk 2 | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | All 24 servos holding and the robot still, about two minutes after the way back of the second walk; four values in three seconds, read from the serial line with the maker's programs stopped. | pending: reading of 2026-12-28, control-board-after-walk-2.json, battery_mv |
| Battery voltage standing, after walk 3 | reported by the control board, which measures VIN with the converter of its microcontroller | the control board's own measurement, not compared with a meter | All 24 servos holding and the robot still, about a minute after the way back of the third walk; three values in three seconds, read from the serial line with the maker's programs stopped. | pending: reading of 2026-12-28, control-board.json, battery_mv |
| Voltage at the servos, standing, after walk 3 | reported by the 24 servos, each at its own socket | the servos' own measurements, not compared with a meter | The same moment as the reading of the control board after the third walk. | pending: reading of 2026-12-28, control-board.json, bus_servos, voltage_mv |
<!-- END GENERATED -->

Ripple and current have not been measured yet:

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,rail,ripple_mv,current_ma,current_peak_ma,known_by notes=no -->
| Reading | Rail | Ripple (mV) | Current (mA) | Highest current (mA) | Known by |
|---|---|---|---|---|---|
| Supply of the servos with only the data cable plugged in | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Battery voltage in walk 1 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Battery voltage in walk 2 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Battery voltage in walk 3 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Battery voltage standing, after walk 2 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Battery voltage standing, after walk 3 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| Voltage at the servos, standing, after walk 3 | VIN | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
<!-- END GENERATED -->

</details>

**Next:** [Wiring](wiring.md) shows where each of these supplies runs through the robot; go to [operations](../software/operations.md) to stop, start and shut down the robot safely.

## Open questions

Two gaps touch you most. No current has been measured, so nobody can say yet how much an added part may draw or how close the power switch is to its limit. And which battery pack your robot has, and whether it
protects itself, only its label and the maker can tell.

<details>
<summary>Values still unknown in the tables above</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/rails.yaml,data/hardware/power-measurements.yaml -->
**Photograph it during the teardown** (16)

- `data/hardware/rails.yaml` computer-vdd-5v0-sys, computer-vdd-5v0-hdmi, computer-vdd-1v8-sys, computer-vdd-fan, computer-vdd-usb-vbus, computer-vdd-usb-vbus2, computer-vdd-3v3-sys, computer-vdd-3v3-sd, computer-avdd-io-edp-1v05, computer-vdd-usb-hub-en, source part: the system knows the rail but not the part that makes it
- `data/hardware/rails.yaml` computer-vdd-cpu, computer-vdd-gpu, source part: a converter set by a pulse signal of the processor; the chip does not show in software
- `data/hardware/rails.yaml` control-board-battery, current limit ma: the label of the battery
- `data/hardware/rails.yaml` control-board-battery, limit set by: the label of the battery
- `data/hardware/rails.yaml` control-board-vin, current limit ma: the type and rating printed on S1
- `data/hardware/rails.yaml` control-board-vdda, measure at

**Measure it during the teardown** (11)

- `data/hardware/rails.yaml` computer-vdd-ac-bat, computer-vdd-5v0-sys, computer-vdd-5v0-hdmi, computer-vdd-1v8-sys, computer-vdd-fan, computer-vdd-usb-vbus, computer-vdd-usb-vbus2, computer-vdd-3v3-sys, computer-vdd-3v3-sd, computer-avdd-io-edp-1v05, computer-vdd-usb-hub-en, board: on the module or on the carrier board

**Read it from the robot while it is switched on** (21)

- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, ripple mv
- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, current ma
- `data/hardware/power-measurements.yaml` vin-data-cable-only, vin-walk-1, vin-walk-2, vin-walk-3, vin-standing-after-walk-2, vin-standing-after-walk-3, vin-at-servos-standing, current peak ma
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Battery and charger:** photograph the pack's label, its plug, and the charger's label with its polarity mark.
- TODO(teardown-measure): **Battery and charger:** measure the inner and outer size of the charger's plug, check which contact is positive, and compare it with the round supply socket of the computer, with everything unplugged.
- TODO(teardown-photo): **Battery and charger:** show whether the pack has a protection circuit and a separate plug for its single cells, without opening it.
- TODO(teardown-photo): **Battery and charger:** enter every plug of the pack and of the charger, with its pins and where pin 1 is.
- TODO(teardown-measure): **What is protected, and what is not:** look for a fuse or other protection between the battery and the servos, in the pack, the lead and the board.
- TODO(robot-on): **What the data cable keeps alive:** with the switch off and only the data cable plugged in, body and arm supported, look at the lights `PWR1` and `PWR2` and measure from ground to pin 1 of an I2C header, to the middle pin of a servo socket and to pin 1 of `J1`. About 4.3 to 4.8 V, 3.4 V and 3.3 V, with `PWR2` lit and `PWR1` dark, confirm the explanation above; a flickering `PWR1` means that the converter U6 keeps trying to start.
- TODO(robot-on): **The computer's supply can rise above 5 V:** switch off, body and arm supported, both ends of the computer's supply cable unplugged and the data cable pulled; then switch on and put a USB-C tester that only displays offers into the socket, and request nothing. With the computer unplugged this is the one exception to the rule that nothing else goes into this socket. Switch off and take the tester out before the computer's cable goes back in. It settles whether more than 5 V is offered.
- TODO(robot-on): **Measured voltages and currents:** with the robot on a stand and by the rules of [layer 11](../teardown/refitting-and-first-power-on.md#layer-11-powered-measurements-body-open), measure the voltage of every rail with a meter, and its ripple if an oscilloscope is at hand.
- TODO(robot-on): **Measured voltages and currents:** measure the servo voltage at the far end of a leg while the robot stands, through an insulated lead that was fitted with the battery out ([how](../teardown/refitting-and-first-power-on.md#layer-12-closing-and-last-measurements)). Never hold a probe to a robot that walks.
- TODO(robot-on): **Measured voltages and currents:** measure the current from the battery on a support, standing on the floor and walking, with a clamp meter on one battery lead, fitted with the robot off and tied to the body. It gives the real load on battery, switch and plugs.
- TODO(robot-on): **Measured voltages and currents:** measure the voltage at the control board's supply output to the computer, with the computer at rest and at work, and the computer's current at full load.
- TODO(robot-on): **Measured voltages and currents:** read the computer's own power sensor as administrator, idle and with the camera and lidar programs running.
- TODO(robot-on): **Budget:** once the currents above are measured, add them up per state and compare each sum with the limit of its rail.
- TODO(robot-on): **Voltages at which something happens:** hearing the alarm means going below the 10 V at which the maker says to stop, so do this at most once, on a stand, and watch the reported voltage all the time. Note the voltage at which it beeps; at 9.5 V stop, beep or no beep, switch off and charge at once.
- TODO(saved-files): **Voltages at which something happens:** enter how a supply that is too weak shows up in the computer's log.
- TODO(robot-on): **Reading the battery from a program:** compare the reported voltage with a meter at the battery terminal, once nearly full and once nearly empty, and state the difference.
- TODO(robot-on): **Run the computer without the battery:** enter which wall supply and which socket were used, what was unplugged, and where the power switch stood.
- TODO(ask-maker): the battery pack's data sheet, cell type and protection circuit.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery (the comment)
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>19 places cited</summary>

  - sheet 2
  - sheet 1
  - sheets 1 and 2
  - sheet 2, power input
  - sheet 2, J8, DC-IN and S1
  - sheet 2, S1 and VIN
  - sheet 2, U6
  - sheet 1, PP1 and 5V5A-OUT
  - sheet 2, U7
  - sheet 1, D3
  - sheet 2, U11, F1 and D8
  - sheet 1, L1 and VDDA
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, servo sockets (net VIN)
  - sheet 2, U6, R48 and R49

  </details>

- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>9 places cited</summary>

  - sections 1.3.1 and 1.3.2
  - section 1.3.1.1
  - section 1.1.2
  - section 1.3.1
  - section 1.8.1
  - section 1.2.2.4
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.6.1
  - section 1.3.1.2

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x0800F16E
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](../overview/references.md#maker-assembly-videos))
  - video 3, 2:34 to 2:38
  - video 3, 2:34 to 2:40
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): page 7
- [Servo driving circuit guide](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf) ([details](../overview/references.md#maker-servo-driving-circuit-guide)): page 7
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet))
  - page 34
  - table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) ([details](../overview/references.md#silergy-sy8370-product-page))
  - section "Parameters"
  - section "Features"
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([details](../overview/references.md#richtek-rt8289-data-sheet))
  - page 3
  - page 1
- [RT9013 data sheet](https://datasheet.lcsc.com/datasheet/pdf/3e4c0e97f96a4457b99f132edf047652.pdf) ([details](../overview/references.md#richtek-rt9013-data-sheet)): page 1
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet))
- [BSMD0603 data sheet](https://datasheet.lcsc.com/datasheet/pdf/ca67730244617a3b515eb1bfee0f8944.pdf) ([details](../overview/references.md#bhfuse-bsmd0603-data-sheet)): page 2

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
