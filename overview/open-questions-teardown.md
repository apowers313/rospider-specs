<!--
title: Open questions for the teardown
description: "What can only be found by opening the robot -- what to photograph and what to measure."
part: overview
status: draft
order: 12
group: For looking things up and contributing
-->
# Open questions for the teardown

Opening the robot answers what no document and no running program can: which parts are fitted, what is printed on them, how the cables run and
how large everything is. Until then many tables of this documentation say "unknown", and a rebuild must work from drawings and the maker's pictures.
This page collects those gaps in two lists, one of things to photograph and one of things to measure. Take them to the bench together with the
[teardown plan](../teardown/teardown-plan.md), which gives the order of work and the safety rules. Look through them before you put a part back, because whatever you miss
means opening the robot again.

The build script of this documentation, `tools/build.py`, gathers both lists from the data files and from the "Open questions" of every page. The examined robot has not
been opened yet, so nothing here has been answered from the inside.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

The power switch alone therefore does not make the robot safe to work on. Before you touch anything inside, support the body and the arm, unplug every outside supply, take the
battery out and check that no voltage is left. The [battery and power gate](../teardown/teardown-plan.md#layer-2-the-battery-and-power-gate) of the plan gives the steps.

## How a question gets its answer

With the robot safe to touch, the work on each point takes the same steps. How any gap gets closed is told on [open questions](open-questions.md#how-a-gap-gets-closed);
in a teardown the plan and a photograph stand in the middle of that way. The drawing follows one point, the model of the lidar, the sensor that measures distances all around.

```mermaid
flowchart TB
  gap["Gap in the data:<br/>lidar model unknown"] -->|build script| list["A line in the list<br/>on this page"]
  list -->|look up the part| plan["Teardown plan,<br/>item 4.2"]
  plan -->|take the lidar off| photo["Photograph of the label,<br/>serial number covered"]
  photo -->|read the print| entry["Model entered in the data,<br/>notes removed from pages"]
  entry -->|build script| gone["The line is gone and<br/>the tables show the model"]
```

The maker's manual and the driver setting say LD19, but the product page says STL-19P. The record of the lidar in `data/components.yaml` therefore
holds "unknown", and the photograph list has a line for it. Item 4.2 of the plan has you take the lidar off
and photograph its label. You enter the model as printed, together with the photograph and with the serial number covered, as
[contributing](../CONTRIBUTING.md#adding-a-fact) describes.

This has two consequences. One photograph often closes several lines: the pages on the lidar and on fitting a new one ask for the same label. So search both lists for a
part while you have it in your hands. And a line that starts with a page is a note on that page. The script does not know when it is answered, so remove the note by hand.

How this is known: the two names of the lidar are Hiwonder's statements; [lidar](../hardware/lidar.md#which-lidar-it-is) weighs them against a measured scan.

## What to look at first

Not every point is worth the same. If your time inside the robot is short, begin with these five, because each decides something for whoever wires, programs or rebuilds it.
The last column gives the item of the [teardown plan](../teardown/teardown-plan.md) that says what to do.

| Look at | It settles | Plan item |
|---|---|---|
| The battery's label, and the path from the battery to the boards | what the pack can deliver, and whether [any fuse or protection](../hardware/power.md#what-is-protected-and-what-is-not) sits in between | 2.2, 6.5 |
| The label of each servo (the motor in a joint), servo 19 first | [which model sits at which joint](../hardware/servos.md#which-model-sits-where), today only inferred | 5.3 for the arm, 9.3 for the legs |
| The name printed on the computer's carrier board (the board that holds the Jetson Nano module) | [whose board it is](../hardware/computer.md#which-carrier-board-you-have), and so whose drawings apply | 7.1 |
| The place of the resistor `R56`, beside the chip `U6` that makes the computer's 5 V, on the control board (the maker's board that drives the servos) | whether that supply [can rise above 5 V](../hardware/power.md#the-computers-supply-can-rise-above-5-v) | 8.3 |
| The last letter on the motion sensor chip `U3` | which data sheet holds: the A and the C type have [different output rates](../hardware/imu.md#at-a-glance) | 8.5 |

The control board matters most of all: if time runs out, the plan has you skip the legs before you skip this board. Read the servo labels where the servos sit, and do not take a
servo off its disc to see one. A servo refitted one tooth further on its disc points the joint the wrong way.

How this is known: what each answer settles stands on the page linked in its row. The choice of the five is this page's own; the plan marks all their items as "must", except 9.3.
The advice on the control board and on the labels is the plan's.

## Find the lines for the part in front of you

For all other points, go through the robot in the order of the plan. The plan works in layers, the stages at which one part after the other comes within reach. The lists are sorted by
file and not by layer, so open both of them and search the page for the words that this table gives for your layer.

| Within reach | Plan layer | Search the lists for |
|---|---|---|
| Battery and charger | 2 | `battery`, `charger`, `power.md` |
| Outside of the closed robot | 3 | `mechanical.md`, `specifications` |
| Lidar, display, gamepad, voice devices | 4 | `lidar`, `display`, `gamepad`, `sound.md`, `voice`, `microphone` |
| Arm and depth camera | 5 | `arm`, `depth-camera`, `gripper`, `servos.md`, `servo-hx` |
| Opened body with all cables | 6 | `cable`, `wiring`, `sensors.md`, `part-dimensions.yaml` |
| Computer and expansion board | 7 | `computer`, `memory`, `expansion` |
| Control board | 8 | `control-board`, `imu.md`, `U3` |
| Legs and frame | 9 | `leg`, `frame`, `servo-models.yaml`, `servo-setup`, `bill-of-materials` |

Two groups of lines belong to no single layer. Those that name `components.md` ask for the label of every part, and those that name `teardown-record.md` ask what you did.

Measure with the battery out unless the plan says otherwise. A few lines do need a powered robot, such as recording the servo bus (the one signal wire that all servos share)
with a logic analyzer. Leave those for layers 10 to 12, in which the robot is refitted and switched on. Some questions stay open even then, because nobody should
open the lidar, the camera, a servo or the battery pack. The plan lists [what it does not reach](../teardown/teardown-plan.md#questions-this-plan-does-not-reach).

## Reference

Here are the two lists to search. Every line begins with the place where its answer belongs, and there are two kinds of place. After a data file come the records that lack the
value, then the field, and after a colon what is known so far, which is a clue and not the answer. After a page comes the section in bold, then what to do.

The number at the head of a list counts points, not lines, because one line can stand for several alike parts.

### Points to photograph

These points need a picture: labels, printed names, chip markings, plugs, and cables as they run before anything is unplugged. Leave serial numbers out of every picture and entry that you publish.

<details>
<summary>Everything to photograph, about 300 points by data file and page</summary>

<!-- BEGIN GENERATED unknowns files=all todos=all how=teardown-photo -->
**Photograph it during the teardown** (289)

- `data/as-examined.yaml` computer-carrier, control-board-revision: the whole record
- `data/as-examined.yaml` computer-carrier, value: printed name and revision; the system names NVIDIA's P3449-0000 revision B00, but that is only what the software was built for
- `data/as-examined.yaml` control-board-revision, value: the text printed on the board; the public schematic is V1.0
- `data/components.yaml` computer-carrier, made by: printed name and revision on the board
- `data/components.yaml` computer-carrier, model
- `data/components.yaml` expansion-board, model: the text printed on the board; the manual shows one marked JetsonAdapter V1.0 on another computer (page 94)
- `data/components.yaml` memory-card, made by: the print on the card
- `data/components.yaml` computer-fan, buzzer, made by
- `data/components.yaml` computer-fan, model: read its label
- `data/components.yaml` battery: the whole record
- `data/components.yaml` battery, made by: the label on the pack
- `data/components.yaml` charger, made by: the label on the charger
- `data/components.yaml` lidar, model: LD19 according to the manual and the driver setting, STL-19P according to the product page
- `data/components.yaml` display, made by: print on the module
- `data/components.yaml` gamepad, made by: the label on the gamepad and on the receiver
- `data/components.yaml` gamepad, model: the label on the gamepad and on the receiver
- `data/components.yaml` six-microphone-array, made by: not part of the examined kit; Hiwonder sells it, and its lesson says that the processing board runs software of iFLYTEK
- `data/hardware/bus-devices.yaml` control-board-display-i2c, address set by: the maker and type of the display module
- `data/hardware/chips.yaml` computer-module-processor, computer-module-memory, computer-module-emmc, computer-module-power-management, computer-module-power-monitor, computer-module-ethernet, computer-module-identity-memory, computer-carrier-usb-hub, radio-card-wifi-bluetooth, control-board-microcontroller, control-board-servo-bus-buffer, control-board-imu, control-board-usb-pd-controller, control-board-computer-supply-converter, control-board-5v-converter, control-board-output-switch-place, control-board-3v3-regulator, control-board-usb-serial, control-board-servo-bus-clamp, control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-usb-protection, control-board-servo-bus-zener, control-board-usb-supply-diode, control-board-servo-bus-supply-diode, control-board-reset-diode, control-board-5v-converter-diode, control-board-3v3-surge-protector, control-board-3v3-fuse, control-board-crystal, marking as read
- `data/hardware/chips.yaml` computer-module-processor, computer-module-memory, computer-module-emmc, computer-module-power-management, computer-module-power-monitor, computer-module-ethernet, computer-module-identity-memory, computer-carrier-usb-hub, radio-card-wifi-bluetooth, package
- `data/hardware/chips.yaml` computer-module-memory, computer-module-identity-memory, part number
- `data/hardware/chips.yaml` computer-module-memory, computer-module-identity-memory, control-board-servo-bus-clamp, control-board-buzzer-transistor, control-board-boot-transistor, control-board-reset-transistor, control-board-usb-supply-diode, control-board-servo-bus-supply-diode, control-board-reset-diode, control-board-5v-converter-diode, control-board-3v3-surge-protector, control-board-crystal, made by
- `data/hardware/chips.yaml` computer-module-emmc, made by: the chip reports the manufacturer number 0x45
- `data/hardware/chips.yaml` control-board-servo-bus-buffer, made by: several companies make this type
- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, voice-device-cable, wires
- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, display-cable, voice-device-cable, antenna-cable, wire colors
- `data/hardware/connections.yaml` lidar-cable, route: from the left end of the expansion board forward to the lidar behind the front of the body
- `data/hardware/connections.yaml` display-cable, antenna-cable, to connector
- `data/hardware/connections.yaml` display-cable, route: from the rear edge of the control board down through the deck and forward to the front plate; the display's socket is at its end on the robot's right
- `data/hardware/connections.yaml` antenna-cable, plug shapes
- `data/hardware/connectors.yaml` computer-carrier-header, computer-carrier-supply, printed label
- `data/hardware/connectors.yaml` computer-carrier-header, pin 1 mark
- `data/hardware/connectors.yaml` computer-carrier-supply, plugged in: by the manual, the cable from the control board's 5 V output
- `data/hardware/connectors.yaml` computer-carrier-usb-device, family: the manual draws a Micro-USB socket and writes of a Type-C port
- `data/hardware/connectors.yaml` computer-carrier-radio-slot, family
- `data/hardware/connectors.yaml` expansion-board-gpio, lidar-connector, depth-camera-connector, control-board-p01, expansion-board-gpio-2, expansion-board-j1, plugged in
- `data/hardware/connectors.yaml` lidar-connector, depth-camera-connector, control-board-dc-in, control-board-servo-sockets, control-board-5v5a-out, control-board-uart, control-board-usb-host, control-board-p01, control-board-p02, latch
- `data/hardware/connectors.yaml` depth-camera-connector, family: the data sheet says only USB 2.0 wafer connector; its photograph shows a white plug with six wires
- `data/hardware/connectors.yaml` control-board-servo-sockets, side: four on the top, and the other six on the bottom, by the solder joints in the maker's photograph
- `data/hardware/connectors.yaml` control-board-servo-sockets, plugged in: one on the top takes the cable of the arm, by the manual
- `data/hardware/connectors.yaml` control-board-5v5a-out, plugged in: by the manual, the cable to the supply socket of the Jetson Nano; on 2026-12-29 a wall supply fed the computer instead
- `data/hardware/connectors.yaml` battery-lead-connector, family: in the maker's wiring video a small black two-way plug in the line, held by a clip; it looks like the JST SM kind with 2.5 mm, but no print can be read
- `data/hardware/connectors.yaml` battery-lead-connector, mates with
- `data/hardware/connectors.yaml` battery-second-lead, family: a black round in-line socket or plug on a black round cable
- `data/hardware/control-board-parts.yaml` part-r56, fitted: drawn as an ordinary part, but without a value
- `data/hardware/control-board-parts.yaml` part-r34, fitted: probably left out: the drawing prints NC first, and the maker's photograph shows a bare place beside D4
- `data/hardware/controls-and-lights.yaml` control-board-rst, control-board-boot, printed label: two buttons beside the power switch; their print cannot be read in the maker's photograph
- `data/hardware/frame-parts.yaml` display-window, turntable-disc-upper, shoulder-foot, shoulder-sleeve, elbow-yoke-43, arm-box, arm-box-cover, elbow-yoke-41, wrist-yoke, camera-bracket, wrist-bracket, gripper-plate, gripper-servo-bracket, gear-link-left, gear-link-right, parallel-link, finger-plate, finger-tip, material
- `data/hardware/part-dimensions.yaml` depth-camera-bracket, box-under-the-deck, horn-driven-hip-and-arm, horn-support-hip, horn-driven-leg, horn-support-leg, horn-support-arm, horn-gripper, material
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, max voltage mv: the carrier board's maker and documents
- `data/hardware/rails.yaml` computer-vdd-5v0-sys, computer-vdd-5v0-hdmi, computer-vdd-1v8-sys, computer-vdd-fan, computer-vdd-usb-vbus, computer-vdd-usb-vbus2, computer-vdd-3v3-sys, computer-vdd-3v3-sd, computer-avdd-io-edp-1v05, computer-vdd-usb-hub-en, source part: the system knows the rail but not the part that makes it
- `data/hardware/rails.yaml` computer-vdd-cpu, computer-vdd-gpu, source part: a converter set by a pulse signal of the processor; the chip does not show in software
- `data/hardware/rails.yaml` control-board-battery, current limit ma: the label of the battery
- `data/hardware/rails.yaml` control-board-battery, limit set by: the label of the battery
- `data/hardware/rails.yaml` control-board-vin, current limit ma: the type and rating printed on S1
- `data/hardware/rails.yaml` control-board-vdda, measure at
- `data/software/storage.yaml` memory-card, removable: where the card slot is on the examined unit and whether the card can be reached without tools; the system does not report the card as removable, but its owner has taken it out and put another one in; how was not recorded
- [hardware/components.md](../hardware/components.md): **All hardware parts:** photograph the label or printed marking of every part and enter the model as printed.
- [hardware/components.md](../hardware/components.md): **All hardware parts:** look on every part whose maker is unknown for a brand, a model number or an approval mark that names its manufacturer.
- [hardware/components.md](../hardware/components.md): **Kits:** lay out and count what came in the box of the examined robot, and enter how many of each item there are. No photograph of its packing list was found, so only the owner can answer it.
- [hardware/components.md](../hardware/components.md): **Photographs:** one picture of all removed parts laid out flat with a ruler, each with a number, and a table under it that gives the name for each number.
- [hardware/computer-under-another-system.md](../hardware/computer-under-another-system.md): **Switch off the search for a start-up chip:** photograph both sides of the computer module and say whether it carries a small flash chip beside the built-in memory, or an empty place for one.
- [hardware/computer.md](../hardware/computer.md): **At a glance:** add rows for the storage card, the radio card, and any fan, heat sink, antenna, USB hub or adapter.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** enter the module's name and part number from its label, with the serial number covered.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** enter the carrier board's printed name, manufacturer, revision and date, and say whether the module's manufacturer makes it too.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** the computer in the robot with every cable plugged in.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** top and bottom of the carrier board, clean and annotated, as `images/computer/computer-top-full-01.jpg` and `images/computer/computer-bottom-full-01.jpg`, with alt text.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** the labels of the module, the radio card and the storage card, with serial numbers and network addresses covered.
- [hardware/computer.md](../hardware/computer.md): **Chips of the carrier board and the radio:** enter the carrier board's chips for USB, network and supply, with their markings as read.
- [hardware/computer.md](../hardware/computer.md): **Connectors:** enter every port and header of the carrier board, with what is plugged into it on the examined robot.
- [hardware/computer.md](../hardware/computer.md): **Supply input:** photograph the round supply socket with the cable from the control board in it, and enter the plug's size and polarity; look for a jumper beside it that chooses between this socket and the small USB socket.
- [hardware/computer.md](../hardware/computer.md): **Wi-Fi and Bluetooth:** enter the radio card's label, its slot and its antenna sockets, with the network addresses covered.
- [hardware/computer.md](../hardware/computer.md): **Storage and working memory:** enter the brand, size and speed class of the storage card, where its slot is, and whether the card comes out without a tool and without taking a part off.
- [hardware/computer.md](../hardware/computer.md): **Temperature sensors and cooling:** photograph the fan at the heat sink, and enter its label, its connector and its number of wires.
- [hardware/computer.md](../hardware/computer.md): **Recovery mode:** show the pins or button for recovery mode on the examined carrier board, and say whether they can be reached in the assembled robot.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** enter every button, jumper and light on the carrier board, with its printed name and each jumper's position as found.
- [hardware/computer.md](../hardware/computer.md): **Which carrier board you have:** find the carrier board's manual and schematic once its maker is known. One example of such a board from another company takes the same module and has a card slot of its own; nothing shows that it is this one.
- [hardware/control-board.md](../hardware/control-board.md): **Identity and photographs:** enter the board's name, revision and date exactly as printed on it, and which side they are on.
- [hardware/control-board.md](../hardware/control-board.md): **Identity and photographs:** compare the board with the maker's schematic: is the printed revision the same, and is every chip in the drawing on the board? Enter each difference as a known problem.
- [hardware/control-board.md](../hardware/control-board.md): **Identity and photographs:** both sides, clean, as `images/control-board/control-board-top-full-01.jpg` and `images/control-board/control-board-bottom-full-01.jpg`, with alt text that says over which edge the board was turned.
- [hardware/control-board.md](../hardware/control-board.md): **Identity and photographs:** annotated copies of both sides, one set with the chips numbered and one with the connectors, buttons and lights numbered.
- [hardware/control-board.md](../hardware/control-board.md): **Identity and photographs:** the board in the robot with every cable still plugged in; one close-up of each chip marking, readable at full size; one of each connector with pin 1 marked.
- [hardware/control-board.md](../hardware/control-board.md): **Chips:** enter the marking as read, the side and the package of every chip, and whether each place in the schematic is fitted. Three places matter most: `R56` beside `U6` (can the computer's supply be raised?), `R34` beside `U2` (what feeds the servo bus buffer? the drawing marks it "NC/0R") and the fuse `F1`.
- [hardware/control-board.md](../hardware/control-board.md): **Connectors:** enter the side, the printed text, the family, the latch, the pin 1 mark and what is plugged in for every connector, including any on the underside.
- [hardware/control-board.md](../hardware/control-board.md): **Battery input and charger jack:** enter which battery terminal is positive, as printed on the examined board.
- [hardware/control-board.md](../hardware/control-board.md): **Finding your way on the board:** read the names of the two buttons above the power switch without glare; by the schematic they are `RST` and `BOOT`. Do not press them.
- [hardware/control-board.md](../hardware/control-board.md): **Finding your way on the board:** enter any connector, unfitted header or row of test points that is not in the schematic.
- [hardware/control-board.md](../hardware/control-board.md): **Known limits:** photograph the print on the side of the power switch `S1`; it settles which switch it is and its rating.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Connector and cable:** photograph the bracket that holds the camera and compare it with the drawing on the rebuild page.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **At a glance:** copy the text of the label, without the serial number: maker, model, revision and light safety class.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **At a glance:** the camera from the front, the back and the sides, with its label and its socket legible.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **At a glance:** the front, annotated: which opening is the color camera, the infrared camera and any light source.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Mounting and axes:** the camera installed on the arm.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Display:** the control board's sockets `P01` and `P02` with the display's cable in them, and the display from front and back with any marking, its text covered. This settles the socket, the type and whether it is the module that the maker sells; the firmware file needs `P02`.
- [hardware/display-and-controls.md](../hardware/display-and-controls.md): **Gamepad:** the gamepad and its receiver with their labels, and the size of the battery cells.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **At a glance:** photograph the examined board from above and at an angle: is it `JetsonAdapter V1.0`, and do its printed pin names agree with the tables here? Enter name, revision and date exactly as printed.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **At a glance:** the board in the robot with every cable plugged in.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **At a glance:** top and bottom, clean and annotated, as `images/expansion-board/expansion-board-top-full-01.jpg` and `images/expansion-board/expansion-board-bottom-full-01.jpg`, with alt text.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **At a glance:** one close-up of each socket with its printed pin names and pin 1 marked.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **How the expansion board works:** enter every part on the underside with its marking as read, or state that there is none.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Sockets and pins:** enter family, latch, pin 1 mark and what is plugged in for every socket, and which of the printed numbers (`P2`, `P3` and `P5` were legible) belongs to which white socket.
- [hardware/imu.md](../hardware/imu.md): **At a glance:** read the full marking on the chip, with the suffix that tells its variant, and compare it with the schematic. The A and the C version have different output rates.
- [hardware/imu.md](../hardware/imu.md): **At a glance:** the chip with a legible marking, and the control board with the chip's place and its pin 1 mark annotated.
- [hardware/imu.md](../hardware/imu.md): **Mounting and axes:** show the chip's own axes, from its document, drawn on a photograph of the installed board.
- [hardware/lidar.md](../hardware/lidar.md): **Which lidar it is:** settle the model from the label; the maker's sources disagree (see known problems).
- [hardware/lidar.md](../hardware/lidar.md): **Socket, position and identity:** enter a row for the bracket that holds the lidar, if there is one, and say whether it is the maker's own part.
- [hardware/lidar.md](../hardware/lidar.md): **Which lidar it is:** copy the text of the label, without the serial number: model, hardware revision, supply and laser class.
- [hardware/lidar.md](../hardware/lidar.md): **Socket, position and identity:** the lidar from the top, the bottom and four sides, with its label and its socket legible.
- [hardware/lidar.md](../hardware/lidar.md): **Mounting and scan direction:** the lidar installed, showing which way its front mark points and what stands in its view.
- [hardware/mechanical.md](../hardware/mechanical.md): **Off the shelf or custom:** find out which of the plates, foot tips, brackets and bearings are catalog parts; the body and the arm have one row each so far.
- [hardware/mechanical.md](../hardware/mechanical.md): **Photographs and drawings:** the robot from six sides with a ruler; name the pose.
- [hardware/mechanical.md](../hardware/mechanical.md): **Photographs and drawings:** one leg and the arm laid flat, straight on, with every joint axis marked and named.
- [hardware/mechanical.md](../hardware/mechanical.md): **Plates, bearings and fasteners:** photograph and count the fasteners of each step, with thread, length and head.
- [hardware/power.md](../hardware/power.md): **Battery and charger:** photograph the pack's label, its plug, and the charger's label with its polarity mark.
- [hardware/power.md](../hardware/power.md): **Battery and charger:** show whether the pack has a protection circuit and a separate plug for its single cells, without opening it.
- [hardware/power.md](../hardware/power.md): **Battery and charger:** enter every plug of the pack and of the charger, with its pins and where pin 1 is.
- [hardware/sensors.md](../hardware/sensors.md): **All sensors:** look for sensors that no document mentions, on every board and inside the body, and enter each one found.
- [hardware/servos.md](../hardware/servos.md): **Sockets of the servos:** confirm for each model which contact is ground, supply and signal and on which side the key is, with a meter at a plugged cable; the entries come from the maker's pictures.
- [hardware/servos.md](../hardware/servos.md): **Which model sits where:** the label of every servo where it sits, without undoing it, servo 19 first. This settles the models.
- [hardware/servos.md](../hardware/servos.md): **Wiring:** the sockets of servos 21 to 24 and the cable between servos 20 and 21. This settles which plug the HX-12H has.
- [hardware/sound.md](../hardware/sound.md): **At a glance:** each device at hand from all sides, with its label, sockets, buttons and lights legible; leave out the serial number.
- [hardware/sound.md](../hardware/sound.md): **At a glance:** the chips of each device at hand, if its case opens with screws; otherwise enter them as not findable.
- [hardware/sound.md](../hardware/sound.md): **Mounting and cable:** show both ends of each device's cable and name the plug types.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** every cable as routed in the closed robot, from each side, before anything is unplugged.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** a close-up of both plugs of every cable, with its numbered tag, the wire colors and pin 1 visible.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** show which socket the depth camera's cable ends in, and its route along the arm.
- [hardware/wiring.md](../hardware/wiring.md): **Servo cables:** show which socket of the control board feeds which leg, with a tag naming the leg on every plug, on both sides of the board.
- [hardware/wiring.md](../hardware/wiring.md): **Servo cables:** show the chain order inside each leg and any splice or adapter in it.
- [hardware/wiring.md](../hardware/wiring.md): **Servo cables:** show how the servos of the arm are chained; if a drawing or video of the maker shows it differently, enter that under "conflict".
- [hardware/wiring.md](../hardware/wiring.md): **Servo cables:** draw a top view of the robot with every servo as a circle with its ID and every chain as a line to its socket.
- [hardware/wiring.md](../hardware/wiring.md): **Wires, colors and lengths:** enter the wire colors of every cable from the close-ups of its plugs.
- [hardware/wiring.md](../hardware/wiring.md): **Wires, colors and lengths:** enter the wire color on each pin of the servo sockets, the battery input and the supply cable to the computer.
- [hardware/wiring.md](../hardware/wiring.md): **Limits:** before the robot is opened, with the battery out, move each joint slowly by hand to both ends of its travel, and photograph and note every cable that is tight or pinched there.
- [overview/system-overview.md](system-overview.md): **What talks to what:** photograph both ends of every cable, above all the display's plug on the control board, and correct the drawing where it differs.
- [rebuild/bill-of-materials.md](../rebuild/bill-of-materials.md): **Servos:** the horns of one servo of each model, and which of them came with the servo.
- [rebuild/bill-of-materials.md](../rebuild/bill-of-materials.md): **Battery and charger:** the pack's label, size, plug and the color of its leads.
- [rebuild/computer-system-image.md](../rebuild/computer-system-image.md): **Switch on the card slot:** read the name of the carrier board, and look for its maker's device tree.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** photograph the underside straight on with a ruler; name the sockets `P1` to `P10`, `P01` and `P02` by their print, and enter any part that sits there.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** take a close picture of the two buttons at the rear end and read which is `RST` and which is `BOOT`.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** photograph `J8`, `DC-IN`, `USB-1`, `S1` and one USB-C socket from the side and read any type name on them.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Copper:** look at a cut edge or an unfilled hole of the board against the light and count the copper layers.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Supply for the computer:** photograph the seven small places between `U4` and `U6`, so close that a part can be told from an empty place, and find `R56`.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Servo bus circuit:** photograph the two resistor places at the end of `U2` with their neighbor diode; which one is empty?
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **How far the model can be trusted:** lay each part taken off the robot beside its drawing here and note every hole or edge that differs.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **What you need:** alloy and finish: is the sheet marked, is the color anodized or painted.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **Room for battery, boards and cables:** the way of the cables along one leg and along the arm, with the clips that hold them and the length left at each joint.
- [rebuild/frame-arm-parts.md](../rebuild/frame-arm-parts.md): **Gripper:** the gear links, parallel links and jaws from the front and from the side beside a ruler; note what is metal and what is plastic, what kind of pin sits in each pivot, whether the jaws are smooth caps or toothed blocks, and what holds them.
- [rebuild/frame-arm-parts.md](../rebuild/frame-arm-parts.md): **Shoulder:** the screws between the two discs, from above with the arm taken off.
- [rebuild/frame-body-parts.md](../rebuild/frame-body-parts.md): **Turntable:** the number on the bearing, and whether clamp ring and tower top hold threads or nuts.
- [rebuild/frame-body-parts.md](../rebuild/frame-body-parts.md): **Plates:** the underside of the deck: is there a box with four ears behind the battery, and what is it.
- [rebuild/frame-leg-parts.md](../rebuild/frame-leg-parts.md): **Lower leg:** the foot from the side and from behind, beside a ruler, and what holds it in the saddle.
- [rebuild/frame-leg-parts.md](../rebuild/frame-leg-parts.md): **Lower leg:** whether the five holes between knee bracket and shin have a thread, and in which part.
- [rebuild/frame-screws-and-fits.md](../rebuild/frame-screws-and-fits.md): **Screws into servo housings:** which screws hold a hip servo from below and a saddle on the front side, short or 28 mm long.
- [rebuild/frame-screws-and-fits.md](../rebuild/frame-screws-and-fits.md): **Put the turntable together on the bench:** what holds the bearing in the middle, and whether the lower disc has nuts or threads.
- [rebuild/frame-screws-and-fits.md](../rebuild/frame-screws-and-fits.md): **Pins of the gripper:** what fills the 2.2 mm between the right gear link and the plate.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Which lidar to order:** copy model and revision from the lidar's label, without the serial number, and note whether the housing has ears.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Wire the camera:** photograph the camera's plug from three sides with a ruler, and measure pitch, cable length and which wire goes where.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **What you need:** both horns and all screws of one hip, one upper leg, one lower leg, servo 19 and servo 24, beside a ruler: thickness, holes, thread, screw length.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **Put the horn on:** the center screws of the horns, for traces of thread lock.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Gamepad:** the labels of gamepad and receiver.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Motion sensor:** the marking of the chip `U3`, which tells the A from the C type, and its place on the board with the printed axes.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Expansion board:** the print beside the 40-pin header of the examined robot's carrier board, which tells the row of the odd pins.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Battery and its lead:** the label of the examined robot's pack: capacity, discharge rate, protection; and both leads with their plugs, each from the side and from the front with a ruler.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Battery and its lead:** the two wire ends taken out of `J8`: bare, tinned or crimped; and the print on the wire.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Where the sockets are:** the six sockets under the control board from the side, with a plug in one of them: which way does the plug go in, and how much height is left to the deck?
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Which way the angled plugs turn:** the right side of the computer with all plugs in: which way the round plug turns its cable, and whether a jumper sits beside the round socket.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Servo cables:** follow every cable from the board to the last servo, and photograph the plugs of servos 20 to 24.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Sensor and display cables:** the display's cable with both plugs and its way through the deck; the antenna leads; the computer's fan with its lead and plug.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Where the sockets are:** the box under the deck behind the battery, most likely a loudspeaker (sizes). In the maker's video a black part with a white label stands there. What is it, and where does its cable go?
- [software/storage-and-boot.md](../software/storage-and-boot.md): **Memory devices:** photograph every removable memory card and its slot, and enter the card's make, capacity and speed class; cover its serial number.
- [software/storage-and-boot.md](../software/storage-and-boot.md): photograph how the computer is put into its recovery mode (which button, pins or jumper, if any).
- [teardown/teardown-record.md](../teardown/teardown-record.md): **The sessions:** enter the dates of the work, how far the teardown went, and which layers of the plan were skipped and why.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Battery and power gate:** state that the pack was looked over and showed none of the stop signs.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Battery and power gate:** state how the pack's leads end (plug, screw terminal or soldered) and how they were disconnected.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Cables unplugged and refitting notes:** enter the numbers of all cables unplugged in each step, and what to watch when refitting.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Photographs taken:** enter every published photograph; list the plan items for which no usable photograph was made.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether any fastener or part was left over, and where it belonged.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Damage and surprises:** list anything broken, worn, replaced or fitted differently than before, and everything that did not go as the plan says.
<!-- END GENERATED -->

</details>

### Points to measure

A picture does not settle the rest. These points need a ruler, a caliper, a scale or a meter: lengths, masses, the spacing of pins, and which contact is joined to which.

<details>
<summary>Everything to measure, about 160 points by data file and page</summary>

<!-- BEGIN GENERATED unknowns files=all todos=all how=teardown-measure -->
**Measure it during the teardown** (167)

- `data/hardware/connections.yaml` computer-supply-cable, control-board-data-cable, depth-camera-cable, lidar-cable, pin order
- `data/hardware/connections.yaml` computer-supply-cable, length mm: no document states it; the two sockets are about 100 mm apart in a straight line
- `data/hardware/connections.yaml` lidar-cable, length mm: the two sockets are about 120 mm apart in a straight line, by the robot model and the maker's pictures
- `data/hardware/connections.yaml` battery-cable, length mm: in the maker's video the plug can be drawn out of the battery bay by about 80 mm
- `data/hardware/connections.yaml` arm-servo-cable, length mm: about 100 mm of it hang out of the body in the maker's video while the arm is off
- `data/hardware/connections.yaml` display-cable, length mm: the two sockets are about 160 mm apart in a straight line, by the robot model and the maker's pictures
- `data/hardware/connections.yaml` leg-1-cable-1, leg-1-cable-2, leg-1-cable-3, leg-2-cable-1, leg-2-cable-2, leg-2-cable-3, leg-3-cable-1, leg-3-cable-2, leg-3-cable-3, leg-4-cable-1, leg-4-cable-2, leg-4-cable-3, leg-5-cable-1, leg-5-cable-2, leg-5-cable-3, leg-6-cable-1, leg-6-cable-2, leg-6-cable-3, turntable-servo-cable, arm-cable-21, arm-cable-22, arm-cable-23, arm-cable-24, length mm: the maker's spare cables are 160 and 200 mm long
- `data/hardware/connections.yaml` antenna-cable, length mm
- `data/hardware/connectors.yaml` computer-carrier-supply, mates with: inner and outer diameter of the plug
- `data/hardware/connectors.yaml` control-board-servo-sockets, pitch mm: by the maker's photograph 2.0 at the four on the top and 2.5 at the six underneath
- `data/hardware/connectors.yaml` control-board-p01, control-board-p02, pitch mm: 2.5 or 2.54, by the maker's photograph
- `data/hardware/connectors.yaml` battery-second-lead, pin 1 mark
- `data/hardware/connectors.yaml` servo-hx-12h-socket, pitch mm: 2.0 if the socket is PH, 2.5 if it is 5264
- `data/hardware/part-dimensions.yaml` depth-camera, depth-camera-bracket, computer-module, control-board, battery-pack, box-under-the-deck, display-module, expansion-board, mass g
- `data/hardware/part-dimensions.yaml` computer-module, mounted
- `data/hardware/pins.yaml` computer-header-08, used by: the lidar only sends, so it needs no data from here
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, signal: whether this contact is 5 V or ground
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, direction
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, voltage mv
- `data/hardware/pins.yaml` lidar-connector-2, used by
- `data/hardware/pins.yaml` expansion-board-i2c-1, goes to: pin 5 or pin 28 of the computer's header
- `data/hardware/pins.yaml` expansion-board-i2c-1, expansion-board-i2c-2, software name: /dev/i2c-1 or /dev/i2c-0
- `data/hardware/pins.yaml` expansion-board-i2c-2, goes to: pin 3 or pin 27 of the computer's header
- `data/hardware/rails.yaml` computer-vdd-ac-bat, computer-vdd-5v0-sys, computer-vdd-5v0-hdmi, computer-vdd-1v8-sys, computer-vdd-fan, computer-vdd-usb-vbus, computer-vdd-usb-vbus2, computer-vdd-3v3-sys, computer-vdd-3v3-sd, computer-avdd-io-edp-1v05, computer-vdd-usb-hub-en, board: on the module or on the carrier board
- `data/hardware/sensor-settings.yaml` lidar-turning-speed, set in: whether the control pin of the lidar is grounded or driven
- `data/hardware/sensor-settings.yaml` lidar-turning-speed, takes effect
- `data/hardware/sensors.yaml` lidar, depth-camera, imu, position measured mm
- `data/hardware/servo-models.yaml` hts-20h, shaft screw: the bore in the maker's 3-D model fits M3; the page of the servo shows its metal horn with five small pan-head screws and names no size
- `data/hardware/specifications.yaml` size-body-length, size-leg-length, size-span-middle-legs, size-front-to-rear-legs-out, size-front-to-rear-standing, size-standing-from-model, size-height-arm-up, size-arm-length, size-gripper-opening, size-gripper-width, mass-robot, measured
- `data/hardware/specifications.yaml` size-standing-from-model: In the same calculation the underside of the body is 76 mm above the floor.
- [hardware/control-board-microcontroller.md](../hardware/control-board-microcontroller.md): **Debug access:** with the battery out, check each hole against the microcontroller's pins with a meter, and enter how it can be reached in the assembled robot.
- [hardware/control-board.md](../hardware/control-board.md): **Connectors:** measure the pitch of every connector and name the plug housing that fits.
- [hardware/control-board.md](../hardware/control-board.md): **Servo sockets:** with the battery out and the data cable pulled, check pin by pin that the same pins of all servo sockets are joined.
- [hardware/control-board.md](../hardware/control-board.md): **Battery input and charger jack:** measure the inner and outer size of the jack and check which contact is positive; the drawing makes the center contact positive.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Mounting and axes:** measure the position of the color lens on that link.
- [hardware/depth-camera.md](../hardware/depth-camera.md): **Connector and cable:** measure the slack of the cable left when the arm is moved by hand to its furthest positions.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Sockets and pins:** measure the pitch of every socket and name the plug housing that fits.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Sockets and pins:** with the battery out and all supply off, find with a meter which header pin each contact leads to. Expected: `IO20`, `IO26`, `IO6`, `IO10` at pins 38, 37, 31 and 19; `RX` and `TX` at 10 and 8; the I2C wires at 3 and 5 or at 27 and 28; the supplies at 1, 2, 4 and 17. It settles the whole pin table and whether both I2C sockets share one bus.
- [hardware/expansion-board.md](../hardware/expansion-board.md): **Power:** with the battery out, find with a meter where each supply pin of the sockets comes from, and whether there is a fuse or regulator in between.
- [hardware/imu.md](../hardware/imu.md): **Mounting and axes:** measure the chip's position on the board and the board's position in the body.
- [hardware/lidar.md](../hardware/lidar.md): **Mounting and scan direction:** measure the position of the scan plane on the body.
- [hardware/lidar.md](../hardware/lidar.md): **Connector and cable:** check that the socket on the lidar has the 1.5 mm pitch of the data sheets. Its cable is an open point of wiring.
- [hardware/lidar.md](../hardware/lidar.md): **Connector and cable:** trace the lidar's 5 V with a meter from the computer's header through the expansion board, and enter the supply on power. So far it is only known that the lidar runs on what the computer gets.
- [hardware/mechanical.md](../hardware/mechanical.md): **Legs:** measure the link lengths of one leg, axis to axis, and the distance from the model's foot point to the real tip.
- [hardware/mechanical.md](../hardware/mechanical.md): **Arm and gripper:** measure the arm's link lengths, axis to axis.
- [hardware/mechanical.md](../hardware/mechanical.md): **Masses:** weigh one leg and the arm, whole and then in the parts that the robot model counts as links.
- [hardware/mechanical.md](../hardware/mechanical.md): **Masses:** find the center of mass of the assembled robot without its battery, by balancing it on a straight edge in two directions; state the pose, and add the battery's share from its mass and position.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` size, thickness, mass and mounting holes with their spacing of the control board.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` size, thickness, mass and mounting holes with their spacing of the computer's carrier board, with its height including the heat sink.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** enter in `data/hardware/part-dimensions.yaml` measured size, thickness and mass of the expansion board (its size and holes stand there from a photograph), with its height above the header it is plugged onto.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** enter size, mass and mounting holes of the battery pack, the lidar, the depth camera and one servo of each model.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** before any board is unscrewed, measure its distances from two named edges of the body and its height, and note which way its printed text faces.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** enter thickness and material of each plate and of the foot tips, and the size of each kind of bearing.
- [hardware/mechanical.md](../hardware/mechanical.md): **Plates, bearings and fasteners:** measure the diameter and spacing of the free mounting holes, from two named edges of their plate.
- [hardware/mechanical.md](../hardware/mechanical.md): **Known limits:** with the battery out, move each leg joint slowly by hand, without force, and measure the angle at which it meets another part. It lies beyond the counts that the servos have reached so far.
- [hardware/mechanical.md](../hardware/mechanical.md): **Size and mounting of boards and parts:** measure the control board's outline, thickness and holes. The figures in the table are worked out from the maker's photograph. The plate that the model calls `imu_link` (63 x 90 mm, four holes 49 x 58 mm apart) is not this board.
- [hardware/power.md](../hardware/power.md): **Battery and charger:** measure the inner and outer size of the charger's plug, check which contact is positive, and compare it with the round supply socket of the computer, with everything unplugged.
- [hardware/power.md](../hardware/power.md): **What is protected, and what is not:** look for a fuse or other protection between the battery and the servos, in the pack, the lead and the board.
- [hardware/sensors.md](../hardware/sensors.md): **Where each one sits:** measure the position of each sensor on the body.
- [hardware/sound.md](../hardware/sound.md): **Mounting and cable:** measure the position of the device on the body once it is mounted.
- [hardware/specifications.md](../hardware/specifications.md): **Size and mass:** measure the drawing's dimensions of the body, and of a leg and the arm laid out straight.
- [hardware/specifications.md](../hardware/specifications.md): **Size and mass:** weigh the whole robot with its battery on a kitchen scale, then without it.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** check with the meter which contact of each supply plug is joined to which at its other end, and enter the wire gauge.
- [hardware/wiring.md](../hardware/wiring.md): **All cables:** trace each wire of the lidar's cable from pin to pin, and note any pin without a wire.
- [hardware/wiring.md](../hardware/wiring.md): **Wires, colors and lengths:** enter for every cable its length between the plugs, number of wires, printed gauge, and which pin joins which from end to end.
- [hardware/wiring.md](../hardware/wiring.md): **Plugs:** for each kind of plug, measure the spacing of the pins, count them and note what holds the plug; name a series only if all three agree with it.
- [rebuild/acceptance-tests.md](../rebuild/acceptance-tests.md): **Shape and size:** mass of the robot, of the battery and of one leg.
- [rebuild/bill-of-materials.md](../rebuild/bill-of-materials.md): **Cables:** length, wire gauge and both plugs of each cable.
- [rebuild/commissioning.md](../rebuild/commissioning.md): **5. Put the horns on at count 500:** compare the side and the thickness of the driven horn at a hip, a leg joint and each joint of the arm with the table.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** measure the board's length, width and thickness, the diameter and spacing of its six holes, and the height of its tallest part on each side.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** measure from two board edges to the middle of each socket, of `S1` and of `U3`, and the height of the board above the body plate.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** measure the room between board and deck under the six sockets, the height of a socket there with its plug, and note which way the mouths look.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Outline, holes and places:** measure the cut-outs of the board at both USB-C sockets, their width along the edge and their depth.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Servo bus circuit:** battery and data cable off: measure the resistance from pin 14 of `U2` to the cathode of `D4`. 0 ohm means that `R34` is fitted.
- [rebuild/control-board-circuit.md](../rebuild/control-board-circuit.md): **Power input:** battery and data cable off: with the knob at its front end, measure from the plus screw of `J8` to the middle contact of a servo socket. Near 0 ohm confirms that the front end is ON.
- [rebuild/control-board-firmware-design.md](../rebuild/control-board-firmware-design.md): **The servo bus:** with a logic analyzer on the servo wire, PE7 and PE8, record one position read and one move of several servos: the time from request to answer, and the pause between two moves.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **What is screwed to what:** thread, length and head of the screw at each line of the table, and whether the thread is in the sheet, in a pressed nut or in a loose nut.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **Room for battery, boards and cables:** length of every standoff; places of the four standoffs of the control board on the deck; size and thickness of the black plate and which holes of the deck its standoffs use.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **Masses:** weigh one upper leg, one lower leg, the arm, the battery and the empty body.
- [rebuild/frame-and-legs.md](../rebuild/frame-and-legs.md): **Check your copy:** play of one knee and one hip at the foot tip, with the servos holding.
- [rebuild/frame-arm-parts.md](../rebuild/frame-arm-parts.md): **Upper arm and forearm:** thickness of one arm box and one cover, and the inside width of each fork.
- [rebuild/frame-body-parts.md](../rebuild/frame-body-parts.md): **Plates:** lay the deck and the bottom plate on paper, draw round them, and measure the spacing of the holes `M`, which of them are used, and of the four standoffs of the control board from the edges.
- [rebuild/frame-body-parts.md](../rebuild/frame-body-parts.md): **Rear frame and top plate:** size and place of the window in the top plate and of the eight M4 holes, inner and outer.
- [rebuild/frame-faces-and-blanks.md](../rebuild/frame-faces-and-blanks.md): **Faces, bends and blanks:** the outside width of one hip bracket and one knee bracket with a caliper, and the inside radius of one bend with a radius gauge.
- [rebuild/frame-leg-parts.md](../rebuild/frame-leg-parts.md): **Upper leg:** the rivets: diameter of the head, length, and whether they come out without damage.
- [rebuild/frame-leg-parts.md](../rebuild/frame-leg-parts.md): **Hip:** the inside width of both forks and the thickness of the sheet with a caliper.
- [rebuild/frame-screws-and-fits.md](../rebuild/frame-screws-and-fits.md): **Screws from sheet to sheet:** the four screws of one foot saddle: thread, length and width of the head, and whether a nut sits inside the saddle.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Fasten the lidar:** count the screws that hold the lidar, measure thread and length, and the distance between them; 28.2 mm confirms a housing without ears. Note the width of the screw's head and the depth at which it sits.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Wire the lidar:** with the battery out and the computer unplugged, measure from header pin 10 to RX and to TX of the lidar socket on the expansion board, and from each contact at the lidar's plug to each contact at the other plug. Note where the lidar's contact 2 goes.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Wire the lidar:** measure pitch and width of the plug at the expansion board, and the length of the cable.
- [rebuild/lidar-and-camera-integration.md](../rebuild/lidar-and-camera-integration.md): **Make the camera bracket:** measure thickness, hole distances and material of the bracket, and the depth of the threads in the camera's back.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **What you need:** count the teeth of the driven shaft of one servo of each model whose horn is off.
- [rebuild/servo-setup.md](../rebuild/servo-setup.md): **Horns that fit the leg forks:** with a caliper, the width over both horns of one hip servo and of one lower leg servo.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Display:** the window, the two screws, the way up and the cable (length, plugs, which pin goes where), compared with the sizes from the model on this page.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Expansion board:** outline, holes, height over the header and pitch of each socket, to check the sizes from the photograph.
- [rebuild/small-devices-integration.md](../rebuild/small-devices-integration.md): **Expansion board:** with the supply off, the resistance from each key line to 3.3 V, from the light's line to the light, and every joint of `Q1`, `Q2` and `R1` to `R5`. This gives the maker's circuit.
- [rebuild/voice-devices.md](../rebuild/voice-devices.md): **WonderEcho Pro:** size of the WonderEcho Pro, the spacing of its four holes and of the inner holes in the top plate.
- [rebuild/wiring-harness-tests.md](../rebuild/wiring-harness-tests.md): **Prove before you join:** pack unplugged: resistance from the minus screw of `J8` to bare metal of the body, and to a standoff in one of the two inner holes of the control board.
- [rebuild/wiring-harness-tests.md](../rebuild/wiring-harness-tests.md): **Check your copy:** pack unplugged, data cable out, `S1` on: the resistance between the two screws of `J8` after a minute, and the values of step 2 at one leg and at servo 24.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Battery and its lead:** length, width, height and mass of the pack, and the contacts of the plug: distance, width and which one is plus.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Where the sockets are:** height of the control board, the computer, the expansion board and the top plate over the deck, and the distance of each board from the front edge of the deck.
- [rebuild/wiring-harness.md](../rebuild/wiring-harness.md): **Supply of the computer:** inner and outer size of the round plug, which contact is plus, resistance of the cable from end to end, and from each CC contact of its USB-C plug to ground.
- [teardown/teardown-plan.md](../teardown/teardown-plan.md): **Layer 6:** the maker's manual names M3 x 6 for the top plate and M2.5 for the computer and its standoffs (list of screws); compare these first, and measure the screws that it does not name.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **The sessions:** enter the instruments used (caliper, scale, meter, clamp meter, oscilloscope, logic analyzer) with their stated accuracy.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Battery and power gate:** state that pack and cell voltages were read and were in the allowed range.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Battery and power gate:** state that the check at the battery connection was made with the pack out and the power switch on, and list the points checked at each board before anything was unplugged from it.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Steps and fasteners:** enter every group of fasteners, with the length measured by caliper.
- [teardown/teardown-record.md](../teardown/teardown-record.md): **Checks after refitting:** state whether the resistance check found a short on any supply before the pack was fitted.
<!-- END GENERATED -->

</details>

**Next:** the [teardown plan](../teardown/teardown-plan.md), for the safety rules and the order of work; then the [teardown record](../teardown/teardown-record.md), where you write down
what you did. The lists for other occasions are on [open questions](open-questions.md).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic))
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1)): section 1.3.1.2 (the plug behind the cover)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
