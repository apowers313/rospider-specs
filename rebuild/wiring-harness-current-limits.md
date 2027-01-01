<!--
title: "Wiring harness: current limits"
description: "What plugs, cables, fuse and battery can bear -- the weakest plugs, a second feed for the arm, the load on the computer's cable, how the fuse and the pack's own protection share the work."
part: rebuild
status: draft
order: 26
group: Hardware
-->
# Wiring harness: current limits

The plugs of the servo cables carry less current than their wires, and the battery gives less than all servos together can ask for. So a copy of the robot works as long as few joints push hard at once, and gets warm at its plugs when one is held fast. This page says which contact reaches its limit first, how to take load off it, what hangs on the computer's supply cable, and what the fuse in the battery lead can and cannot do. Remember one thing: **a blocked joint overloads its plug long before the fuse notices.**

This page rests on data sheets and on the maker's rule of 1 A for each servo. Of the currents on this robot only that of the computer's module has been measured, by its own sensor ([readings](../hardware/computer-supply.md)); nobody has measured the current of the servos or of the battery. Read first: [wire thickness](wiring-harness.md#wire-thickness), which gives the current and the wire for each cable.

<!-- BEGIN GENERATED hazards id=held-joint-overheats-plug form=short -->
- HAZARD: A leg or arm joint that is held against its command can overheat its plug and wire; no fuse stops that. ([full text](../hardware/wiring.md#limits))
<!-- END GENERATED -->

## How the limits follow from each other

Follow the current of one leg that is held fast. Its three servos draw up to 9 A. That current passes the plug of the leg's first cable, which is made for 3 A, and the plug gets hot. The fuse in the battery lead bears 15 A, so it stays whole. Only when a second leg is held fast as well does the fuse, or the battery's own protection, end the overload. Then all servos go limp and the robot drops.

This has two consequences. The first cable of each chain needs the thickest wire that its plug takes. And only your program, or your hand at the switch, protects a servo cable from a blocked joint.

How this is known: worked out from the stall currents in the servo manuals ([models](../hardware/servos.md#models)) and the plug's data sheet, both given below.

## The plugs are weaker than the wires

The plugs come first on that way, so they are the first limit. A 5264 contact is made for 3.0 A with AWG 22 wire, 2.5 A with AWG 24 and 2.0 A with AWG 26. A PH contact is made for 2 A with AWG 24, the thickest that it takes. One blocked HX-35H draws 3 A and a blocked leg 9 A, so a leg that is held fast overloads its first plug.

The arm's first cable starts in a PH2.0 socket, so it is over its limit by the maker's own rule as soon as all five servos pull. On the examined robot, where servo 19 hangs in the same chain, it is six servos. If the HX-12H has PH sockets, the next two cables are over it too, with 4 A to servo 21 and 3 A to servo 22. Expect warm plugs there. Never hold a joint against a stop, and do not plug or unplug a 5264 under voltage.

Build the single feed of the arm all the same, because it is the maker's way and the examined robot walks with even one servo more on it. The 5 A come from the rule of 1 A for each servo, not from a measurement. If you measure more than 2 A in that cable, or its plug gets hot, add the second feed.

How this is known: stall currents from the servo manuals ([models](../hardware/servos.md#models)); 1 A a servo from the [driving circuit guide](../overview/references.md#maker-servo-driving-circuit-guide) page 7; plugs from [Molex 5264](../overview/references.md#molex-5264-product-specification) page 2 and [JST PH](../overview/references.md#jst-ph-connector-data-sheet) page 1. That the maker's plugs come from these companies is not known.

## A second feed for the arm

You can share the arm's current between two sockets without a change of the board (inferred, not tried). With the battery out and the data cable pulled, leave out the cable from servo 21 to servo 22, and run one from a free socket on the top of the board straight to servo 22 instead. The first feed then serves servos 20 and 21, the second 22, 23 and 24. All sockets are one bus, so no program notices. In [step 2 of the tests](wiring-harness-tests.md#check-your-copy) the first feed then ends at servo 21, so measure there too.

The way to servo 22 is up to 250 mm in a straight line with the arm stretched. So take 350 mm or more, with a loop at the turntable and at both joints.

How this is known: the common bus from the [schematic](../overview/references.md#maker-schematic) sheet 2; the distance from the robot model.

## The computer's cable feeds more than the module

The other large load is the computer. Camera, lidar, radio, voice device and, over the data cable, the control board all hang on its supply cable. The table adds the largest figures on paper:

| Load | Largest current at 5 V |
|---|---|
| computer module | 5 A |
| depth camera | 1.5 A, the source that it asks for |
| radio card, its Bluetooth half | 0.5 A, declared over USB |
| lidar | 0.3 A |
| control board, over the data cable | 0.14 A, declared over USB |
| radio card, its Wi-Fi half; voice device | no figure known |

They add up to 7.4 A without the last row, but they will hardly meet. At its 10 W the module takes about 2 A. The examined one took at most 1.05 A on the battery, where full load was not tried. Under full load on a wall supply it took about 1.7 A on average, and at its highest peak no more than about 1.9 A, worked out from 8.7 W and the lowest voltage of 4.52 V ([readings](../hardware/computer-supply.md)). Its sensor does not see what the other parts in the table take. NVIDIA makes the round socket of its own carrier for a supply of 4 A. So plan the cable for 5 A, and measure the current on your robot (inferred).

If this cable is shorted, the computer stays dead after the short is gone, while the servos go on. The converter `U6` that feeds it switches itself off and stays off. Find and mend the short first. To bring the supply back, support the body and the arm, turn `S1` off, pull the data cable, then switch on again ([in full](../hardware/power.md#if-the-computer-goes-dark-while-the-servos-still-hold)).

How this is known: module from its [data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) table 28, camera from its [specification](../overview/references.md#deptrum-aurora-930-data-sheet) section 5, lidar from its [data sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 5.3, the USB figures from the [USB list](../evidence/2026-12-29-computer-and-container/usb-devices.txt) of 2026-12-29; the socket from [NVIDIA's guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3. That the converter stays off is from its [manufacturer's page](../overview/references.md#silergy-sy8370-product-page) section "Features"; the way back is inferred.

## What the battery and the board's own 5 V can bear

Both paths start at the battery. All 24 servos blocked would ask for 65 A, and at 1 A each for 24 A. Both are more than the pack may give, which is 10 A by the maker's staff. The pack's stated run time of 60 minutes with 6000 mAh allows 6 A on average.

The board's own 5 V feeds only the display, the receiver, the buzzer and its logic. Their currents are not known, so keep added loads there below 0.5 A (advice).

How this is known: ratings of the pack from [forum topic 348](../overview/references.md#maker-forum-topic-348) and the [product page](../overview/references.md#maker-product-page); the sums are this spec's.

## What the fuse does and what the pack does

The last limit is in the battery lead. The fuse there and a protection circuit inside the pack guard against different faults, so take both. A blade fuse is slow near its rating and fast far above it. One of 15 A bears 15 A without end:

| Current through a 15 A mini blade fuse | Time until it opens |
|---|---|
| 20 A | 0.75 seconds to 10 minutes |
| 30 A | 0.15 to 5 seconds |
| 52 A | well under a second |

So the fuse ends an overload of 15 to 20 A that lasts, which the pack lets pass. Above the pack's own limit the pack may well switch off first, because such circuits usually act within a fraction of a second (inferred). Do not count on the fuse blowing before the pack; in either case the servos go limp. The fuse is what remains if the pack has no protection circuit, or if that circuit fails.

An ordinary mini blade fuse is sold as fast-acting, and it will do. If yours blows while the robot only walks or stands up, look for a joint that is held fast before you take a slower kind of the same 15 A. Never take a larger one, because plug, wire and terminal are chosen for 15 A.

How this is known: opening times from the [Littelfuse sheet](../overview/references.md#littelfuse-mini-blade-fuse-data-sheet) page 1, which gives them for 135, 200 and 350 percent of the rating; the rest is this spec's advice.

## Check your copy

You can check these limits only on the running robot, with a clamp meter that reads direct current (not tried on the robot). Put the clamp around one wire only, the red or a supply wire. Fit it with the robot switched off and on a stand, set the meter to hold the highest value, tie it clear of the joints, and keep your hands away while the robot has power. Never block a joint to see the largest current. If a value is passed, switch off with the body and the arm supported:

| Where | More than this is too much |
|---|---|
| red wire of the battery lead | 10 A for longer than a moment |
| supply wire of a leg's first cable | 3 A |
| supply wire of the cable to servo 20 | 2 A |
| one wire of the computer's supply cable | 5 A |

**Next:** [Proofs and tests](wiring-harness-tests.md), to prove the contacts before anything is joined.

## Open questions

Of an original robot only the current of the computer's module is known, so the planning for the servos rests on the rule of 1 A for each.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How the limits follow from each other:** current in one battery wire with a clamp meter, fitted and tied on as under "Check your copy": right after switching on with the programs kept from starting, at their start, standing, and during counted walks; and the same in the first cable of one leg and of the arm.
- TODO(robot-on): **The computer's cable feeds more than the module:** current in the computer's supply cable with all programs running.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>14 documents cited on this page</summary>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheet 2, servo sockets
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
- [Servo driving circuit guide](https://drive.google.com/drive/folders/1nYdyOBrV4LQEjBDFGiHTb9yw-bD2LAx6#Servo%20Secondary%20Development-Driving%20Cuircuit%20Instruction%20.pdf) ([details](../overview/references.md#maker-servo-driving-circuit-guide)): page 7
- [JST PH data sheet](https://www.jst-mfg.com/product/pdf/eng/ePH.pdf) ([details](../overview/references.md#jst-ph-connector-data-sheet)): page 1
- [Molex 5264 specification](https://www.farnell.com/datasheets/2649112.pdf) ([details](../overview/references.md#molex-5264-product-specification)): page 2
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [SY8370 product page](https://www.silergy.com/productsview/SY21249TMC) ([details](../overview/references.md#silergy-sy8370-product-page)): section "Features"
- [Littelfuse mini blade fuse sheet](https://cdn-reichelt.de/documents/datenblatt/C400/297-SERIES_ENG_TDS.pdf) ([details](../overview/references.md#littelfuse-mini-blade-fuse-data-sheet)): page 1
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet)): section 5.3
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet)): section 5

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
