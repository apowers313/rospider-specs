<!--
title: From parts to a walking robot
description: "The first power-on of a robot made from parts, step by step -- control board, firmware, servo set-up, horns at count 500, assembly, computer, programs, first start on a stand, first steps."
part: rebuild
status: draft
order: 3
group: Start here
-->
# From parts to a walking robot

The first power-on turns a pile of finished parts into a robot that stands up by itself and walks. You bring the control board, the frame, 24 servos and
the computer; the other pages of this part tell how to buy or make them. The order matters more than any single step. Later, a wrong byte, a wrong servo number and a badly mounted joint all look alike: a leg in the wrong place. So each stage proves one part while the others cannot disturb it.

The one thing to remember is **count 500**, the middle of a servo's travel. Every servo must stand there when its horn, the disc that carries the next part, goes on its shaft.
That alone decides whether the legs later stand where the walking program believes they stand.

The stages are put together from the maker's manual, code, schematic and servo documents and from readings of the examined robot. **Nobody has carried them out.** Limits of
current and voltage without another source are this spec's advice, marked "(advice)".

Read first: [what a rebuild takes](rebuild-overview.md), [power](../hardware/power.md) and [servos](../hardware/servos.md).

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows the eleven stages. Two lines of work run side by side, and battery, servos and computer meet only at stage 8.

```mermaid
flowchart TB
  A["1 to 3. Control board<br/>and its firmware"] -->|"can send servo packets"| B["4. Servos: number<br/>and limits"]
  B -->|"each obeys alone"| C["5. Horns at count 500"]
  C -->|"joints know their zero"| D["6. Assembly"]
  E["7. Computer and its<br/>programs, outside the robot"]
  D --> F["8. All joined,<br/>programs off"]
  E --> F
  F -->|"every joint tested singly"| G["9. Motion sensor"]
  G --> H["10. First start,<br/>on a stand"]
  H --> I["11. First steps,<br/>on the floor"]
```

## How the stages build on each other

Follow one leg. Its three servos hang on the servo bus, one shared wire on which every servo hears every command and obeys only its own number, the ID. So each servo must have its ID and its limits before it joins the others (stage 4). It can get them only through a control board that already works (stages 1 to 3).

Next comes the horn. A servo knows only its own angle, so the horn must go on while the servo holds count 500 (stage 5), before the leg is closed. Then the body is filled from the bottom up, because the control board lies under the computer (stage 6).

The computer is prepared outside the robot (stage 7). When everything is joined for the first time, its programs are kept from starting, so that nothing moves but what you move (stage 8). The motion
sensor gets its calibration before the full start, because the program that corrects its readings ends if it finds no calibration file (stage 9). Only then does the robot stand up by itself, first on a stand (stage 10), then on the floor (stage 11).

