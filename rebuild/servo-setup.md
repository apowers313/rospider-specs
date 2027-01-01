<!--
title: Servo set-up
description: "How to turn 24 new servos into the servos of this robot -- shafts and horns, stored settings with every packet, a set-up program, mounting, trimming, and tests of the result."
part: rebuild
status: draft
order: 16
group: Hardware
-->
# Servo set-up

The 24 servos move every joint of the legs and the arm. Each is a motor with electronics of its own, and you buy it ready made. What you make is its set-up: the number it answers to, the limits stored in it, the way round it is built in, and its zero. The robot's programs send a servo only its number, a position and a time. So they move the right part to the right place only if every servo is set up like the original. The control board carries these orders to the servos, and the frame holds them. Remember one rule: every new servo answers to number 1, so connect them one at a time until each has a number of its own.

The settings were read from the 24 servos of the examined robot. Shafts, horns and mounting directions come from the maker's drawings and robot model, and the behavior from the maker's documents. No setting command was sent to the examined robot, so the procedures are **not tried** there; what other owners tried on their ROSpider is marked. A rebuild still cannot know which sign of the zero's correction turns which way, or where to buy the horns of the leg joints; the [open questions](#open-questions) list the rest.

Read first: [servo bus protocol](../api/servo-bus-protocol.md) for the packets, [from parts to a walking robot](commissioning.md) for where these steps belong in the whole work.

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The drawing shows one servo among its neighbors. What you set up are the settings in the servo's upper box, and the place where the horn, a disc that carries the next part, is pushed onto the shaft.

```mermaid
flowchart TB
  programs["The robot's programs"] -->|"servo number, position, time"| board["Control board"]
  board -->|"servo bus: one wire<br/>shared by all 24"| stored
  subgraph servo ["One servo"]
    stored["Stored: ID, limits, offset"] --> motor["Motor and toothed shaft"]
  end
  motor -->|"horn, fits only<br/>tooth by tooth"| part["Next part of the leg or arm"]
```

## How a servo comes to its place

Follow servo 22, the third tilt joint of the arm, from the box to the finished joint. You plug it alone into a servo socket of the control board and ask for its ID, the number by which a servo knows that it is meant. The question goes to address 254, which reaches whatever servo is there, and it answers 1.

Now you write its settings. The voltage limits become 4500 and 14000 mV, because the maker's protocol names 12000 mV as the upper limit of a new servo and a full battery has 12600. The temperature limit becomes 70 degrees C and the position limits 80 and 980. These are counts, the servo's unit of position: 0 to 1000 over 240 degrees, so one count is 0.24 degrees. The offset, a stored correction of the zero, becomes 0, and last comes the ID 22. All of that stays in the servo when the power goes.

Then you send it to 500, the middle of its range, and it holds there. Now you push the horn onto its toothed shaft. The shaft has 25 teeth, so the horn goes on only in steps of 14.4 degrees, which are 60 counts, and the arm may stand up to 30 counts off. The offset takes the rest away: it shifts the servo's zero, so that count 500 means "straight" for this joint.

```mermaid
flowchart TB
  A["New servo: ID 1, offset 0"] -->|"alone on the bus"| B["Voltage, temperature and position limits stored"]
  B --> C["Own ID, 1 to 24"]
  C -->|"command 500"| D["Holds its middle"]
  D -->|"push the horn on"| E["Joint within half a tooth of its zero"]
  E -->|"offset, then save"| F["Joint at its zero"]
  F --> G["All servos on one bus"]
```

This has three consequences:

- **The programs need no table of errors,** because the correction sits in the servo.
- **Never copy offsets to another robot.** Each belongs to one servo with one horn.
- **Copy the limits.** They do not belong to one unit: another team read the same limits from its robot.

