<!--
title: Wiring harness
description: "Make and lay every cable of the robot -- battery pack and its lead, supply of the computer, servo chains, sensor cables, USB tree, wire thickness, places of the sockets."
part: rebuild
status: draft
order: 24
group: Hardware
-->
# Wiring harness

The wiring harness carries the battery's current and the computer's orders to every part of the robot, and brings back what the sensors see. It joins the battery, the control board, the computer with its expansion board, the servos in the joints and the sensors. Eight cables run between boards and devices, and 24 short ones feed the servos, one to each. You can buy most of them. Only the battery lead, and perhaps the cables of the lidar and the display, are made by hand.

Remember one thing: **no fuse stands between the battery and the servos**, so a wrong contact or a pinched wire on that side can start a fire. Put a fuse into the battery lead, and test each cable before you join it.

This page rests on the maker's schematic, manual, robot model and assembly videos, on the USB list of the examined robot and on one photograph of that robot from its left side. It has not been opened, so none of its cables was measured or followed to both ends. The maker's pictures show other robots, some with another computer. What stays open is the length and thickness of most original cables, the kind of the battery plug and the order of the servos inside a leg. For these the page gives a design of its own and says so.

Read first: [power](../hardware/power.md), for what is live when.

<!-- BEGIN GENERATED hazards id=battery-side-unprotected form=short -->
- HAZARD: By the schematic battery input, charger jack and servo sockets have no fuse, and the charger jack always carries battery voltage. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=lithium-pack-can-burn form=short -->
- HAZARD: A shorted, damaged, overcharged or wrongly charged lithium battery pack can catch fire. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=held-joint-overheats-plug form=short -->
- HAZARD: A leg or arm joint that is held against its command can overheat its plug and wire; no fuse stops that. ([full text](../hardware/wiring.md#limits))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](../hardware/power.md#charge))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

The drawing shows which cable joins what. Look first at the top edge of the control board: `5V5A-OUT` and `UART` are both USB-C sockets and look alike, but one supplies the computer and the other carries its data.

![Every cable of the robot, with the socket at each end, the voltage on each supply line and the eight servo chains](../images/wiring/cables-and-sockets.svg)

## How the current gets from the battery to a foot

Follow the current from the battery pack to one foot. The pack lies in a bay in the belly. Its red and black wires end in a small black plug, whose other half belongs to the robot. From there the battery lead climbs on the right side through an opening of the deck, the plate between the two storeys of the body. It ends at the screw terminal `J8` of the control board, the maker's board that drives the servos.

The power switch `S1` passes the current to a copper area, `VIN`, which feeds all ten servo sockets, `P1` to `P10`. A short flat cable with three black wires takes it to the servo of the hip. A second one leads from there to the servo of the upper leg, and a third to the lower leg. The three wires are supply, ground and one signal wire, and each servo passes all three on to the next. Such a row of servos is a chain.

The computer gets a supply of its own. A converter on the control board makes about 5.2 V, which leaves through the socket `5V5A-OUT` and reaches the round supply socket of the computer. The second USB-C socket, `UART`, takes the computer's orders. The cable in it also brings 5 V back from the computer, so the control board stays under voltage even when the battery is off, although it may not answer then.

This has three consequences:

- The first cable of a chain carries the current of every servo behind it, so its wire and its plugs bear the most.
- The data cable is also a supply, so pull it as well before you touch servo wiring.
- The two USB-C sockets must not be mixed up, although they look alike.

How this is known: circuit from the [schematic](../overview/references.md#maker-schematic) sheets 1 and 2; places of the cables from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1.2 and the [assembly videos](../overview/references.md#maker-assembly-videos), video 3. The chain inside a leg is inferred.

## What you need

To build this path and the sensor cables beside it, buy against the list below. The last column says where each figure comes from. "Advice" means that this spec chose it, because the original's is not known. AWG is the American measure of wire thickness, in which a smaller number means a thicker wire. 5264 and PH2.0 are the two kinds of servo plug, and they [do not fit each other](#two-kinds-of-plug).

| Item | How many | What to take | From |
|---|---|---|---|
| Battery pack, ordered with its plug half fitted | 1 | three lithium cells in series, 11.1 V, able to give 15 A without a break and to be charged with 2 A, with a protection circuit that watches each cell, three round cells side by side, about 70 x 57 x 19 mm; see [below](#battery-and-its-lead) | maker's video and robot model; 15 A is advice |
| Charger | 1 | 12.6 V, 2 A, for three lithium cells, ends the charge by itself; round plug 5.5 x 2.5 mm, plus in the middle | manual; polarity from the schematic |
| Pair of plugs for the battery | 1 | two contacts, keyed, held by a clip or by firm friction, made for 15 A or more direct current, such as the XT30 kind; it will not fit an original pack | advice; the original's kind is not known |
| Fuse with holder in the red wire | 1 | 15 A, for 32 V direct current or more, for example an ordinary mini blade fuse ([how fast it blows](wiring-harness-current-limits.md#what-the-fuse-does-and-what-the-pack-does)); an in-line holder not thicker than about 10 mm ([where it goes](#where-plug-fuse-and-slack-go)) | advice; the original has none on its board |
| Wire, silicone, red and black | 0.3 m each | AWG 16 or thicker | advice |
| Supply cable of the computer: USB-C to round plug, both [angled](#which-way-the-angled-plugs-turn) | 1 | 5 A, 250 mm, **no chip that asks for 9, 12 or 20 V** ([why](#supply-of-the-computer)) | installation guide page 3; length is advice |
| Data cable of the control board: USB-A to USB-C with data, both [angled](#which-way-the-angled-plugs-turn) | 1 | USB 2.0, about 220 mm | videos |
| Camera cable: USB-A (angled) to the camera's six-contact plug | 1 | 550 mm, round and flexible | kit list |
| Servo cable 5264 to 5264, three wires | 18 | 200 mm to the two front hips, 160 mm for the others; AWG 22 | plugs inferred, lengths and thickness advice |
| Servo cable PH2.0 to PH2.0, three wires | 1 | 200 mm, for servo 19; AWG 24 | inferred |
| Servo cable PH2.0 to 5264, three wires | 1 | 200 mm, for servo 20; AWG 24 | inferred |
| Servo cables of the arm beyond servo 20 | 4 | plugs as the sockets of your HX-12H servos, most likely PH2.0, and 5264 at servo 20; 200 mm for the last one, from servo 23 to 24, and 160 mm for the other three; AWG 24 | open, see [two kinds of plug](#two-kinds-of-plug) |
| Lidar cable | 1 | ZH plug, four contacts, 1.5 mm, at both ends; 250 mm; AWG 26 or 28 | lidar end from its data sheet, the other from its shape on the examined robot |
| Display cable | 1 | four wires, 200 to 250 mm, AWG 26 | inferred; thickness is advice |
| Voice device's cable | with the device | not needed for the first start | [below](#voice-device-and-antenna) |
| Antenna leads | with the radio card | not needed for the first start; they must fit both your radio card and your antennas | [below](#voice-device-and-antenna) |
| Cable ties, 2.5 mm wide | 2 or more | for the camera cable along the arm | videos |

A maker's kit holds nine spare servo cables: three PH2.0 of 200 mm, and six 5264 of 160 and 200 mm. They do not fill a robot, but they show the plugs that fit.

New servos bring cables too. By the shop pages each HX-35H and each HX-12H comes with one cable of 200 mm, and the HTS-20H with one of a length that is not stated ([what comes with each servo](servo-setup.md#what-you-need)). You may use them wherever the plugs fit and the length suffices. Test each one like a cable of your own, because its wire thickness is not stated. Two cables have different plugs at their ends and still have to be made or bought: the one that arrives at servo 20 and, if your HX-12H have PH2.0 sockets, the one from servo 20 to servo 21.

### Parts for servo cables of your own

You may have to crimp a cable yourself, or fit a socket on a board of your own. Then order by these names. The first two rows are the servo cables, the third is the lidar's and the last the display's. Whether the maker's own parts come from these companies is not known.

| Family | Plug housing | Crimp contact and wire | Socket on a board: upright; lying | Most current for a contact |
|---|---|---|---|---|
| 5264 (Molex) | 5264-03 | 5263PBT, AWG 28 to 22 | 5267-03A; 5268-03A | 3 A |
| PH (JST) | PHR-3 | SPH-002T-P0.5S, AWG 30 to 24 | B3B-PH-K-S; S3B-PH-K-S | 2 A |
| ZH (JST) | ZHR-4 | SZH-002T-P0.5, AWG 28 to 26 | B4B-ZR; S4B-ZR | 1 A |
| XH (JST) | XHP-4 | SXH-001T-P0.6, AWG 28 to 22 | B4B-XH-A; S4B-XH-A | 3 A |

Under the control board the height counts as well. With the plug in, an upright PH socket stands 8.0 mm over the board and an upright XH socket 9.8 mm. Lying ones need 4.8 mm (PH) and 6.1 mm (XH), but their plugs then come from the side.

For 5264 no drawing of Molex's could be opened. The sockets of this kind in the HX-35H are drawn in the maker's robot model, 9.5 mm wide, 6.1 mm deep and 4.6 mm thick. So an upright one stands about 6 mm high even without its plug, and a lying one about 5 mm (inferred). Measure the socket you buy.

How this is known: [Molex 5264](../overview/references.md#molex-5264-product-specification) pages 1 and 2, where the 3 stands for the number of contacts; the size of the 5264 socket from [Hiwonder's code](../overview/references.md#maker-code), meshes `base_link` and `tibla_LM`; [JST PH](../overview/references.md#jst-ph-connector-data-sheet) pages 1 and 2; [JST ZH](../overview/references.md#jst-zh-connector-data-sheet) pages 1, 3 and 4; [JST XH](../overview/references.md#jst-xh-connector-data-sheet) pages 1 to 5. That the display's plugs are XH is inferred.

## Where the sockets are

With the parts at hand you need the places of the sockets, because the lengths must be chosen before the body is closed. In the picture, look at the two sides. Supply and data leave the control board on the left, but the computer takes them in on the right, so these two cables go around the rear.

![Sockets and cables of the robot seen from above, with the front at the top](../images/wiring-harness/sockets-and-cables-from-above.svg)

The table gives the same places in millimeters. They are measured in `base_link`, the frame of the robot model: x to the front, y to the left, z up. Its origin lies on the middle line of the robot, 11 mm behind the axes of the two middle hips, at the height of the battery cover's inner face. "Faces" is the side from which the plug or wire comes.

| End | x | y | z | Faces |
|---|---|---|---|---|
| Battery pack, whole | -1 to 69 | -28 to 28 | 3 to 22 | label down |
| Opening of the bay in the bottom plate | -4 to 72 | -32 to 32 | 1.5 | down |
| `J8`, battery terminal, middle | 14 | -28 | 43 | wires enter from the right |
| `DC-IN`, charger jack | 25 | -32 | 43 | right |
| Knob of the switch `S1` | -20 | -53 | 45 | right; **ON is toward the front** |
| `5V5A-OUT` (the rear USB-C) | -31 | 43 | 43 | left |
| `UART` (the front USB-C) | -16 | 42 | 43 | left |
| `USB-OTG` by its print, `USB-1` in the schematic, for the gamepad's receiver | 26 | 32 | 43 | left |
| Four servo sockets on the top of the board | 8 and 17 | 25 and 31 | 43 | up |
| Six servo sockets underneath | -16, -11, -6 | -26 and 26 | 41 | not known |
| `P01`, `P02`, one of them for the display | -44 | -8, 5 | 41 | down or rear |
| Sockets of the hip servos, middle legs | 11 | 60 and -60 | 28 | up |
| the same, front legs | 94 | 41 and -41 | 28 | up |
| the same, rear legs | -72 | 41 and -41 | 28 | up |
| Round supply socket of the computer | about -80 | -50 | 70 | right |
| USB sockets of the computer, left and right pair | about -47, -31 | -50 | 68 to 76 | right |
| Lidar socket of the expansion board | about 5 | about 36 | 79 | up |
| Lidar's own socket | 102 | -19 | about 40 | right |
| Display's socket | 111 | -22 | 11 to 24 | right |

Take the places on the control board as right within 3 mm and those of the computer within 10 mm (inferred). That is good enough to choose a length, not to cut a cable without slack. `P1` to `P6` are most likely the six underneath and `P7` to `P10` the four on the top (inferred, [reason](control-board-circuit.md#sockets-switch-and-buttons)); which is which within a group is not known. It does not matter, because all ten sockets are joined contact by contact.

### Openings and heights

Battery lead and display cable must pass the deck, and the cables of the hip servos come up to it from below. Those of the hips have their own way, the six notches in the edge of the deck that hold the hip servos. The other openings for cables lie behind the turntable, the turning base of the arm: one of 16 x 35 mm in the middle (x 3 to 19), one of 16 x 10 mm on each side of it, and four smaller ones beside the corner hips. The exact shapes are on [frame, body parts](frame-body-parts.md#deck).

Divide the three openings like this. The battery lead takes the right one, as in the maker's video. The left one lies under the servo sockets on the top of the board, so it suits the cable of servo 19; on the examined robot a bundle of servo cables passes there. The middle one is left for the display's cable. Which opening the original uses for the display and for servo 19 is not known, so these two are advice.

Above the deck the boards stand in storeys. By the maker's side view the deck is at z 35, the control board at about 43 and the black plate under the computer at about 53 to 56. The carrier board, the computer's board with the sockets, is at 64, the expansion board on its 40-pin header at 77 and the top plate at 94. So **only about 6 mm lie between the control board and the deck.** The examined robot has the same gap: worked out from its photograph it is 5 to 7 mm, on four hexagonal brass standoffs.

Plugs in the six sockets underneath must fit into that height, and no picture shows how the maker's do it. An upright 5264 socket fills the 6 mm already without its plug. So on a board of your own lay the six sockets flat at the left and right edges, mouths outward. They then need about 5 mm, and the standoffs, the spacers under the board, can stay as they are ([room above and below](control-board-circuit.md#room-above-and-below)). For the display's header `P02` take a lying socket of the same 5264 kind with four contacts (5268-04A, plug 5264-04), mouth to the rear, because a lying XH socket needs 6.1 mm. The display's end of that cable stays as it is.

If you keep an upright kind, the standoffs must be longer. They lift everything above them, and the whole stack has 57.7 mm up to the top plate, so try the plugs before you order them. On the examined robot a bundle of servo cables passes the small opening on the left side, right under the front of the board. The cables of the middle hip run over the deck. They come up through the notch above the hip servo, not from inside the body.

How this is known: pack, bay, hips, lidar and display from the shapes in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), mesh `base_link`), computed. The places on the control board come from its [photograph](control-board-circuit.md#outline-holes-and-places), set into the body by the drawing on page 3 of the [installation guide](../overview/references.md#maker-control-board-installation-guide). Those of the computer and all heights of boards were estimated from the drawings in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 24. As a check, the camera of a photograph of the examined robot (2026-12-27, not published yet) was worked out from 15 holes and screws of the frame. It gives z 42 for the control board, 63 for the carrier board and 77 for the expansion board, each within about 2 mm, if the boards sit where this page says.

## The cables one by one

Between these sockets run the eight cables that are not servo cables. This section says what the plugs of each look like, which way it takes and how long to make it. The names of the sockets at both ends are on [wiring](../hardware/wiring.md#all-cables), and which contact joins which stands in the sections below.

The first two cables bring nothing but a supply. How long the maker's are is not known:

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,plug_shapes,route where=group:power notes=no -->
| Cable | Plugs | Route |
|---|---|---|
| computer supply cable | USB-C plug, angled so that the cable leaves toward the robot's rear; round plug, angled (Hiwonder's document) | From the left side of the control board under or behind the computer to its right side, where the round socket is the rearmost one. (inferred) |
| battery cable | black two-way in-line plug with a clip; bare wire ends under the two screws, each with a short sleeve of its color (Hiwonder's document) | From J8 down through the opening of the deck beside it, on the right side, into the battery bay. The joined plug and the slack are pushed in beside the pack on the robot's left, past the edge of the opening, between bottom plate and deck. (Hiwonder's document) |
<!-- END GENERATED -->

The other six carry data, and all but the antenna lead bring their device its supply as well. Three lengths can be given, all inferred. The display's cable has not been seen, and of the lidar's only the end at the expansion board:

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,plug_shapes,length_mm where=group:data notes=no -->
| Cable | Plugs | Length (mm) |
|---|---|---|
| control board data cable | USB-A plug, angled so that the cable leaves upward; USB-C plug, angled so that it leaves toward the front; a ferrite sleeve near the USB-A plug (seen) | 220 (inferred) |
| depth camera cable | USB-A plug, angled so that the cable leaves upward; white plug with six contacts for the camera (Hiwonder's document) | 550 (inferred) |
| lidar cable | white plug with four contacts, 1.5 mm apart (ZH kind), at both ends (inferred) | unknown (measure it during the teardown) |
| display cable | four contacts at both ends; at the display a socket 12.5 mm long, as a four-way XH socket has it (inferred) | unknown (measure it during the teardown) |
| voice device cable | USB-A plug, angled; USB-C plug (Hiwonder's document) | 280 (inferred) |
| antenna lead of the radio card | unknown (photograph it during the teardown) | unknown (measure it during the teardown) |
<!-- END GENERATED -->

Where the original's length is not known, start from the way it takes around the boards, not from the straight distance, and add some slack:

| Cable | Distance between its ends | Length to take (advice) |
|---|---|---|
| computer supply cable | about 110 mm straight, 220 mm around the rear, 180 mm through the gap under the computer | 250 mm |
| battery cable | a path of about 80 mm from `J8` to the bay | that, and about 80 mm more, so that the plug can be drawn out |
| lidar cable | about 120 mm straight, 220 mm by the way told below | 250 mm |
| display cable | about 160 mm straight, 180 mm through the middle opening of the deck | 200 to 250 mm |

The data cables take these ways through the body:

- **Control board data cable:** on the examined robot from the socket `UART` on the left side forward, between the turntable's housing and the boards to the right side, over the front right corner of the top plate, and from above into the computer. The manual's figure and the maker's video show another way: to the rear and through the gap between the computer and the plate under it. Both work; the first keeps the rear free.
- **Depth camera cable:** from the upper left USB socket up, through the gap between the top plate and the housing of the turntable on the right side, and along the right side of the arm. It enters the camera from behind, through the window of the camera bracket. Two cable ties hold it to the arm, with a loop left at each joint.
- **Voice device cable:** from the right side of the computer up to the device on the top plate.
- **Antenna lead:** from the radio card under the computer to the flat antenna plate that stands on two standoffs at the rear end of the computer, below the top plate.
- **Lidar cable:** it leaves the left end of the expansion board upward and passes to the robot's right, under the top plate (seen on the examined robot). The rest of its way to the lidar, behind the front of the body, is not known. In a copy lead it down the robot's right side and forward to the lidar, whose socket faces right, clear of the turntable and of the lidar's turning head.
- **Display cable:** the original's way is not known. By its two ends it leads from the rear edge of the control board down through the deck and forward to the front plate, where the display's socket is at the end on the robot's right.

### Which way the angled plugs turn

Angled plugs are sold in versions that differ in the side to which the cable leaves, so choose the version before you order. The examined robot has these:

| Plug | The cable leaves |
|---|---|
| USB-C at `UART` | toward the front |
| USB-C at `5V5A-OUT` | toward the rear, away from the other one |
| both USB-A plugs in the upper sockets of the computer | upward |
| round plug at the computer | not known; toward the rear or down leaves the sockets beside it free (advice) |

A USB-C plug can be put in either way round, so one kind with a sideways exit serves at both sockets of the control board. A USB-A plug cannot. If your two USB-A plugs do not turn upward, they cover the lower sockets or hit each other.

How this is known: seen on a photograph of the examined robot (2026-12-27, not published yet); the two USB-C plugs also in the [installation guide](../overview/references.md#maker-control-board-installation-guide) page 3. Plugs, and the routes of the two supply cables, as marked in the tables. The routes of the data cables are from the same photograph, the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1.2 and pages 10, 24 and 27, and from the assembly videos 2 and 3. The length of 220 mm was read off a cutting mat in the maker's [assembly video](../overview/references.md#maker-assembly-videos) 1, about 20 mm uncertain, and those of 550 and 280 mm come from the kit list. The distances and the lengths of the ways were worked out from the places in the table [above](#where-the-sockets-are).

## Battery and its lead

The first of these cables starts at the battery, and there the size comes before everything else. The pack must go in through an opening in the bottom plate and lie under servo 19, so its size decides whether you can use the maker's body.

### Choose the pack

The room is at most 71 x 63 x 27 mm, leads and plug not counted. The flaps of the cover stand 71 mm apart, the opening in the bottom plate is 63.5 mm wide, and servo 19, which turns the arm, hangs down to 27 mm above the cover. Behind servo 19 the deck is 32 mm above the cover. Leads, plug and slack go [beside the opening](#where-plug-fuse-and-slack-go), not into this room.

Take three cells of 18 mm diameter side by side, able to give 15 A without a break. That is more than the 10 A of the maker's staff, because the fuse lets 15 A pass and must not leave the cells unguarded (advice). **The current comes before the capacity.** Many cells of this size with 3500 mAh are made for 10 A or less, so look up the continuous current in the data sheet of the cell, not on the wrapper of the pack, and take fewer milliampere-hours if you must. The pack must also bear the charger's 2 A. The two larger choices do not go in: six such cells in two layers would be about 37 mm high, and three cells of 21 mm diameter about 64 mm wide. A pack of 6000 mAh fits only if it is a flat one within the room above. With 3500 mAh or less expect less run time than the 60 minutes that the maker states for 6000 mAh.

The maker itself names two packs. The one in its video holds three round lithium cells in series, side by side, wrapped in black film. Its label reads 11.1 V, 3500 mAh, 5C. The C figure times the capacity is the current it may give, here 17.5 A. The maker's shop page and staff state 6000 mAh, with 10 A as the most it may give. Which pack a given robot has must be read from its label.

Buy a pack with a protection circuit inside, because nothing on the control board stops a deep discharge or an overcurrent. When that circuit trips, the robot drops. So it should cut off well below the 10 V at which you stop: 7.5 to 8.4 V for the pack, which is 2.5 to 2.8 V for a cell, as the maker of your cells allows. And it should trip at 20 to 30 A, so that short peaks pass (advice). It must also watch every cell singly and stop the charge when one of them is full, because the charger sees only the whole pack: with unequal cells one can be overcharged, which can set it on fire, while the pack still shows less than 12.6 V. Buy the pack ready made with this circuit. Do not build one from loose cells unless you have learned how. Whether the maker's pack has one is not known. A balance plug, the small plug that gives access to each cell, cannot be seen on it.

The fuse and this circuit guard against different faults, so take both ([why](wiring-harness-current-limits.md#what-the-fuse-does-and-what-the-pack-does)).

### The two leads of the maker's pack

If you use an original pack, you meet two leads. The first is red and black, about 100 mm long (estimated from the video), and ends in a black two-way plug with a clip. The robot's half has the same colors, red on red and black on black. The plug looks like the JST SM kind with 2.5 mm between contacts, but no print can be read, so do not order by that (inferred). Do not choose that kind for a copy either. JST makes it for 3 A and for wires of AWG 22 at most, while the red wire in the video looks about as thick as a silicone wire of AWG 16 to 18 (estimated). If the original plug is of this kind, it is the weakest point between battery and board.

The second is a round black cable with a round in-line connector, most likely for charging outside the robot (inferred). The robot does not use it. Cap it before you push it into the bay, because it is most likely live.

### Where plug, fuse and slack go

A full pack leaves only about 3 mm to the edges of the opening. The body is wider than its opening, though. On each side of the pack a channel about 11 mm wide, 32 mm high and 45 mm long lies between the pack and the side panel, from the front hip servo to the middle one. The maker's video uses the channel on the robot's left:

1. The pack goes in with its label down. Its leads leave it at the front end, at the corner on the robot's left.
2. The joined plug, the red and black slack and the second lead are pushed over that corner into the left channel. The pack itself is moved over to the robot's right.
3. The robot's half comes from the other side, down the opening beside `J8` on the robot's right. It crosses over the pack, under the deck, behind servo 19.

Put the fuse holder into the same channel, on the pack's side of the crossing. Lay everything out before you cut the wires, and try whether the cover closes without pressing on a wire. If your fuse holder does not fit into the channel, it may lie over the rear end of the pack, where about 10 mm are free under the deck (not tried).

### Make the robot's half of the lead

The robot's half leads from the plug through the fuse to `J8`. **The charger jack is joined to the same two screws**, so everything here is live as soon as the pack is plugged in, whatever the switch says. Work with the pack unplugged and in its box, the charger out and the data cable pulled. Nobody has tried these steps.

1. Cut red and black wire so that the plug can be drawn about 80 mm out of the bay; a path of about 80 mm leads from there to `J8`. Solder or crimp the robot's half of the plug to them, as its kind asks; XT30 contacts are soldered. The **pack** carries the half that cannot be touched when it is live. Order the pack with that half already on, because the maker's rules [forbid soldering a battery](../hardware/power.md#care-of-the-battery) and its contacts must never be shorted. Leave the plug of an original pack as it is. Colors can be wrong, also on a bought pack: before you solder, find plus at the pack's own plug with the meter, and give the red wire the contact that meets it. Cover each soldered joint with shrink tube.
2. Put the fuse into the red wire, close to the plug, because only there does it guard the wire as well. Plug, wire, terminal `J8` and switch must all bear the 15 A at which the fuse is still allowed to hold. For `J8` on a board of your own that means a terminal for 15 A or more that takes wire of 1.3 square millimeters (AWG 16) to 2.1 (AWG 14).
3. Fit a crimped sleeve (ferrule) to each end at `J8`. Do not solder the ends, because soldered strands creep under a screw and the joint gets loose.
4. Put red under the screw next to the charger jack, where a plus sign is printed, and black under the other one. [Prove first](wiring-harness-tests.md#prove-before-you-join) with a meter which screw is plus. The two screws are 5.1 mm apart, as a terminal of the common 5.0 or 5.08 mm kind has them.
5. Lead both wires down through the opening on the right side of the deck. Servo cables pass through it as well, so nothing with a sharp edge may follow.
6. Prove the finished lead before the pack ever meets it: less than 1 ohm from the plug's plus contact through the fuse to the plus screw of `J8`, the same from the minus contact to the other screw, and no short between the two contacts with the switch off. Then follow [first current](wiring-harness-tests.md#check-your-copy) with a bench supply, not with the pack.

One fuse is enough: with it, the board needs none behind `J8`. A fuse that blows makes the robot drop, but it keeps the battery lead from burning and ends a dead short anywhere behind it. **It does not guard the thin servo cables against an overload.** A chain that draws 9 A because a leg is held fast warms its wire and its plugs, and the fuse stays whole. The original has no guard there either. A copy can do without one if nobody holds a joint against a stop. If you design your own board, a self-resetting fuse of 4 to 5 A at each servo socket closes this gap (advice, not tried), but then a tripped leg gives way while the others stand. The original seems to have no fuse in its lead. Whether the maker's wire ends are crimped cannot be seen; each has a sleeve of its own color over the insulation.

### Keep the supply wires off the metal

Treat the metal body as ground, because a pinched red wire may then be a dead short. In the schematic the battery's minus goes to the shell of `USB-1`, the gamepad receiver's socket, while the shells of both USB-C sockets are left open. Whether it also reaches the body, through the bare copper rims of the board's two inner holes or through the computer, is not known. So put a sleeve or an edge guard wherever a wire passes sheet metal, and [measure your robot](wiring-harness-tests.md#prove-before-you-join) (inferred).

How this is known: pack and plugs from [video 3](../overview/references.md#maker-assembly-videos) (2:33 to 2:48), the other rating from the [product page](../overview/references.md#maker-product-page) and [forum topic 348](../overview/references.md#maker-forum-topic-348); sizes computed from the robot model; wires at `J8` from two photographs in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) pages 34 and 35; the limits of the SM kind from the [JST SM data sheet](../overview/references.md#jst-sm-connector-data-sheet) page 1. The place of plug and slack is from video 3 at 2:33 to 2:42; the width of the channel was worked out from the robot model. Fuse, plug rating and ferrules are this spec's advice.

## Supply of the computer

Behind the switch the current divides, and one part leaves the control board again for the computer. Take the most care with this cable, because a wrong polarity or a wrong voltage in it can destroy the computer. It joins only plus and ground:

| USB-C plug, at `5V5A-OUT` | Round plug, at the computer |
|---|---|
| `A4`, `A9`, `B4`, `B9` (`VBUS`, the supply contacts, 5.2 V) | plus: the center, if your carrier board follows NVIDIA's; measure first |
| `A1`, `A12`, `B1`, `B12` (ground) | ground: the sleeve |
| `A5`, `B5` (`CC1`, `CC2`, by which a device asks for current and voltage) | not joined to the round plug. A normal cable marks itself with one resistor of 5.1 kiloohm from `A5` to ground |
| all others | not joined |

Robots with a Jetson Orin computer have another supply cable, which starts at a servo socket. Do not follow a picture of such a robot:

<!-- BEGIN GENERATED hazards id=servo-sockets-carry-battery-voltage form=short -->
- HAZARD: By the schematic the servo sockets carry the battery's voltage, up to 12.6 V; never feed a Jetson Nano or a 5 V part from them. ([full text](../hardware/power.md#what-is-protected-and-what-is-not))
<!-- END GENERATED -->

### Buy a plain cable that fits

Cables with a USB-C and a round plug are often sold with a chip that asks the source for 9, 12 or 20 V. The controller behind `5V5A-OUT` might grant it ([why](../hardware/power.md#the-computers-supply-can-rise-above-5-v)). So test the cable on a USB-C charger of your own before it comes near the computer: the round plug must show 5 V, not more. Do not use the robot's own socket for such trials.

A marker chip is another thing. It sits in many USB-C cables and only tells the source how much current the cable bears; it asks for nothing, so it does no harm here. Neither the marker nor the resistor on `A5` is needed for this robot, because by the schematic the socket is live even with nothing plugged in. But a USB-C charger gives nothing to a cable without the resistor, and the original cable got nothing from one USB-C source (reported by its owner). So if the trial above shows 0 V, the cable may still be good: try it on a USB-A socket with an adapter. What counts is copper: plain USB-C cables are made for 3 A, so take one that is sold for 5 A, or make your own with AWG 18 wire on all four `VBUS` and all four ground contacts. A cable of your own needs the same proof as a bought one, for shorts and for polarity, [before it is joined](wiring-harness-tests.md#prove-before-you-join).

<!-- BEGIN GENERATED hazards id=computer-supply-socket form=short -->
- HAZARD: Plug nothing but the computer's supply cable into the socket 5V5A-OUT. ([full text](../hardware/power.md#the-computers-supply-can-rise-above-5-v))
<!-- END GENERATED -->

The round plug must also have the right hole. NVIDIA's own carrier takes 5.5 mm outside, 2.1 mm inside, 9.5 mm long, plus in the middle. The robot's carrier is another maker's, and its socket was not measured. A plug with a 2.5 mm hole looks the same and makes poor contact on a 2.1 mm pin.

NVIDIA's own carrier board needs one thing more, a jumper on its header `J48`, to take its supply from the round socket. If you use that board, close it. Carriers of other makers may need none.

### The voltage that must arrive

The computer's module needs 4.75 to 5.25 V and never more than 5.5 V. The converter on the control board makes 5.22 V, set by the two resistors [`R52` and `R53`](control-board-circuit.md#supply-for-the-computer) of 100 and 13 kiloohm. No resistor is exact, so the real voltage lies in a range. With 1 percent on both resistors and on the converter's reference it is 5.07 to 5.36 V, with resistors of 0.1 percent 5.15 to 5.28 V.

On its way the current loses a little in the cable, the plugs and the measuring resistor `R47` (0.05 V at 5 A). **Two limits follow for your meter:** 5.07 to 5.36 V at the open plug, and 4.75 to 5.25 V at the plug with the computer running. If the open plug shows more than 5.36 V or the wrong polarity, do not plug the computer in. If yours is still above 5.25 V with the computer running, shut the computer down and change `R53` to 13.3 kiloohm: 0.600 V x (1 + 100 / 13.3) = 5.11 V.

On the examined robot 4.66 to 5.26 V arrived inside the computer, and about 4.9 V at work ([readings](../hardware/computer-supply.md#what-arrives-from-the-battery)). So for single seconds it already left the range that the module asks for, and your cable should lose no more than the original's.

On the examined robot this path was in use on 2026-12-28: it walked freely with its programs running, which no wall supply allows (inferred). In the readings of 2026-12-29 a wall supply fed the computer instead.

How this is known: contacts from the [schematic](../overview/references.md#maker-schematic) sheet 1, `5V5A-OUT`; plug size, polarity and jumper from [NVIDIA's guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) pages 3 to 5, for NVIDIA's board; limits from the [module's data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) table 28. The range of the voltage was worked out here.

## Data cable and the USB tree

Beside the supply runs the cable that brings the computer's orders. A bought USB 2.0 cable joins `UART` to the upper right USB socket of the computer. Upper, lower, left and right are meant as you see the sockets from outside, looking at the robot's right side. Follow the maker's choice of sockets, although only some devices depend on it.

All four USB sockets hang on one hub, a splitter on the carrier board. In the table a path such as `1-2.3` means bus 1, port 2, where the hub sits, and port 3 of that hub:

| USB path | Speed | What answers there | Socket of the computer |
|---|---|---|---|
| `1-2` | 480 Mbit/s | hub 0bda:5411 with four ports, on the carrier board | none, built in |
| `1-2.1` | 480 Mbit/s | depth camera, 3251:1930 | upper left |
| `1-2.3` | 12 Mbit/s | control board, 1a86:55d4 | upper right |
| `1-2.4` | none seen | the voice device, if the kit has one; free on the examined robot | lower right (inferred) |
| `1-2.2` | none seen | free for your own devices | lower left (inferred) |
| `1-3` | 12 Mbit/s | Bluetooth part of the radio card, 0bda:c822 | none, built in |
| `2-1` | 5000 Mbit/s | hub 0bda:0411, the fast half of the same four sockets | the same four |

So the camera belongs in the upper left socket and the control board in the upper right one. Neither would fail in another socket: the depth camera's driver takes the first camera it finds, and the rule that names the control board fits any port. Two other devices do depend on the port. The plain USB camera of the Starter kit gets its name `usb_cam` only on port 1. The voice device must be on port 3 or 4, because the [rule that names it](voice-devices.md) matches only these, and 3 is taken. So the lower right socket, where the manual puts it, is port 4 and the lower left one port 2. Which socket is which port follows from this and from the manual's wiring; it was not traced (inferred). On a carrier board of another kind the numbers can differ; then change the [device rules](start-up-chain.md), not the cables. A memory stick on the published USB list is not part of the robot; no packing list names one.

Keep camera and control board in different pairs of sockets, as the maker has them, because NVIDIA's own board gives only 1 A to each pair of sockets that stand above each other. The camera asks for a source of 1.5 A but takes less than 1.6 W on average. The control board asks for up to 136 mA, and more when it runs from this cable alone.

Any proper data cable will do. By the USB standard a cable from USB-A to USB-C carries one resistor of 56 kiloohm from the CC contact to the supply inside its USB-C plug, but the control board does not look at it.

With this cable the ground of the computer reaches the control board on two paths, here and through the supply cable. That is so in the original and does no harm. It only means that the measuring resistor `R47` does not see the whole return current.

How this is known: paths, speeds and currents from the [USB list](../evidence/2026-12-29-computer-and-container/usb-devices.txt) of 2026-12-29; sockets from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.1.2 and section 1.2.2.1; the camera's supply from its [specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 5; the limit of a pair from [NVIDIA's guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3.

## Servo cables

The orders that arrive at the control board leave it over the servo cables, together with the battery's current. Each servo needs one cable that comes in, so there are 24. What you have to decide is which socket feeds which servo, how long each cable is, and which plugs it needs.

### Which socket feeds which servo

All ten sockets of the control board are one bus, one signal line that every servo hears, so any socket can feed any servo. The choice only decides lengths and how the current is shared. Use the arrangement below. It needs all six sockets underneath and two on the top, and it matches the maker's pictures as far as these show anything.

Each leg has a chain of its own, from the hip outward. Left legs have odd numbers and right legs even ones:

| Chain | Socket | First servo | then | then |
|---|---|---|---|---|
| leg 1, left front | underneath, left | 5 | 3 | 1 |
| leg 2, left middle | underneath, left | 11 | 9 | 7 |
| leg 3, left rear | underneath, left | 17 | 15 | 13 |
| leg 4, right rear | underneath, right | 18 | 16 | 14 |
| leg 5, right middle | underneath, right | 12 | 10 | 8 |
| leg 6, right front | underneath, right | 6 | 4 | 2 |
| arm | top, the front one of the outer two | 20 | 21, 22 | 23, 24 |
| turntable | top, any other | 19 | | |

The arm so has one feed, as the maker's manual draws it, and the parts list and the [tests](wiring-harness-tests.md) count on that. [A second feed](wiring-harness-current-limits.md#a-second-feed-for-the-arm) is an option.

**The examined robot is joined in another way.** There servo 19 hangs on the board and servo 20 on servo 19, so that turntable and arm are one chain of six. Two loose cables come from under the turntable of that robot, one with a PH2.0 plug for the top of the board and one with a 5264 plug for servo 20. No program notices the difference. But the first plug then carries the current of six servos instead of five, so for a copy the manual's way is better. The maker shows only the arm's socket; the chains inside the legs are inferred. On the examined robot both sockets of the left middle hip servo are in use, and one of its two cables goes on to the leg, as the table says.

### How long each servo cable must be

From the sockets underneath the straight way is about 40 mm to a middle hip, 65 mm to a rear one and 105 mm to a front one. So 160 mm and, for the front legs, 200 mm leave room for the bends. Servo 19 sits about 55 mm from the sockets on the top.

From servo to servo the distance changes as the joint turns, but only a little, because the sockets sit close to the joint axes. The table gives it with all joints in the middle of their travel (position 500 of 1000) and at its largest over the whole travel of 240 degrees:

| From | To | Straight distance, joints at 500 | Longest |
|---|---|---|---|
| hip servo | upper leg | 76 mm | 76 mm |
| upper leg | lower leg | 79 mm | 82 mm |
| board, front one of the outer sockets | servo 20 | 89 mm | 97 mm |
| servo 20 | servo 21 | 84 mm | 85 mm |
| servo 21 | servo 22 | 80 mm | 81 mm |
| servo 22 | servo 23 | 44 mm | 44 mm |
| servo 23 | servo 24 | 67 mm | 77 mm |

So 160 mm leaves about 75 mm for bends and the loop at every joint of leg and arm. For the arm's first cable 200 mm is right, because it must also follow the turntable. The cable runs around brackets, not straight, so try it at both ends of the travel.

### Order of the contacts

Ground is contact 1, supply contact 2 and signal contact 3, at every socket. In the maker's cables all three wires are black, so nothing but the plug tells them apart. The key of the socket, the shape that lets the plug in only one way round, does. **Look into the mouth of the socket and turn the key side up: ground is then on the left**, the supply in the middle and the signal on the right. All servo sockets of which the maker shows the mouth and the contacts follow this one rule:

| Socket | Key side | Where ground is as the part stands |
|---|---|---|
| PH2.0, on the top of the control board | the side with the wide gap in the middle; it looks to the robot's left | at the rear; the print beside them reads minus, plus, S from the rear to the front |
| PH2.0, HTS-20H, seen with the shaft up | the same gap; it is at the top | left |
| PH2.0, HX-12H, seen from the back with the shaft at the top | the same gap; it is at the bottom in the maker's photograph | right, at both of its sockets |
| 5264, HX-35H, seen from the back with the shaft at the top | the side with the two slanted corners; it is at the top | left, at both of its sockets |
| 5264, the six under the control board | not seen | in the [picture of the board](control-board-circuit.md#outline-holes-and-places), which looks from **above**, the left joint of each row, the one toward the robot's right side |

So the HX-12H is not wired the other way round. Its sockets are only turned by half a turn, and a picture on its shop page draws them the other way up again, so never go by the side. The PH rule also agrees with JST's own numbers: contact 1 of the housing PHR-3 is ground. For the 5264 housing no number was found, so crimp by the key side. On a board of your own place the sockets so that they follow the rule.

A cable is right if contact 1 at one end leads to contact 1 at the other. Hold both plugs of a finished cable side by side, contacts toward you and key sides up. Then the same wire must be at the same side of both, also when one plug is PH2.0 and the other 5264. **Test each one with a meter before use.** A swap of 1 and 3 puts the battery's ground on the signal. A swap of 2 and 3 puts 12 V on the signal wire **of all 24 servos at once**, because they share it.

### Two kinds of plug

5264 has its contacts 2.5 mm apart and PH2.0 2.0 mm; they do not mate. By the maker's photograph the sockets underneath the board are 5264, those on the top PH2.0 (inferred). The leg servos and servo 20, which are of the model HX-35H, take 5264, and servo 19, an HTS-20H, takes PH2.0. On the examined robot the free sockets on the top have the shape of PH sockets too.

For the other arm servos, model HX-12H, the maker's documents disagree: the shop page says PH2.0, the manual 5264. Two things speak for PH2.0 (inferred). In the maker's drawing of this servo the sockets are 8.0 mm wide, like those of the HTS-20H, and not 9.5 mm like those of the HX-35H. And the photograph in the HX-12H's own manual shows the square mouth with one wide gap in its wall that a PH socket has, not the slanted corners of a 5264. Look into the socket before you order: slanted corners mean 5264.

How this is known: the bus from the [schematic](../overview/references.md#maker-schematic) sheet 2; servo numbers from the [servo map](../hardware/servos.md#servo-map); socket kinds from the [photograph of the board](../overview/references.md#maker-manual-chapter-1) section 1.2.2.4 and the servo manuals; the key sides from the same photograph and from the pictures in the manuals of the [HX-35H](../overview/references.md#maker-hx-35h-user-manual) page 3, the [HTS-20H](../overview/references.md#maker-hts-20h-user-manual) page 3 and the [HX-12H](../overview/references.md#maker-hx-12h-user-manual) page 2, where the contacts of only one of the two sockets are marked; the number of the PH contact from the [JST PH](../overview/references.md#jst-ph-connector-data-sheet) page 2. The chains are inferred. What is said of the examined robot was seen on a photograph of 2026-12-27 (not published yet), and that servos 19 and 20 are joined in this way was reported by its owner. The width of the sockets is from the maker's [model of the HX-12H](../overview/references.md#maker-hx-12h-3d-model). The distances between servos were computed from the sockets drawn in the maker's robot model ([Hiwonder's code](../overview/references.md#maker-code), the meshes of body, legs and arm). They are from socket to socket, the farther pair of each two servos.

<details>
<summary>Every servo cable: 24 rows with its two ends, plugs and route</summary>

<!-- BEGIN GENERATED table file=data/hardware/connections.yaml columns=cable,from_connector,to_board,plug_shapes,route where=group:servo-bus notes=no -->
| Cable | Connector | To | Plugs | Route |
|---|---|---|---|---|
| arm servo cable | P1 to P10: of the four on the top, the front one of the outer two (Hiwonder's document) | servo-20 (inferred) | PH2.0 plug at the board; white 5264 plug at servo 20 (inferred) | Up through the gap between the top plate and the housing of the turntable, behind the arm on the left side. It must allow the whole turn of the turntable. (Hiwonder's document) |
| leg 1 (left front), board to hip | P1 to P10: one of the three underneath on the robot's left | servo-5 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 1 (left front), hip to upper leg | servo socket | servo-3 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 1 (left front), upper to lower leg | servo socket | servo-1 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| leg 2 (left middle), board to hip | P1 to P10: one of the three underneath on the robot's left | servo-11 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 2 (left middle), hip to upper leg | servo socket | servo-9 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 2 (left middle), upper to lower leg | servo socket | servo-7 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| leg 3 (left rear), board to hip | P1 to P10: one of the three underneath on the robot's left | servo-17 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 3 (left rear), hip to upper leg | servo socket | servo-15 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 3 (left rear), upper to lower leg | servo socket | servo-13 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| leg 4 (right rear), board to hip | P1 to P10: one of the three underneath on the robot's right | servo-18 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 4 (right rear), hip to upper leg | servo socket | servo-16 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 4 (right rear), upper to lower leg | servo socket | servo-14 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| leg 5 (right middle), board to hip | P1 to P10: one of the three underneath on the robot's right | servo-12 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 5 (right middle), hip to upper leg | servo socket | servo-10 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 5 (right middle), upper to lower leg | servo socket | servo-8 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| leg 6 (right front), board to hip | P1 to P10: one of the three underneath on the robot's right | servo-6 | 5264 at both ends | Over the deck, under the board, to the notch above the hip servo, whose sockets face up just below the deck. |
| leg 6 (right front), hip to upper leg | servo socket | servo-4 | 5264 at both ends | Over the hip joint, with a loop that lets the leg swing. |
| leg 6 (right front), upper to lower leg | servo socket | servo-2 | 5264 at both ends | Past the knee, with a loop on the open side of the leg. |
| turntable servo cable | P1 to P10: one of the four on the top | servo-19 | PH2.0 at both ends | Inside the body, from the control board forward to the housing under the turntable. |
| arm, servo 20 to servo 21 | servo socket | servo-21 | 5264 at servo 20; the plug that fits the HX-12H at servo 21 | Along the left side of the arm, with a loop at the joint. |
| arm, servo 21 to servo 22 | servo socket | servo-22 | the plug that fits the HX-12H, at both ends | Along the left side of the arm, with a loop at the joint. |
| arm, servo 22 to servo 23 | servo socket | servo-23 | the plug that fits the HX-12H, at both ends | Along the left side of the arm, with a loop at the joint. |
| arm, servo 23 to servo 24 | servo socket | servo-24 | the plug that fits the HX-12H, at both ends | Along the left side of the arm, with a loop at the joint. |
<!-- END GENERATED -->

</details>

## Sensor and display cables

The remaining cables serve the sensors, the display and a few small parts. They carry less current than the servo cables, so what matters most is the order of the contacts. A cable whose two plugs have the same number of contacts is not always straight, as the lidar's shows:

| Cable | Contacts |
|---|---|
| Lidar | lidar 4 (P5V) to `5V`, 3 (GND) to `GND`, 1 (Tx) to the contact that leads to header pin 10; 2 (PWM) to ground at the lidar |
| Depth camera | USB-A 1 (5 V) to camera 1 and 2; USB-A 3 (D+) to camera 3; USB-A 2 (D-) to camera 4; USB-A 4 (ground) to camera 5 and 6 |
| Display | `P02` 1 to 1 (5 V), 2 to 2 (ground), 3 to 3 (SDA), 4 to 4 (SCL); see [small devices](small-devices-integration.md#connection) |

Join the lidar by name, never by number, because the contacts stand in a different order at each end. Header pin 10 is the receive line of the computer's 40-pin header; the expansion board, which sits on that header, leads it to the lidar's socket. The maker's own cable has four wires, all black, so do not copy it by color; where its fourth wire goes is not known. In a cable of your own solder a short wire from contact 2 onto the ground wire, about 15 mm behind the lidar's plug, and cover the joint with shrink tube, because a ZH contact is made for one wire. The full story is on [lidar and camera integration](lidar-and-camera-integration.md#wire-the-lidar).

### Which header is P02

The display's cable has two sockets to choose from. Both headers at the rear edge of the control board carry the same print, and only one serves the display. Look at the board from above with the rear edge at the top: `P02` is the right one, toward the robot's left side. The four joints read `SCL`, `SDA`, `GND`, `5V` from left to right. `SDA` and `SCL` are the two signal wires of I2C, the bus over which the board writes to the display. For the cable take 200 to 250 mm.

### Voice device and antenna

Two more cables hang on the computer, and you can leave both for later. Only the Advanced and Ultimate kits have a voice device. It takes one bought USB cable, 280 mm, with USB-C at the device, into the lower right socket. The bare boards of the six-microphone array have two USB sockets, one for sound and one for commands. The maker's housing has one, so a hub probably sits inside it (inferred). On the examined robot the device was not plugged in.

The antenna needs thin leads from the radio card to the antenna plate at the rear of the computer. There are most likely two, because the radio [works with two antennas](../hardware/computer.md#wi-fi-and-bluetooth) (inferred). Their plugs are not known, so take what fits your radio card. That there are such leads at all is inferred: the maker's manual mounts the plate, and the only radio of the robot is that card.

### Parts without a cable, and parts in doubt

Two parts plug in directly. The expansion board sits on the 40-pin header of the computer, its keys toward the robot's right side. The gamepad's receiver sits in `USB-OTG` of the control board.

Three things in the maker's pictures may puzzle you:

- **A plug in the display socket of the computer.** The robot needs none. The dummy plug in some of the maker's photographs belongs to robots with a Jetson Orin.
- **A box under the deck, most likely a loudspeaker.** It must have a cable, but no document names it. The Ultimate kit is the one drawn with it. Leave it out.
- **A fan on the computer.** The examined robot has one, and it reports its speed ([cooling](../hardware/computer.md#temperature-sensors-and-cooling)), although of the maker's pictures only the figure of the Nano's sockets shows a fan; its photograph and the assembly drawings show the bare heat sink. Its lead is probably the thin red and yellow wires past the front end of the heat sink (inferred), but no fan can be seen on the one photograph; its plug and its number of wires have not been seen. NVIDIA says that the bare heat sink is enough for 10 W at 25 degrees Celsius around it. If you fit one, take a 5 V fan with four wires for the fan header of your carrier.

How this is known: camera contacts from its [specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 5, those of USB-A from the USB standard; `P02` from the places worked out on [control board circuit](control-board-circuit.md#outline-holes-and-places) (inferred); the seat of the expansion board and the antenna from the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 10, the voice device's one cable from its pages 24 and 27 and the two of the bare boards from the [six-microphone lesson](../overview/references.md#maker-ring-microphone-lesson) page 17; the fan from the manual's pages 9, 10, 29 and 93 and [NVIDIA's guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3.

## Wire thickness

Now that every cable has its ends, its wire must be thick enough for the current. The maker states no thickness and nobody has measured the current in any of these cables, so the figures below are worked out from the documents, to choose by. "Drop" is the voltage lost on the way; "small" means that it does not matter.

| Path | Current to plan for | Why | Take | Drop in it |
|---|---|---|---|---|
| Battery lead | 10 A, for moments more | the most that the pack may give, by the maker's staff | AWG 16 | 53 mV at 10 A over 0.2 m |
| Supply of the computer | 5 A | the name of the socket, and the most that the module takes; [more hangs on it](wiring-harness-current-limits.md#the-computers-cable-feeds-more-than-the-module) | AWG 18 | 52 mV at 5 A over 0.25 m |
| First cable of a leg | 3 A | three servos at the 1 A that the maker's guide allows for each | AWG 22 | 64 mV at 3 A over 0.2 m |
| Cable to servo 20 | 5 A by the same rule | five servos | AWG 24, the thickest that a PH contact takes; [a second feed](wiring-harness-current-limits.md#a-second-feed-for-the-arm) halves the load, if you want it | 168 mV at 5 A over 0.2 m |
| Servo to servo, last cable | 1 A, 3 A when blocked | one servo | AWG 22, or 24 with a PH plug | small |
| Lidar | 0.3 A | its data sheet | AWG 26 or 28 | small |
| Display | not known | nobody measured it; it is one small module | AWG 26 | small |
| Depth camera | 1.5 A, the source that it asks for; about 0.3 A on average | its data sheet | supply wires AWG 24 | 139 mV at 1.5 A over 0.55 m |
| Data cable of the control board | 0.14 A | what the board declares over USB | as bought | small |

The drop counts both wires: V = 2 x length x current x resistance per meter, with 13.2 milliohm per meter for AWG 16, 20.9 for AWG 18, 53 for AWG 22 and 84.2 for AWG 24.

The row to look at twice is the cable to servo 20, because its plug is too small for the current. Build it all the same, and never hold a joint against a stop, because a blocked servo or leg overloads its plug in the same way. The page [current limits](wiring-harness-current-limits.md) says what each plug bears, how a second feed takes load off the arm's first cable, and what else hangs on the computer's cable.

How this is known: stall currents from the servo manuals ([models](../hardware/servos.md#models)); 1 A a servo from the [driving circuit guide](../overview/references.md#maker-servo-driving-circuit-guide) page 7; the thickest wires that the plugs take from [Molex 5264](../overview/references.md#molex-5264-product-specification) page 2 and [JST PH](../overview/references.md#jst-ph-connector-data-sheet) page 1. All sums are this spec's.

## Slack and fixing

A cable of the right length and thickness can still tear, because joints move by up to 240 degrees and what fits in one pose can be too short in another. Lay the cables as the maker's robots show it:

- At each leg joint a flat loop stands free on the open side, and none is tied to a moving part. Both cables of a hip servo come up through the notch of the deck above it: the feed from the board, and the cable that goes back over the edge of the deck, beside the hip, down to the leg.
- Along the arm the servo cables run on the left side with one loop at each joint, and the camera cable on the right side. Two ties hold the camera cable, one at the lower arm and one near the turntable, with a wide loop past the elbow. Set the ties with the arm stretched up, then fold the arm and look again.
- At the wrist the cable from servo 23 to servo 24 needs the longest loop, because the wrist turns.
- At the turntable both cables come out of the gap between the top plate and the arm's housing, the servo cable left and the camera cable right. Each needs a loop long enough for the whole turn.
- At the rear the supply cable lies between the computer and the rear panel, clear of the rear legs, and so does the data cable if you lay it to the rear. The angled plugs save the room that straight ones would need.
- In the bay the battery's plug lies [in the channel beside the pack](#where-plug-fuse-and-slack-go), not on it, so that the cover does not press on it.

How this is known: seen in the [assembly videos](../overview/references.md#maker-assembly-videos), video 1 at 0:07, video 2 at 0:12 to 0:40 and video 3 at 1:11 and 2:59 to 3:45, and in the photograph of the standing robot in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 39. The advice to test in several poses is this spec's, and the loop at the wrist is inferred.

## Check your copy

Before the cables are joined, prove every contact that this page calls inferred. The page [proofs and tests](wiring-harness-tests.md#prove-before-you-join) has one short measurement for each: which screw of `J8` is plus, which contact of the computer's round socket is ground, whether the supply cable is plain, and eight more. Never join a bought or original part by an inferred value. With every contact proved, join the harness and test it as a whole, in the nine steps of [proofs and tests](wiring-harness-tests.md#check-your-copy). They find a short, a swapped wire and a poor crimp before the battery is plugged in, and a weak contact afterwards.

## What to copy and what not

A harness that passes these tests need not be a likeness of the maker's. Four things must stay as they are, because other parts of the robot rely on them:

| Keep | Because |
|---|---|
| the two different plugs of the supply and data path, and their sockets left and right | the boards are laid out for them |
| a USB camera in the upper left socket, a voice device in the lower right one | their device rules look at the port; those of the depth camera and the control board do not |
| the data cable that also feeds the board | the maker's programs talk to the board with the battery off |
| angled USB plugs, each [with its cable to the right side](#which-way-the-angled-plugs-turn) | straight ones need more room beside the legs |

The second table changes what is weak in the original, and nothing else notices the change:

| Change | Because |
|---|---|
| add a fuse at the pack | a short is otherwise limited only by the battery, the wires and the switch |
| a plug and a switch made for 15 A direct current, or a transistor that the switch drives ([circuit](control-board-circuit.md#power-input)) | the original's ratings are not known, and the switches of the same series in [one catalog](../overview/references.md#ck-slide-switches-data-sheet) (pages 60 to 89) are made for 0.3 A a contact |
| colored wires in the servo cables, at least for ground | three black wires hide a swap |
| a second feed for the arm | its first plug is overloaded by the maker's own rule |
| cap the pack's second lead | it is most likely live, in a metal box |

How this is known: the reasons are given, with their sources, in the sections above.

**Next:** [Proofs and tests](wiring-harness-tests.md), before you join anything; then [commissioning](commissioning.md), for the order in which everything is joined for the first time, and [servo set-up](servo-setup.md), before the servos hang on one bus.

## Open questions

Lengths, wire thickness, the kind of the battery plug and the chains inside the legs stay open until a robot is opened. You can build without them, but your cables will then be your own design and may not fit an original part.

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **Battery and its lead:** the label of the examined robot's pack: capacity, discharge rate, protection; and both leads with their plugs, each from the side and from the front with a ruler.
- TODO(teardown-measure): **Battery and its lead:** length, width, height and mass of the pack, and the contacts of the plug: distance, width and which one is plus.
- TODO(teardown-photo): **Battery and its lead:** the two wire ends taken out of `J8`: bare, tinned or crimped; and the print on the wire.
- TODO(teardown-photo): **Where the sockets are:** the six sockets under the control board from the side, with a plug in one of them: which way does the plug go in, and how much height is left to the deck?
- TODO(teardown-measure): **Where the sockets are:** height of the control board, the computer, the expansion board and the top plate over the deck, and the distance of each board from the front edge of the deck.
- TODO(teardown-photo): **Which way the angled plugs turn:** the right side of the computer with all plugs in: which way the round plug turns its cable, and whether a jumper sits beside the round socket.
- TODO(teardown-measure): **Supply of the computer:** inner and outer size of the round plug, which contact is plus, resistance of the cable from end to end, and from each CC contact of its USB-C plug to ground.
- TODO(teardown-photo): **Servo cables:** follow every cable from the board to the last servo, and photograph the plugs of servos 20 to 24.
- TODO(teardown-photo): **Sensor and display cables:** the display's cable with both plugs and its way through the deck; the antenna leads; the computer's fan with its lead and plug.
- TODO(teardown-photo): **Where the sockets are:** the box under the deck behind the battery, most likely a loudspeaker ([sizes](../hardware/mechanical.md#size-and-mounting-of-boards-and-parts)). In the maker's video a black part with a white label stands there. What is it, and where does its cable go?
- TODO(ask-maker): **Battery and its lead:** which pack belongs to which kit, 3500 mAh or 6000 mAh; kind of its plug; rating of the switch `S1`.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>24 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/simulations/rospider_description/meshes/body/base_link.STL
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>13 places cited</summary>

  - sheets 1 and 2
  - sheet 1
  - sheet 2
  - sheet 2, power input (J8, DC-IN, S1), servo sockets and 3.3 V supply (fuse F1)
  - sheet 2, power input
  - sheet 2, servo sockets
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
  - sheet 2, P02
  - sheet 2, servo sockets (net VIN)
  - sheet 1, PD output circuit (U4, U8, PP1, R42)
  - sheet 2, 5V5A supply (R56)
  - sheet 2, P1 to P10

  </details>

- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page))
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>22 places cited</summary>

  - section 1.2.1.2
  - page 24
  - section 1.2.1.2 and pages 10, 24 and 27
  - pages 34 and 35
  - section 1.2.1.2 and section 1.2.2.1
  - section 1.2.2.4
  - page 10
  - page 39
  - section 1.3.1.2 (the plug behind the cover)
  - section 1.3.1.1
  - section 1.1.2
  - section 1.2.2.1, figure of the Jetson Nano
  - section 1.2.1.2, figures of the control board's cable
  - section 1.3.1.2
  - section 1.3.1.2, photograph of the charger jack
  - section 1.8.2.1
  - section 1.8.1
  - page 27
  - pages 24 and 27
  - section 1.2.1.2, figure of the arm's cable
  - section 1.2.2.4, photograph of the control board
  - section 1.3.2.2, photograph of the standing robot

  </details>

- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide))
  - page 3
  - page 3, cables for the Jetson Nano
- [Hiwonder's assembly videos](https://www.youtube.com/playlist?list=PLFbzd0m6AcmKRgvwlMZkxmDms8BGc_XYk) ([details](../overview/references.md#maker-assembly-videos))

  <details>
  <summary>7 places cited</summary>

  - video 3, 2:34 to 2:38
  - video 3, 2:33 to 2:42
  - video 1, 0:07
  - video 2, 0:20 to 1:00
  - video 1, 0:07 and 1:04 to 1:20
  - video 1, 0:07 to 0:46
  - video 3, 1:11

  </details>

- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): page 17
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual)): page 3
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
  - page 3
  - page 4
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual)): page 2
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))
- [Servo driving circuit guide](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf) ([details](../overview/references.md#maker-servo-driving-circuit-guide)): page 7
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) ([details](../overview/references.md#jst-ph-connector-data-sheet))
  - pages 1 and 2
  - page 2
  - page 1
- [JST ZH data sheet](https://www.jst-mfg.com/product/pdf/eng/eZH.pdf) ([details](../overview/references.md#jst-zh-connector-data-sheet)): pages 1, 3 and 4
- [JST XH data sheet](https://www.jst-mfg.com/product/pdf/eng/eXH.pdf) ([details](../overview/references.md#jst-xh-connector-data-sheet)): pages 1 to 5
- [JST SM data sheet](https://www.jst-mfg.com/product/pdf/eng/eSM.pdf) ([details](../overview/references.md#jst-sm-connector-data-sheet)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification))
  - pages 1 and 2
  - page 2
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide))
  - pages 3 to 5
  - page 3
- [IP2723T data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20210701/C2838875_666915D3270A55C14E1355E28560FD2D.pdf) ([details](../overview/references.md#injoinic-ip2723t-data-sheet))
- [C&K slide switch catalog](https://www.farnell.com/datasheets/1851186.pdf) ([details](../overview/references.md#ck-slide-switches-data-sheet)): pages 60 to 89
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet)): section 5.3
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet)): section 5

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