This has two consequences. Do not go on while a stage fails, because the next one hides the fault; [Check your copy](#check-your-copy) says for each stage when it is done. And do not switch on the automatic start of the programs before stage 10, because it moves all legs and the arm at once.

## What you need

Have these things ready before you begin; only the items for stage 7 can wait.

- All parts of the [bill of materials](bill-of-materials.md). The control board and the frame are made as [their](control-board-circuit.md) [pages](frame-and-legs.md) say, and the [firmware](control-board-firmware-design.md), the control board's own program, is compiled.
- A bench supply for 9 to 12.6 V with an adjustable current limit up to 4 A.
- A multimeter with thin insulated probes, a square, a small spirit level, a steel ruler, hex keys and precision screwdrivers.
- A Linux computer with Python 3, `pyserial` and `stm32flash`. It stands in for the robot's computer in stages 2 to 6.
- A USB serial adapter with 3.3 V signals, for the test of the lidar before stage 6.
- A USB-C charger that can give more than 5 V, for the [proof of the supply cable](wiring-harness-tests.md#prove-before-you-join).
- For stage 7: a 5 V supply of 4 A with the plug of your carrier board, a screen, a keyboard, a network cable, and a PC with Ubuntu 18.04 and a USB cable to [write the built-in memory](computer-system-image.md#what-you-need).
- A stand that carries the body with all feet free, 200 mm high or more, because at count 500 the feet hang 134 mm below the body (by the robot model). A soft support for the arm, and a nonflammable box for the battery. The rules for handling the pack are on the [teardown plan](../teardown/teardown-plan.md#safety-rules) and hold here too.

Stages 1 to 5 use one arrangement on the bench, to which one piece after the other is added:

```mermaid
flowchart LR
  supply["Bench supply"] -->|"from stage 1:<br/>terminal J8"| board["Control board"]
  pc["Linux computer"] <-->|"from stage 2:<br/>data cable, socket UART"| board
  board <-->|"from the end of stage 3:<br/>any servo socket"| servo["One servo"]
```

## 1. Prove the control board alone

Begin with the board, because everything else gets its supply or its orders through it. A short on a new board does little harm at 0.3 A and much at the current of a battery. So nothing is connected but the bench supply.

1. Leave the supply off and set the board's power switch `S1` to on. Measure the resistance to ground at these five points:
   - plus of the battery terminal `J8`;
   - the middle contact of a servo socket;
   - the plus end of the capacitor `C1`, where the computer's 5 V stand;
   - pin 1 of `P02`, the header for the display, which carries the board's own 5 V;
   - hole 1 of `J1`, the row for a debug probe, which carries the 3.3 V.

   If your board has the [added transistors](control-board-circuit.md#what-the-switch-must-carry) `Q101` and `Q102`, they block without a supply. Then `J8` tells nothing about a short behind them, and the servo socket's contact stands for the whole net `VIN`.

   A reading that climbs is a capacitor charging. One that stays near zero is a short: stop and find it. For a board fresh from the soldering bench do the longer list of [bench tests](control-board-circuit.md#check-your-copy) first; the steps here are the short form.
2. Set the bench supply to 11.1 V and 0.3 A (advice). Join plus to pin 1 of `J8`, minus to pin 2. A board like the original has no protection against the wrong polarity, only one with the added `Q101` has, so measure first.
3. Switch on. The lights `PWR1` and `PWR2` come on. If the supply stays at its limit for more than a second, or a part smells or gets hot, switch the supply off and look for the fault before you try again.
4. Measure the four voltages:

   | Point | Expected | From |
   |---|---|---|
   | middle contact of any servo socket | the input, less the drop of the switch | schematic, net VIN |
   | plus end of `C1` | 5.07 to 5.36 V; with resistors of 0.1 percent 5.15 to 5.28 V | divider 100 and 13 kiloohm at a 0.600 V reference, all within 1 percent |
   | pin 1 of `P02` | 4.96 to 5.20 V | divider 10 kiloohm (0.1 percent) and 3.16 kiloohm (1 percent) at a reference of 1.202 to 1.239 V |
   | hole 1 of `J1` | 3.15 to 3.37 V | fixed regulator, 2 percent, less up to 0.08 V across the fuse `F1` |

5. Lower the supply to 9 V and raise it to 12.6 V. The last three must not move.
6. Read the current on the supply and write it down. What the original draws was never measured, so there is no right value. It must stand still after the first second and lie well below the limit, and no part may get hot.

The second row matters most: this voltage will feed the computer, whose module is damaged above 5.5 V.

How this is known: nets and resistors from the [maker's schematic](../overview/references.md#maker-schematic) sheets 1 and 2; the ranges are worked out from the converters'
[data](../overview/references.md#richtek-rt8289-data-sheet) page 3 and the tolerances of the resistors. Not measured on the original.

## 2. Write the firmware

A board with sound supplies still does nothing, because its microcontroller holds no program yet. The chip has a loader of its own that speaks over the same USB cable as later the robot's computer, so you need no debug probe.

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

That warning is for a finished robot. This stage is for a board that you made; do it with no servo connected. Load the firmware that you wrote or compiled. **Do not load the maker's published file:** it reads the move command in another layout than the maker's programs send, so servos would go to wrong places.

1. Switch the bench supply off. Join the board's USB-C socket `UART` to the Linux computer; the cable alone feeds the 3.3 V part. A port `/dev/ttyACM0` appears, USB number `1a86:55d4`.
2. Hold the button `BOOT`, press and release `RST`, let go of `BOOT`. The chip is now in its loader.
3. Ask who is there, then write and compare (not tried on this board). The program goes to address 0x08000000:

   ```sh
   stm32flash /dev/ttyACM0
   stm32flash -w firmware.bin -v -S 0x08000000 /dev/ttyACM0
   ```

   The first command must name an STM32F40x. The second ends with a verified write. If it fails, begin again at step 2: the loader should stay usable after a failed write.
4. Close the program and press `RST`. The firmware runs.

If the board stays silent after that, a program has probably left RTS on, a line of the serial port that by the schematic can hold the chip in its loader. Close every program that uses the port and press `RST` again.

How this is known: the wiring of the two buttons and of the lines DTR and RTS from the schematic, sheet 1; the loader from
[ST's note](../overview/references.md#st-stm32-usart-bootloader-application-note). The commands were not tried on this board; on the maker's smaller Lite board
[somebody has used the same program](../overview/references.md#hmarthens1-rrc-lite-firmware-lab).

## 3. Check the board's packets

Now the board talks, in packets: short messages that begin with `AA 55` and end with a check byte. Every later stage goes through this line, so prove it before a servo hangs on it.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

Switch the bench supply on at 11.1 V. Open the port at 1000000 baud, with the lines DTR and RTS set to off **before** you open it; the [serial protocol](../api/control-board-serial-protocol.md#link-settings) says how and why. Then go through the table from top to bottom:

| Do | Expect |
|---|---|
| listen | about once a second a battery packet; for exactly 11100 mV it is `AA 55 00 03 04 5C 2B 2F` |
| compare its value with the multimeter at `J8` | the same within 5 percent; the divider and the chip's reference are not adjusted on the original either |
| listen, board flat on the table | motion packets, function 0x07 with 24 bytes; the original sends about 114 a second, and more than 100 is enough; the third number is +1.00 g |
| lift the edge with the servo sockets | the second number grows: y points out of that edge |
| lift the edge with the power switch | the first number grows: x points out of that edge |
| send `AA 55 02 08 6C 07 C8 00 0A 00 01 00 54` | one beep, 1900 Hz, 0.2 s |
| look at a display in `P02` | two lines of dashes and dots, a third with `BAT:` and millivolts |
| plug in one servo, as [stage 4](#4-give-each-servo-its-number-and-its-limits) tells | it does not move until you command it |

If no motion packets come while the board has only USB power, or no packets at all, repeat the test on the bench supply. The examined robot's sensor was silent on USB power too, and later [its whole board](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all); on its battery both worked. The cause is not known.

How this is known: packets, rate and axes from the examined robot's readings and the maker's documents; the display and the silence on the servo
bus from the maker's published firmware file. The battery packet is computed.

## 4. Give each servo its number and its limits

With a board that sends packets you can now set up the servos. New ones all answer to ID 1, and all sockets are one bus. So **only one servo is connected at a time** until every one has its own ID. The limits come with the ID, because by the maker's document a new servo stops above 12.0 V, and a full battery has 12.6 V.

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

**Before you plug or unplug a servo, switch the supply off and pull the data cable of the board too.** The plugs are not made to be pulled under voltage, and the data cable alone keeps the servo sockets at [about 3.4 V](../hardware/power.md#what-the-data-cable-keeps-alive).

For each servo:

1. Write its number and its joint on a label. In the legs the numbers follow a pattern. Front legs have 1 to 6, middle legs 7 to 12, rear legs 13 to 18, and odd is left. In each leg the lowest number is the lower leg, the next the upper leg, the highest the hip. The arm has 19 to 24, from the turntable to the gripper.
2. Plug it alone into any servo socket, with nothing on its shaft. Lay it so that it cannot fall and its shaft touches nothing, and keep your fingers away from the shaft. Join the data cable and switch the supply on at 11.1 V and 3.5 A (advice: one HX-35H, the model at most joints, draws up to 3 A when it is blocked).
3. Send the packets of the table (not tried on the robot). The bytes are for a new servo that becomes number 5, the left front hip. Wait at least 30 ms after each setting.

   | Step | Packet to the board | Expect |
   |---|---|---|
   | 1. Ask for its ID | `AA 55 05 02 12 FE D8` | an answer whose last value is 1; none means no servo, no supply or two servos |
   | 2. Voltage limits 4500 and 14000 mV | `AA 55 05 06 34 01 94 11 B0 36 4B` | nothing |
   | 3. Position limits 0 and 1000 | `AA 55 05 06 30 01 00 00 E8 03 19` | nothing |
   | 4. Temperature limit 85 | `AA 55 05 03 38 01 55 81` | nothing |
   | 5. New ID 5 | `AA 55 05 03 10 01 05 EB` | nothing |
   | 6. Read the ID as number 5 | `AA 55 05 02 12 05 8C` | `AA 55 05 04 05 12 00 05 4F` |
   | 7. Read the voltage limits | `AA 55 05 02 36 05 76` | `AA 55 05 07 05 36 00 94 11 B0 36 2F` |
   | 8. Supply off and data cable out, both on again, repeat steps 6 and 7 | | the same answers: the values are stored |
   | 9. Go to 500 in 2 seconds | `AA 55 05 07 01 D0 07 01 05 F4 01 38` | the shaft turns and holds |

Four steps need a word:

- **Step 5** comes last of the settings. The order of the limits does not matter.
- **Step 6** should be answered at once. If the servo stays silent all the same, do step 8 first and ask again.
- **Step 8** proves something only if the data cable is out while the supply is off. Otherwise the servo may never have lost its supply.
- **Step 9** also shows on the bench supply. The maker states 0.1 A in one place and 0.3 A in another for an HX-35H that turns without load ([models](../hardware/servos.md#more-about-each-model)). A current that stays near 3 A means a blocked shaft: switch off.

For any other servo the ID, the limits and the check byte change. The [program on servo set-up](servo-setup.md#a-program-that-does-it) makes the packets for all 24 and does the steps for you. It opens the port `/dev/rrc`, a name that only the robot's computer has, so on the bench computer write `/dev/ttyACM0` in its place.

This is the short form for a new servo, whose offset, the stored correction of its zero, is 0. For a used one follow [servo set-up](servo-setup.md#set-up-one-servo), which also clears the offset and stores the 0. Otherwise the old owner's correction stays in it.

### The limits of each place

Two of the settings depend on the place. The voltage limits are 4500 and 14000 mV everywhere, so look up only these:

| Servo | Place | Lowest position | Highest position | Temperature limit (C) |
|---|---|---|---|---|
| 1 to 18 | legs | 0 | 1000 | 85 |
| 19 | turntable of the arm | 20 | 980 | 85 |
| 20 | first tilt joint of the arm | 0 | 1000 | 85 |
| 21 | second tilt joint | 50 | 950 | 70 |
| 22 | third tilt joint | 80 | 980 | 70 |
| 23 | wrist | 50 | 950 | 70 |
| 24 | gripper | 380 | 800 | 70 |

Only five servos need care: 19 and 21 to 24 have narrower position limits, and 21 to 24 a lower temperature limit. Leave every offset at 0 for now. The offsets in the data file of this spec belong to the single servos of one robot; **never copy them.**

The same limits servo by servo, with the model that sits at each place, are on [servo set-up](servo-setup.md#what-each-servo-stores).

How this is known: limits measured on 2026-12-28; the packets are made by the rules of the [serial protocol](../api/control-board-serial-protocol.md). Reading commands were used on the examined robot, the
setting commands were not. The answer under the new ID: the maker's own set-up program `servo_tool` counts on it (read, not run), and a student team saw it on a new HX-35H ([servo map](../overview/references.md#rospider-2nd-servo-map)).

## 5. Put the horns on at count 500

Each servo now obeys, but it knows only its own angle. Which direction of the leg belongs to that angle is fixed the moment you push the horn onto the shaft. So do that while the servo holds 500 under power. A count is the servo's unit of position, 0.24 degrees. The offset can later correct the small error that is left, because the horn fits only in steps of one tooth.

HAZARD: A servo that holds 500 resists your hand with full force. Do not turn a joint by hand while it has power, and keep fingers out of the forks.

Work with the same bench set-up as in stage 4. This stage has two halves. The horns go onto the loose servos now. The brackets follow in [stage 6](#6-assemble-the-robot), and the second half of this stage tells how to check and trim each joint there.

### The shape at count 500

With all 24 servos at 500 the robot must have one known shape. The drawing shows it for a leg: both servo housings stand square, although the joint axes do not.

![One leg with its three servos at 500 counts](../images/servo-setup/leg-at-500.svg)

Each leg points outward in line with the housing of its hip servo. The housing of the upper leg servo is level, and that of the lower leg servo upright. The arm stands straight up, with the jaws 25 mm apart. The table under [trim the zero](servo-setup.md#trim-the-zero) gives the mark for every joint and the tool to check it with, so keep it at hand in this stage.

**Measure on the housings, not on the axes,** because the knee axis lies [lower than that of the upper leg](servo-setup.md#trim-the-zero). If you bring the two axes level instead, the robot stands too low and its feet too near.

### Which way round the servo goes

The right shape is not enough: the count must also rise in the right direction. That depends on the side to which the servo's toothed shaft points. At the hips it points down, and in the upper and lower legs to the front of the robot. For the arm and the gripper look into the table under [build the servo in](servo-setup.md#build-the-servo-in), which also shows which way a horn turns.

### Fit each horn

The horn goes on before the bracket. Most brackets are forks that just enclose both horns of a servo, so once a fork is on, the horn cannot leave its teeth any more. And you need no bracket to find the right tooth: the screw holes of all brackets lie [in line with the housing](frame-and-legs.md#how-the-load-travels) at count 500, so the holes of the horn must do the same.

On the bench, with the loose servo (not tried on the robot):

1. Bring the servo to 500 and let it hold. Push the driven horn on so that its holes form a cross with the long side of the housing.
2. Lay a straightedge through two opposite holes. If they do not run along the housing, take the horn off, turn it by a quarter turn and push it on again. With 25 teeth each of the four positions sits a quarter of a tooth from the next. The best of them is at most 7.5 counts off, about 2 degrees.
3. Fix the center screw, hand-tight, because [no document gives a torque](servo-setup.md#put-the-horn-on). Then screw the support horn to the smooth shaft on the back; it turns freely, so its place does not matter yet.

On two servos the part goes onto the horn first, because its screws are out of reach later. These are servo 19 with the [turntable](frame-screws-and-fits.md#put-the-turntable-together-on-the-bench), and servo 24 if you hold its [gear link with nuts](frame-screws-and-fits.md#screws-into-horns). There choose the tooth by the part itself.

### Check and trim each joint

As soon as the bracket is screwed to its horns, in stage 6, test the joint with the servo under power (not tried on the robot). The part swings with full force, so clamp or lay the fixed part so that the moving one is free all round, keep your hands away from it, and stay at the switch of the bench supply, set to 11.1 V and 3.5 A. Switch it off if the part meets anything or the current stays near 3 A. A part without power sinks, so support it first:

1. Send 500 in two seconds and hold the square to the housings: the joint has the [shape above](#the-shape-at-count-500), or nearly.
2. Send 520 in one second (for servo 5: `AA 55 05 07 01 E8 03 01 05 08 02 5D`). The part moves by about 5 degrees in the direction of the table on [first movements](commissioning-joints.md#which-way-each-joint-moves-and-where-it-stands). If it goes the other way, the servo is mounted the wrong way round. Turn the servo; do not turn a sign in the software.
3. Go back to 500. If the part is not right yet, move it in steps of 3 counts until the square fits: the counts from 500 to there are the size of the offset ([in full](servo-setup.md#set-the-offset)). Which sign turns the horn which way is not documented, so try +10 first (`AA 55 05 03 20 05 0A 4F`), look, and choose the sign. The joint moves as soon as you set it. Allowed are -125 to 125. An offset that was not stored is gone after a power cycle, and that is the way back.
4. Store the offset with a command of its own (`AA 55 05 02 24 05 0B`). Switch off and on, and check that the part still stands right.

One tooth of the shaft is 60 counts ([25 teeth](servo-setup.md#what-you-need), counted in the maker's model). So an offset beyond 30 means that a horn sits on the wrong tooth, or the bracket on the wrong hole: take the bracket off, then set the horn again. For comparison, all 24 offsets of the examined robot lie between -24 and +26.

How this is known: the shape from the [manual, chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.1.1, the sides of the toothed shafts from the maker's robot model, both as told on [servo set-up](servo-setup.md#build-the-servo-in). The cross is shown in the servos' manuals. That a closed fork holds the horn on its teeth, and so the order horn first, follows from the drawn widths. The packets are computed, and the offsets were measured on 2026-12-28.

## 6. Assemble the robot

Servos with a known zero can now be built into the body. All of this is done without power, except where a joint is [checked and trimmed](#check-and-trim-each-joint). For that the control board stays on the bench until step 3, and you plug the leg or the arm into it. The maker's guide covers only the upper half of the robot, from the top plate to the computer and the arm. The order below adds the lower half so that no part closes the way to the next one (steps 1 to 5 are inferred).

**Four things must be in before the deck and the bottom plate are joined,** because nobody reaches their screws or plugs afterwards. The deck is the plate between the two storeys of the body.

- The lidar: it stands under the arm, in front of the battery opening, so its screws are out of reach later from above and from below.
- The display: its nuts sit behind the front panel.
- The standoffs that are screwed into the deck from below.
- The plugs of the six hip servos, which face the deck.

### Test what will be out of reach

So test these parts on the bench now, because a dead lidar found in stage 10 means opening the body again (not tried with these parts):

1. **Cables.** Prove every servo cable, the lidar's cable and the computer's supply cable as on [prove before you join](wiring-harness-tests.md#prove-before-you-join).
2. **Lidar.** Find each contact by its name, not by its place, because 5 V on a wrong one can destroy the lidar. Take the 5 V from a supply of 0.5 A or more, and measure it first: 4.5 to 5.5 V. With the supply off, join the lidar's supply contact to 5 V, its ground and PWM contacts to ground and to the ground of the adapter, and its Tx to the receive line of the 3.3 V serial adapter ([contacts](lidar-and-camera-integration.md#wire-the-lidar)). It draws up to 0.3 A. Switch on, and switch off again if it gets hot or the head does not turn. The head begins to turn within a few seconds. Then count the packets on the Linux computer; the adapter's port is often `/dev/ttyUSB0`:

   ```sh
   python3 -c "import serial; d = serial.Serial('/dev/ttyUSB0', 230400, timeout=3).read(9400); print(len(d), d.count(b'\x54\x2c'))"
   ```

   It must print 9400 and about 200, because a packet has 47 bytes and begins with `54 2C`. A 0 in the first place means no data: look at Tx. Many bytes with few packets mean a wrong speed or a bad ground.
3. **Camera.** Plug it into the Linux computer: `lsusb` lists `3251:1930`.
4. **Display.** It was tested on `P02` in [stage 3](#3-check-the-boards-packets). If you left that row out, do it now.

How this is known: speed, length and start of a packet from the [lidar's protocol](../api/lidar-serial-protocol.md); the current from the data sheets named on [lidar and camera](lidar-and-camera-integration.md#which-lidar-to-order). The count is computed.

### Put it together

What each part looks like is on [frame and legs](frame-and-legs.md). The picture shows the body from above with the ends of every cable; how each one runs is on [wiring harness](wiring-harness.md).

![Sockets and cables of the robot seen from above, with the front at the top](../images/wiring-harness/sockets-and-cables-from-above.svg)

1. **Body.** Put it together by [steps 1 to 4 of the frame](frame-and-legs.md#put-the-frame-together): the open deck with servo 19, standoffs, lidar and display first, then the arm tower, the back wall and the turntable, and last the hip servos, the panels and the deck. Mind the cables and directions on the way:
   - The lidar's front mark points ahead and its socket to the robot's right. [Fasten the lidar](lidar-and-camera-integration.md#fasten-the-lidar) tells which of its corners take a screw. Plug its cable and lay it to the rear.
   - The display sits behind the window of the front panel, its cable plugged.
   - The long side of each hip servo's housing points away from its leg, toward the middle of the body. Plug two cables into each, one for the board and one for the leg, and lead them up through the notch of the deck above the servo. The display's cable goes up through an opening behind the turntable.
2. **Legs.** From the body outward: the upright fork of the hip bracket over the horns of the hip servo, the upper leg's horns into the level fork, the lower leg's horns into the fork of the upper leg. Check and trim [each joint](#check-and-trim-each-joint) before you add the next. Each housing sits in the part that comes after the joint: servo 3 in the upper leg, servo 1 in the lower leg. Plug the cables of each leg from servo to servo.
3. **Control board.** Plug the servo cables into the underside before the board goes in: by the schematic there are ten sockets, and only four are on the top in the maker's photograph. Mount it on standoffs, its servo and gamepad sockets toward the front, the power switch to the robot's right, the two USB-C sockets to its left. Then the arrows of the motion sensor point as they must, x to the right and y ahead.

   The original has only about [6 mm](wiring-harness.md#openings-and-heights) under the board, too little for upright sockets with their plugs, and how the maker solves this is not known. So decide it when you make the board: lay the six sockets flat at its edges, or take longer standoffs. The whole stack up to the top plate has 57.7 mm.
4. **Display cable** into `P02`.
5. **Battery side.** Battery lead to `J8`, red to the screw next to the charger jack, with the plug still open. The pack stays out until stage 8.
6. **Computer.** Put the memory card in first if its slot will be covered. Plate on standoffs above the control board; computer on it with two M2.5 screws and two M2.5 standoffs. Then the expansion board straight onto the 40-pin header, and the antenna plate onto the two standoffs with two M2.5 screws.
7. **Cables inside,** before the top plate closes them in:
   - Lidar to the four-way socket of the expansion board, by name and not by place, with the lidar's PWM contact joined to its ground contact ([wire the lidar](lidar-and-camera-integration.md#wire-the-lidar)).
   - `UART` of the control board, the front one of its two USB-C sockets, to the upper right USB socket of the computer.
   - The supply cable into `5V5A OUT` (`5V5A-OUT` in the schematic), the rear one. Leave it open at the computer's end.
8. **Top plate,** four black M3 x 6.
9. **Arm,** with its joints trimmed on the bench like those of the legs, on the turntable with four black M3 x 6; its cable from a socket on top of the control board to servo 20. Camera and bracket with four black M3 x 6, on the last link before the wrist, so that it does not turn with the gripper. Camera cable to the upper left USB socket.
10. **Gamepad receiver** into the socket `USB-OTG` of the control board (`USB-1` in the schematic), not into the computer. Leave a voice box out for now.
11. **Travel.** With the pack out and the data cable pulled, move every joint slowly by hand to both ends of its travel. No cable may become tight or get between two parts.
12. **Feed.** Measure that the supply reaches the last servo of each chain, by [step 2 of the harness tests](wiring-harness-tests.md#check-your-copy). It finds a swapped wire before the battery does.

How this is known: steps 6 to 10 from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2 and its [installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 and 4; the place of
each servo housing from the robot model; the direction of the board from the manual's drawings and the printed arrows. That lidar and display come first follows from the drawn holes: the lidar's lie at x 87 and 116 mm, the opening of the bottom plate ends at 72. The original has not been opened.

## 7. Prepare the computer outside the robot

The body needs a computer that is ready to command it. It runs from a 5 V supply of its own on the bench, so all software can be ready before it goes into the robot. If you built it in already, unplug the control board's supply cable first. Before you plug that supply in, prove its voltage, 4.75 to 5.25 V, and its polarity [against the socket](wiring-harness-tests.md#prove-before-you-join) of your carrier board. A wrong polarity, or more than 5.5 V, can destroy the module.

The robot's programs run in ROS 2, inside a Docker container on the computer: a closed-off Linux system named `rospider`. A service of the computer, `start_app_node.service`, starts them at power-on. In this stage it stays switched off.

1. Write the system and make its settings as [computer system image](computer-system-image.md) says. Choose your own account and network passwords. Put the radio card with both antennas in before you go on. While the network cable is still plugged, decide what makes the [wireless connection](computer-system-services-and-files.md#network). If it is not a program of your own, one command makes a lasting one: `sudo nmcli --ask device wifi connect YOUR_NETWORK` (not tried on the robot). `ip addr show wlan0` then shows an address, also after a restart. Stage 10 needs this address.
2. Make the container and start it once: [fill the container](commissioning-container.md).
3. Install the device rules, scripts and services: [start-up chain](start-up-chain.md). **Do not enable `start_app_node.service` yet.** `systemctl is-enabled start_app_node.service` must print `disabled`, also after a restart. If it prints `enabled`, type `sudo systemctl disable start_app_node.service`, because otherwise the robot moves all its joints about a minute after its first power-on in stage 8.
4. Join the control board by its data cable alone. `ls -l /dev/rrc /dev/lidar` shows two links, to `ttyACM0` and to `ttyTHS1`. These are the names under which the programs look for the board and the lidar.
5. In [a shell in the container](../api/ros2-basics.md#get-a-shell), `echo $ROS_DISTRO $ROS_DOMAIN_ID` prints `humble 14`, and `ros2 pkg list` holds `bringup`, `controller`, `servo_controller` and `ros_robot_controller`.
6. Check that the motion sensor's calibration file `src/peripherals/config/imu_calib.yaml` exists in the workspace, the folder `~/ros2_ws` of the container. For a robot that was never calibrated, write one that changes nothing (not tried on the robot):

   ```yaml
   SM: [1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
   bias: [0.0, 0.0, 0.0]
   ```

   Without the file the program `imu_calib` ends, and the topics `/imu_corrected`, `/imu` and `/odom`, the channels for motion and position, stay silent. The file in the maker's public code belongs to another robot, so do not use it.
7. Go through the [list of files that must be there before the first start](commissioning-container.md#what-must-be-there-before-the-first-start). The one most easily forgotten is `init.d6a`, the start pose that legs and arm take after every start. The maker's public code does not hold it, and without it the robot never stands up.

How this is known: device names, settings and the numbers of the calibration file were read from the examined robot and the maker's code. The program works out `SM` times the raw acceleration minus `bias`, with `SM` read row by row in m/s2, so ones on the diagonal and zeros elsewhere change nothing (measured: the program's source on the robot; the neutral file was not tried).

## 8. Join everything with the programs off

This is the first moment at which battery, servos and computer meet. The robot's programs stay off, so that a fault shows at one joint and not at 24. Put the robot on the stand, feet free, arm supported, no cover over the boards. A servo [holds no force](servo-behavior-and-adapter.md#moving-and-holding) until its first command; on the examined robot all 24 were limp a minute after switching on. Nobody has watched the first seconds, so keep your hands clear.

1. Bring the joints by hand near the shape of stage 5, so that no leg starts from under the body.
2. Leave the computer's supply cable open. Look for a short in the whole robot by [step 1 of the harness tests](wiring-harness-tests.md#check-your-copy): less than 100 ohm between the robot's red and black battery wires counts as one (advice). What a good robot shows is not known, so write your value down.

   Then switch the robot on once from the bench supply, 11.1 V and 2 A, joined to the battery wires in place of the pack: plus to red, proved with the meter before you join it, because a board like the original has no guard against the wrong polarity. A hidden fault so meets the limit of the supply and not the current of a battery (advice, not tried). The current must settle below the limit within a second or two; if it does not, or if something smells or gets hot, switch off and look for the short. Write the current down as well. Switch off, take the supply away, set `S1` to off and give the pack its [first charge](#the-first-charge). After it the pack stays joined.
3. With the charger out and your hands clear, switch on. **At smoke, smell or heat switch off and unplug the pack.** At the open end of the computer's cable measure 5.07 to 5.36 V and the polarity that the carrier asks for. The module is damaged above 5.5 V. If either is wrong, do not plug the computer in: switch off and [find out why](wiring-harness.md#the-voltage-that-must-arrive).
4. Switch off, wait a minute, plug in the computer, switch on. With the computer running the same plug must have 4.75 to 5.25 V ([if not](wiring-harness.md#supply-of-the-computer)). Log in. `systemctl is-enabled start_app_node.service` prints `disabled`, and `docker top rospider` shows only `/bin/zsh`: the container runs, but no robot program in it. Look at the other cables now as well: the lidar turns, and `lsusb -t` shows camera and control board where [steps 4 to 6 of the harness tests](wiring-harness-tests.md#check-your-copy) say.
5. Ask all 24 servos who they are.
   - Free the serial port, which the service for the two buttons holds: `sudo systemctl stop button_scan.service`. If you made no such service, as the [start-up chain](start-up-chain.md#how-far-they-can-be-written-again) allows, leave this line out here and in stage 10; the robot stands and walks without it.
   - Read ID and limits: `python3 set_up_servo.py check` and the numbers 1 to 24. This is the [program of stage 4](servo-setup.md#a-program-that-does-it). Run it in a shell in the container, because the computer's own Python 3.6 is too old for it (not tried on the robot). The [exchange folder](../software/container.md#folders-shared-with-the-computer) brings it there.
   - Read position, supply voltage, temperature and holding state: `python3 joints.py state`, with the program on [first movements](commissioning-joints.md#a-program-that-moves-one-joint). By hand these are the read commands 0x05, 0x07, 0x09 and 0x0D, for servo 1 `AA 55 05 02 05 01 6F`, `AA 55 05 02 07 01 FE`, `AA 55 05 02 09 01 22` and `AA 55 05 02 0D 01 19`.

   All must answer. A gap in the numbers points to a cable; two servos that spoil each other's answers point to equal IDs. A chain whose supply lies more than 0.3 V below the others has a bad contact (advice).
6. Move one joint at a time, slowly: first to 500 in 3 seconds (`python3 joints.py move 24 500 3`), then to 520 and back. **Stay with a hand at the power switch and the arm supported,** because Ctrl+C does not stop a move that has begun. Switch off if a joint meets anything. Begin with the gripper, go down the arm, then leg by leg. Compare each with the [table of directions](commissioning-joints.md#which-way-each-joint-moves-and-where-it-stands).
7. Bring all joints to their standing count, each in 3 seconds: `python3 joints.py stand`. In the arm servo 20 goes before 21 and 22, because then [the gripper stays high](commissioning-joints.md#how-far-a-joint-may-go). The first start then moves the legs little, although it commands all of them within one second.

### The first charge

A new pack may come only partly charged, and stages 10 and 11 need more than 11 V. The charge also proves the path from the charger jack to the pack, before anything else hangs on it. The robot has [no charge control of its own](../hardware/power.md#charge), so the charger must be one that ends by itself, and the data sheet of the pack must allow its 2 A. Put the robot where nothing around it can burn. Do not charge a pack that is swollen, dented or below 9 V.

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

1. Leave the robot off, the computer's cable open and the battery plug open. Measure at the pack's half of the plug: 9 to 12.6 V. Then follow its plus contact through the robot's half with the ohm range: it must lead to the screw of `J8` next to the charger jack. Do not join the plug before both are right, because the board has no guard against a pack the wrong way round.
2. Join the plug, hands clear. Plug the charger into `DC-IN` of the control board and stay beside it. The light of the maker's charger is red. The voltage at `J8` must rise slowly; by the manual it takes two to three hours from 10 V to about 12.3 V. If it does not change at all in ten minutes and the pack was not full, the path from the jack is open. **At heat, smell or swelling pull the charger from the wall** and act as [charge](../hardware/power.md#charge) says. If the light is still red after four hours, or the voltage passes 12.7 V, unplug the charger and do not use that charger or pack again before you know why.
3. When the light turns green, unplug the charger at once. `J8` then shows up to 12.6 V, never more.

How this is known: the charging itself from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.1, the path from the schematic. The measurements are this spec's advice and were not tried.

### Directions, standing counts and ends of travel

Which way each of the 24 joints must turn, where it stands in the start pose and how far it may go is on [first movements](commissioning-joints.md), together with the program `joints.py`. Keep that page beside you in steps 6 and 7. A joint that goes the wrong way has its servo mounted the wrong way round: go back to [stage 5](#which-way-round-the-servo-goes).

How this is known: the computer's Python version was measured; that `set_up_servo.py` does not run with it follows from the program's text. The procedure is inferred.

## 9. Calibrate the motion sensor

Every joint is right now, but the robot's sense of "down" still rests on the neutral file of stage 7. That file lets everything run, so this stage can wait. A calibration improves the direction "down" by a few percent.

Follow [calibrate the acceleration](../hardware/imu.md#calibrate-the-acceleration): six positions of the robot, one person to hold it and one at the keyboard. The robot is turned onto its sides and upside down by hand, so read the hazard there first. Start only the board driver (`/ros_robot_controller`), the program that talks to the control board, and not the whole robot. How to tell a good result is on [settings and calibration](settings-and-calibration.md#motion-sensor).

## 10. First start on the stand

From here on the robot moves by itself. Keep it on the stand, feet free, a soft support under the arm that does not hold it, the charger out, and one hand near the power switch, but none near a joint. **If a joint pushes against a stop or against another part, switch off at once.** Leave the gamepad off, because it can move the robot too.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

1. Start the two services on the computer: `sudo systemctl start button_scan.service`, then `sudo systemctl start start_app_node.service`.
2. Wait and watch. Two fixed waits and a restart of Docker come first, then the launch, which starts all programs together and ends with the start pose:

   | After the command, about | You see or hear |
   |---|---|
   | 15 to 21 s | `docker top rospider` lists `ros2 launch` |
   | 60 to 75 s | the display shows `SSID:` and `IP:`; a few seconds later all legs and the arm go to the start pose within one second |
   | 85 s | about forty names from `ros2 node list`, the list of running programs |
   | 120 to 150 s | one short beep |

3. If no leg moves, look in this order:
   1. Does `/home/ubuntu/software/actionset_editor/ActionGroups/init.d6a` exist? Without it the start pose is skipped in silence.
   2. Is the board driver, `/ros_robot_controller`, in the node list? If not, look at the serial line.
   3. Does `ros2 topic echo --once /controller_manager/servo_states` show the standing counts? If not, look at the servo program (`/controller_manager`), which turns joint commands into servo commands.
   4. Does the newest folder in `~/.ros/log` name a program that ended?
4. Run the comparison of [names and rates](acceptance-tests.md#programs-topics-and-services).
5. Try both stops before the first walk, still on the stand: send twenty steps, and after three seconds the message with `gait: 0`. Then do the same with `gait: -2`. The messages are on [walking](../api/walking.md#stop-the-robot), the times that pass on [motion on the stand](acceptance-tests.md#motion-on-the-stand). Neither stop was ever tried on the original, so your robot shows whether they work. Go to the floor only when both do. If a stop fails, the walk of twenty steps ends by itself after about 24 seconds; the power switch ends it sooner.
6. Now let the programs start at every power-on: `sudo systemctl enable start_app_node.service`, then `sudo poweroff`. No sign of the original for a finished shutdown is known. So wait until the computer no longer answers a `ping` and then 30 seconds more (advice), or watch a screen joined to it.
7. Switch off and on. The same must happen without a login, only later, because the computer has to start first.

These times are sums. The start script waits 5 and 10 seconds and restarts Docker in between, which made 21 seconds in all at a power-on of the examined robot. The launch then took 43 seconds until the start pose on a computer that had run it before. The first launch after power-on is slower, because the files come from the card. By the code the beep comes 100 seconds after the programs start.

How this is known: the waits from the start script; 43 seconds from a start by hand on 2026-12-28, 21 seconds from the script to the launch command and 27 seconds from there to the first programs from the power-on of 2026-12-29. The times in the table are sums of these; the upper ones are for a cold computer (inferred). They were not taken from the power switch.

## 11. First steps

A robot that takes its pose and obeys the stop on the stand may go to the floor. There you find out whether the horns sit right and whether it walks as far as the original.

1. Set the robot on a hard level floor, a meter free all round, charger unplugged, battery above 11 V. Lay the legs into the [starting posture](../software/startup.md) before you switch on, because legs that lie under the body or against each other block their servos when the start pose comes. Start the programs. It must stand on six feet without rocking.
2. Take a ruler and measure from the floor to the center screw of an upper leg servo. About 95 mm is right. About 70 mm means that the horns were set with the axes level instead of the housings: go back to [stage 5](#5-put-the-horns-on-at-count-500).
3. Type the stop into a second shell, ready to send. Then walk five steps as on [walk a few steps](../api/walking.md#walk-a-few-steps): the robot goes about 0.28 m in about 6 seconds and stops by itself.
4. Turn one step to the left (`stride: 0.0`, `rotation: 0.2`, `steps: 1`): about 19 degrees.
5. Read the servo temperatures after a few minutes: [stop the robot's programs](../software/operations.md#stop-the-robots-programs), free the port as in stage 8, and run `python3 joints.py state`. On the original the hottest had 66 degrees C.
6. Let the robot stand for five minutes, switch it off with the body supported, and feel all plugs of the [harness](wiring-harness-tests.md#check-your-copy). None may be hot.
7. Do the full [acceptance tests](acceptance-tests.md).
8. Save what you made. For a robot that you built, most of it is still on your PC, so a full copy is needed of the card only. HAZARD: a program for card images erases whatever disk you name as its target, also the one your PC runs from. So do the last row on the PC, never on the robot, and prove the [name of the card](computer-system-image.md#write-the-card) before each start.

   | What | How (not tried on the robot) |
   |---|---|
   | servos | keep the output of `set_up_servo.py check` for all 24: it holds the offsets |
   | control board | keep the file `firmware.bin` that you loaded in stage 2 |
   | built-in memory | keep the folder on the PC from which you wrote it, and a copy of the changed `/boot/extlinux/extlinux.conf` |
   | memory card | shut the computer down, put the card into a PC, and read the whole device into a file with a program for card images. The file is as large as the card, about 64 GB. Write it to a second card and start from that: only this proves the copy |

   A card image holds your passwords and network settings, so never pass it on. For a robot that came finished, all four memories must be read; see [storage and boot](../software/storage-and-boot.md#what-a-backup-must-hold).

How this is known: distance, time, angle and temperature were measured on 2026-12-28; the height is worked out from the robot model.

## Check your copy

You can go on to the next stage when its line here is true. Stage 9 has no line, because it can wait.

| Stage | True when |
|---|---|
| 1 | four supplies in range, input current steady without load |
| 2, 3 | battery and motion packets come after every `RST` |
| 4 | after a power cycle each servo reports its own ID, limits and offset |
| 5 | at 500 the housings of each leg stand at a right angle, and 520 moves every joint in the direction of the table |
| 6 | lidar and camera answered on the bench; no tight cable at either end of any joint; supply, ground and signal reach the last servo of each chain |
| 7 | `/dev/rrc` and `/dev/lidar` exist, the packages are found, `wlan0` has an address |
| 8 | 24 of 24 servos answer on the battery |
| 10 | the start pose is taken once, without a joint pushing against anything |
| 11 | the ruler shows about 95 mm, and five steps end by themselves |

How this is known: each line sums up the results that its stage names; nobody has gone through them.

## What a rebuild should not copy, and what it must

Leave out these three things, which come from the maker's programs, manual and board:

- Do not run the maker's `servo_tool` on a bus with several servos, because its button "Default" gives all of them ID 1 and the same limits.
- Do not follow the manual's order for the first start. It has the robot on the floor; a robot whose joints were never tested belongs on a stand.
- Do not leave the battery lead without a fuse, because the board has none on that side. Which one to take is on [wiring harness](wiring-harness.md#battery-and-its-lead).

What you must keep are the IDs, the limits, the zero at count 500 and the direction of every joint, because the walking program, the arm library and all stored motions have them [built in](servo-setup.md#what-to-copy-and-what-not).

How this is known: the button from the maker's program on the examined robot, read and not run; the first start from the maker's manual; the missing fuse from the schematic.

**Next:** [check the robot against the original](acceptance-tests.md), test by test, now that it stands and walks.

## Open questions

The open points below change single steps, not the order. Whoever builds a robot by this page can answer most of them on the bench.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **4. Give each servo its number and its limits:** with one spare servo alone on the bus, send the setting packets of the table, and note for each whether it reads back, before and after the supply was switched off and on.
- TODO(robot-on): **5. Put the horns on at count 500:** with one spare servo holding 500, set the offset +10 without storing it, and note which way the driven horn turns, seen from the front, and whether the position that it reports changes.
- TODO(teardown-measure): **5. Put the horns on at count 500:** compare the side and the thickness of the driven horn at a hip, a leg joint and each joint of the arm with the table.
- TODO(robot-on): **8. Join everything with the programs off:** robot on a stand, arm supported, hands clear, programs kept from starting: does any joint twitch in the first seconds after power-on. About a minute later all servos of the examined robot were limp.
- TODO(robot-on): **10. First start on the stand:** the times of light, start pose and beep, taken from the power switch with a stop watch, on the battery.
- TODO(ask-maker): **6. Assemble the robot:** the maker's own order of assembly for body, legs and boards; its guide begins at the top plate.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>15 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>6 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>8 places cited</summary>

  - sheets 1 and 2
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, power input
  - sheet 1, buttons BOOT and RST
  - sheet 1, serial download circuit and buttons
  - sheet 2, servo sockets
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.2
  - section 1.3.1
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.3.1.1
  - section 1.1.2
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): pages 3 and 4
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 13
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [STM32 serial loader note (AN3155)](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-usart-bootloader-application-note))
- [RT8289 data sheet](https://datasheet.lcsc.com/datasheet/pdf/c3455a27dfb24f219663e32814420378.pdf) ([details](../overview/references.md#richtek-rt8289-data-sheet)): page 3
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) ([details](../overview/references.md#rospider-2nd-servo-map))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