How this is known: settings measured on 2026-12-28; the same limits at a [second robot](../overview/references.md#rospider-2nd-robot-measurements) section 2; teeth counted in the shafts that the maker's robot model contains; the maker's [servo bus protocol](../overview/references.md#maker-servo-bus-protocol) section 4.

## What you need

Before you can follow that path you need the servos, their horns, a way to talk to them, and a supply:

- **24 servos** of three models: 19 HX-35H (servos 1 to 18 and 20), one HTS-20H (servo 19) and four HX-12H (servos 21 to 24). Which model sits where is inferred ([why](../hardware/servos.md#which-model-sits-where)). Ask for the HX-12H for 9 to 12.6 V: the shop page also describes one for 6 to 8.4 V, which this robot's battery would overload.
- **Horns,** described below. The HTS-20H comes with plastic horns only. Its metal horn is a separate article on the same shop page, "Metal Servo Horn", number 21100041: one round horn with four threaded holes and five small screws. By its picture one of the five should hold the horn on the shaft (inferred), so try it before you look for another.
- **A way to the bus.** Use the robot's own control board with your computer, or an [adapter](servo-behavior-and-adapter.md#talking-to-a-servo-without-the-control-board), or the maker's [debugging board](../overview/references.md#maker-servo-debug-board-manual) V2 with its Windows program. Only the last two reach the servo's light, its alarms and motor mode, in which it turns without end.
- **A supply** of 11 to 11.8 V and at least 3 A, the current that an HX-35H may draw when it is blocked. Stay below 12 V for the first set-up, because by the protocol a new servo may stop above that. Use a bench supply with its current limit at 3.5 A, not a battery, and prove its polarity before you join it: neither the original board nor a servo is known to survive a reversed supply.
- **Tools:** a square, a straightedge, a ruler, a plumb line, and a marker for the number of each servo.

### Shafts and sockets of the three models

Whether a horn, a screw or a cable fits depends on the model. All three have 25 teeth on the driven shaft, so look for the differences:

<!-- BEGIN GENERATED table file=data/hardware/servo-models.yaml columns=model,shaft_diameter_mm,shaft_screw,sockets,delivered_with notes=no -->
| Model | Shaft over the teeth (mm) | Screw in the driven shaft | Sockets | Comes with |
|---|---|---|---|---|
| HX-35H | 6.0 (Hiwonder's code) | M3 x 6 (Hiwonder's document) | two side by side on the back, the side of the support shaft (Hiwonder's document) | a driven and a support horn of metal with four holes each, a 200 mm cable, one M3 x 6 machine screw, one M3 x 5 x 7 washer-head self-tapping screw, ten M2 x 6 flat-head screws whose thread is coated with thread lock (Hiwonder's document) |
| HTS-20H | 6.0 (Hiwonder's code) | unknown (measure it during the teardown) | three, one on each of three sides of the housing (Hiwonder's document) | plastic arms and a plastic horn, a cable, a bag of screws; the metal horn is sold separately, as "Metal Servo Horn", article 21100041 (Hiwonder's document) |
| HX-12H | 5.9 (Hiwonder's code) | M3, thread 5.5 mm deep (Hiwonder's document) | two side by side on the back, the side of the support shaft (Hiwonder's document) | a driven horn of metal with four holes, a support horn of plastic with eight holes, a ball bearing 3 x 8 x 4 mm for the support shaft, a 200 mm cable, screws (Hiwonder's document) |
<!-- END GENERATED -->

The HX-35H and the HX-12H have a second, smooth shaft on the back, the support shaft. It carries load but does not drive. So most joints have two horns, one on each side; servos 19, 23 and 24 have only the driven one.

If you cut a horn yourself, these are the teeth as the robot model draws them: V-shaped with rounded valleys, 14.4 degrees apart, 6.0 mm over the tips and 5.2 mm between the valleys, on the last 3 mm of the shaft (5.9 and 5.05 mm on the HX-12H, over 3.5 mm). The drawn socket of a horn is 0.05 mm wider over the tips. No measured tooth stands behind this, so reworking a bought horn is safer.

How this is known: teeth and shaft diameters worked out from the maker's robot model; screws, sockets and package contents from the maker's manuals and shop pages.

### Servo bodies and horns

The next table gives the sizes to order, turn or drill by. The first three rows are the bare servos, the others the horns. Find a horn by its side, driven or support, and by the servo's number:

<!-- BEGIN GENERATED table file=data/hardware/part-dimensions.yaml columns=part,size_mm,mounting_holes where=component:bus-servos notes=no -->
| Part | Size (mm) | Mounting holes |
|---|---|---|
| HX-35H | 45.2 x 24.7 x 36.3 | four on the front and four on the back, 24.5 apart along and 20.5 apart across; 1.6 in diameter and about 5 deep, for self-tapping M2. The front pair far from the shaft differs: 20.0 apart, 2.2 wide and through the housing, for M2 x 28 (Hiwonder's document) |
| HTS-20H | 40 x 20 x 40.5 | four open slots in the ears, 10.0 apart across and 49.5 apart along, 4.5 wide (Hiwonder's document) |
| HX-12H | 35.19 x 26.19 x 28.20 | four, 23.0 apart across and 13.3 apart along, on the front and on the back; 1.6 in diameter (Hiwonder's document) |
| Horn on the driven shaft, servos 5, 6, 11, 12, 17 to 23 | 19.0 diameter x 5.5 | four on a circle of 14.0, 90 apart, 1.6 in diameter; one in the middle for the M3 screw |
| Horn on the support shaft, servos 5, 6, 11, 12, 17, 18 and 20 | 20.0 diameter x 5.8 | four on a circle of 14.0, 90 apart, 1.6 in diameter; one of 6.0 in the middle for the support shaft |
| Horn on the driven shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 5.0 | eight on a circle of 14.0, 45 apart, 1.8 in diameter, widened to 3.8; one in the middle for the M3 screw |
| Horn on the support shaft, upper and lower leg servos (1 to 4, 7 to 10, 13 to 16) | 19.5 diameter x 3.5 | eight on a circle of 14.0, 45 apart, 1.8 in diameter, widened to 3.8; one of 6.3 in the middle |
| Horn on the support shaft, servos 21 and 22 | 19.4 diameter x 4.5 | eight on a circle of 14.0, 45 apart, 1.6 in diameter; one of 7.9 in the middle for the ball bearing |
| Horn on the driven shaft of servo 24 | 19.2 diameter x 5.0 | four on a circle of 14.0, 90 apart, 2.5 in diameter; one in the middle for the M3 screw |
<!-- END GENERATED -->

All horns have their holes on the same circle of 14.0 mm. The two rows for the upper and lower legs are the ones to plan for, because these horns with eight holes are in no shop package that was found.

By the picture on the HX-35H's product page, these screws hold the joint together:

| What is held | Screw |
|---|---|
| driven horn on the shaft | one M3 x 6 machine screw |
| support horn | one washer-head self-tapping screw M3 x 5 x 7 |
| bracket on a horn | M2 x 6 flat-head screws, coated with thread lock |
| bracket on the housing | self-tapping screws M2 x 4; M2 x 28 in the two holes on the toothed side that lie far from the shaft, because [a short screw does not hold there](frame-screws-and-fits.md#screws-into-servo-housings) |

The same page contradicts itself about the horns: its packing list holds both, but the picture above calls them "sold separately", and the shop has them as article 21100146. So ask before you order.

The pictures of the assembled robot show raised round heads on the horns, [not flat ones](frame-and-legs.md#what-is-screwed-to-what). Which screws the robot really has waits for the teardown.

How this is known: sizes of the servos and their holes from the maker's documents and 3-D models; horns worked out from the shapes in the maker's robot model; packages and screws seen on the shop pages, the pictured screws on the [HX-35H product page](../overview/references.md#maker-hx-35h-product-page). The article numbers stand in the data of the shop pages, not in their visible text.

### Horns that fit the leg forks

If you use the horns that come with the HX-35H, make two forks of each leg wider than the robot model's 38.1 mm: the level fork of the hip bracket and that of the upper leg frame. The 38.1 mm are for the model's thin horns with eight holes. The maker's 3-D model of the HX-35H holds only two horns with four holes, 19.0 and 20.0 mm in diameter. A horn with four holes on the same circle fits the same bracket in every fourth part of a turn, but it is thicker: 5.5 and 5.8 mm in place of 5.0 and 3.5, together 2.8 mm.

**How much wider, measure on one servo with both horns screwed on,** from the outer face of one horn to that of the other. The maker's drawings give between 39.0 and 41.0 mm, and [most of them lie near 40.5 mm](frame-screws-and-fits.md#width-over-the-horns). So plan with that figure until you have measured (inferred). [Both walls of a fork move alike](frame-screws-and-fits.md#which-wall-moves), and the upper leg cover grows with its frame. The other way is to turn horns of your own by the sizes in the table above, and to keep the fork at 38.1 mm.

How this is known: worked out from the shapes in the maker's robot model and the maker's 3-D model of the servo. No horn has been measured.

## What each servo stores

With the parts at hand, you need the values to write. Two are the same everywhere: the voltage limits are 4500 and 14000 mV in all 24 servos. Servos 1 to 18, in the legs, also share the others, 0 to 1000 counts and 85 degrees C. Only the arm needs a table:

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,limit_low,limit_high,temperature_limit_c where=group:arm sort=servo_id notes=no -->
| Servo ID | Joint | Lowest position | Highest position | Temperature limit (C) |
|---|---|---|---|---|
| 19 | joint1 (Hiwonder's code) | 20 | 980 | 85 |
| 20 | joint2 (Hiwonder's code) | 0 | 1000 | 85 |
| 21 | joint3 (Hiwonder's code) | 50 | 950 | 70 |
| 22 | joint4 (Hiwonder's code) | 80 | 980 | 70 |
| 23 | joint5 (Hiwonder's code) | 50 | 950 | 70 |
| 24 | r_joint (Hiwonder's code) | 380 | 800 | 70 |
<!-- END GENERATED -->

So servo 20 is set like a leg servo, and only servo 19 and servos 21 to 24 differ. The gripper, 24, has the narrowest range: a command for a tighter or wider grip than 380 to 800 stops at the limit. The offsets of the examined robot lie between -24 and 26 and are of no use to you.

<details>
<summary>Joint, model, position limits and temperature limit of every servo (24 rows)</summary>

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,model,limit_low,limit_high,temperature_limit_c,known_by sort=servo_id notes=no -->
| Servo ID | Joint | Model | Lowest position | Highest position | Temperature limit (C) | Known by |
|---|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 2 | tibla_RF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 3 | femur_LF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 4 | femur_RF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 5 | coxa_LF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 6 | coxa_RF_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 7 | tibla_LM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 8 | tibla_RM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 9 | femur_LM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 10 | femur_RM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 11 | coxa_LM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 12 | coxa_RM_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 13 | tibla_LR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 14 | tibla_RR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 15 | femur_LR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 16 | femur_RR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 17 | coxa_LR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 18 | coxa_RR_joint (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 19 | joint1 (Hiwonder's code) | HTS-20H (inferred) | 20 | 980 | 85 | measured |
| 20 | joint2 (Hiwonder's code) | HX-35H (inferred) | 0 | 1000 | 85 | measured |
| 21 | joint3 (Hiwonder's code) | HX-12H (inferred) | 50 | 950 | 70 | measured |
| 22 | joint4 (Hiwonder's code) | HX-12H (inferred) | 80 | 980 | 70 | measured |
| 23 | joint5 (Hiwonder's code) | HX-12H (inferred) | 50 | 950 | 70 | measured |
| 24 | r_joint (Hiwonder's code) | HX-12H (inferred) | 380 | 800 | 70 | measured |
<!-- END GENERATED -->

</details>

Three further settings cannot be reached through the control board, so the examined robot's were never read. Leave them as delivered. If you have an adapter, you can compare them:

| Setting | Read with | Expected value |
|---|---|---|
| Mode | 0x1E | 0 (goes to positions); not stored, so every start gives it |
| Light | 0x22 | 0 (on) |
| Alarms that make the light flash | 0x24 | 7 (all three: heat, voltage, blocked shaft) |

How this is known: limits and offsets measured on 2026-12-28; the expected values of the three unread settings are the maker's documents, among them the pictures in the [HX-35H manual](../overview/references.md#maker-hx-35h-user-manual) page 16, which show the light on and all three alarms chosen.

### What a new servo holds

Write every value, even if a new servo seems to have it already, because the maker's documents disagree. ID 1 and offset 0 are stated by every manual. For the voltage limits the protocol gives 6500 and 12000 mV as delivered. But the four servos that the maker's texts read out all hold 4500 and 14000 mV, with 0 to 1000 counts and 85 degrees C: one in a picture that the manuals of the HX-35H and the HTS-20H share, and one each in the guides for the Jetson Nano, Arduino and STM32 boards.

So your new servos probably hold 4500 and 14000 mV already, and the protocol's figures are out of date (inferred). Do not count on it, because none of the four was fresh (their offsets are -5, 38, -24 and -125), no text names their models, and three of them ran on 6.7 to 8.1 V, below the range of this robot's models. For the HX-12H the 85 degrees C are doubtful too: those of the examined robot hold 70, and it is not known who set that. A student team found a new HX-35H at ID 1 and count 499.

How this is known: [servo bus protocol](../overview/references.md#maker-servo-bus-protocol); manuals of the HX-35H (pages 16 and 18, the latter with the 6.7 V) and the HTS-20H (page 17); the guides for three kinds of computer in the maker's [servo folder](../overview/references.md#maker-servo-folder), the same text for all three models; the team's [servo map](../overview/references.md#rospider-2nd-servo-map).

## Set up one servo

You write these values into each new servo before its horn goes on (not tried on the robot). This is the full procedure, for new and used servos. [Stage 4 of commissioning](commissioning.md#4-give-each-servo-its-number-and-its-limits) is its short form without the offset, and gives a new servo the same settings; follow one of the two, not both. Only this one servo is connected, and no other program holds the control board's port. If you work on the robot itself, first support the body and the arm, then stop the [robot's programs](../software/operations.md) and the service `button_scan`, which also uses the port.

Switch the supply off and pull the board's data cable before you plug or unplug a servo:

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](../hardware/power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

The packets below make a new servo into servo 22; the [program](#a-program-that-does-it) makes them for any other. The second column is what you send to the control board, the third what then travels on the servo wire. Through an adapter you send the third column yourself. Numbers of two bytes go lowest byte first, so 4500, which is 0x1194, appears as `94 11`.

| Step | To the control board | On the servo wire | Expect |
|---|---|---|---|
| 1. Ask for the ID | `AA 55 05 02 12 FE D8` | `55 55 FE 03 0E F0` | ID 1; on the wire `55 55 01 04 0E 01 EB` |
| 2. Voltage limits 4500, 14000 | `AA 55 05 06 34 01 94 11 B0 36 4B` | `55 55 01 07 16 94 11 B0 36 56` | no answer |
| 3. Temperature limit 70 | `AA 55 05 03 38 01 46 FE` | `55 55 01 04 18 46 9C` | no answer |
| 4. Position limits 80, 980 | `AA 55 05 06 30 01 50 00 D4 03 A1` | `55 55 01 07 14 50 00 D4 03 BC` | no answer |
| 5. Offset 0 | `AA 55 05 03 20 01 00 0A` | `55 55 01 04 11 00 E9` | no answer; the shaft may turn |
| 6. Save the offset | `AA 55 05 02 24 01 6A` | `55 55 01 03 12 E9` | no answer |
| 7. New ID 22 | `AA 55 05 03 10 01 16 94` | `55 55 01 04 0D 16 D7` | no answer |
| 8. Read ID, voltage, temperature and position limits and offset back from 22 | subcommands 0x12, 0x36, 0x3A, 0x32, 0x22 | 0x0E, 0x17, 0x19, 0x15, 0x13 | the values you wrote |
| 9. Supply off and data cable out, both on again, read once more | the same | the same | the same values: they are stored |
| 10. To 500 in 2 s | `AA 55 05 07 01 D0 07 01 16 F4 01 96` | `55 55 16 07 01 F4 01 D0 07 15` | **the shaft turns** and holds; the position read afterwards lies within 10 counts of 500 |

**Wait at least 30 ms after each setting.** The maker's library sleeps 20 ms, and its set-up program 10 ms more, before it reads the value back. How long storing itself takes is stated nowhere, so leave the supply on for a second after the last setting. If a read gets no answer, ask again up to three times.

**The servo answers under its new ID at once,** without a power cycle. Step 9 is there to prove the storing, not to wake the new ID. It proves something only if the data cable is out too, because the cable alone keeps the servo sockets at [about 3.4 V](../hardware/power.md#what-the-data-cable-keeps-alive). If the new ID stays silent all the same, do step 9 first and ask again. Then write the number on the housing at once, because from outside all servos of a model look alike.

**Send no hold command before step 10,** because a move makes the servo hold by itself. The bare hold command would be `AA 55 05 02 0C 16 C3`, on the wire `55 55 16 04 1F 01 C5`. Where a servo holds after it is not known, so do not use it here.

**Judge the last position too.** A servo without load stops 2 to 4 counts short after a longer move ([measured by another team](servo-behavior-and-adapter.md#figures-for-a-simulation)), so 10 counts leave room (this limit is the spec's own). If the servo stands further away, it did not carry out the move: do not put its horn on. If a value came out wrong, write the right one to the ID that the servo now has. If you do not know that ID, repeat step 1 with this servo alone.

How this is known: the packets are computed by the rules of the [serial protocol](../api/control-board-serial-protocol.md) and the bus protocol. Through the control board of [another ROSpider](../overview/references.md#rospider-2nd-servo-map) three things worked: the same ID write (0x10, to a new HX-35H), after which ID 1 was silent and the new ID 20 answered; a move to 500 as its first move; and a write of position limits (0x30, to an HX-12H). The writes of offset, voltage and temperature limits have been seen nowhere. The maker's `servo_tool` asks the new ID 30 ms after writing it and reports a failure otherwise (read, not run). That these servos take 14000 mV as a limit follows from the 24 of the examined robot, which hold it.

### If two servos have one ID

Two servos with one ID move together and answer together, and a read may even look right if they answer the same. A student team plugged a new servo into the complete robot. The new one did not answer as expected, and the old servo 1 fell silent as well. The cure is always the same: unplug all but one.

How this is known: the same team's [servo map](../overview/references.md#rospider-2nd-servo-map).

### A program that does it

For 24 servos you will not want to type packets. This program sends steps 1 to 8 and step 10 through the control board and checks every value; step 9 stays with you. It was run against a simulated board and servos, not against real ones.

It needs `pyserial`, and it opens the port `/dev/rrc`, a name that only the robot's computer has. On another Linux computer write `/dev/ttyACM0` in its place.

- `python3 set_up_servo.py new 22` sets up the one servo that is connected; **its shaft turns** and then holds. It ends with a message if the offset is not 0 or the servo does not stand within 10 counts of 500.
- `python3 set_up_servo.py check 1 2 3` only reads, and prints "right" with offset and position for each servo, or stops at the first wrong value.

```python
import struct, sys, time

LIMITS = {n: (0, 1000, 85) for n in range(1, 25)}          # lowest, highest count, degrees C
LIMITS.update({19: (20, 980, 85), 21: (50, 950, 70), 22: (80, 980, 70), 23: (50, 950, 70), 24: (380, 800, 70)})

def crc8(data):
    crc = 0
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0x8C if crc & 1 else 0)
    return crc

class Bus:
    """Servo bus through the control board. port: an open serial port with read(n), write(data) and a timeout."""
    def __init__(self, port):
        self.port, self.data = port, b""

    def send(self, sub, *payload):
        body = bytes([5, len(payload) + 1, sub, *payload])
        self.port.write(b"\xAA\x55" + body + bytes([crc8(body)]))
        time.sleep(0.03)

    def packets(self, seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            self.data += self.port.read(64)
            while (start := self.data.find(b"\xAA\x55")) >= 0 and len(self.data) >= start + 4:
                size = self.data[start + 3] + 5
                if len(self.data) < start + size:
                    break
                packet, rest = self.data[start:start + size], self.data[start + size:]
                good = crc8(packet[2:-1]) == packet[-1]
                self.data = rest if good else self.data[start + 2:]
                if good:
                    yield packet[2], packet[4:-1]

    def ask(self, sub, servo, form, tries=3):
        """Value or tuple, or None if the servo is silent."""
        for _ in range(tries):
            self.send(sub, servo)
            for function, answer in self.packets(0.3):
                if function == 5 and answer[1] == sub and servo in (answer[0], 254):
                    if answer[2] == 0:
                        value = struct.unpack("<" + form, answer[3:3 + struct.calcsize("<" + form)])
                        return value if len(value) > 1 else value[0]
                    break
        return None

    def check(self, servo):
        low, high, hot = LIMITS[servo]
        got = [self.ask(0x12, servo, "B"), self.ask(0x32, servo, "HH"), self.ask(0x36, servo, "HH"), self.ask(0x3A, servo, "B")]
        want = [servo, (low, high), (4500, 14000), hot]
        if got != want:
            raise SystemExit("servo %d holds %s, should hold %s" % (servo, got, want))
        offset, position = self.ask(0x22, servo, "b"), self.ask(0x05, servo, "h")
        print("servo", servo, "right; offset", offset, "position", position)
        return offset, position

    def set_up(self, new):
        low, high, hot = LIMITS[new]
        old = self.ask(0x12, 254, "B")
        if old is None:
            raise SystemExit("no clear answer: no servo, no supply, or more than one servo")
        others = [n for n in range(1, 25) if n != old and self.ask(0x12, n, "B", 1) is not None]
        if others:
            raise SystemExit("more than one servo is connected: %s" % [old, *others])
        self.send(0x34, old, *struct.pack("<HH", 4500, 14000))
        self.send(0x38, old, hot)
        self.send(0x30, old, *struct.pack("<HH", low, high))
        self.send(0x20, old, 0)
        self.send(0x24, old)
        self.send(0x10, old, new)
        self.check(new)
        self.send(0x01, *struct.pack("<HBBH", 2000, 1, new, 500))           # 500 in 2 s: the shaft turns, then holds
        time.sleep(2.5)
        offset, position = self.check(new)
        if offset != 0 or position is None or abs(position - 500) > 10:
            raise SystemExit("servo %d: offset %s, should be 0; position %s, should be near 500" % (new, offset, position))

if __name__ == "__main__":
    import serial
    port = serial.Serial(None, 1000000, timeout=0.02)
    port.rts = port.dtr = False
    port.port = "/dev/rrc"
    port.open()
    time.sleep(0.5)
    bus = Bus(port)
    if sys.argv[1] == "check":
        for n in map(int, sys.argv[2:]):
            bus.check(n)
    else:
        bus.set_up(int(sys.argv[2]))
```

RTS and DTR are lines of the USB serial chip that lead to the reset circuit of the control board, so the program switches both off before it opens the port, as the maker's library does. On Linux the system may still raise both for a moment at opening. The examined board answered after every such opening, half a second later.

How this is known: the example is this spec's own; limits measured; the port names from [from parts to a walking robot](commissioning.md#4-give-each-servo-its-number-and-its-limits).

### With the maker's program

On the maker's system image the program `servo_tool` ([how to start it](../api/maker-applications.md#desktop-tools)) does the same in a window. "Setting" writes in this order: ID, offset, save, temperature, position limits, voltage limits. It reads each value back some 30 ms after the write (20 ms in the library and 10 ms of its own), asking up to 31 times, 10 ms apart. How it works inside is on [the servo tool's page](desktop-tools-servo-tool.md). Its fields allow 4.5 to 14 V for both voltage limits, 50 to 100 degrees C and offsets of -125 to 125. Three of its buttons can surprise you:

- **"Read" can move the servo.** It sets the position slider, and the slider sends a move to the position just read, at full speed. A released servo is thereby told to hold. A servo that stands below 0 or above 1000 turns to the nearer end.
- **"Setting" ends with a move** at full speed to where the slider stands. For a negative offset use the slider or the minus button, because the field does not take a minus sign: the input checks of the two number fields are swapped.
- **"Default" gives the wrong limits to servos 19 and 21 to 24.** It gives ID 1 to every connected servo, by a write to address 254. Then it gives ID 1 the offset 0, 85 degrees C, 0 to 1000 counts and 4500 to 14000 mV, and moves it to 500 at full speed.

How this is known: the maker's program on the examined robot, read and not run.

## Build the servo in

A servo with its ID and limits still has to go in the right way round, because its count rises in one direction only. Look at the side of the driven, toothed shaft: when the counts rise, the horn turns **counterclockwise** against the housing.

![A servo seen from the side of its driven shaft at 0, 500 and 1000 counts](../images/servo-setup/horn-and-counts.svg)

So the side that the driven shaft faces decides which way the joint moves. Mount each servo by this table, and its last column follows by itself:

| Joint | Servos | Housing sits in | Driven shaft faces | Higher counts move it |
|---|---|---|---|---|
| hip | 5, 6, 11, 12, 17, 18 | body | down | left legs forward, right legs backward |
| upper leg | 3, 4, 9, 10, 15, 16 | upper part of the leg | the front of the robot | left legs down, right legs up |
| lower leg | 1, 2, 7, 8, 13, 14 | lower part of the leg | the front of the robot | left legs down, right legs up |
| turntable of the arm | 19 | body, under the turntable | up | left |
| tilt joints of the arm | 20, 21, 22 | first, second and third part of the arm | the right of the robot | backward |
| wrist | 23 | fourth part of the arm | along the arm, toward the gripper | left |
| gripper | 24 | base of the gripper | the side on which the camera sits | open |

Odd leg servos are left, even ones right. In the hips and the arm the housing sits in the part before the joint, in the legs in the part after it. The long side of the turntable servo runs fore and aft, with the shaft at the front end.

If a joint moves the wrong way in the test below, the servo sits the wrong way round. **Do not turn the sign in the software,** because the walking program has these directions built in.

<details>
<summary>Housing, driven side, direction and count in the start pose of every servo (24 rows)</summary>

The count when standing is the position in the pose that the robot takes after every start.

<!-- BEGIN GENERATED table file=data/hardware/servos.yaml columns=servo_id,joint,housing_in,driven_shaft_faces,rising_counts_move,standing_count,known_by sort=servo_id notes=no -->
| Servo ID | Joint | Housing sits in | Driven shaft faces | Higher counts move it | Count when standing | Known by |
|---|---|---|---|---|---|---|
| 1 | tibla_LF_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | measured |
| 2 | tibla_RF_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | measured |
| 3 | femur_LF_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | measured |
| 4 | femur_RF_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | measured |
| 5 | coxa_LF_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | forward (Hiwonder's document) | 470 (measured) | measured |
| 6 | coxa_RF_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | backward (Hiwonder's document) | 530 (measured) | measured |
| 7 | tibla_LM_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | measured |
| 8 | tibla_RM_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | measured |
| 9 | femur_LM_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | measured |
| 10 | femur_RM_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | measured |
| 11 | coxa_LM_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | forward (Hiwonder's document) | 500 (measured) | measured |
| 12 | coxa_RM_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | backward (Hiwonder's document) | 500 (measured) | measured |
| 13 | tibla_LR_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 660 (measured) | measured |
| 14 | tibla_RR_joint (Hiwonder's code) | lower part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 340 (measured) | measured |
| 15 | femur_LR_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | down (Hiwonder's document) | 320 (measured) | measured |
| 16 | femur_RR_joint (Hiwonder's code) | upper part of the leg (Hiwonder's code) | toward the front of the robot (Hiwonder's code) | up (Hiwonder's document) | 680 (measured) | measured |
| 17 | coxa_LR_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | forward (Hiwonder's document) | 530 (measured) | measured |
| 18 | coxa_RR_joint (Hiwonder's code) | body (Hiwonder's code) | down (Hiwonder's code) | backward (Hiwonder's document) | 470 (measured) | measured |
| 19 | joint1 (Hiwonder's code) | body, under the turntable (Hiwonder's code) | up (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | measured |
| 20 | joint2 (Hiwonder's code) | first part of the arm (Hiwonder's code) | to the right of the robot (Hiwonder's code) | backward (Hiwonder's document) | 720 (measured) | measured |
| 21 | joint3 (Hiwonder's code) | second part of the arm (Hiwonder's code) | to the right of the robot (Hiwonder's code) | backward (Hiwonder's document) | 130 (measured) | measured |
| 22 | joint4 (Hiwonder's code) | third part of the arm (Hiwonder's code) | to the right of the robot (Hiwonder's code) | backward (Hiwonder's document) | 150 (measured) | measured |
| 23 | joint5 (Hiwonder's code) | fourth part of the arm (Hiwonder's code) | along the arm, toward the gripper (Hiwonder's code) | left (Hiwonder's document) | 500 (measured) | measured |
| 24 | r_joint (Hiwonder's code) | base of the gripper (Hiwonder's code) | to the side on which the camera sits (Hiwonder's code) | open (Hiwonder's document) | 500 (measured) | measured |
<!-- END GENERATED -->

</details>

How this is known: the rotation from the pictures in the HX-35H manual pages 13 and 14; the sides from the toothed shafts in the maker's robot model. Together they give the direction of the maker's walking settings at all 24 joints, also at servo 12, where the maker's [two files disagree](../hardware/servos.md#position-units).

### Put the horn on

The horn fixes which direction of the joint belongs to count 500, so it goes on while the servo holds there under power (not tried on the robot). Keep your fingers out of the bracket, because the servo pushes back with its full force.

1. Supply on, servo at 500 and holding. Do not turn the shaft by hand while it holds.
2. Put the driven horn on so that its holes form a cross with the long side of the housing: one hole points along the housing. This is how the manuals show it.
3. Choose the best tooth before the bracket goes on, because a fork that encloses both horns holds the horn on its teeth. The holes of every bracket lie in line with the housing at count 500, so the line through two opposite holes must run along the housing. If it does not, take the horn off and try it a quarter turn further.
4. Fix the center screw, then the support horn on the other side. The horn of servo 19, and that of servo 24 if nuts hold its gear link, [go onto their part first](commissioning.md#fit-each-horn).
5. Screw the bracket to the horns and command 20 counts more, slowly (520 in 1 s). The joint must move by about 5 degrees in the direction of the table.

No document gives a tightening torque for the center screws, so tighten them by hand. The maker coats the M2 screws of the bracket with thread lock, but shows the center screws bare. Look at all center screws again after the first walk.

One tooth is 60 counts, so the best tooth leaves at most 30 counts of error. If your bracket fits the horn in any of its holes, you can come closer: a horn with four holes, turned on by a hole, moves the pattern by a quarter of a tooth, which leaves at most 7.5 counts.

How this is known: the teeth from the robot model, the rest computed; the cross from the manuals of all three servos (HX-35H page 3); the coated screws from the [HX-35H product page](../overview/references.md#maker-hx-35h-product-page).

## Trim the zero

The horn leaves a small error, and trimming takes it away. The zero of every joint is the pose with all servos at 500. The maker states marks for it, and all of them are seen on the **housings and brackets**, not on the joint axes:

| Joint | Right at 500 | Check it with |
|---|---|---|
| hip | the edge of the bracket on the hip servo is parallel to the long side of the servo's housing; the leg points 45, 90 or 135 degrees from straight ahead, front to rear | straightedge |
| upper leg | the long side of the servo's housing is level, in line with the hip bracket | square or level |
| lower leg | the long side of the servo's housing is upright, a right angle to the one above | square |
| arm, 19 to 22 | the turntable straight ahead, the arm straight up from the body; one line passes through the center screws of all horns | plumb line |
| wrist, 23 | the jaws left and right of the arm | by eye |
| gripper, 24 | 2 to 3 cm between the jaws, two fingers' width | ruler |

The drawing shows one leg in this pose: the two housings (gray boxes) stand square, while the dotted line between the joint axes slopes.

![One leg with its three servos at 500 counts](../images/servo-setup/leg-at-500.svg)

So do not set the leg by its axes. The line between the two axes of the upper leg falls by 22 degrees: the knee axis lies 71 mm outward of the upper leg's axis and 29 mm below it, and the tip of the foot stands 10 mm outward of the knee axis. The maker's walking code reckons as if the line were level. That is a simplification of the code, by which the robot stands about 25 mm higher than the code says, and no guide for the assembly ([more](../hardware/mechanical.md#where-angle-zero-is)).

How this is known: the marks from the [maker's manual, chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.1.1 and its photographs; lengths and angles from the robot model, whose housings stand level, upright and in line with the legs to 0.1 degree.

### Set the offset

Use the offset only for errors up to 30 counts, half a tooth. If more is needed, the horn sits on the wrong tooth, or the bracket on the wrong hole (a quarter turn with four holes): take it off and set it again. When you put an existing robot together again, keep its offsets and find the old tooth instead.

Put the body on a stand and support the arm. Then, for each joint (not tried on the robot):

1. Send 500 in 2 s and hold the square, level or ruler of the table above to the joint. If it fits, the joint is done.
2. If not, let the servo measure the error for you, because a square shows only right or wrong. Send 503, 506 and so on, or 497, 494 and so on, each in 0.5 s, until the tool fits. How far that count lies from 500 is the size of the offset. If it fits at 512, the size is 12. Finer steps are of no use, because a servo reacts only to changes of about 3 counts (0.7 degrees). So a joint is right when it fits its mark within 3 counts. At a leg that is 1.6 mm at the tip of the foot, 126 mm from the axis. Then send 500 again.
3. Set the offset. **The joint moves at once.** No document says which sign turns which way, so try 10 first: with servo 22, `AA 55 05 03 20 16 0A F6`. If the joint moves away from its zero, use the
   other sign for the full size. A negative number is sent as its 8-bit complement, -5 as `FB`. Allowed are -125 to 125 counts. To go back, set the old offset again, or cut the supply before you save.
4. When it is right, save: `AA 55 05 02 24 16 74`. Without that the offset is lost at power-off.
5. Switch off and on, with the data cable out in between, send 500 again and measure again. That also proves the saving, because it is not known whether a read gives the stored offset or the one in use.
6. Whether the stored position limits and the readings count before or after the offset is not known either. For servos 19 and 21 to 24, whose limits lie near real ends, it matters: the ends may shift by the size of the offset. So after trimming go toward both limits in steps of 10 counts, one joint at a time with the others at 500, with a hand at the switch and nobody near the arm. Stop at the first touch and go back, because a servo that pushes against a stop can be damaged. **Take the gripper no higher than 700.** Its own limit of 800 is too far:

<!-- BEGIN GENERATED hazards id=gripper-opens-too-far form=short -->
- HAZARD: Do not send the gripper, servo 24, above 700 counts, although the servo accepts 800. ([full text](../api/manipulator.md#opening-and-closing-the-gripper))
<!-- END GENERATED -->

On the maker's image the desktop program ROSpider ([motion editor](desktop-tools.md#offsets)) does the same. "Reset servo" sends all 24 servos to 500 in 1 s, one after the other, so **the whole robot moves.** "Read deviation" then reads the 24 offsets, each move of a lower slider sets one offset at once, and "Download deviation" saves all 24.

How this is known: the dead zone of 3 counts measured by [another team](../overview/references.md#rospider-2nd-robot-measurements) section 14; that the save is a command of its own from the servo bus protocol; the desktop program read on the examined robot, not run. The method of stepping and the limit of 3 counts are this spec's own. The pictures of the trimming in the HX-35H manual (pages 25 to 27) do not settle the sign, because the offset shown there does not belong to the error shown.

### The gripper

The gripper needs a rule of its own, because the maker's mark leaves a span of 10 mm. **Trim to 25 mm between the jaws at count 500,** the middle of the maker's 20 to 30 mm. The exact gap of the examined robot was not measured.

The span is some 45 counts wide. What the maker's own counts do depends on where in it you stand:

| Gap at 500 (mm) | at 380 | at 450, where the maker's program holds a block | at 600 | at 700, its open position | jaws meet at count |
|---|---|---|---|---|---|
| 20 | closed, pressing | 8 | 41 | 54 | 418 |
| 25 | closed, pressing | 13 | 44 | 55 | 396 |
| 30 | 2 | 19 | 48 | 57 | 373 |

The columns with a count give the gap in mm. So a wider zero only grips more weakly, and with 30 mm the jaws no longer close within the stored limit of 380. The maker does not always hit the same trim either: the examined gripper stores the offset 5, that of [another ROSpider](../overview/references.md#rospider-2nd-robot-measurements) 100.

Do not trim by the robot model. There the jaws are 36 mm apart at angle zero, so the counts of a real gripper lie some 25 to 75 counts higher than in the model at the same opening. The stored lower limit of 380 then lies at the closed end and lets the jaws press a little. The model's gap for each angle, if you work with it:

| Angle of `r_joint` (rad) | -0.629 | -0.503 | -0.3 | -0.2 | -0.1 | 0 | 0.2 | 0.507 | 0.75 |
|---|---|---|---|---|---|---|---|---|---|
| Count, if 500 is angle zero | 350 | 380 | 428 | 452 | 476 | 500 | 548 | 621 | 679 |
| Gap in the model (mm) | 1 | 9 | 21 | 26 | 31 | 36 | 44 | 54 | 57 |

The named poses "close" (-0.629) and "open" (0.507) belong to the maker's motion planning set-up, not to the servo's limits. On the real robot stay between 380, the servo's lower limit, and 700, the most that the maker's programs use. The servo accepts up to 800, but [the gears can part before that](frame-arm-parts.md#how-far-you-may-open-it). Find the count for closed by moving slowly in steps of 10 with a hand at the switch, and stop when the servo no longer follows.

How this is known: gaps computed from the shapes of the fingers, those of the first table with the [formula of the gear links](frame-and-legs.md#how-the-gripper-moves); limits measured; the relation between them is inferred.

## How a servo behaves

What a servo that is set up and trimmed does with each command, beyond its limits, when it is hot and when it is blocked, is told on [servo behavior and bus adapter](servo-behavior-and-adapter.md#how-a-servo-behaves). You need that page if you write a bus library, simulate servos or use another model. For the set-up three of its rules matter:

- **A servo holds no force after power-on** until it gets its first command.
- **A command beyond the stored position limits stops at the nearer limit.** So limits that are too narrow show up as a joint that does not go far enough.
- **After its last command a servo keeps pushing toward that target,** also when your program has ended.

How this is known: all three measured on the examined robot, the first on [2026-12-30](../evidence/2026-12-30-servo-holding/README.md), the second only on [servos 21 to 24](../evidence/2026-12-31-servo-limits/README.md); the maker's documents agree.

## Check your copy

Servos set up like the original's pass all these tests. Do them in this order, because the first need only the servos on the bus, and the others need the built robot. Tests for a packet library of your own, which need no hardware, are on [servo behavior and bus adapter](servo-behavior-and-adapter.md#check-your-copy).

### On the bus

Now ask real servos. The first row is for a single one, the others for all 24 together:

| Test | Expected result |
|---|---|
| The new ID asked for 30 ms after it was written, supply left on | an answer; the old ID is silent |
| Ask IDs 1 to 24, then 25 to 50 | 24 answers, then none |
| All settings read back | the values under [what each servo stores](#what-each-servo-stores); voltage limits 4500 and 14000 everywhere |
| Supply switched off and on, data cable out in between, read again | nothing has changed |

How this is known: the settings measured on 2026-12-28; the answer of a new ID as under [set up one servo](#set-up-one-servo).

### On the built robot

Do the first two tests on a stand with the feet clear and the arm free, one joint at a time and 3 s for each move ([the program](commissioning-joints.md#a-program-that-moves-one-joint)). Do not go from one of these poses to the other on the floor: joint by joint the robot would stand on fewer and fewer legs and tip over. For the test on the floor bring all joints to the start pose on the stand, then set the robot down. The start pose is the last count of the folded table under [build the servo in](#build-the-servo-in).

| Test | Expected result |
|---|---|
| Every joint 20 counts up from 500, robot on a stand | moves as in the column "Higher counts move it"; 24 of 24 right |
| All servos at 500, robot on a stand, feet clear | each hip axis 126 mm inward of its foot tip, the foot tips 134 mm below the underside of the body, by the robot model |
| Start pose, on the floor | the underside of the body 76 mm above the floor, by the model; loaded servos give way, so a few millimeters less |
| Offsets of all 24 | within -30 to 30, by the rule of half a tooth |
| Position read in the start pose | within 10 counts of the command, as at the 18 leg servos and at least five of the six arm servos of the examined robot |
| Holding state (0x0D) in the start pose | 1 from all 24 |
| Temperatures, minutes after a walk | 23 to 66 degrees C on the examined robot, servo 19 the hottest, 21 to 24 at most 40 |

Rest the robot when one of the servos 1 to 20 passes 70 degrees C, or one of 21 to 24 passes 55, because these four let go at 70 already.

How this is known: heights and distances computed from the robot model. If you compute them yourself, take the lowest point of the foot, [124.6 mm from the knee axis](frame-and-legs.md#check-your-copy). The frames `end_LF` and its five sisters in the robot description lie higher, and give heights about 9 mm too small. Positions, holding state and temperatures measured on 2026-12-28, minutes after a walk.

## What to copy and what not

A copy must agree with the programs, not with every habit of the original. **Copy** the IDs, the limits, the zero at 500 and the direction of every joint, because the walking program (`/controller`), the arm library and all stored motions have them built in. If your own programs turn an angle into a count, drop the fraction and do not round, as the walking program and the servo program (`/controller_manager`) do ([formula](../hardware/servos.md#position-units)).

**Do not copy** these points of the original:

- the offsets of the examined robot;
- the lower voltage limit as a protection: at 4500 mV a servo goes on pulling long after the battery is ruined, so [watch the battery](../hardware/power.md#voltages-at-which-something-happens) yourself;
- the maker's name for the holding command: subcommand 0x0B releases and 0x0C holds, whatever the function that sends them [is called](../api/servo-control.md#holding-force);
- endless waiting for an answer: give every read a time limit.

How this is known: the maker's code; the two subcommands [measured](../evidence/2026-12-30-servo-holding/README.md) on the examined robot.

**Next:** [servo behavior and bus adapter](servo-behavior-and-adapter.md), if you write programs for servos or want to reach one without the control board, or back to [putting the horns on](commissioning.md#5-put-the-horns-on-at-count-500) in the course of the whole build.

## Open questions

You can set up all 24 servos without these answers. They matter if you order horns and screws before you hold a servo in your hand. What is not known about a servo's behavior is listed on [servo behavior and bus adapter](servo-behavior-and-adapter.md#open-questions).

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Set the offset:** with one spare servo off the robot at 500, send offset +20 and note whether the horn, seen from the driven side, turns counterclockwise (toward higher counts) or clockwise; read position and offset before, after, and after a power cycle without saving. That gives the sign, and whether the readings include the offset. Then set the limits 400 and 600, send 700, mark where the horn stops with offset 0 and with offset +20, and read the position each time: does the stop move with the offset? Keep fingers off the horn, and at the end write the old limits and the offset 0 back.
- TODO(robot-on): **What each servo stores:** read mode, light and alarm choice (0x1E, 0x22, 0x24) of servos 1, 19 and 24, each alone on a debugging board.
- TODO(robot-on): **The gripper:** the gap between the jaws at 380, 500, 600 and 700 counts, not above, with a caliper, moving in steps of 10 and stopping when the servo no longer follows.
- TODO(teardown-photo): **What you need:** both horns and all screws of one hip, one upper leg, one lower leg, servo 19 and servo 24, beside a ruler: thickness, holes, thread, screw length.
- TODO(teardown-measure): **What you need:** count the teeth of the driven shaft of one servo of each model whose horn is off.
- TODO(teardown-measure): **Horns that fit the leg forks:** with a caliper, the width over both horns of one hip servo and of one lower leg servo.
- TODO(ask-maker): **What you need:** the article number of the horns with eight holes on the leg joints.
- TODO(teardown-photo): **Put the horn on:** the center screws of the horns, for traces of thread lock.
- TODO(ask-maker): **Set up one servo:** how long a servo needs to store a setting before its supply may go.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>19 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>22 places cited</summary>

  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/meshes/arm/link2.STL
  - src/simulations/rospider_description/meshes/body/coxa_LF.STL
  - src/simulations/rospider_description/meshes/arm/link3.STL
  - src/simulations/rospider_description/meshes/arm/gripper_link.STL
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
  - src/simulations/rospider_description/meshes/body/tibla_RF.STL
  - src/simulations/rospider_description/meshes/body/femur_RF.STL
  - src/simulations/rospider_description/meshes/body/tibla_LM.STL
  - src/simulations/rospider_description/meshes/body/tibla_RM.STL
  - src/simulations/rospider_description/meshes/body/femur_LM.STL
  - src/simulations/rospider_description/meshes/body/femur_RM.STL
  - src/simulations/rospider_description/meshes/body/tibla_LR.STL
  - src/simulations/rospider_description/meshes/body/tibla_RR.STL
  - src/simulations/rospider_description/meshes/body/femur_LR.STL
  - src/simulations/rospider_description/meshes/body/femur_RR.STL
  - src/simulations/rospider_description/meshes/arm/link1.STL
  - src/simulations/rospider_description/meshes/arm/link4.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro, joints and shapes of the gripper; worked out on rebuild/frame-arm-parts.md, section "How far you may open it"
  - src/example/example/navigation_transport/automatic_pick.py (servo 24 at 450, 500 and 700)

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2, servo sockets
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 34
  - page 39
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): page 44
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.1.1
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4
  - section 4, command 13
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
  - page 16
  - pages 2, 4 and 5
  - page 3
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
  - pages 2, 5 and 6
  - page 4
  - page 5
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual))
  - pages 3, 4 and 5
  - page 6
  - page 2
  - page 5
- [HX-35H product page](https://www.hiwonder.com/products/hx-35h) ([details](../overview/references.md#maker-hx-35h-product-page)): section "Specifications"
- [HTS-20H product page](https://www.hiwonder.com/products/hts-20h) ([details](../overview/references.md#maker-hts-20h-product-page))
- [HX-12H product page](https://www.hiwonder.com/products/hx-12h) ([details](../overview/references.md#maker-hx-12h-product-page))
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](../overview/references.md#maker-servo-folder))
- [HX-35H 3-D model](https://drive.google.com/drive/folders/1_tpJxnGVpeM9kDzE4QAY48hutJIl4CJP#HX-35H.stp) ([details](../overview/references.md#maker-hx-35h-3d-model))
- [HTS-20H 3-D model](https://drive.google.com/drive/folders/1Jg3rr1bHqlsrXCy77NkF_iNH-kvabgvT#HTS-20H.stp) ([details](../overview/references.md#maker-hts-20h-3d-model))
- [HX-12H 3-D model](https://drive.google.com/drive/folders/18tfe3FYh8atPqspz2GA8Oftxx52cNQA0#0_DS-LH8A_stp.stp) ([details](../overview/references.md#maker-hx-12h-3d-model))
- [Servo debugging board manual](https://drive.google.com/drive/folders/1aN-HyCQpXY6WlqDwE30ecHcXu8R1BxdS#Servo%20Debugging%20Board%20User%20Manual.pdf) ([details](../overview/references.md#maker-servo-debug-board-manual))
- [Student project: servo map](https://github.com/rospider/rospider-2nd/blob/main/docs/jetson/SERVO_MAP.md) ([details](../overview/references.md#rospider-2nd-servo-map))
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](../overview/references.md#rospider-2nd-robot-measurements))
  - section 2
  - section 14

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
