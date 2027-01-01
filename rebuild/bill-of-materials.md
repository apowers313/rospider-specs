<!--
title: Bill of materials
description: "Everything one robot needs, with type, number and what a replacement must keep -- boards, servos, sensors, power, metal parts, cables, screws, accessories and programs, and what is not known about each."
part: rebuild
status: draft
order: 2
group: Start here
-->
# Bill of materials

The bill of materials holds everything that one robot takes: 24 servos, a computer, sensors, a battery, a metal frame, cables and programs. Most of it you buy or
download. The frame, the control board and the small expansion board on the computer's header are the maker's own designs, so plan to make them, and
to write the control board's program. The other pages of this part build on these parts, and [what a rebuild takes](rebuild-overview.md) gives the order of
the work. Remember one rule: a part of yours may differ from the original in everything except the few properties that its neighbors rely on. Each table
names them in its last column.

The list rests on the maker's packing list, manual, schematic, robot model and code, and on readings of the examined robot, an Advanced kit. **That robot has not been taken apart,**
so screws, standoffs, cable lengths and the labels of battery and servos are open. Nobody has built a robot from this list yet. Prices and shops are left out, because they change.

The drawing shows which parts must fit each other. The label on a line says in what the two must agree, and a thick border marks the maker's own designs, which you have to make.

```mermaid
flowchart LR
  battery[Battery pack] -- "room in<br/>the belly" --- frame[Body, legs, arm]
  battery -- "at most<br/>12.6 V" --- board["Control board<br/>and its program"]
  board -- "battery voltage,<br/>servo bus" --- servos[24 servos]
  frame -- "housings, horns,<br/>screw holes" --- servos
  board -- "serial packets" --- programs["Robot's programs,<br/>on the computer"]
  board -- "5 V, at<br/>least 5 A" --- computer["Computer module<br/>on its carrier board"]
  programs -- "USB numbers" --- camera[Depth camera]
  computer -- "40-pin<br/>header" --- small[Expansion board]
  small -- "5 V, ground,<br/>data" --- lidar[Lidar]
  classDef own stroke-width:4px
  class board,frame,small own
```

## How one part decides the next

Follow the battery's voltage through the list. A full pack has 12.6 V, and the control board, the maker's board that drives the servos, hands this voltage on to its servo
sockets as it is. So every servo must be made for it, and one made for 6 to 8.4 V would be destroyed. The servos are bus servos, motors with their own electronics that share one signal wire. They are
also part of the frame: the metal brackets are screwed to their housings and to their horns, the discs on their shafts.

The brackets set the distances between the joint axes, and the walking program reckons with fixed values for these distances. Like the robot's other programs it uses
ROS 2, the messaging system through which they talk to each other. All of them run on the computer in a container, a closed-off second system built for a 64-bit ARM processor. Their orders to the servos
travel as packets to the control board, whose own program must read exactly the same layout. The computer gets its 5 V from that board, and so in the end from the battery.

This has three consequences:

- You can exchange one part alone only if the new one keeps what its row names under "What a replacement must keep".
- The servos decide the brackets, so have them in hand before you cut metal.
- The frame limits the battery. The pack must go into the belly, and a pack of round cells with the 6000 mAh that the maker states is too large for it.

