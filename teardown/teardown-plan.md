<!--
title: Teardown plan
description: "How to take the robot apart and put it back working -- safety rules, the battery and power checks, what to photograph and measure at each layer, the tools, and which questions stay open."
part: teardown
status: draft
order: 1
-->
# Teardown plan

The teardown takes the robot apart from the outside inward, photographs and measures every part, and puts it back together so that it works as before.
It settles what no document and no running program can tell: which boards, plugs and servos are really fitted. At the end you have a working robot, a set
of pictures and readings, and a filled-in [teardown record](teardown-record.md). You need a bench with [tools and meters](#what-to-prepare), and a tested copy of the computer's storage.
One rule comes before all others. Take the battery out and prove with a meter that no voltage is left before you touch
anything behind it, because the power switch alone does not make the robot safe.

The examined robot has not been opened yet, so this plan is untried, and [some procedures that it needs](#do-not-start-until) do not exist yet. It says what to look for, not what is inside.
If a part named here is not fitted, record that it is not. What it says about the inside comes from the maker's manual, guide and videos. Limits of voltage, time and resistance are
general practice in electronics and battery work, not values from the maker or facts about this robot.

The work goes in twelve stages, called layers. If you only want to get at one part, the [safety rules](#safety-rules), [layer 2](#layer-2-the-battery-and-power-gate), which takes the battery out, and [layer 10](refitting-and-first-power-on.md), the first power-on, apply all the same.

Read first: [what is live when](../hardware/power.md#what-is-live-when) and [operations](../software/operations.md).

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=charger-while-on form=short -->
- HAZARD: Never switch the robot on while its charger is plugged in. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

The drawing shows the twelve layers. Look at the two arrows that name the battery: it comes out after layer 1, and it goes back only in layer 10, when the refitted robot has been checked for a short. Layer 2 is the gate between them.

```mermaid
flowchart TB
  one["1: read and photograph<br/>the running robot"]
  two{"2: no voltage left?"}
  stop["Go no further<br/>until it is gone"]
  outside["3 to 5: outside, lidar,<br/>arm with camera"]
  body["6: opened body,<br/>all cables in place"]
  boards["7 and 8: computer,<br/>control board"]
  legs["9: legs, servos, frame"]
  refit["10: refit,<br/>look for a short"]
  ten["10: check voltages<br/>and servo positions"]
  eleven["11: measure under power,<br/>body open"]
  twelve["12: close, stand, walk"]
  one -- "battery comes out" --> two
  two -- no --> stop
  two -- yes --> outside --> body --> boards --> legs --> refit
  refit -- "battery goes back in" --> ten
  ten --> eleven --> twelve
```

## How the teardown runs

Follow one part through the whole work: the [control board](../hardware/control-board.md), the maker's own board. It feeds the 24 servos, the motors in the joints, and passes them the computer's commands.
In layer 1 it still works. You save what the robot reports, above all the position of every servo in a pose that you can set again. Later this is the only proof that every joint went back to its place.
In layer 2 the battery comes out, and the meter shows that the robot's supply is dead.

Layers 3 to 5 clear the way. You photograph the cables from outside. Then the [lidar](../hardware/lidar.md), a turning distance sensor, comes off, and after it the arm with the depth camera. In layer 6 the body is open,
and you see the control board in its place with every cable plugged in. This is the moment for pictures, tags and the measure of its position, before any cable moves.

The control board lies at the bottom of a stack. Above it are the computer and the [expansion board](../hardware/expansion-board.md), a small board that sits on the computer's row of pins. Those two leave first,
in layer 7. In layer 8 the control board is out. You photograph both sides, read every chip, follow its lines with the meter and put it in its bag. Then the legs come off, in layer 9.

On the way back the board is tested before anything depends on it. In layer 10 it is refitted, and [the power comes back in steps](refitting-and-first-power-on.md#how-the-power-comes-back): first to the board alone, then to the servos and the computer.
You compare the servo positions with those of layer 1, and only after that may the robot's programs move a joint. In layer 11 you measure the board at work, and in layer 12 the body closes.

This has three consequences:

- What you miss while a layer is open means opening the robot again, so check every picture before you go on.
- Work with and without power is never mixed. Voltages of the running robot are measured only in layers 10 to 12.
- You can put the robot together only as well as you wrote down how it came apart. Enter each step in the [record](teardown-record.md) before you start the next.

How this is known: the order of the boards is drawn in the maker's [computer installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 and 4; the order of work is this plan's own.

### The layers and the sessions

The layers are grouped into six sessions, A to F, each meant for one sitting. How long one takes is not known, because nobody has done it. The table shows what each layer opens and which pages it mainly fills.
Use it to plan your stops and to find the layer for a part.

| Session | Layer | Reached by | Mainly fills |
|---|---|---|---|
| A | 1 | nothing; the robot is switched on | servos, specifications |
| A | 2 | the gate: battery out, power gone | power |
| A | 3 | nothing further; the outside | wiring, specifications |
| B | 4 | taking off the lidar and loose devices | lidar, sound |
| B | 5 | taking off the arm with the depth camera | depth camera, manipulator, servos |
| B | 6 | opening the body | wiring, mechanical, power |
| C | 7 | taking out the computer and expansion board | computer, expansion board |
| C | 8 | taking out the control board | control board, IMU, buses, power |
| D | 9 | taking off the legs | servos, wiring, mechanical |
| E | 10 | refitting, first power-on with the body open | the teardown record |
| E | 11 | same state, powered | power, buses |
| F | 12 | closing the body | power, mechanical, the teardown record |

Do one session at a sitting. If you must stop earlier, you may pause after any layer from 2 to 9. Leave the battery pack in its box, the power switch off, loose boards in their bags, every tag on and the record up to date.
If the robot comes apart in a different order, do the layers in the order you reach them. The item numbers stay as they are here.

If time runs out, do only the items marked "must" in the layers still ahead. Skip layer 9 before you skip layer 8, which is the most important one. You may stop after any
layer from 3 on and go to layers 10 and 12; the powered items of layers 11 and 12 can all be left open.

## Safety rules

These rules hold in every layer, also if you open the robot for one part only. The hazards at the top of the page say why the first and the fourth matter most. Further hazards stand before the
step they concern, and [all of them](../overview/hazards.md) have a page of their own.

1. **The battery comes out first.** Loosen no screw and pull no plug, except what is needed to reach the pack, until layer 2 is passed.
2. **Never open the battery pack.** Do not cut its wrap, its leads or its plug, and never let its two contacts touch each other or the same piece of metal. Take off rings and watches. A shorted or pierced pack can burn.
3. **If the pack hisses, smokes, swells or grows hot:** do not touch it, leave the room, close the door and call the fire service. Do not go back in to save the robot.
4. **Support the body and the arm before switching off.** Assume that every joint goes limp. Keep fingers out of the joints.
5. **Ground yourself before touching a board.** Strap and mat are joined to mains earth. Hold boards by their edges; a bare board lies only on a grounded mat or in its antistatic bag. Take the strap off for any work on the powered robot, and take the robot off the mat.
6. **Powered and unpowered work are never mixed.** Layers 3 to 9 are done with the pack out: photographs, lengths, weights, continuity, resistance. Voltages and currents of the running robot are measured only in layers 10 to 12. From layer 3 on, plug and unplug nothing, and fit no test lead, while the pack is in.
7. **Sealed parts stay closed:** the lidar's housing, the depth camera, the servos. Opening an optical part can spoil its alignment.
8. **Do not force anything.** If a part does not come off, look for another screw, a clip or glue, and photograph it before going on.
9. **"Switch off" always means, here and on the way back:** support the body and the arm, shut the computer down as [operations](../software/operations.md#shut-down-and-switch-off) describes, wait until it has stopped, then use the power switch. Use the switch at once only if there is smoke, a smell, heat, or a joint pushing against a stop.

## Before you begin

The rules above need some things on the bench, and the plan needs some procedures that work. Get both in order before the first screw.

### What to prepare

Most of this list protects something. The first group protects you, the battery and the boards, so do not start without it.

- **For safety.** Wrist strap with a built-in resistor of 1 megohm, and two grounded mats: one for the work, one matte gray or black for the photograph place, where the mat itself is the background. One antistatic bag for each board. Eye protection; a nonflammable box for the battery, away from the bench and from anything that burns; insulating caps or tape; an insulated screwdriver.
- **To hold and to charge.** A stand or firm foam block that carries the body with all feet clear of the table, and a soft support for the arm. A cell checker that plugs into the pack's balance plug, and a charger that suits the pack's cell type and has a storage setting.
- **Tools.** Precision screwdrivers and hex keys that fit exactly; plastic levers and tweezers, no metal ones. Small mirror, hand magnifier, flashlight. Parts tray with numbered cells, masking tape, a fine pen, cable tags, small labels for the bags.
- **Instruments.** Caliper, steel ruler, two short millimeter rulers that can lie along two board edges; a scale that reads to 1 g and one that can carry the whole robot. Multimeter with thin, insulated probe tips, and test leads with insulated clips.
- **For layers 11 and 12.** A clamp meter that reads direct current. Optional: an oscilloscope and a logic analyzer; items that need one say so.
- **Photographs.** A camera or phone with a macro lens that focuses at about 5 cm, on a fixed support that points straight down, with a 2-second timer. Switch off location recording and automatic upload. Two diffused lamps and one small lamp that can be placed low at the side. A plain sheet to hang behind the whole robot. A computer beside the bench with ImageMagick and `exiftool` installed.

A balance plug, a small plug that gives access to each cell, cannot be seen on the pack in the [maker's wiring video](../rebuild/wiring-harness.md#battery-and-its-lead). If yours has none either, you do not need the cell checker.

### Do not start until

You need every line of this list to bring the robot back, or to prove that it is back. **They cannot all be checked off yet.** A backup can be made, but none was ever written back, a safe way to read every servo is not written,
and turning off the start of the programs has not been tried ([operations](../software/operations.md)). So this work comes first, before the robot is opened.

- [ ] Everything under [What to prepare](#what-to-prepare) is on the bench, and you have read [What to do at every layer](#what-to-do-at-every-layer) and
  [The layers and the sessions](#the-layers-and-the-sessions), which says where you may pause.
- [ ] These procedures are written out and have been tried: [Save the state of the robot](../software/operations.md#save-the-state-of-the-robot), [Choose what starts at power-on](../software/operations.md#choose-what-starts-at-power-on) and [Shut down and switch off](../software/operations.md#shut-down-and-switch-off). You also have a tried way to read every servo that sends no movement and works while the robot's programs are not started.
- [ ] A [complete copy of the computer's storage](../software/operations.md#back-up) exists and has been tested by opening it. Keep it private; it is never added to this repository.
- [ ] The maker's [schematic](../overview/references.md#maker-schematic) and the assembly steps of [Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2 are at hand, and the maker's [wiring video](../overview/references.md#maker-assembly-videos) has been watched.

## What to do at every layer

The layers differ in what they open, but the handwork is always the same. Its aim is that each screw and each plug can go back to the place it came from.

1. Photograph the layer as it is, before touching it.
2. Give every cable you will unplug a number of its own, and tag both halves of each of its plugs with that number. Beside the number write where that end goes; for a servo cable, name the leg or the arm. Photograph the plugs while still together. The number is entered as `callout` in `data/hardware/connections.yaml`.
3. Mark, in one photograph, the screws you are about to take out. Take them out; each group of identical screws goes in its own tray cell.
4. Unplug cables by the plug's body, never by the wires. Lift the latch of flat cables first. Photograph the open plug from its contact side, with the wire colors visible.
5. Photograph the part that came off and the place it left.
6. Enter the step in the record: fasteners, numbers of the cables, refitting notes.
7. Check on your own computer that every picture is sharp and every marking can be read at full size. Only then go on. Missing one now means opening the robot again.

### How to read the tables of the layers

From here on the page is worked through layer by layer, and each layer has a table. A row is one thing to photograph, to measure or to save, which means to keep a copy or a note of the running robot's state. "(must)" marks the rows that you do even if time runs out.
"Fills" names the pages that wait for the answer. The first page named there also gives the image folder: a picture for `hardware/lidar.md` goes in `images/lidar/`.

Every **Photo** has a ruler in the frame, and one that shows a board follows
[how to take a board photograph](teardown-photographs-and-measurements.md#how-to-take-a-board-photograph). For every **Measure** item, [writing down measurements](teardown-photographs-and-measurements.md#writing-down-measurements) says how to
take and note the reading. Many of them ask for continuity, which means whether the meter finds two points joined. No picture is published before it is [cleaned](teardown-photographs-and-measurements.md#preparing-photographs-for-publishing).

### Servo labels and discs

One part needs more care than all others, because a mistake with it does not show. The disc on a servo's shaft carries the next part of the leg or arm. Refitted one tooth further, the joint points the wrong way, and only the [reference pose](#the-reference-pose) of layer 1 shows it.

So servo discs stay on their shafts: undo the bracket from the disc instead. If a disc must come off, first draw a fine line across shaft and disc, and photograph it. Move limp joints slowly by hand.

**Servo labels are read in place,** with the mirror or a phone. Do not undo a servo from its disc or bracket to see a label. If a label is hidden, uncover one servo of that kind of joint only, and compare case, sockets and size of the others with it. Enter those as `inferred`, with that reason.

## Layer 1: switched on, before anything is opened

This is the last time that you see the robot as it was. You read out all that it can tell about itself, so that you can compare after refitting, and you set the pose that proves the servo positions later.

Look at the pack as far as it can be seen. If it is swollen or damaged, do not switch on and go to layer 2, step 5. Unplug the charger. For items 1.1 to 1.6 the robot stands on the floor in its
normal posture, and no program that makes it walk is running. Keep hands out of its joints; it can move. Switch the gamepad off:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

Items 1.2 and 1.8 read the servos, and a wrong way of asking takes away your control of them. The safer way asks through the control board, with the robot on the stand and its programs stopped. So if you use it,
do item 1.2 after item 1.7. The other way goes through ROS, the software that joins the robot's programs, and it has a fault:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

The safer way has a danger of its own:

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 1.1 (must) | Save | Lists of USB devices and serial ports, software versions, the battery voltage the robot reports, and whether each sensor sends data. Follow [Save the state of the robot](../software/operations.md#save-the-state-of-the-robot). Remove serial numbers, names and addresses before any of it goes into `evidence/`. | [as examined](../overview/as-examined.md) |
| 1.2 (must) | Save | Every servo's ID, position, offset, temperature and limits, and nothing else. What is known about a safe way is on [servo control](../api/servo-control.md#ask-a-servo-where-it-really-is). | [servos](../hardware/servos.md) |
| 1.3 | Photo | The whole robot from the front, back, left, right and top, standing, with a ruler. Hang the plain sheet behind it; no window, screen, paper or furniture in the frame. | [mechanical](../hardware/mechanical.md), [specifications](../hardware/specifications.md) |
| 1.4 | Measure | Length, width and height as it stands, and the gap under the body. Write down the posture. | [specifications](../hardware/specifications.md) |
| 1.5 | Measure | Height above the floor of the middle of the lidar's window and of the depth camera's lens with the arm at rest; how far each is ahead of or behind, and beside, the middle of the body. | [lidar](../hardware/lidar.md), [sensors](../hardware/sensors.md), [specifications](../hardware/specifications.md) |
| 1.6 | Photo | Any display and any lights while they are lit, with what each shows. **Cover part of the display first, see below.** | [display and controls](../hardware/display-and-controls.md), [expansion board](../hardware/expansion-board.md) |
| 1.7 (must) | Save | Put the robot on the stand and support the arm. Turn off the start of the robot's programs at power-on ([how](../software/operations.md#choose-what-starts-at-power-on)). Switch off and on, and check that they did not start. Write down how to turn it back on. | [teardown record](teardown-record.md) |
| 1.8 (must) | Save, Photo | The reference pose, described below. | [teardown record](teardown-record.md) |

**Privacy in item 1.6:** lay a paper strip over the upper two lines of a display before the camera comes near. They show a network name made from the robot's serial number and
its network address; only the third line, the battery voltage, may be seen. On the control board, show the row of three lights beside the battery terminal, and which of them are lit.

### The reference pose

Item 1.8 catches the one mistake that nothing else shows. A servo's ID and settings do not change when its disc is refitted one tooth off; only its position in a known pose shows it.
So, with the robot on the stand and its programs not started:

1. Switch off. Set every joint by hand in a pose that you can set again exactly, using a straightedge, a square or a cut block at each joint. Write down how each joint is set.
2. Photograph the pose straight on from the front, both sides and above, with a ruler and the plain sheet.
3. Switch on, hands clear, and see that no joint moved. Read the position of every servo through the control board, in the way that you tried before you began.
4. Switch off, disturb the pose, set it again and read once more. The difference between the two readings shows how exactly the pose can be repeated.

The readings belong to this one robot. Keep them in your private notes; do not publish them as values for the model.

## Layer 2: the battery and power gate

With the robot's state saved, its battery comes out. This layer is a gate because everything behind it is touched by hand and with metal tools: do the steps in order, and touch nothing behind the battery until step 10 is passed. Step 11 comes back at every board, so keep the meter at hand. The pack stays in its box to the end of layer 9.

By the maker's manual the pack is at the bottom of the robot, behind a metal cover held by two screws. The pack in the maker's wiring video ends in a black two-way plug with a clip, so expect the first case of step 6. That pack also has
a second lead with a round connector, which the robot does not use. If yours has one, cap it as well, because it is [most likely live](../rebuild/wiring-harness.md#the-two-leads-of-the-makers-pack) (inferred).

The voltage limits here are general practice for lithium-ion and lithium-polymer packs. If the label (item 2.2) names another cell type, or none can be read, stop and ask the seller of the pack for its limits.

The drawing shows the decisions of steps 5 to 10. Look at the three boxes on the left and in the middle from which no arrow leads on. There the teardown ends, because the pack is unsafe or cannot be disconnected.

```mermaid
flowchart TB
  look{"Step 5: how does<br/>the pack look?"}
  look -- "hot, smoking,<br/>swelling now" --> leave["Leave the room,<br/>call the fire service"]
  look -- "cold, but swollen,<br/>pierced or leaking" --> retire["Out of use: box outdoors,<br/>never charge it again"]
  look -- sound --> leads{"Step 6: how do<br/>its leads end?"}
  leads -- soldered or out of reach --> finish["Cover back on,<br/>end of the teardown"]
  leads -- plug or screw terminal --> cells{"Step 7:<br/>volts per cell?"}
  cells -- below 3.0 --> retire
  cells -- 3.0 or more --> empty["Steps 8 and 9: pack in its box,<br/>switch ON for one minute"]
  empty --> meter{"Step 10:<br/>below 0.5 V?"}
  meter -- no --> wait["Wait a minute,<br/>measure again"] --> meter
  meter -- yes --> go["Layer 3, then step 11<br/>at every board"]
```

An outside supply can keep part of the robot alive although the battery is out, which is why the first step pulls every cable:

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

1. Unplug the charger, and every cable that leads from the robot to something else (screen, network, USB). A connected screen or hub can feed power back in.
2. Put the robot on the stand, feet clear, and support the arm.
3. Shut down the computer as [operations](../software/operations.md#shut-down-and-switch-off) describes, and wait until it has stopped. If the computer runs from a wall supply of its own, unplug that now. Then switch the robot off. Be ready for every joint to go limp.
4. If a cover hides the pack, remove only that cover and record its screws. Photograph the pack in place, still connected (item 2.1).
5. Look at the whole pack, without pressing on it.
   - **If it is hot, hisses, smokes or is swelling as you watch, do not touch it: follow safety rule 3.**
   - **Stop also if it is cold but swollen, punctured, leaking or smells sweet or sharp.** Only in this second case, disconnect it and lift it out, and only if that takes no pressing or pulling on the pack. Put it in the nonflammable box outdoors, never charge it again, and ask a battery collection point how to hand it over.
6. Disconnect the pack. See how its leads end:
   - **A plug:** unplug it by its body and cover the pack's contacts with a cap or tape at once.
   - **A screw terminal:** note and photograph which color goes to which mark, and take the voltage of item 2.3 at the terminal's screws. With the insulated screwdriver loosen the negative lead only and cover its bare end at once; then do the same with the positive. Never have both ends bare together. Negative goes first because the frame may be joined to it: a tool that slips from the positive screw then closes no circuit.
   - **Soldered, or not reachable:** stop. Do not cut the leads. Put the cover back and end the teardown here; everything behind it would stay powered.
7. Take the pack out and do items 2.2 to 2.5. Read single cells with the cell checker, not with loose probes. Without a balance plug, divide the pack's voltage by the number of cells on its label. **Below 3.0 V per cell,** treat the pack as the cold, damaged one in step 5.
8. Put the pack in the nonflammable box. For more than a few days, store it at about 3.8 V per cell, using the charger's storage setting.
9. Pack out and charger unplugged, set the robot's power switch to ON and leave it on for one minute. This lets the boards use up what they still hold.
10. **With the switch still ON,** measure between the two contacts of the robot's half of the battery connection. It must be below 0.5 V. If not, wait a minute and repeat. Then set the switch to OFF.
11. Step 10 does not prove that every supply is empty. **At every board, when you can first reach it and before unplugging anything from it,** measure against ground, the minus side that the boards share: the battery input, the supply pin of one servo socket, the supply output to the computer, and each lower supply that has a reachable point. All must be below 0.5 V. Look also for a small coin cell, which keeps part of a board powered with the pack out.

The items belong to steps 4 and 7, except the last, which you do when the pack is in its box. They answer what the pack can deliver, which the maker's sources
[state in two ways](../hardware/power.md#battery-and-charger).

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 2.1 (must) | Photo | The pack in its place, how it is held, and the run of its leads to where they end. | [power](../hardware/power.md) |
| 2.2 (must) | Photo | The pack's label, all sides of the pack, and both halves of its connection with the wire colors. Look for cell type, number of cells, capacity, a balance plug and any named protection. | [power](../hardware/power.md) |
| 2.3 (must) | Measure | Pack voltage and polarity; the voltage of each cell, if there is a balance plug. | [power](../hardware/power.md) |
| 2.4 | Measure | Length, width, thickness and weight of the pack; the wire gauge printed on its leads. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts), [wiring](../hardware/wiring.md) |
| 2.5 | Photo, Measure | Labels and plugs of the charger. Look for output voltage and current and the polarity mark. Inner and outer diameter of its plug. | [power](../hardware/power.md) |
| 2.6 | Measure | Weight of the whole robot without the pack. With item 2.4 this gives the weight as equipped. | [specifications](../hardware/specifications.md) |

How this is known: the pack's place and cover from [Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.1.2; its plug and second lead from the maker's [wiring video](../overview/references.md#maker-assembly-videos);
the use of the second lead is inferred. The limits are general practice.

## Layer 3: the outside, battery out

The battery is out, and the body is still closed. Its cables still lie as the maker laid them, so items 3.6 and 3.7 cannot be made up for once a cable or device has been moved.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 3.1 | Photo | The underside of the robot, whole, on the plain sheet, with a ruler. | [mechanical](../hardware/mechanical.md) |
| 3.2 (must) | Photo | Every cable that can be seen from outside, as it is routed, from both ends. | [wiring](../hardware/wiring.md) |
| 3.3 | Photo | Every port, switch, button, light and free mounting hole that can be reached from outside, with the text printed beside it. Note whether each header can be reached in the closed robot, the computer's recovery pins or button above all. | [computer](../hardware/computer.md), [control board](../hardware/control-board.md), [mechanical](../hardware/mechanical.md) |
| 3.4 | Photo | Every label on the outside. Cover serial numbers and codes before publishing. | [components](../hardware/components.md) |
| 3.5 | Photo | Each foot tip, from the side and from below. Look for its material and how it is fixed. | [mechanical](../hardware/mechanical.md) |
| 3.6 (must) | Photo, Measure | Move each leg joint and arm joint slowly by hand to both ends of its travel. Photograph the cable at each end and note slack in millimeters, "tight" or "pinched". Write down the angle at which a leg joint meets another part. | [wiring](../hardware/wiring.md), [depth camera](../hardware/depth-camera.md), [mechanical](../hardware/mechanical.md#known-limits) |
| 3.7 | Measure | Position on the body of any microphone, speaker or voice device: from two named body edges, and its height. | [sensors](../hardware/sensors.md), [sound](../hardware/sound.md) |

A turned servo can make a little voltage. So after item 3.6 repeat layer 2, steps 9 and 10. You need the notes of that item again in layer 10, to see that no refitted cable is tighter than before.

## Layer 4: lidar and loose devices

With the outside photographed, the devices that sit on the body come off, as far as the closed body lets them go. The lidar matters most. The maker's sources give two names for it, LD19 and STL-19P,
and the measured scan fits the second, but only the label settles which one is fitted.

Two parts may not come off yet. By the maker's robot model the lidar's screws enter the body's deck from below and the display's nuts sit behind the front panel (inferred). If you find it so, photograph both in place
and do their items when the body is open.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 4.1 | Photo | The lidar in place, showing its bracket, which way its front mark points relative to the robot, and what stands in its view. | [lidar](../hardware/lidar.md) |
| 4.2 (must) | Photo | The lidar off the robot: top, four sides, underside and label. The pictures in the [LD19 manual](../overview/references.md#ldrobot-ld19-development-manual) are for comparison. | [lidar](../hardware/lidar.md) |
| 4.3 | Photo | The lidar's socket and both ends of its cable, with wire colors and pin 1. | [lidar](../hardware/lidar.md), [wiring](../hardware/wiring.md) |
| 4.4 | Measure | The lidar's cable, unplugged at both ends: length, which pin joins which, pins left empty, and pins, pitch and latch of both plugs. | [wiring](../hardware/wiring.md), [lidar](../hardware/lidar.md) |
| 4.5 | Measure | The lidar's size, weight and mounting holes. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts) |
| 4.6 (must) | Photo | The display, if one is fitted, switched off so that it shows nothing: both sides, any markings, its size, its cable, and the socket on the control board it plugs into, `P01` or `P02`. | [display and controls](../hardware/display-and-controls.md), [wiring](../hardware/wiring.md), [buses and registers](../hardware/buses-and-registers.md) |
| 4.7 | Photo | Each microphone, speaker or voice device in the kit: all sides, label, sockets, both ends of its cable. If it opens with screws and has no glue, its board as well. | [sound](../hardware/sound.md) |
| 4.8 | Photo | Labels of the gamepad and its receiver, any network adapter, and any USB hub or storage stick. | [components](../hardware/components.md), [computer](../hardware/computer.md) |

On the display, look for the controller's name, the address setting and the number of pins, and compare it with the maker's separate [display module](../overview/references.md#maker-oled-module-manual). The published firmware needs it in `P02`.

How this is known: the two names of the lidar are [weighed on its page](../hardware/lidar.md#which-lidar-it-is). The screws from below and the nuts behind the panel are inferred from the drawn holes
([assembly order](../rebuild/commissioning.md#6-assemble-the-robot)).

## Layer 5: the arm and the depth camera

The maker's guide puts the arm on last, after the top plate, so it is the last thing to take off before the body is opened. The depth camera comes off with it. Photograph the cables along the arm first, because the way they lie
must be found again when you refit: which cables get tight at the end of a joint's travel [is not known](../hardware/wiring.md).

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 5.1 | Photo | The arm in place, from both sides, with every cable that runs along it. | [wiring](../hardware/wiring.md) |
| 5.2 | Photo | The plugs between arm and body, together and then apart, with tags. Look for the order in which the arm's servos are chained. | [wiring](../hardware/wiring.md), [servos](../hardware/servos.md) |
| 5.3 (must) | Photo | The label of each of the arm's servos, in place, with its joint named on a paper slip in the frame. | [servos](../hardware/servos.md) |
| 5.4 | Photo | The depth camera: front, back, both sides, label, socket and mount. Do not open it. | [depth camera](../hardware/depth-camera.md) |
| 5.5 | Photo | The depth camera's cable: both plugs, its route along the arm and the socket it ends in. | [depth camera](../hardware/depth-camera.md), [wiring](../hardware/wiring.md) |
| 5.6 | Measure | The depth camera's size, weight, mounting holes, and cable length. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts), [depth camera](../hardware/depth-camera.md) |
| 5.7 | Measure | Distance between neighboring joint axes along the arm, and from the last axis and the wrist to the gripper's tips. | [mechanical](../hardware/mechanical.md), [manipulator](../api/manipulator.md) |
| 5.8 | Measure | Distance and direction from the nearest joint axis, and from the camera's mounting holes, to each of the camera's lenses. | [mechanical](../hardware/mechanical.md), [depth camera](../hardware/depth-camera.md) |
| 5.9 | Measure | Weight of the arm with and without the depth camera. | [mechanical](../hardware/mechanical.md) |
| 5.10 | Photo, Measure | The arm laid flat, straight on, with a ruler, and its length laid out straight; mark every joint axis with a small numbered sticker. | [mechanical](../hardware/mechanical.md), [specifications](../hardware/specifications.md) |

The servo labels of item 5.3 tell which model sits at which joint, which is [only inferred today](../hardware/servos.md#which-model-sits-where).

How this is known: the place of the arm in the order from the maker's [computer installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 and 4.

## Layer 6: the opened body

With the arm gone the body opens, and you see the boards with every cable in place. This view is lost when the first plug is pulled. So do items 6.2 to 6.8 before any board is unscrewed,
and do layer 2, step 11, as soon as a board can be reached.

The maker's drawings show the stack from below: control board, a black adapter plate on standoffs, computer, expansion board on the 40-pin header, top plate. Expect to remove the parts in this order:

1. The four screws of the top plate, then the plate.
2. The antenna of the radio card, a flat black part held by two screws. Look for its thin leads before you lift it.
3. The expansion board.
4. The computer, held by two screws and two standoffs.
5. The adapter plate.
6. The control board.

Only the screws of steps 1 and 2 and the covers come out in this layer; the boards leave in layers 7 and 8. The screws that the manual names are on
[mechanical](../hardware/mechanical.md#plates-bearings-and-fasteners). The drawings are not photographs of the examined robot; follow what you find.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 6.1 | Photo | Each cover or plate that comes off: outside, inside, and the fasteners that held it. | [mechanical](../hardware/mechanical.md) |
| 6.2 (must) | Photo | The open body, whole, then four overlapping quarters, before any cable is moved. | [wiring](../hardware/wiring.md) |
| 6.3 (must) | Photo | Each board in its place with all cables plugged in. | [control board](../hardware/control-board.md), [computer](../hardware/computer.md), [expansion board](../hardware/expansion-board.md) |
| 6.4 (must) | Photo | Both ends of every cable between boards, still plugged in, with its tag. | [wiring](../hardware/wiring.md) |
| 6.5 (must) | Photo | The path from the battery connection to the boards and the servos. One picture shows the battery input, the switch and the charger jack together, with the printed polarity. Look for a fuse, a protection circuit or splices anywhere on the path. | [power](../hardware/power.md), [control board](../hardware/control-board.md) |
| 6.6 (must) | Measure, Photo | Each board's position in the body: from two named body edges, its height, and which way its printed text faces. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts), [IMU](../hardware/imu.md) |
| 6.7 | Photo | Any sensor or board that no document names. | [sensors](../hardware/sensors.md), [components](../hardware/components.md) |
| 6.8 | Measure | Height of the expansion board above the header it sits on. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts) |
| 6.9 | Measure | Each cable once unplugged at both ends: length, number of wires, colors, printed gauge, which pin joins which; pins, pitch and latch of each kind of plug. | [wiring](../hardware/wiring.md) |

For item 6.6 lay a paper arrow that points to the robot's front beside the board and photograph both. For the control board, have the motion sensor chip in view if it can be seen, because the way the chip faces decides what its axes mean on the robot.

How this is known: the stack from the maker's [computer installation guide](../overview/references.md#maker-control-board-installation-guide) pages 3 and 4; the antenna from
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 10.

## Layer 7: the computer and the expansion board

The upper two boards of the stack come out first. The computer is itself two parts: a module with the processor, and the carrier board, which holds the module and the sockets. Who made the carrier board is not known,
and what the system reports about it cannot be trusted, so its print is what you want most from this layer.

1. Do layer 2, step 11, first.
2. Take the storage card out before handling the computer, and keep it safe: it holds private data.
3. Leave the antenna plugs on if the board can be photographed with them, because they are small and wear out.
4. Lift the expansion board off straight, a little at each end in turn: a long header bends easily.
5. Leave the module in its carrier board. Bag both boards at the end.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 7.1 (must) | Photo | The carrier board, both sides: maker's name, part number, revision and date. Then every chip marking, port, header, button and light with its printed name; every jumper and its position; the recovery pins or button. | [computer](../hardware/computer.md), [storage and boot](../software/storage-and-boot.md) |
| 7.2 (must) | Photo | The computer module's label and visible side. Look for the part number (the system reports 699-13448-0002) and cover the serial number and any code beside it. Leave the heatsink on. | [computer](../hardware/computer.md) |
| 7.3 | Photo | The heatsink, any fan, radio card and antennas: labels, slot, plugs, number of wires, and where they sit. | [computer](../hardware/computer.md) |
| 7.4 | Photo | The storage card's maker, size and speed markings, its slot, and how it comes out. | [computer](../hardware/computer.md), [storage and boot](../software/storage-and-boot.md) |
| 7.5 (must) | Photo | The expansion board, both sides: printed name, revision and date (the maker's pictures of such a board show JetsonAdapter V1.0); the text beside each socket; every chip, socket, jumper, button and light. | [expansion board](../hardware/expansion-board.md) |
| 7.6 | Measure | The expansion board, off the computer and lying alone: from each socket pin, button and light to the pins of the board's own header connector, and to any fuse or regulator between. | [expansion board](../hardware/expansion-board.md), [buses and registers](../hardware/buses-and-registers.md) |
| 7.7 | Measure | For both boards: length, width, thickness, weight, mounting holes and their spacing. For the computer, the height with the heatsink. For the expansion board, pins, pitch and latch of each socket. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts), [expansion board](../hardware/expansion-board.md) |
| 7.8 | Photo, Measure | The cable that powers the computer: which socket it uses, both plugs, any markings, and the plug's size. Which contact joins which from end to end, with the cable lying alone. | [wiring](../hardware/wiring.md), [power](../hardware/power.md) |

In item 7.1 the name, number and date settle whether it is the module maker's own board ([how NVIDIA tells its own](../overview/references.md#nvidia-developer-kit-identification-post)). The readings of the running
system point to another maker, because the storage card sits on the carrier. So show the card slot, the small USB socket (Micro-USB or Type-C), a power jumper and a fan socket.

In item 7.6 include every pin of the lidar's socket and the free headers. List the header pins that the board uses, passes on and leaves free. Do not probe the computer's header, because the meter sends a small current into what it touches.

How this is known: the carrier board is [weighed on the computer's page](../hardware/computer.md#which-carrier-board-you-have).

## Layer 8: the control board

Under the computer lies the maker's own board, and this is the most important layer. Everything that moves depends on this board, and what this documentation says about its circuit comes from the
maker's drawing. Here you find out whether the board was built as drawn. (Names such as `U3` are those of the drawing.)

Do layer 2, step 11, first. Before unplugging, tag each servo cable with its number and the leg or arm it serves. Look under the board too: in the maker's photograph only four of the
[ten servo sockets](../rebuild/commissioning.md#6-assemble-the-robot) are on the top.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 8.1 (must) | Photo | Each servo socket with its plug still in and the tag in view, on both sides of the board. | [wiring](../hardware/wiring.md), [control board](../hardware/control-board.md) |
| 8.2 (must) | Photo | The bare board, both sides, whole and in quarters. Look for its printed name, revision and date, to compare with [Hiwonder's schematic](../overview/references.md#maker-schematic), which is V1.0 of 2025-07-07; an empty place for a revision is a finding too. | [control board](../hardware/control-board.md), [as examined](../overview/as-examined.md) |
| 8.3 (must) | Photo | The marking of every chip, in both kinds of light. Compare each with the schematic; note places where a part is missing, bridged or different: `U8`, which the drawing marks as left out, and `R34` beside `U2`, `R56` beside `U6` and the fuse `F1`. | [control board](../hardware/control-board.md) |
| 8.4 (must) | Photo | Every connector, header, switch, button, light, crystal and fuse, with its printed name; every empty place and test pad. Show the two USB-C sockets with their lettering, the side print of the power switch, and the buttons `RST` and `BOOT` without pressing them. | [control board](../hardware/control-board.md) |
| 8.5 (must) | Photo | The motion sensor chip (`U3`) with its full marking and pin 1 mark; its last letter, A or C, decides which data sheet holds; and the board edge that faced the robot's front in item 6.6. | [IMU](../hardware/imu.md) |
| 8.6 | Measure | Size, thickness, weight, mounting holes and their spacing; the motion sensor's distance from two board edges. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts), [IMU](../hardware/imu.md) |
| 8.7 | Measure | Each connector: number of pins, pitch, latch, housing. For the charger jack, inner and outer diameter, and which contact joins the positive battery contact. | [control board](../hardware/control-board.md) |
| 8.8 (must) | Measure | Continuity from each connector pin to ground, then to each supply. | [control board](../hardware/control-board.md), [power](../hardware/power.md) |
| 8.9 | Measure | Continuity between the same pins of all servo sockets, and from the signal pin to the chip that drives it. | [control board](../hardware/control-board.md#servo-bus-circuit) |
| 8.10 | Measure | Continuity from the serial, I2C and debug connections, and from every free header, to their chip pins, as named in the schematic and the chips' data sheets, which the [chip table](../hardware/control-board.md#chips) links to. | [buses and registers](../hardware/buses-and-registers.md), [control board](../hardware/control-board.md) |
| 8.11 | Measure | Continuity from the battery input to the servo sockets, to look for any switch, fuse or protection part between them. | [power](../hardware/power.md) |

Two of these answers change how the robot may be used. The place `R56` shows whether the computer's supply [can rise above 5 V](../hardware/power.md#the-computers-supply-can-rise-above-5-v), and item 8.11 whether
[anything protects](../hardware/power.md#what-is-protected-and-what-is-not) the servo sockets.

Stop there. Tracing every line of the board is not needed. Bag the board before going on.

How this is known: names and values of parts from [Hiwonder's schematic](../overview/references.md#maker-schematic); the place of the servo sockets from the maker's photograph. None of it was checked on the examined robot.

## Layer 9: legs, servos and frame

What remains is the mechanical part, and it is the layer to skip if time is short. Lengths and weights here let somebody check the robot model of the maker.

Tag each leg with its name before removing it, and keep its screws together. Read the rules on [servo labels and discs](#servo-labels-and-discs) again. Take apart no more than one leg, and that one only if its links cannot be measured whole.

| Item | Kind | What to do | Fills |
|---|---|---|---|
| 9.1 | Photo | Each leg in place, showing its cable from the body to the last servo. | [wiring](../hardware/wiring.md) |
| 9.2 (must) | Photo, Measure | One leg laid flat, with its length laid out straight, whole chain in view, every joint axis marked. Look for the order of the servos, plug types, splices and adapters. Then any leg that differs. | [wiring](../hardware/wiring.md), [mechanical](../hardware/mechanical.md), [specifications](../hardware/specifications.md) |
| 9.3 | Photo | The label of each leg servo, in place, with leg and joint named on a paper slip in the frame. | [servos](../hardware/servos.md) |
| 9.4 | Photo | One servo of each model found on the robot: all sides that can be seen, label, sockets with pin 1. Choose one that comes off without removing its disc. | [servos](../hardware/servos.md) |
| 9.5 | Measure | The same servos: size, weight, mounting holes, shaft and disc. If a servo cannot come off, take its weight from the manufacturer's documents. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts) |
| 9.6 | Measure | Leg cables: length and wire gauge of each piece, which pin joins which, and pins, pitch and latch of each kind of plug. Measure pin to pin only on a piece unplugged at both ends. | [wiring](../hardware/wiring.md) |
| 9.7 | Measure | One leg, between joint axes: hip turn to upper leg, upper leg to lower leg, lower leg to the point of the foot that touches the ground. Compare a second leg. | [mechanical](../hardware/mechanical.md) |
| 9.8 | Measure | On the body: its length, width and height without legs and arm; position of each leg's first axis from the middle of the body. | [mechanical](../hardware/mechanical.md), [specifications](../hardware/specifications.md) |
| 9.9 | Photo | Bearings, plates, standoffs and brackets, laid out flat, one of each kind. | [mechanical](../hardware/mechanical.md) |
| 9.10 | Measure | Thickness and material of each plate; spacing of its free mounting holes; size of each bearing; diameter of the foot tip. | [mechanical](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts) |
| 9.11 | Measure | Weight of one leg, then of every remaining part. The parts must add up to item 2.6; if not, something was missed. | [mechanical](../hardware/mechanical.md) |
| 9.12 | Photo | All parts laid out flat with a ruler, each with a number on a paper slip. Boards lie on their antistatic bags on the grounded mat. | [components](../hardware/components.md) |

This is the last layer without the battery. Compare the list of "must" items with your pictures once more before you put anything back.

## Layers 10 to 12: the way back

With every part photographed and measured, the robot goes together again. This has a page of its own, [refitting and first power-on](refitting-and-first-power-on.md), because you need it however far you took the robot apart.
In [layer 10](refitting-and-first-power-on.md#layer-10-refitting-and-first-power-on-body-still-open) you refit the parts, look for a short, and check voltages and servo positions before anything moves.
In [layer 11](refitting-and-first-power-on.md#layer-11-powered-measurements-body-open) you measure the running robot while the body is open. In [layer 12](refitting-and-first-power-on.md#layer-12-closing-and-last-measurements) the body closes, and the robot stands and walks.

## Questions this plan does not reach

Even a complete teardown leaves some gaps, mostly because the parts concerned must stay closed. Every line of [open questions for the teardown](../overview/open-questions-teardown.md) belongs to an item of the twelve layers, except these:

| Question | Why it is not in the plan |
|---|---|
| Insides of the servos, the lidar, the depth camera and the battery pack; chips hidden under the computer module, a heatsink or a shield | These stay in place and are entered as not findable. Opening them is likely to spoil them, and opening the pack is dangerous. Protection inside the pack is known only if the label or the seller names it. |
| Current with a servo held still against its command | It can ruin the servo; the figure comes from the manufacturer's documents. |
| A sound device that is not in the examined kit | There is no unit to photograph. |
| Height of the center of mass | Item 12.5, in [layer 12](refitting-and-first-power-on.md#layer-12-closing-and-last-measurements), gives its place seen from above only. |
| Annotated pictures, drawings, sums of currents, and comparisons with the maker's schematic, figures and robot model | Desk work, done afterward from the pictures and readings. |
| Questions about the [teardown record](teardown-record.md) itself | They are answered by filling it in. |

Before session B, read the generated list once more: lines may have been added since this table was written. A line that is neither in an item nor in this table needs a new item.

**Next:** [teardown photographs and measurements](teardown-photographs-and-measurements.md), before you take the first picture; then the [teardown record](teardown-record.md), which you fill in while you work. Both, and the way back, are to be read before layer 1.

## Open questions

Two gaps concern your safety and the robot's. About a minute after switch-on, with no program commanding them, all servos of the examined robot [were limp](../api/servo-control.md#holding-force); whether a joint twitches in the first seconds is not known, so keep hands clear every time. And with the maker's programs there is no tried way to fold
the robot down before it is switched off, so support the body and the arm each time. A [posture in which the examined robot stayed](../rebuild/commissioning-joints.md#a-posture-in-which-the-robot-can-be-switched-off) is known, but another program brought it there. The other lines are comparisons and a source still to be entered.

<details>
<summary>Still to be entered on this page</summary>

- TODO(part-document): **Do not start until:** watch the maker's three [assembly videos](../overview/references.md#maker-assembly-videos), above all the one about the wiring, and compare each cable's two ends with layer 6.
- TODO(teardown-measure): **Layer 6:** the maker's manual names M3 x 6 for the top plate and M2.5 for the computer and its standoffs ([list of screws](../hardware/mechanical.md#plates-bearings-and-fasteners)); compare these first, and measure the screws that it does not name.
- TODO(robot-on): establish a safe way to bring the robot with the maker's programs into the [posture on its belly](../rebuild/commissioning-joints.md#a-posture-in-which-the-robot-can-be-switched-off) before switching off, so that less has to be supported. The positions and the way down are known from another program.
- TODO(robot-on): with the robot on a stand and its programs kept from starting, find out whether any joint twitches in the first seconds after switch-on; item 1.8 and layer 10 rely on it. About a minute later all servos [were limp](../api/servo-control.md#holding-force).
- TODO(part-document): enter one public battery-safety document in `data/references.yaml` and link the limits of layer 2 to it.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, power input
  - sheet 1, serial download circuit and buttons
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>6 places cited</summary>

  - section 1.2
  - section 1.3.1.2
  - page 10
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.3.1.1
  - section 1.3.1

  </details>

- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide)): pages 3 and 4
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](../overview/references.md#maker-assembly-videos))
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](../overview/references.md#maker-oled-module-manual))
- [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) ([details](../overview/references.md#nvidia-developer-kit-identification-post))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