How this is known: the voltage path from the [maker's schematic](../overview/references.md#maker-schematic) sheet 2, the rest from the pages that the
[reference table](#reference) names for each part.

## What to order first

Order the servos, the computer and the sensors first. Their real sizes decide holes and plugs, and you can [check them](#check-your-copy) before any metal is cut. Leave the screws until you have
measured your servos and sheets.

The maker's [kit without a computer](../overview/as-examined.md#kits-and-computers-on-sale) gives you the frame, the control board, the servos and the lidar at once, and so spares you
[the parts that are hard to make](rebuild-overview.md#what-is-bought-what-is-made-what-is-written).

How this is known: the kit without a computer from the maker's [product page](../overview/references.md#maker-product-page) and packing list; the order of buying is this spec's advice.

## How to read the list

Nine tables follow, one for each kind of part. A column "Get it by" stands only where the rows differ in it. *Buying* means a catalog product, or a download. *Making* means that no such product
exists or that the maker does not sell it alone. *Writing* means a program. Read the last column before you choose another type.

The notes under a table say what is not known of a part and what is this spec's advice instead of a fact about the original. The [reference table](#reference) gives for every row the
number, the page that describes the part, and what the row rests on.

## Boards and computer

Six boards and cards make up the computer and its link to the servos. Two of them you make, the control board and the expansion board. The computer comes in two pieces: the module, a small board with
processor and memory, and the carrier board under it, which gives it its sockets. Choose these two together, because the original runs from a memory card in a slot of the
carrier, and not every carrier has one.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,get_by,specification,must_keep where=group:boards -->
| Part | Quantity | Get it by | Specification | What a replacement must keep |
|---|---|---|---|---|
| Control board | 1 | making | Board of 99.5 x 77 mm with parts on both faces (the number of copper layers is not known), an STM32F407VET6, a QMI8658 motion sensor, a CH9102F USB serial chip, two step-down converters and ten servo sockets, after the maker's schematic V1.0. | The serial packets at 1000000 baud, the USB numbers 1a86:55d4, the direction of the motion sensor's axes in the robot, battery voltage on the servo sockets and 5 V with at least 5 A for the computer. |
| Computer module | 1 | buying | NVIDIA Jetson Nano P3448-0002, 4 GB memory, 16 GB built-in storage, with its heat sink. | A 64-bit ARM processor, because the container and its closed libraries are built for it; 4 GB of memory; the 40-pin header functions of the carrier. |
| Carrier board under the computer module | 1 | buying | Carrier for the Jetson Nano module in the outline of NVIDIA's P3449-B01, with a 40-pin header, four USB sockets, a round 5 V socket, a slot for a radio card and, for the module with built-in storage, a memory card slot of its own. | The 40-pin header with serial port, I2C and signal pins in NVIDIA's places; the card slot on the controller SDMMC3, if the robot is to run from a card as the original does; a USB socket for the camera and one for the control board. |
| Expansion board on the 40-pin header | 1 | making | Small board with a 40-way socket, two push buttons on header pins 22 and 7, a light on pin 18, all three active low, and a four-way socket with 5 V, ground, RX and TX for the lidar. | Those five signal pins and their levels. The four white sockets for added devices can be left out. |
| Wi-Fi and Bluetooth card | 1 | buying | Card with the chip Realtek RTL8822CE for an M.2 Key E slot, with two antennas. | A chip that the kernel 4.9 of the computer has a driver for and that can open a hotspot. The band is your choice. |
| Memory card | 1 | buying | SD or microSD card, 64 GB, to fit the slot of the carrier. | At least 64 GB: about 50 GiB are in use on the examined robot. |

- **Control board:** The maker publishes the schematic, but no board layout and no list of parts. This spec's own list to order from is at the end of the page rebuild/control-board-nets-and-parts.md. Whether the maker sells the board alone has not been asked.
- **Computer module:** The maker's installation pictures show NVIDIA's developer kit instead, whose card slot is on the module. A robot of that kind was not examined. Make sure that a heat sink made for this module comes with it, because a module can be sold bare. The one in the maker's assembly pictures is black, has fins along its length and stays below the top plate; its type and height are not known. Measure yours before you make the posts: module, carrier, heat sink and their posts share 36.7 mm between black plate and top plate, and the top plate is cut open above the heat sink. The examined computer has a fan that reports its speed, but its type and its way of fastening have not been seen, and the assembly pictures show the heat sink bare. If you begin without one, watch the temperatures.
- **Carrier board under the computer module:** The one on the examined robot has not been identified. A carrier of the same description is sold by Waveshare under the name JETSON-NANO-DEV-KIT; nothing shows that the robot has that one. Whatever you choose, read its round socket (size and polarity), its hole pattern and its detect pin of the card slot from its own documents before you make the supply cable, the black plate and the device tree. The black plate of the original is drilled for a hole pattern of 86.0 x 58.0 mm. Reasoning: The running system uses a card slot on the module's third card controller, which leads to the carrier, while NVIDIA's own carrier has no slot.
- **Expansion board on the 40-pin header:** No schematic of it is public. The maker uses the same board, printed JetsonAdapter V1.0, on other robots. For your own, any small P-channel MOSFET for logic levels drives the light, and a 40-way socket 8.5 mm high, pushed home, puts the board's underside about 11 mm over the computer's carrier board; in the maker's side view the original stands about 14 mm over it, not pushed fully home (inferred). Both heights work. The spacers follow the one you choose.
- **Wi-Fi and Bluetooth card:** Any card with this chip will do; which one the robot has, and the plugs of its antennas, have not been seen. Buy card, leads and antennas together, so that their plugs fit.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The parts on the control board, chips and transistors with their diodes, coils, resistors and capacitors, are summed up in [one list to order from](control-board-nets-and-parts.md#one-list-to-order-from). The expansion board needs so few parts that they fit into the next table. Its [circuit](small-devices-integration.md#a-circuit-that-does-this) is this spec's own. "Active low" in its row means that a button
or light is on while its pin is at ground level.

| Part of the expansion board | How many | What to order (proposal) |
|---|---|---|
| socket for the 40-pin header | 1 | 2 x 20 contacts, 2.54 mm, body 8.5 mm high, for the underside |
| push button | 2 | 6 x 6 mm |
| light | 1 | blue, small chip type |
| transistor | 1 | P-channel MOSFET that is fully on at 3.3 V between gate and source |
| resistor | 4 | two of 4.7 kiloohm at the buttons, one of 10 kiloohm, one of 100 ohm at the light |
| socket for the lidar | 1 | JST ZH, four contacts, 1.5 mm |
| white sockets for added devices | 4, or none | Molex 5264 kind, upright, four contacts, 2.5 mm: 5267-04A (inferred; [compare a plug first](../hardware/expansion-board.md#sockets-and-pins)) |

How this is known: the computer module, the radio card and the memory card were measured, that is, they named themselves to the running system. The control board is from the maker's schematic and the
expansion board from the maker's code. The carrier board is inferred. The parts of the expansion board follow from this spec's circuit, and the two kinds of socket from a photograph of the maker's board.

## Servos

The control board drives 24 servos, and nineteen of them are alike, so keep a spare of that model, the HX-35H. Take care with the HX-12H: it is also described in a version for a lower voltage, which this robot would
destroy ([the two statements](../hardware/servos.md#the-maker-states-two-supply-voltages-for-the-hx-12h-servo)). All servos and horns are bought. "At stall" means the turning force of a servo that is blocked, and 1000 counts are the
steps into which a servo divides its 240 degrees.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,specification,must_keep where=group:servos -->
| Part | Quantity | Specification | What a replacement must keep |
|---|---|---|---|
| Bus servo HX-35H | 19 | Hiwonder HX-35H: 9 to 12.6 V, 3.43 N m at stall, shafts at the front and at the back, two 5264 sockets. For all 18 leg joints and servo 20 of the arm. | The bus protocol at 115200 baud, 1000 counts over 240 degrees, the sense of rotation, the housing and its screw holes. |
| Bus servo HTS-20H | 1 | Hiwonder HTS-20H: 9 to 12.6 V, 1.96 N m at stall, one shaft, ears for screws, PH2.0 sockets. For servo 19 under the arm's turntable. | As the HX-35H, and the ears by which it is fixed in the body. |
| Bus servo HX-12H | 4 | Hiwonder HX-12H, the version for 9 to 12.6 V: 1.18 N m at stall, shafts at the front and at the back. For servos 21 to 24 of the arm. | As the HX-35H. Ask for the supply voltage before ordering: the shop page describes a version for 6 to 8.4 V, which this robot would destroy. |
| Servo horns | 45, by the robot model | Round horns, 19 to 20 mm across, with screw holes on a circle of 14 mm: one on the driven shaft of each servo, one on the free shaft of each HX-35H and of servos 21 and 22. The sizes are in the note. | The spline of the servo, the hole circle and the thickness, which sets the width of the brackets. |

- **Bus servo HX-35H:** Reasoning: The maker names the three models for the robot; which one sits where follows from the housings in its robot model. No label on the examined robot has been read.
- **Bus servo HTS-20H:** Reasoning: The one housing of this shape in the maker's robot model sits under the turntable. No label has been read.
- **Bus servo HX-12H:** Its sockets are 5264 by the manual and PH2.0 by the shop page. Look at the servo that you got before you order the last four cables of the arm. Reasoning: Housings of this size in the maker's robot model, and the other temperature limit and voltage steps that servos 21 to 24 reported.
- **Servo horns:** Diameter and thickness in the robot model. Hips and servo 20: 19.0 x 5.5 mm driven, 20.0 x 5.8 mm free. Upper and lower legs: 19.5 x 5.0 mm driven, 19.5 x 3.5 mm free. Servos 21 and 22: 19.0 x 5.5 mm driven, 19.4 x 4.5 mm free. Servos 19, 23 and 24: one driven horn. Counted in the maker's meshes: 12 at the hips, 24 at the other leg joints, 9 in the arm and gripper. The 24 thin ones of the upper and lower legs are in no shop package that was found: turn them, or use the horns that come with the HX-35H and make the leg forks as wide as one servo with both horns measures. That is 39.0 to 41.0 mm by three figures that do not agree, in place of 38.1 mm; see rebuild/servo-setup.md. The horn of servo 19 must be ordered apart from its servo: article 21100041 on the product page of the HTS-20H, one horn with four holes and five screws. Reasoning: Read as separate round bodies in the meshes of the maker's robot model; the article number stands in the data of the product page.
<!-- END GENERATED -->

Each HX-35H and servos 21 and 22 take two horns, one at the front and one at the back; servos 19, 23 and 24 take one. What each model is sold with is on [servo set-up](servo-setup.md#what-you-need), so look there before you
order horns separately. By the stated masses the servos weigh 1.19 kg together, more than a third of the robot. What a servo needs in current, and what the battery can give, is on [power](../hardware/power.md#budget).

How this is known: inferred, which model sits where and the horns too, from the maker's robot model and what the servos reported. The masses are from the servos' manuals and the maker's 3.2 kg for the whole robot, as listed on
[frame and legs](frame-and-legs.md#masses).

## Sensors and display

The servos move the robot; the lidar, a laser scanner that measures distances all around, and the depth camera let it see. The display shows text on the front. All three are bought, one of each.
Only the camera must be exactly this product, because its driver uses a closed library that looks for it.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,specification,must_keep where=group:sensors -->
| Part | Specification | What a replacement must keep |
|---|---|---|
| Lidar | LDROBOT LD19 by the maker's manual, STL-19P by its product page; the scans of the examined robot fit the STL-19P better. Order one whose housing has no ears for screws: the four holes of the deck fit no other. | The 47-byte packets at 230400 baud, 3.3 V signals, about 10 turns a second, and a housing of 38.6 x 38.6 mm without ears. |
| Depth camera with its bracket | Deptrum Aurora 930, sold by Hiwonder as Aurora930 Pro; the bracket is the maker's. | The USB numbers 3251:1930, because the closed driver library looks for them, and the two screw holes in the rear, 45.0 mm apart, to which the bracket is fastened. |
| Display | OLED module of 128 x 32 dots with an SSD1306 chip, I2C, address 0x3C, supply 5 V. The maker's own has the order number 21090039. | Chip type, size and address, unless the firmware is written for another. Its I2C lines must not pull up to 5 V. |

- **Lidar:** Without ears are known the LD19, for which no order number was found, so ask the seller, and LDROBOT's LD06, whose shape the maker's robot model draws. The LD06 runs with the same driver and the same settings; the driver's product name can stay LDLiDAR_LD19. If the seller has no STL-19P without ears, order the LD06, the one that is sold by its name. Which one the examined robot carries has not been read off its label.
- **Depth camera with its bracket:** The Starter kit has a color camera without depth instead.
- **Display:** Reasoning: The published firmware file starts a display of this kind, and the maker sells one of the size drawn in its robot model; the module itself has not been looked at.
<!-- END GENERATED -->

Before you order the lidar, read [which lidar to order](lidar-and-camera-integration.md#which-lidar-to-order): the body as the maker drew it has no place for one with ears for screws.
The motion sensor is not in the table, because it is a chip on the control board.

How this is known: the camera was measured, the lidar is from the maker's document, and the display is inferred.

## Battery and charger

One battery feeds everything above. Buy the pack by its size first, because it must go into the closed bay in the robot's belly. Buy a charger that ends the charge by itself, because nothing in the robot does.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,specification,must_keep where=group:power -->
| Part | Specification | What a replacement must keep |
|---|---|---|
| Battery pack | Three lithium cells in a row, 11.1 V, able to give 15 A without a break by the data sheet of the cells and to be charged with 2 A, up to about 3500 mAh in round cells, with its plug fitted and a protection circuit that watches every single cell, stops an overcharge, trips at 20 to 30 A and cuts off at 7.5 to 8.4 V; most simply three round cells of 18 mm diameter side by side. | At most 12.6 V when full; at most 71 x 63 x 27 mm without leads and plug, the room under the body's bottom cover. |
| Charger | Lithium charger for three cells, 12.6 V, 2 A, round plug 5.5 x 2.5 mm, plus in the middle. | All of it, and the charger must end the charge by itself: nothing on the control board does. |

- **Battery pack:** The maker states 6000 mAh and 10 A; a pack of that capacity made of round cells does not go into the room, a flat one might. The protection circuit and its limits are this spec's advice: the control board has no fuse, and the 15 A fuse in the battery lead ends a lasting overload that the pack lets pass. The pack in the maker's wiring video is labeled 3500 mAh, 5C, has three round cells and measures about 70 x 57 x 19 mm; its plug is described on rebuild/wiring-harness.md.
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

The charger brings a danger of its own, because its plug may also fit the computer:

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->

So mark both sockets before the first charge. The other hazards of charging are on
[hazards](../overview/hazards.md#before-you-charge-or-plug-in-a-cable). How to choose the pack and its plug is on [wiring harness](wiring-harness.md#battery-and-its-lead).

How this is known: the maker's documents; the room for the pack was worked out from its robot model. That the charger's plug fits the computer is inferred.

## Metal parts

The frame carries the parts above, and it is the largest piece of work. Its axes and lengths are known to a tenth of a millimeter from the robot model, and every plate has a drawing.

Body, leg brackets and arm are what you make, and so are the finger tips and the two plates at the end. The other rows are the metal and the small parts that you need for them.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,get_by,specification,must_keep where=group:mechanics -->
| Part | Quantity | Get it by | Specification | What a replacement must keep |
|---|---|---|---|---|
| Body | 1 | making | Shell of anodized aluminum sheet, 223 x 167 x 119 mm, that holds six hip servos, the turntable servo, the boards, the battery and the lidar, with a top plate and a bottom cover. | The places of the seven servo axes and of the lidar; room for the stack of boards and for the battery. |
| Leg brackets | 6 sets of 3 | making | Hip bracket, upper leg and lower leg with foot, of aluminum sheet; every sheet part is the same on all six legs, only the servo turns its driven side to the front. | 45.0, 77.1 and 124.6 mm between the axes and to the foot tip, and the right angle between the two leg servos at count 500. |
| Arm brackets, turntable and gripper | 1 set | making | Turntable, four links and a gripper with two geared jaws; a bracket on the last link before the wrist carries the camera. | 43.0, 80.0, 80.6 and 49.6 mm between the axes, and a gripper that is 2 to 3 cm open at count 500. |
| Sheet metal for all plates and brackets | about 0.3 square meters of 1.5 mm; 0.02 of 1.0 mm; 0.01 each of 2.0 and 3.0 mm | buying | Aluminum that can be bent, for 33 kinds of sheet part, 74 pieces in all; the 3.0 mm for the links of the gripper. The pieces are listed one by one on the pages with their drawings. | The thickness, because the forks are measured between the inner faces and the screws are short. |
| Ball bearing of the turntable | 1 | buying | Thin ball bearing, 45 mm inside, 55 mm outside, 6 mm high; this size is sold under the number 6709. | All three sizes. It carries the whole arm. |
| Push rivets of the upper leg covers | 24 | buying | For holes of 3.2 mm and 3.0 mm of metal, head about 6 mm; four on each leg. | The hole size. Screws with nuts serve as well if they clear the servo. |
| Foot tips | 6 | buying or making | Half balls of rubber, 18 mm in diameter, one on each foot. | The height, which is part of the 124.6 mm from the knee axis to the tip, and grip: the walk depends on it. |
| Finger tips of the gripper | 2 | making | Jaws of 9.0 x 11.7 x 21.5 mm, solid, with a pocket for the two finger plates; left and right are the same part. Teeth and two cross holes of 2 mm are by the robot model only; the maker's photograph shows a smooth cap. | The pocket and the face that touches the object, which sets the gap between the jaws. |
| Black plate under the computer, and antenna plate | 1 each | making | Plate of about 94 x 76 mm with two windows and two hole patterns of 86.0 x 58.0 mm; narrow strip with two M2.5 holes 58 mm apart for the antennas. | Both hole patterns, room for the plugs of the control board below, and no metal around the antennas. |

- **Body:** The maker publishes only the surface meshes of its robot model, no drawing of a plate.
- **Sheet metal for all plates and brackets:** The areas include waste and are estimated from the drawings. The maker names an anodized aluminum alloy, but not which. Reasoning: Thickness and number of the parts read in the meshes of the maker's robot model.
- **Ball bearing of the turntable:** Reasoning: Drawn as a body of its own in the maker's robot model; the number follows from the size and was not read on the part.
- **Push rivets of the upper leg covers:** Reasoning: Drawn as separate bodies of two parts each in the maker's robot model.
- **Foot tips:** The maker states no material. On the examined robot the tip is a self-adhesive dome that sticks to the foot saddle (reported by its owner; not photographed yet), so a stick-on bumper foot of the same size can replace it. A half ball of rubber with an M3 screw molded into its back also fits the drawn hole of 3.6 mm (a proposal). Judge the rubber by its result: the robot must go 56 to 57 mm with a step of the setting stride 40 on a hard floor, as on rebuild/acceptance-tests.md. Reasoning: Shape and size from the maker's robot model.
- **Finger tips of the gripper:** The material is not known. A flexible plastic from a 3-D printer will do (a proposal).
- **Black plate under the computer, and antenna plate:** The robot model lacks both. The sizes were read off pictures, within 2 to 3 mm. The thickness of the black plate is not known: take 2 mm (a proposal), and count it in the height of the stack. The shape of the strip cannot be seen, so make it to fit your antennas.
<!-- END GENERATED -->

If a length between two axes is wrong, the feet do not go where the walking program sends them, so these lengths matter more than the look of a plate. How to make and check the parts is on [frame and legs](frame-and-legs.md).

How this is known: body, legs and arm from the maker's code, that is, its robot model; the black plate and the antenna plate from the maker's document. The sheet metal, the bearing, the rivets and the foot tips are inferred.

## Cables

With the frame and the boards at hand, the cables join them. Twenty-four short cables feed the servos, one to each, and eight more run between the boards and devices. Six of these eight stand in the table; the antenna leads come with the radio card and its antennas, the voice device's cable with that device.
Names such as `J8` and `P02` are those of the maker's drawing of the control board. AWG is a scale of wire thickness in which a smaller number means a thicker wire.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,get_by,specification,must_keep where=group:cables -->
| Part | Quantity | Get it by | Specification | What a replacement must keep |
|---|---|---|---|---|
| Servo cables | 24 | buying | Three wires, straight; plugs 5264 at the HX-35H and PH2.0 at the HTS-20H; 160 and 200 mm are the lengths of the maker's spares. | Ground, supply, signal in this order at both ends, and a wire that carries 3 A for each stalled servo behind it. |
| Supply cable of the computer | 1 | buying or making | USB-C plug to a round plug for the carrier's 5 V socket, both angled, 250 mm. NVIDIA's carrier takes 5.5 x 2.1 mm, plus in the middle. | 5 A; no chip in the USB-C plug that asks for a higher voltage; the polarity of the carrier in use, measured at its socket before the cable is made or plugged in. |
| Data cable of the control board | 1 | buying | USB-A to USB-C, USB 2.0, with data lines, both plugs angled, about 220 mm long; the original has a ferrite sleeve near the USB-A plug. | Data lines; many charging cables have none. |
| Cable of the depth camera | 1 | buying | USB-A to the camera's socket, 550 mm, soft enough to follow the arm. | The length: it has to reach the camera in every pose of the arm. |
| Cable of the lidar | 1 | buying or making | Four-way ZH plug, 1.5 mm, at the lidar, and by its shape the same at the expansion board; 250 mm (advice); 5 V, ground and data are needed. | Go by the names of the contacts, not their order: the two sockets are not laid out alike. The lidar's Tx goes to the contact that leads to pin 10 of the computer's header. |
| Cable of the display | 1 | buying or making | Four wires: 5 V, ground, SDA, SCL; 200 to 250 mm. | It ends in the header P02, the one whose bus the firmware uses. |
| Battery lead | 1 | making | Red and black wire from a plug for the pack to the screw terminal J8 of the control board; add a fuse of 15 A near the pack. | Red to the screw next to the charger jack (plus); a wire for 15 A or more, AWG 16 or thicker. |
| Small parts for the cables | 1 set | buying | One pair of plugs for the battery, two contacts, keyed, for 15 A or more; one fuse of 15 A, for example a mini blade fuse, with an in-line holder, for 32 V or more; two ferrules for J8; edge guard or sleeve for wires that pass sheet metal; two or more cable ties 2.5 mm wide. | The rating of 15 A of plugs, holder and wire. The plug need not fit an original pack. |

- **Servo cables:** 24, because every servo has exactly one cable that comes from the board or from the servo before it. AWG 22 between two 5264 plugs is this spec's advice, since their maker allows 3 A with it; a cable with a PH2.0 plug takes AWG 24 at most. Which plug the HX-12H and the sockets of the control board have, and the original lengths, have not been read. Reasoning: The number follows from one bus with a chain; the plugs and lengths are those the maker names for its servos and spare cables.
- **Cable of the display:** The maker's display module is sold with a four-wire cable that has the same white plug at both ends. Its length is not stated, so check that it reaches.
- **Battery lead:** The fuse and the gauge are this spec's advice, and a fuse that blows makes the robot drop; no fuse was found in the original's drawing, and its wire has not been measured.
- **Small parts for the cables:** All but the ties are this spec's advice. The plug of the maker's pack is a small black one with a clip that was not identified. Reasoning: The fuse is this spec's addition, and the ratings follow from it; ties are seen on the arm in the maker's videos.
<!-- END GENERATED -->

Look twice at three rows. The supply cable can destroy the computer if its polarity or its voltage is wrong. The battery lead carries the current of the whole robot, so it needs the thick wire and the fuse. The lidar's cable does not run contact to contact, so wire it by the names. Routes, thickness and the order names of the plugs are on
[wiring harness](wiring-harness.md#what-you-need).

How this is known: the maker's documents, the display's cable from the maker's schematic. The number and the plugs of the servo cables are inferred. No cable of the examined robot has been measured.

## Screws and standoffs

Screws hold the metal, the servos and the boards together, and they are the least known group of this list. The maker's manual names only those that an owner loosens. The others were counted from the holes in the robot model, so buy them after you have measured your servos and sheets. Standoffs are the posts that keep one board above another.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,get_by,specification,must_keep where=group:fasteners -->
| Part | Quantity | Get it by | Specification | What a replacement must keep |
|---|---|---|---|---|
| Posts under the turntable servo | 4 | buying or making | Posts 19.6 mm high for the holes of 4.3 mm in the deck; the ears of servo 19, with open slots 4.5 mm wide, lie on them. In the maker's pictures they are six-sided brass standoffs with silver screws from above. | The height, which sets the turntable's place: too high a post lifts the inner ring of the bearing and strains it. And the width: the two rear posts stand in the cut of the control board's front edge, so they may be 6 mm wide at most, with a flat side toward the board. |
| Window and screws of the display | 1 window, 2 spacers, 2 screws, 2 nuts | buying or making | Clear plate 37.7 x 21.2 x 2 mm, two spacers 2 mm thick and 6 mm wide, two M4 x 12 screws with nuts. | The two holes, 16 mm apart, that front panel, window and display share. The spacers must clear the display's glass. |
| Screws named by the maker | 12 M3 x 6, 4 M2.5, 2 for the bottom cover | buying | Black M3 x 6: four for the top plate, four for the arm, four for the camera and its bracket. M2.5 screws: two for the computer, two for the antenna plate. The size of the bottom cover's two is not named. | The thread and the length, so that no screw reaches a board or a battery cell. |
| Standoffs named by the maker | 2 | buying | M2.5 standoffs of copper alloy with one threaded end. They hold the rear edge of the computer, 58 mm apart, and carry the antenna plate. | The thread, which goes through the holes of the computer's carrier board, and enough height for the antenna plate to clear the parts below it. |
| Standoffs between the boards | 4 short, 4 long, 4 short | buying | From below: four of about 6 mm between deck and control board; four of about 18 mm, six-sided and of brass, between deck and black plate; four of about 8 mm between that plate and the computer. | The stack from the deck to the top plate stays under 57.7 mm, and the plugs of the control board have room. The two front long ones pass through a hole of 7.3 mm and a cut-out of the control board, so they may be 6 mm wide at most from corner to corner. |
| Screws of servos, horns, legs and body | about 540, by the holes of the robot model (inferred) | buying | By the servo maker's drawings: M3 x 6 in the shaft of each horn, M2 in the horn's circle and M2 self-tapping screws in the servo housings. An order by size is in the table below this one. | The length: a longer screw in a servo housing can reach the gears. |
| Nuts of the frame | 46 to press in, 26 loose, 7 that lock | buying | M3 nuts for the joints of the frame in which sheet lies on sheet: pressed ones where the place is out of reach afterwards, loose ones elsewhere, and lock nuts for the pins of the gripper. | Room: a loose nut must not touch a servo, a cable or the bearing. A pressed nut must allow a hole only 2.9 to 3.75 mm from the edge of the sheet, and in the arm box covers a sheet of 1.0 mm; if it does not, take plain nuts and glue them in. |

- **Posts under the turntable servo:** The gap in the robot model is 19.9 mm, but there the horn of servo 19 reaches 0.3 mm into the turntable disc, which no real part can do. So the posts are 0.3 mm shorter (worked out, not tried); measure your horn on its servo first. From the middle of each rear post to the edge of the control board are 3.3 to 3.5 mm, worked out from places that are good to about 1 mm. The usual six-sided M4 post, 7 mm across its flats, would touch the board. Six-sided M3 posts of 5.5 mm, with washers over the holes, stay clear (a proposal); on a board of your own you can also make the cut deeper. Reasoning: The robot model leaves a gap between the deck and the ears of the servo, over four holes, and draws nothing in it.
- **Window and screws of the display:** The robot model draws the spacers 7 mm wide, but such a one overlaps the drawn glass by 0.2 mm. The length of the screws follows from the drawn stack of 10.5 mm. Reasoning: Shapes and holes in the maker's robot model; M4 follows from the holes of 4.1 mm and the size of the nuts.
- **Standoffs between the boards:** The long ones were read off a picture whose camera was computed, within about 2 mm, the short ones under the computer within 4 mm. The gap under the control board of the examined robot is 5 to 7 mm. Upright sockets with their plugs do not fit into it, so lay out your own boards with their plugs before you order. Threads are proposals by the holes: M3 under the control board (3.2 mm), M2.5 for the long ones (2.7 mm in the deck) and under the computer. In the picture screws hold the long ones from above the plate and nuts hold the short ones from below it. So the short ones under the computer need a stud at their lower end. Their screws and nuts are in the table by size below. Reasoning: Counted in the maker's pictures of the open robot, which show the heads, the brass and the holes; the length is the height of the plate over the deck, 21 mm, less a plate of 2 to 3 mm.
- **Screws of servos, horns, legs and body:** The joints one by one are on rebuild/frame-and-legs.md, the lengths on rebuild/frame-screws-and-fits.md. Thread and length are proposals there, not readings.
- **Nuts of the frame:** Two sheets of 1.5 mm hold too few turns of thread, so without nuts most of these joints do not hold. What holds the thread on the original is not known. The nuts of the display, the lidar, the camera and the black plate come in addition; they are in the table of small parts below. Reasoning: Counted from the proposals for each joint. To press in: panels 24, box covers 16, top plate 4, battery cover 2. Loose: arm tower top 4, clamp ring 4, turntable discs 4, gripper plate 4, back wall 2, forks 8. The other joints are tapped.
<!-- END GENERATED -->

### Screws by size

This table turns the counted holes into an order. Every thread and length in it is a proposal, except where the maker names the screw. So buy a few of each size, try them in your servos and sheets, and order the rest.

| Screw | How many | Where |
|---|---|---|
| M2 x 4, self-tapping | 114 | servo housings: hips 36, upper legs 12, knees 36, arm and gripper 30 |
| M2 x 28, self-tapping, thread only at the end | 38 | the far holes on the toothed side of an HX-35H: hips 12, upper legs 12, knees 12, servo 20 two |
| M2 x 6, machine screw | 169 | brackets on horns: hips and leg joints 144, turntable 4, arm 21; [some need M2 x 5](frame-screws-and-fits.md#screws-into-horns), above all on thin leg horns |
| M2 with nut | 2 | gear link on the horn of servo 24; [length by trial](frame-screws-and-fits.md#screws-into-horns) |
| M3 x 6, machine screw | 23 | middle of each driven horn but that of servo 19; one comes with each HX-35H, and the HX-12H also come with a bag of screws |
| screw from the pack of the metal horn | 1 | middle of the horn of servo 19; its size is not stated |
| M3 x 5 x 7, self-tapping, with a washer head | 19 | middle of each support horn of an HX-35H; one comes with each |
| screw in the support shaft of an HX-12H | 2 | servos 21 and 22: it holds the ball bearing on which the support horn turns. The maker's picture shows it already in the servo; its size is not stated |
| black M3 x 6, round head | 12 | top plate, arm, camera and its bracket (the maker's) |
| M3 x 5 | 94 | legs 78, arm box covers 16 |
| M3 x 6 | 42 | panels 24, forks of the arm 8, arm tower on the deck 4, back wall 2, battery cover 2, gripper 2 |
| M3 x 8 | 4 | arm tower top |
| M3 x 10 | 2 | gripper |
| M3 x 12 | 8 | clamp ring and discs of the turntable |
| M3 with a smooth shank, and a lock nut | 7 | [pins of the gripper](frame-screws-and-fits.md#pins-of-the-gripper) |
| M3 x 6 with a washer | 8 | both ends of the posts of servo 19, which are 19.6 mm long. M4 only if your posts are still 6 mm wide at most |
| M3 x 4 | 8 | both ends of the four 6 mm posts of the control board. Two longer screws would meet in the middle: through the deck 2.5 mm of thread go in, through the board 2.4 |
| M4 with nut | 2 | display |
| M2 x 18 with nut | 2 | [lidar](lidar-and-camera-integration.md#fasten-the-lidar) |
| M2.5 x 5 | 4 | computer 2, antenna plate 2 (thread and number are the maker's, the length is a proposal) |
| M2.5 x 5 | 8 | both ends of the four long posts: from below through the deck, from above through the black plate |

The expansion board needs no screw: in the maker's guide it is only pushed onto the header. If you put the two [spacers](small-devices-integration.md#shape) under yours, add four screws M2.5 x 5.

Mind the length, because a screw that is too long can reach the gears of a servo, a board or a battery cell. Where each screw goes is on [frame and legs](frame-and-legs.md#what-is-screwed-to-what), and why it has its length on
[frame: corrections, screws and pivots](frame-screws-and-fits.md).

How this is known: the maker's documents for the screws and standoffs that they name. The numbers of the other screws were counted from the holes in the maker's robot model, and their thread and length are proposals. The posts under the turntable servo and the fixing of the display are inferred from the robot model. The bag of the HX-12H and the screw in its support shaft were seen on its [product page](../overview/references.md#maker-hx-12h-product-page), the pack of the metal horn on that of the [HTS-20H](../overview/references.md#maker-hts-20h-product-page), and the seat of the expansion board in the [installation guide](../overview/references.md#maker-control-board-installation-guide) page 4. The screws of the board posts are proposals.

### Small parts that are easy to forget

These nuts, rings and washers belong to single joints and stand in no table above. Order them with the screws. Except for the two rows that name another source, they are proposals:

| Part | How many | Where |
|---|---|---|
| nut M3 | 4 | camera on its bracket, bracket on the arm ([why](lidar-and-camera-integration.md#make-the-camera-bracket)) |
| nut M2.5 | 4 | below the black plate, on the studs of the four short posts (seen in the maker's picture) |
| nut M2 | 4 | lidar 2, gear link of servo 24 2 |
| nut M4 | 2 | display |
| ring 2.2 mm and two rings 2.0 mm high | 3 | [pins of the gripper](frame-screws-and-fits.md#pins-of-the-gripper) |
| washer 8.0 x 3.2 x 2.0 mm | 2 | bosses of the [wrist bracket](frame-screws-and-fits.md#screws-from-sheet-to-sheet) |
| washer for M3, wide enough for a hole of 4.3 mm | 8 | posts of servo 19 |
| centering ring, 44.9 mm outside, 6.0 mm high | 1, if you want it | bearing of the [turntable](frame-screws-and-fits.md#put-the-turntable-together-on-the-bench) |
| ball bearing 3 x 8 x 4 mm | none to order | servos 21 and 22; it comes with each HX-12H |

How this is known: each row from the page it links to; the bearing from the [HX-12H product page](../overview/references.md#maker-hx-12h-product-page).

## Accessories

With the last screw the robot itself is complete. It walks without the two devices below, and both are bought.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,quantity,specification,must_keep where=group:accessories -->
| Part | Quantity | Specification | What a replacement must keep |
|---|---|---|---|
| Wireless gamepad with its receiver | 1 | Gamepad whose USB receiver reports 2563:0526 or 2563:0575 (hexadecimal). | One of these two USB numbers and its report format, or a firmware that accepts another receiver. The robot walks without a gamepad. |
| WonderEcho Pro voice box | 1 in the Advanced kit, otherwise none | The maker's own USB voice box, with a cable of 280 mm and four M4 x 10 screws. The Ultimate kit has a ring of six microphones instead, with four M4 x 16. | Leave it out of the first robot: with it, every start also starts voice control. |

- **Wireless gamepad with its receiver:** It takes two AAA cells, by the print on the cells in the maker's picture. They are in no packing list. The maker's shop sells a gamepad of this shape with a USB receiver, order number 21090170; that its receiver fits has not been checked.
<!-- END GENERATED -->

The maker's box holds more, such as the red block, the tag cards and the spare cables. These are props and spares, listed with the [kits](../hardware/components.md#kits).

How this is known: the gamepad's USB numbers from the maker's firmware file, the voice box from the maker's document.

## Programs

A robot without its programs does not stand up, so they belong on the list. There are four, one in each row: the control board's program, the computer's own system,
the container on that system, and the robot's programs in the container. Keep to the versions given, because the programs depend on them.

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,get_by,specification,must_keep where=group:programs -->
| Part | Get it by | Specification | What a replacement must keep |
|---|---|---|---|
| Program of the control board | writing | Firmware for the STM32F407 that serves the serial packets, the servo bus, the motion sensor, the display, buttons, buzzer, light, gamepad and battery. | The byte layout of the maker's Python library. The maker's published file reads move commands in another layout and must not be used. |
| System of the computer | buying or writing | NVIDIA's Jetson Linux R32.7.6 (Ubuntu 18.04) with Docker, the device rules, the start service and the maker's scripts. | The device names /dev/rrc and /dev/lidar, the shared folders, sound and a desktop for the programs with windows, and the start order. |
| Container image | writing | Ubuntu 22.04 with ROS 2 Humble from the official image, 1786 further packages, Python packages, and the third-party workspaces built from source. | The versions that programs depend on, the account ubuntu, the folders under /home/ubuntu and the shell set-up. |
| The robot's ROS 2 programs | buying or writing | Driver of the control board, servo program, walking program, arm program, start-up, app modes, examples. Most of it is public under the MIT license, except three compiled libraries whose source the maker does not give. | Names, types and units of every topic, service and parameter. |

- **Program of the control board:** Reasoning: The examined board carries out the library's packets, while the published file would misread them.
- **System of the computer:** NVIDIA's system is free to download. The maker's finished image is sent to its customers only and may not be passed on.
- **The robot's ROS 2 programs:** Here buying stands for taking the maker's public code, which costs nothing.
<!-- END GENERATED -->

You do not have to write all of it yourself. Which programs may be taken from the maker's public code, and what is missing there, is on [what a rebuild takes](rebuild-overview.md#the-makers-code-may-be-used-as-it-is). The control board's program
is the exception: write it to the [firmware design](control-board-firmware-design.md), and do not load the maker's published file.

How this is known: the computer's system and the container were measured, and the robot's programs are from the maker's code. How the published file differs from the program in the examined board is inferred.

## Tools for the first start

When parts and programs are together, you need some tools to bring the robot to life. They are not part of it:

- a bench supply for 9 to 12.6 V and 4 A, which stands in for the battery;
- a 5 V supply of 4 A with the plug of the carrier board, for the computer on the bench;
- a multimeter, and a stand that carries the robot with its feet free;
- a screen and a keyboard for the robot's computer;
- a Linux computer, which stands in for the robot's computer in the first tests;
- a PC with Ubuntu 18.04 for writing the computer's built-in memory.

The small tools, and the step that needs each one, are on [from parts to a walking robot](commissioning.md#what-you-need).

## Check your copy

Before you cut metal or solder, check the bought parts, because their real sizes decide holes and plugs. `lsusb` is the Linux command that lists the USB devices with their numbers. Nobody has built a robot from this
list, so the tests are not tried on new parts.

| Part | Test | Expected |
|---|---|---|
| each servo | alone on the bus at 11.1 V, ask for its ID ([how](commissioning.md#4-give-each-servo-its-number-and-its-limits)) | ID 1, and a supply reading near 11.1 V |
| HX-12H | supply range on the label or in the offer | 9 to 12.6 V |
| HX-35H housing | caliper | 45.2 x 24.7 mm, screw holes 20.5 x 24.5 mm apart |
| horns | screw circle | 14 mm |
| lidar | 5 V, measured first and joined [by the names of the contacts](commissioning.md#test-what-will-be-out-of-reach); listen at 230400 baud | packets that begin with 54 2C (hexadecimal), about 10 turns a second |
| camera | `lsusb` | `3251:1930` |
| gamepad receiver | `lsusb` | `2563:0526` or `2563:0575` |
| display | search its bus at 3.3 V | it answers at 0x3C |
| computer supply cable | on a USB-C charger that can give more than 5 V, not on the robot; meter at the round plug, nothing else joined | 5 V or 0 V, never 9 V or more; polarity as measured at your carrier's socket ([how](wiring-harness-tests.md#prove-before-you-join)) |
| battery | meter; label | 9 to 12.6 V; three cells; plus at the red wire on both halves of the plug, proved with the meter, because the original's plug shows no mark |

Two of these tests prevent damage. Check the HX-12H before it meets the battery's voltage, and the supply cable before it meets the computer.

How this is known: sizes from the maker's 3-D models of the servos, numbers of the USB devices from the examined robot and the maker's firmware file, the lidar's packets from its [protocol](../api/lidar-serial-protocol.md).

## What a rebuild should not copy, and what it must

**Do not copy** two weak points of the original, both in the path from the battery:

- By the schematic it has [no fuse](../hardware/power.md#what-is-protected-and-what-is-not) between the battery and the board. Put one into the battery lead, as its row under [cables](#cables) says.
- The power switch on the control board is a small type whose rating is not known ([known limits](../hardware/control-board.md#known-limits)). Choose one that carries the 15 A of your fuse, or let it drive a transistor ([circuit](control-board-circuit.md#power-input)).

**Do copy** what the last column of each table names. The points at which two parts meet, each with its exact description, are in one table on
[what a rebuild takes](rebuild-overview.md#how-the-parts-fit-together).

How this is known: the maker's schematic. The fuse and the stronger switch are this spec's advice and were not built.

## Reference

This table has every row of the list once. It gives the number and the way to get the part, the page that describes it, whether the original is a catalog product, and what the row rests on.

<details>
<summary>Number, page, origin and basis of all 45 rows</summary>

<!-- BEGIN GENERATED table file=data/hardware/bill-of-materials.yaml columns=part,group,quantity,get_by,page,origin,known_by notes=no -->
| Part | Group | Quantity | Get it by | Page | Origin | Known by |
|---|---|---|---|---|---|---|
| Control board | boards | 1 | making | [hardware/control-board.md](../hardware/control-board.md) | custom (Hiwonder) | Hiwonder's schematic |
| Computer module | boards | 1 | buying | [hardware/computer.md](../hardware/computer.md) | off the shelf | measured |
| Carrier board under the computer module | boards | 1 | buying | [hardware/computer.md](../hardware/computer.md) | unknown | inferred |
| Expansion board on the 40-pin header | boards | 1 | making | [hardware/expansion-board.md](../hardware/expansion-board.md) | custom (Hiwonder) | Hiwonder's code |
| Wi-Fi and Bluetooth card | boards | 1 | buying | [hardware/computer.md](../hardware/computer.md) | off the shelf | measured |
| Memory card | boards | 1 | buying | [software/storage-and-boot.md](../software/storage-and-boot.md) | off the shelf | measured |
| Bus servo HX-35H | servos | 19 | buying | [hardware/servos.md](../hardware/servos.md) | off the shelf | inferred |
| Bus servo HTS-20H | servos | 1 | buying | [hardware/servos.md](../hardware/servos.md) | off the shelf | inferred |
| Bus servo HX-12H | servos | 4 | buying | [hardware/servos.md](../hardware/servos.md) | off the shelf | inferred |
| Servo horns | servos | 45, by the robot model | buying | [hardware/servos.md](../hardware/servos.md) | off the shelf | inferred |
| Lidar | sensors | 1 | buying | [hardware/lidar.md](../hardware/lidar.md) | off the shelf | Hiwonder's document |
| Depth camera with its bracket | sensors | 1 | buying | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| Display | sensors | 1 | buying | [hardware/display-and-controls.md](../hardware/display-and-controls.md) | unknown | inferred |
| Battery pack | power | 1 | buying | [hardware/power.md](../hardware/power.md) | unknown | Hiwonder's document |
| Charger | power | 1 | buying | [hardware/power.md](../hardware/power.md) | unknown | Hiwonder's document |
| Body | mechanics | 1 | making | [hardware/mechanical.md](../hardware/mechanical.md) | custom (Hiwonder) | Hiwonder's code |
| Leg brackets | mechanics | 6 sets of 3 | making | [hardware/mechanical.md](../hardware/mechanical.md) | custom (Hiwonder) | Hiwonder's code |
| Arm brackets, turntable and gripper | mechanics | 1 set | making | [hardware/mechanical.md](../hardware/mechanical.md) | custom (Hiwonder) | Hiwonder's code |
| Sheet metal for all plates and brackets | mechanics | about 0.3 square meters of 1.5 mm; 0.02 of 1.0 mm; 0.01 each of 2.0 and 3.0 mm | buying | [rebuild/frame-and-legs.md](frame-and-legs.md) | off the shelf | inferred |
| Ball bearing of the turntable | mechanics | 1 | buying | [rebuild/frame-body-parts.md](frame-body-parts.md) | off the shelf | inferred |
| Push rivets of the upper leg covers | mechanics | 24 | buying | [rebuild/frame-leg-parts.md](frame-leg-parts.md) | off the shelf | inferred |
| Foot tips | mechanics | 6 | buying or making | [rebuild/frame-leg-parts.md](frame-leg-parts.md) | unknown | inferred |
| Finger tips of the gripper | mechanics | 2 | making | [rebuild/frame-arm-parts.md](frame-arm-parts.md) | unknown | Hiwonder's code |
| Black plate under the computer, and antenna plate | mechanics | 1 each | making | [rebuild/frame-body-parts.md](frame-body-parts.md) | custom (Hiwonder) | Hiwonder's document |
| Posts under the turntable servo | fasteners | 4 | buying or making | [rebuild/frame-body-parts.md](frame-body-parts.md) | unknown | inferred |
| Window and screws of the display | fasteners | 1 window, 2 spacers, 2 screws, 2 nuts | buying or making | [rebuild/small-devices-integration.md](small-devices-integration.md) | unknown | inferred |
| Servo cables | cables | 24 | buying | [hardware/wiring.md](../hardware/wiring.md) | off the shelf | inferred |
| Supply cable of the computer | cables | 1 | buying or making | [hardware/wiring.md](../hardware/wiring.md) | unknown | Hiwonder's document |
| Data cable of the control board | cables | 1 | buying | [hardware/wiring.md](../hardware/wiring.md) | off the shelf | Hiwonder's document |
| Cable of the depth camera | cables | 1 | buying | [hardware/depth-camera.md](../hardware/depth-camera.md) | unknown | Hiwonder's document |
| Cable of the lidar | cables | 1 | buying or making | [hardware/lidar.md](../hardware/lidar.md) | unknown | Hiwonder's document |
| Cable of the display | cables | 1 | buying or making | [hardware/display-and-controls.md](../hardware/display-and-controls.md) | unknown | Hiwonder's schematic |
| Battery lead | cables | 1 | making | [hardware/wiring.md](../hardware/wiring.md) | unknown | Hiwonder's document |
| Small parts for the cables | cables | 1 set | buying | [rebuild/wiring-harness.md](wiring-harness.md) | off the shelf | inferred |
| Screws named by the maker | fasteners | 12 M3 x 6, 4 M2.5, 2 for the bottom cover | buying | [hardware/mechanical.md](../hardware/mechanical.md) | off the shelf | Hiwonder's document |
| Standoffs named by the maker | fasteners | 2 | buying | [hardware/mechanical.md](../hardware/mechanical.md) | off the shelf | Hiwonder's document |
| Standoffs between the boards | fasteners | 4 short, 4 long, 4 short | buying | [rebuild/frame-body-parts.md](frame-body-parts.md) | off the shelf | inferred |
| Screws of servos, horns, legs and body | fasteners | about 540, by the holes of the robot model (inferred) | buying | [rebuild/frame-screws-and-fits.md](frame-screws-and-fits.md) | off the shelf | Hiwonder's document |
| Nuts of the frame | fasteners | 46 to press in, 26 loose, 7 that lock | buying | [rebuild/frame-screws-and-fits.md](frame-screws-and-fits.md) | unknown | inferred |
| Wireless gamepad with its receiver | accessories | 1 | buying | [hardware/display-and-controls.md](../hardware/display-and-controls.md) | unknown | Hiwonder's firmware file |
| WonderEcho Pro voice box | accessories | 1 in the Advanced kit, otherwise none | buying | [hardware/sound.md](../hardware/sound.md) | off the shelf | Hiwonder's document |
| Program of the control board | programs | 1 | writing | [software/control-board-firmware.md](../software/control-board-firmware.md) | custom (Hiwonder) | inferred |
| System of the computer | programs | 1 | buying or writing | [software/operating-system.md](../software/operating-system.md) | off the shelf, modified | measured |
| Container image | programs | 1 | writing | [software/container.md](../software/container.md) | custom (Hiwonder) | measured |
| The robot's ROS 2 programs | programs | the maker's workspace | buying or writing | [software/ros2-workspace.md](../software/ros2-workspace.md) | custom (Hiwonder) | Hiwonder's code |
<!-- END GENERATED -->

</details>

**Next:** [from parts to a walking robot](commissioning.md), which tells how to test the parts one by one and join them. If you make the metal yourself, go to [frame and legs](frame-and-legs.md) first.

## Open questions

These gaps concern looks, spares and exchange of parts with an original robot. None stops a rebuild. A part whose type is not known says so in its note, because the list then names what will do in its place.

<!-- BEGIN GENERATED unknowns files=data/hardware/bill-of-materials.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Servos:** the horns of one servo of each model, and which of them came with the servo.
- TODO(teardown-photo): **Battery and charger:** the pack's label, size, plug and the color of its leads.
- TODO(teardown-measure): **Cables:** length, wire gauge and both plugs of each cable.
- TODO(ask-maker): **What to order first:** which of the control board, expansion board, frame, camera bracket and battery pack the maker sells alone.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>25 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/simulations/rospider_description/meshes
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro
  - src/simulations/rospider_description/urdf/arm.urdf.xacro
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
  - src/simulations/rospider_description/meshes/gripper/l_out_link.STL
  - LICENSE

  </details>

- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.8.2.4
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheets 1 and 2
  - sheet 2, power input
  - sheet 2, servo sockets
  - sheet 2, P02
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>9 places cited</summary>

  - section 1.8.2.7
  - section 1.1.2
  - section 1.3.1.1
  - page 10
  - section 1.3.2.2, photograph of the lights
  - section 1.2.1
  - section 1.2.1.1
  - page 56
  - page 26

  </details>

- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08019538
  - address 0x0800AED6
  - address 0x080117DE
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide))
  - page 4
  - page 3
  - pages 3 and 4
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](../overview/references.md#maker-assembly-videos)): video 2 at 0:12 to 0:40
- [Hiwonder's notice on the system image](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf) ([details](../overview/references.md#maker-system-image-notice))
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page)): the picture of horns and screws
- [HTS-20H product page](https://www.hiwonder.com/products/hts-20h) ([details](../overview/references.md#maker-hts-20h-product-page))
- [HX-12H product page](https://www.hiwonder.com/products/hx-12h) ([details](../overview/references.md#maker-hx-12h-product-page))
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](../overview/references.md#maker-hx-35h-3d-model))
- [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) ([details](../overview/references.md#maker-hts-20h-3d-model))
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))
- [Servo cable types](https://drive.google.com/drive/folders/1D73JTO6mecfFVXBRFmzTqvqdP-nhZKh3#Wire%20Specification.pdf) ([details](../overview/references.md#maker-servo-wire-specification)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification)): page 2
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](../overview/references.md#maker-forum-topic-542))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) ([details](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation))
- [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([details](../overview/references.md#maker-ps2-gamepad-product-page))
- [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([details](../overview/references.md#maker-oled-module-product-page))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
