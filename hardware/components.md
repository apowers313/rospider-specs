<!--
title: Components
description: "The complete list of the robot's hardware parts -- who makes each, whether it is off the shelf or the maker's own, where it is described -- and which kit contains what."
part: hardware
status: draft
order: 2
group: Whole robot
-->
# Components

The ROSpider is built from the twenty hardware parts listed here; which camera and which voice device yours has depends on its [kit](#kits).
At the center stands the control board, because it powers the servos and the computer and passes every movement on. That board, the small
expansion board on the computer, the body with its legs, and the arm are the maker's own designs. The computer module, the servos, the lidar
and the depth camera are catalog products. For most of the rest, the battery and its charger among them, it is not known who makes them. So
read the label on your own part before you order a replacement: a servo for the wrong voltage, for example, would be destroyed.

This page rests on the maker's packing lists, manual, product page and schematic, and on what the running computer reports about itself. The robot
has not been taken apart, and the list may not be complete: a part that is missing here may still be on the robot. The software has its own list,
the [software stack](../software/software-stack.md).

## How the parts fit together

Two boards share the work, and the drawing shows which part hangs on which: the battery and the servos on the control board, the camera and the
lidar on the computer. Thick arrows carry power. A thick border marks the maker's own design, a thin one a catalog product, and a dashed one a part of unknown
origin. The camera and the voice device are drawn as the examined robot's kit has them; in other kits their origin can be unknown.

```mermaid
flowchart TB
  charger[Charger] == "12.6 V" ==> board
  battery[Battery pack] == "battery voltage" ==> board
  gamepad[Gamepad receiver] -- USB --> board
  board[Control board with buzzer] --> display[Display]
  board == "power and commands" ==> servos[24 bus servos]
  servos --> body[Body and six legs]
  servos --> arm[Arm with gripper]
  board == "5 V, and USB data" ==> carrier
  lidar[Lidar] -- serial --> expansion[Expansion board]
  expansion -- "40-pin header" --> carrier
  devices[Camera and voice device, by kit] -- USB --> carrier
  subgraph computer [Computer]
    carrier[Carrier board] --- module[Computer module] --- fan[Fan]
    carrier --- card[Memory card]
    carrier --- radio[Radio]
  end
  classDef own stroke-width:4px
  classDef unsure stroke-dasharray:6 4
  class board,expansion,body,arm own
  class charger,battery,gamepad,display,carrier,fan unsure
```

Follow the current from the battery. The battery pack feeds the control board, and so does the charger, which you plug in only while the robot is
switched off. The control board passes the battery's voltage straight on to the 24 bus servos, motors that share one data wire. Eighteen of them
move the legs of the body and six move the arm.

The computer cannot use the battery's voltage, so the control board makes 5 V for it. That supply enters the carrier board, which gives the computer
module its sockets, its slot for the memory card and its 40-pin header, a double row of contacts. The module is the computer proper. It runs
the Ubuntu system on the memory card and, inside that, the [container](../software/container.md), a closed-off second system. The container holds ROS 2, the messaging
system through which the robot's programs talk to each other. The radio joins the computer to a Wi-Fi network, and the fan cools it.

The sensors that look at the surroundings are joined to the computer. The lidar, which measures distances all around, reaches it through the
expansion board on the header. The camera and the voice device use USB. From what they report, a program decides on a movement, and its command goes
back to the control board over a USB cable. The display and the receiver of the gamepad are joined to the control board as well, so a program
reaches them only through that board.

This has two consequences for a repair:

- **A part at the end of a line can be exchanged alone** for one of the same model. A servo is the exception, because it must first learn its ID, the number it answers to,
  and its limits ([replace a servo](servos.md#replace-a-servo)).
- **A board in the middle must fit on every side.** A new control board, carrier board or expansion board has to offer the same sockets and signals
  to all the parts that hang on it.

What talks to what, link by link, is on the [system overview](../overview/system-overview.md).

**How this is known:** the links from the maker's documents and from readings, one by one on the system overview. That a fan is fitted was measured, and
whether the radio is a plug-in card or soldered to the carrier board has not been seen. The two consequences are inferred from the links.

## Parts of the maker's own design

The two boards in thick borders, the body and the arm are in no catalog, so what the maker has published about them decides how well you can repair or remake one. The
third column tells it: "partly" means that some of the design is public. In the roles, IMU is the motion sensor, and I2C is a two-wire bus for small devices.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,public_design,page where=layer:hardware,origin:maker-custom notes=no -->
| Name | Role | Source or design public | Page |
|---|---|---|---|
| Control board | Drives the 24 bus servos, holds the IMU, measures the battery, and makes the 5 V supply for the computer. | partly | [hardware/control-board.md](control-board.md) |
| Expansion board on the computer's 40-pin header | Carries buttons and lights for the computer and sockets for the lidar, I2C and general-purpose pins. (Hiwonder's document) | no | [hardware/expansion-board.md](expansion-board.md) |
| Body and six legs | The frame that holds the boards, the battery and the servos, and the 18 moving parts of the legs. | partly | [hardware/mechanical.md](mechanical.md) |
| Arm with its gripper | Carries the depth camera and grasps small objects; six servos move it. | partly | [hardware/mechanical.md](mechanical.md) |
<!-- END GENERATED -->

The control board matters most here. Its schematic is public, but the board layout and the source of its firmware, the program inside it, are not. For the body and the arm the maker publishes the
outer shape only, as the surface drawings of its robot model. No schematic of the expansion board was found.

So none of the four can be remade from the maker's files alone. Whether the control board or the frame of the body can be bought alone has not been asked. The maker does sell the
assembled robot without a computer, which gives you both at once. How each part can be made again is on the [bill of materials](../rebuild/bill-of-materials.md).

**How this is known:** Hiwonder's schematic for the control board, Hiwonder's documents for body and arm. That the expansion board is the maker's own is inferred: the maker lists it as
part of the kit, its software reads the board's buttons, its manuals for other robots show the same board, and no other seller was found.

## Parts you can buy again

The next eight parts are easier to replace, because each is sold as a product of its own. The servos and the voice box count here although Hiwonder makes them, because it sells them separately. Use the maker and
the model to search for a part, and the page to learn what a replacement must match.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,role,page where=layer:hardware,origin:off-the-shelf notes=no -->
| Name | Made by | Model | Role | Page |
|---|---|---|---|---|
| Computer module | NVIDIA | Jetson Nano, P3448-0002, 4 GB memory, 16 GB built-in storage | Runs the operating system, the container and all ROS 2 programs. | [hardware/computer.md](computer.md) |
| Wi-Fi and Bluetooth radio of the computer | Realtek (the chip) | chip RTL8822CE (measured) | Connects the computer to a Wi-Fi network, or makes the robot's own; the Bluetooth half is not known to be used by the maker's programs. | [hardware/computer.md](computer.md) |
| Memory card of the computer | unknown (photograph it during the teardown) | SD card, 58.2 GiB (measured) | Holds the running system: Ubuntu, Docker, the container and the maker's programs. | [software/storage-and-boot.md](../software/storage-and-boot.md) |
| Serial bus servos (24) | Hiwonder | HX-35H, HTS-20H and HX-12H (Hiwonder's document) | Move the 18 leg joints and the 6 joints of the arm; report position, temperature and voltage. | [hardware/servos.md](servos.md) |
| Lidar (2-D, 360 degrees) | LDROBOT (inferred) | unknown (photograph it during the teardown) | Measures distances all around in one plane. | [hardware/lidar.md](lidar.md) |
| Depth camera | Deptrum (Hiwonder's document) | Aurora 930 | Gives color, depth and infrared pictures; it is mounted on the arm. | [hardware/depth-camera.md](depth-camera.md) |
| Buzzer of the control board | unknown (photograph it during the teardown) | MLT-8530 (Hiwonder's schematic) | Gives the beeps of the control board and of the maker's programs. | [hardware/display-and-controls.md](display-and-controls.md) |
| WonderEcho Pro voice box | Hiwonder | WonderEcho Pro, speech chip CI1302 | Microphone and loudspeaker on USB; recognizes a wake word and fixed commands by itself. | [hardware/sound.md](sound.md) |
<!-- END GENERATED -->

For five of them the name alone can lead you to the wrong product, or to one that does not work yet:

- **Servos:** the robot uses three models, so look up first [which model sits at your joint](servos.md#which-model-sits-where). The HX-12H is also described in a version for a lower voltage, which this robot
  would destroy ([what to ask for](../rebuild/bill-of-materials.md#servos)).
- **Lidar:** the manual says LD19 and the product page STL-19P. The scans of the examined robot fit the STL-19P better (inferred), but the driver works with either.
- **Depth camera:** the maker sells the camera as Aurora930 Pro, while the camera itself reports the name Aurora 930. Use the first name to order and the second to find documents.
- **Computer module:** the running system calls itself a "Developer Kit", but the module is the version with built-in storage, which NVIDIA sells to makers of carrier boards. So go by the
  number P3448-0002 and not by that name.
- **Memory card:** the maker states 64 GB. A new card is empty, and it does not hold the running system until the maker's system image has been written to it. The maker sends that image on request only, so
  [ask for it before you need it](../software/storage-and-boot.md#the-makers-system-image).

**How this is known:** the computer module, the radio, the memory card and the depth camera named themselves to the running system (measured). The servos, the lidar and the voice box
are from Hiwonder's documents, the buzzer from its schematic. No label has been read.

## Parts whose origin is not known

The last eight parts are the hardest to order, because it is not established who manufactures them or whether they are catalog products. The table gives what is known about the type. Compare it with
the label on yours.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,model,role,page where=layer:hardware,origin:unknown notes=no -->
| Name | Model | Role | Page |
|---|---|---|---|
| Carrier board under the computer module | unknown (photograph it during the teardown) | Gives the module its ports, storage card slot and 40-pin header. | [hardware/computer.md](computer.md) |
| Cooling fan of the computer | unknown (photograph it during the teardown) | Cools the computer module; the kernel sets its speed by the temperature. | [hardware/computer.md](computer.md) |
| Battery pack | 11.1 V, 6000 mAh (Hiwonder's document) | Powers the servos directly and everything else through the control board. | [hardware/power.md](power.md) |
| Battery charger | 12.6 V, 2 A, round plug 5.5 x 2.5 mm (Hiwonder's document) | Charges the battery pack through the jack on the control board, with the robot switched off. | [hardware/power.md](power.md) |
| Display of the robot (OLED) | Hiwonder's 0.91 inch display module, 128 x 32 dots, SSD1306, board 50 x 20 mm (inferred) | Shows three lines: two of text, which any program can set, and the battery voltage. | [hardware/display-and-controls.md](display-and-controls.md) |
| Wireless gamepad with its receiver | unknown (photograph it during the teardown) | Drives the robot by hand. The receiver plugs into the USB socket of the control board, not into the computer. | [hardware/display-and-controls.md](display-and-controls.md) |
| Six-microphone array | ring of six microphones with a processing board named R818 | Picks up sound from all directions, finds the direction of the speaker and wakes on a phrase. | [hardware/sound.md](sound.md) |
| Color camera without depth (USB) | unknown (ask Hiwonder) | Gives color pictures in place of the depth camera. | [hardware/components.md](components.md) |
<!-- END GENERATED -->

The battery matters most, because everything else runs on it. The product page states 6000 mAh, but the pack in the maker's wiring video is labeled 3500 mAh, so two packs seem to exist. Read
the label of yours before you buy a spare. As the charger, use only the kit's own, because by the schematic nothing but wire lies between its jack and the battery. The figures of both are on
[power](power.md#battery-and-charger).

The carrier board is a trap of another kind. It is probably not NVIDIA's own (inferred), although the computer reports it as such. So do not order a new one by the name that the software gives. How to
tell which board you have is on [computer](computer.md#which-carrier-board-you-have).

Two of the parts have a likely source. The maker's shop sells a ring of six microphones alone, and a gamepad with a USB receiver. Whether they are the same as those in the box has not been
checked. Read [sound](sound.md) and [display and controls](display-and-controls.md) before you order one.

**How this is known:** Hiwonder's documents, unless a cell says otherwise. That the module sits on a separate carrier board is inferred; that there is a fan was measured. For the battery the figures are Hiwonder's; no label has been read.

### The color camera of the Starter kit

The last part of that table, the color camera, has no page of its own, so it is described here. A robot from the Starter kit carries a USB color camera in place of the depth camera, so it gives color pictures but no distances. Its manufacturer and
model are not known. The maker's sheet covers three lenses, with angles of view of 70, 130 and 170 degrees, and does not say which one the kit has. How a program
reads this camera is on [sensors](sensors.md#only-on-robots-without-the-depth-camera). The examined robot has the depth camera instead.

**How this is known:** Hiwonder's document, the [USB camera introduction](../overview/references.md#maker-usb-camera-introduction) pages 1 to 3, and the packing list in its
[manual](../overview/references.md#maker-manual-chapter-1) section 1.1.2.

## Kits

Not every robot has all the parts above: the two cameras and the two voice devices come with the kit you bought. The maker sells four kits, and they differ only in camera, voice device and what
belongs to them:

- **Camera:** the Starter kit has the USB color camera with a data cable of 650 mm. The Standard, Advanced and Ultimate kits have the depth camera with its bracket and a data cable of 550 mm.
- **Voice device:** the Advanced kit has the WonderEcho Pro voice box and the Ultimate kit the six-microphone array. Both kits add a USB-C data cable of 280 mm. The Starter and Standard kits have no voice device.

By the packing lists everything else is in every box, whichever computer you chose. Use the table below to check that nothing is missing from yours. One item in it can do harm on
the first day, the charger, because its plug may also fit the computer (inferred):

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/kits.yaml columns=item,quantity,used_for where=in_kits:all sort=item -->
| Item | Quantity | Used for |
|---|---|---|
| Accessory bag | 1 | Assembly. |
| Card reader | 1 | Writes the system image to the memory card on another computer. |
| Cards with printed tags, 65 x 65 mm | 3 | Markers for the camera examples. |
| Charger, 12.6 V, 2 A, with a round plug of 5.5 x 2.5 mm | 1 | Charges the battery through the jack on the control board. |
| Printed user manual | 1 | First steps. |
| ROSpider, assembled, with the lidar | 1 | The robot itself. |
| Red block, 30 x 30 mm | 1 | An object for the camera and grasping examples. |
| Robotic arm | 1 | Carries the camera and the gripper. |
| Servo cable with 5264 plugs, 160 mm and 200 mm | 6 | Spare cables for servos with this kind of socket. |
| Servo cable with PH2.0 plugs, 200 mm | 3 | Spare cables for servos with this kind of socket. |
| Waste sorting cards, 40 x 40 mm | 12 | Pictures for the waste sorting example. |
| Wireless gamepad with its receiver | 1 | Drives the robot by hand. |

- **Accessory bag:** The picture in the manual shows screws of several kinds and a screwdriver.
- **ROSpider, assembled, with the lidar:** The list names no battery, control board, computer, memory card or display as an item of its own. Every kit is also sold without a computer.
- **Robotic arm:** An item of its own in the list; its assembly onto the body is shown in the manual, section 1.2.
- **Servo cable with 5264 plugs, 160 mm and 200 mm:** Six in all; the picture in the manual shows three of each length.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

Battery, control board, computer, memory card and display are not named in the packing list, so do not take their absence from it for a missing item. In a kit bought without a
computer, the computer is yours to add. Which kits and computers are on sale, and which one was examined, is on
[as examined](../overview/as-examined.md).

**How this is known:** Hiwonder's document, the packing lists in the [manual](../overview/references.md#maker-manual-chapter-1) section 1.1.2. What the data cables connect is inferred from the kits
they are in. The box of the examined robot has not been counted.

## Reference

These lists hold the same parts and items as the sections above, but complete and with every column. Search them for an exact name, a document or the source of an entry.

### All hardware parts

The first list tells what each part is and how the entry is known, the second what it does and where its documents are. The chips on the boards are in neither; they are on the page of their board:
[control board](control-board.md#chips), [computer](computer.md), [expansion board](expansion-board.md). Size and mass of each part are on
[mechanical](mechanical.md#size-and-mounting-of-boards-and-parts).

<details>
<summary>All 20 hardware parts: kind, maker, model, origin and page</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,kind,made_by,model,origin,page,known_by where=layer:hardware notes=no -->
| Name | Kind | Made by | Model | Origin | Page | Known by |
|---|---|---|---|---|---|---|
| Control board | board | Hiwonder | ROSpider Controller, schematic revision V1.0 | custom (Hiwonder) | [hardware/control-board.md](control-board.md) | Hiwonder's schematic |
| Computer module | computer | NVIDIA | Jetson Nano, P3448-0002, 4 GB memory, 16 GB built-in storage | off the shelf | [hardware/computer.md](computer.md) | measured |
| Carrier board under the computer module | board | unknown (photograph it during the teardown) | unknown (photograph it during the teardown) | unknown | [hardware/computer.md](computer.md) | inferred |
| Expansion board on the computer's 40-pin header | board | Hiwonder (Hiwonder's document) | unknown (photograph it during the teardown) | custom (Hiwonder) | [hardware/expansion-board.md](expansion-board.md) | inferred |
| Wi-Fi and Bluetooth radio of the computer | board | Realtek (the chip) | chip RTL8822CE (measured) | off the shelf | [hardware/computer.md](computer.md) | measured |
| Memory card of the computer | storage | unknown (photograph it during the teardown) | SD card, 58.2 GiB (measured) | off the shelf | [software/storage-and-boot.md](../software/storage-and-boot.md) | measured |
| Cooling fan of the computer | accessory | unknown (photograph it during the teardown) | unknown (photograph it during the teardown) | unknown | [hardware/computer.md](computer.md) | measured |
| Serial bus servos (24) | actuator | Hiwonder | HX-35H, HTS-20H and HX-12H (Hiwonder's document) | off the shelf | [hardware/servos.md](servos.md) | Hiwonder's document |
| Battery pack | power | unknown (photograph it during the teardown) | 11.1 V, 6000 mAh (Hiwonder's document) | unknown | [hardware/power.md](power.md) | unknown |
| Battery charger | power | unknown (photograph it during the teardown) | 12.6 V, 2 A, round plug 5.5 x 2.5 mm (Hiwonder's document) | unknown | [hardware/power.md](power.md) | Hiwonder's document |
| Lidar (2-D, 360 degrees) | sensor | LDROBOT (inferred) | unknown (photograph it during the teardown) | off the shelf | [hardware/lidar.md](lidar.md) | Hiwonder's document |
| Depth camera | sensor | Deptrum (Hiwonder's document) | Aurora 930 | off the shelf | [hardware/depth-camera.md](depth-camera.md) | measured |
| Display of the robot (OLED) | output | unknown (photograph it during the teardown) | Hiwonder's 0.91 inch display module, 128 x 32 dots, SSD1306, board 50 x 20 mm (inferred) | unknown | [hardware/display-and-controls.md](display-and-controls.md) | Hiwonder's document |
| Buzzer of the control board | output | unknown (photograph it during the teardown) | MLT-8530 (Hiwonder's schematic) | off the shelf | [hardware/display-and-controls.md](display-and-controls.md) | Hiwonder's schematic |
| Wireless gamepad with its receiver | accessory | unknown (photograph it during the teardown) | unknown (photograph it during the teardown) | unknown | [hardware/display-and-controls.md](display-and-controls.md) | Hiwonder's document |
| Body and six legs | mechanical | Hiwonder | does not apply | custom (Hiwonder) | [hardware/mechanical.md](mechanical.md) | Hiwonder's document |
| Arm with its gripper | mechanical | Hiwonder | does not apply | custom (Hiwonder) | [hardware/mechanical.md](mechanical.md) | Hiwonder's document |
| WonderEcho Pro voice box | sensor | Hiwonder | WonderEcho Pro, speech chip CI1302 | off the shelf | [hardware/sound.md](sound.md) | Hiwonder's document |
| Six-microphone array | sensor | unknown (photograph it during the teardown) | ring of six microphones with a processing board named R818 | unknown | [hardware/sound.md](sound.md) | Hiwonder's document |
| Color camera without depth (USB) | sensor | unknown (ask Hiwonder) | unknown (ask Hiwonder) | unknown | [hardware/components.md](components.md) | Hiwonder's document |
<!-- END GENERATED -->

</details>

<details>
<summary>All 20 hardware parts: what each does, its documents, and what the entry rests on</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,contains,public_design,references,evidence where=layer:hardware notes=no -->
| Name | Role | What is in it | Source or design public | Documents | Evidence |
|---|---|---|---|---|---|
| Control board | Drives the 24 bus servos, holds the IMU, measures the battery, and makes the 5 V supply for the computer. | The maker's own board; the chips on it are catalog parts, among them an STM32F407VET6 microcontroller; its firmware is the maker's. | partly | [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([entry](../overview/references.md#maker-schematic)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([entry](../overview/references.md#maker-control-board-installation-guide)); [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([entry](../overview/references.md#st-stm32f407-data-sheet)) | [maker-schematic](../overview/references.md#maker-schematic) title block |
| Computer module | Runs the operating system, the container and all ROS 2 programs. | not recorded | does not apply | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)); [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([entry](../overview/references.md#nvidia-jetson-product-lifecycle)) | [evidence/2026-12-29-computer-and-container/board-device-tree.txt](../evidence/2026-12-29-computer-and-container/board-device-tree.txt) compatible; [evidence/2026-12-29-computer-and-container/board-release.txt](../evidence/2026-12-29-computer-and-container/board-release.txt) TNSPEC; [evidence/2026-12-29-computer-and-container/memory.txt](../evidence/2026-12-29-computer-and-container/memory.txt); [evidence/2026-12-29-computer-and-container/storage.txt](../evidence/2026-12-29-computer-and-container/storage.txt) row mmcblk0; pending: reading of 2026-12-29, jetson_release (not published) |
| Carrier board under the computer module | Gives the module its ports, storage card slot and 40-pin header. | not recorded | not recorded | [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) ([entry](../overview/references.md#nvidia-developer-kit-identification-post)); [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)); [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) ([entry](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation)) | [evidence/2026-12-29-computer-and-container/storage.txt](../evidence/2026-12-29-computer-and-container/storage.txt) rows mmcblk0 and mmcblk1; [evidence/2026-12-29-computer-and-container/board-device-tree.txt](../evidence/2026-12-29-computer-and-container/board-device-tree.txt) compatible; [nvidia-developer-kit-identification-post](../overview/references.md#nvidia-developer-kit-identification-post) section "Background story" |
| Expansion board on the computer's 40-pin header | Carries buttons and lights for the computer and sockets for the lidar, I2C and general-purpose pins. (Hiwonder's document) | not recorded | no | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([entry](../overview/references.md#maker-jetson-orin-nano-hardware-course)); [JetAcker manual: expansion board](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md) ([entry](../overview/references.md#maker-jetacker-getting-ready)) | [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"; [maker-code](../overview/references.md#maker-code) src/driver/sdk; [maker-jetacker-getting-ready](../overview/references.md#maker-jetacker-getting-ready) |
| Wi-Fi and Bluetooth radio of the computer | Connects the computer to a Wi-Fi network, or makes the robot's own; the Bluetooth half is not known to be used by the maker's programs. | not recorded | does not apply | does not apply | [evidence/2026-12-29-computer-and-container/pci.txt](../evidence/2026-12-29-computer-and-container/pci.txt) 01:00.0, kernel module rtl8822ce; [evidence/2026-12-29-computer-and-container/usb-devices.txt](../evidence/2026-12-29-computer-and-container/usb-devices.txt) Bluetooth Radio; [evidence/2026-12-30-computer-radio-slot-and-power-monitor/wifi-link-and-delay.txt](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/wifi-link-and-delay.txt); [evidence/2026-12-31-computer-radio-two-networks/two-networks-at-once.txt](../evidence/2026-12-31-computer-radio-two-networks/two-networks-at-once.txt) |
| Memory card of the computer | Holds the running system: Ubuntu, Docker, the container and the maker's programs. | A bought card with the maker's system image written to it. | does not apply | unknown (look it up in the part maker's documents) | [evidence/2026-12-29-computer-and-container/storage.txt](../evidence/2026-12-29-computer-and-container/storage.txt) row mmcblk1 and the device line with type SD |
| Cooling fan of the computer | Cools the computer module; the kernel sets its speed by the temperature. | not recorded | not recorded | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)); [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([entry](../overview/references.md#oe4t-linux-tegra-source)); [NVIDIA forum: fan control](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363) ([entry](../overview/references.md#nvidia-jetson-nano-fan-thread)) | [evidence/2026-12-29-computer-fan-load-and-restarts/fan-speed.txt](../evidence/2026-12-29-computer-fan-load-and-restarts/fan-speed.txt); [evidence/2026-12-29-computer-and-container/hardware-inventory.txt](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt) target_pwm and rpm_measured |
| Serial bus servos (24) | Move the 18 leg joints and the 6 joints of the arm; report position, temperature and voltage. | By the maker's robot model 19 HX-35H (all legs and the first tilt joint of the arm), one HTS-20H (turning joint of the arm) and four HX-12H (inferred; the reason stands with each servo). | no | [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([entry](../overview/references.md#maker-servo-bus-protocol)); [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([entry](../overview/references.md#maker-hx-35h-user-manual)); [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([entry](../overview/references.md#maker-hts-20h-user-manual)); [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([entry](../overview/references.md#maker-hx-12h-user-manual)); [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([entry](../overview/references.md#maker-servo-folder)) | [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.7 |
| Battery pack | Powers the servos directly and everything else through the control board. | Lithium cells (Hiwonder's document); three round cells side by side in the pack of the maker's video. Whether a protection circuit is inside is not known. | not recorded | [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([entry](../overview/references.md#maker-forum-topic-348)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)) | none |
| Battery charger | Charges the battery pack through the jack on the control board, with the robot switched off. | not recorded | does not apply | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.3.1 |
| Lidar (2-D, 360 degrees) | Measures distances all around in one plane. | not recorded | does not apply | [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([entry](../overview/references.md#ldrobot-ld19-development-manual)); [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([entry](../overview/references.md#ldrobot-ld19-data-sheet)); [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([entry](../overview/references.md#ldrobot-stl-19p-data-sheet)); [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([entry](../overview/references.md#ldrobot-ldlidar-ros2-source)) | [maker-manual](../overview/references.md#maker-manual) section 1.8.2.4; [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"; [ldrobot-stl-19p-data-sheet](../overview/references.md#ldrobot-stl-19p-data-sheet) section 4.1 |
| Depth camera | Gives color, depth and infrared pictures; it is mounted on the arm. | not recorded | does not apply | [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([entry](../overview/references.md#deptrum-aurora-930-data-sheet)); [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([entry](../overview/references.md#maker-aurora-930-introduction)); [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([entry](../overview/references.md#maker-depth-camera-introduction)); [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) | [evidence/2026-12-29-computer-and-container/usb-devices.txt](../evidence/2026-12-29-computer-and-container/usb-devices.txt) product Aurora 930 |
| Display of the robot (OLED) | Shows three lines: two of text, which any program can set, and the battery voltage. | not recorded | does not apply | [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-2)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([entry](../overview/references.md#maker-oled-module-manual)); [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([entry](../overview/references.md#maker-oled-module-product-page)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) page 91; [maker-manual-chapter-2](../overview/references.md#maker-manual-chapter-2) section 2.10; [maker-manual-chapter-2](../overview/references.md#maker-manual-chapter-2) page 71 |
| Buzzer of the control board | Gives the beeps of the control board and of the maker's programs. | not recorded | does not apply | [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([entry](../overview/references.md#huaneng-mlt-8530-data-sheet)); [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([entry](../overview/references.md#maker-schematic)) | [maker-schematic](../overview/references.md#maker-schematic) sheet 2, BUZ1 |
| Wireless gamepad with its receiver | Drives the robot by hand. The receiver plugs into the USB socket of the control board, not into the computer. | not recorded | does not apply | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([entry](../overview/references.md#maker-ps2-gamepad-product-page)); [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([entry](../overview/references.md#hbiyik-hid-shanwan-source)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.3.5.1 |
| Body and six legs | The frame that holds the boards, the battery and the servos, and the 18 moving parts of the legs. | Sheet parts of anodized aluminum alloy (Hiwonder's document) and bought servos. | partly | [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([entry](../overview/references.md#maker-dimension-drawing)); [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([entry](../overview/references.md#maker-code)); [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) ([entry](../overview/references.md#maker-code-issue-1)) | [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"; [maker-dimension-drawing](../overview/references.md#maker-dimension-drawing) |
| Arm with its gripper | Carries the depth camera and grasps small objects; six servos move it. | The maker's parts and six bought servos. | partly | [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([entry](../overview/references.md#maker-dimension-drawing)); [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([entry](../overview/references.md#maker-code)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-product-page](../overview/references.md#maker-product-page) section "Specifications" |
| WonderEcho Pro voice box | Microphone and loudspeaker on USB; recognizes a wake word and fixed commands by itself. | not recorded | no | [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([entry](../overview/references.md#maker-wonderecho-pro-introduction)); [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([entry](../overview/references.md#maker-wonderecho-pro-overview)); [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([entry](../overview/references.md#chipintelli-ci1302-data-sheet)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.6; [maker-wonderecho-pro-introduction](../overview/references.md#maker-wonderecho-pro-introduction) pages 1 and 2 |
| Six-microphone array | Picks up sound from all directions, finds the direction of the speaker and wakes on a phrase. | not recorded | does not apply | [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) ([entry](../overview/references.md#maker-six-microphone-product-page)); [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([entry](../overview/references.md#maker-ring-microphone-lesson)); [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)); [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([entry](../overview/references.md#iflytek-msc-api-documentation)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.5; [maker-ring-microphone-lesson](../overview/references.md#maker-ring-microphone-lesson) pages 5 to 11 |
| Color camera without depth (USB) | Gives color pictures in place of the depth camera. | not recorded | does not apply | [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) ([entry](../overview/references.md#maker-usb-camera-introduction)); [Hiwonder's manual, chapter 4](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html) ([entry](../overview/references.md#maker-manual-chapter-4)); [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([entry](../overview/references.md#ros-usb-cam-source)) | [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.1.2; [maker-usb-camera-introduction](../overview/references.md#maker-usb-camera-introduction) pages 1 to 3 |
<!-- END GENERATED -->

</details>

### All items of the kits

These two lists hold every item of the maker's packing lists, also those that only some kits contain. The first tells which kit has an item, the second what it is for. How many of each came with the examined robot is not recorded.

<details>
<summary>All 20 items: quantity, and the kits that contain them</summary>

<!-- BEGIN GENERATED table file=data/hardware/kits.yaml columns=item,category,quantity,in_kits,with_computer,origin,known_by sort=item notes=no -->
| Item | Category | Quantity | In kits | With computer | Origin | Known by |
|---|---|---|---|---|---|---|
| Accessory bag | spare | 1 | all | any | unknown | Hiwonder's document |
| Bracket of the depth camera | spare | 1 | Standard; Advanced; Ultimate | any | unknown | Hiwonder's document |
| Card reader | tool | 1 | all | any | unknown | Hiwonder's document |
| Cards with printed tags, 65 x 65 mm | object | 3 | all | any | unknown | Hiwonder's document |
| Charger, 12.6 V, 2 A, with a round plug of 5.5 x 2.5 mm | power | 1 | all | any | unknown | Hiwonder's document |
| Color camera without depth (USB) | sensor | 1 | Starter | any | unknown | Hiwonder's document |
| Data cable, 550 mm | cable | 1 | Standard; Advanced; Ultimate | any | unknown | Hiwonder's document |
| Data cable, 650 mm | cable | 1 | Starter | any | unknown | Hiwonder's document |
| Depth camera Aurora930 Pro | sensor | 1 | Standard; Advanced; Ultimate | any | off the shelf | Hiwonder's document |
| Printed user manual | document | 1 | all | any | unknown | Hiwonder's document |
| ROSpider, assembled, with the lidar | assembled | 1 | all | any | custom (Hiwonder) | Hiwonder's document |
| Red block, 30 x 30 mm | object | 1 | all | any | unknown | Hiwonder's document |
| Robotic arm | assembled | 1 | all | any | custom (Hiwonder) | Hiwonder's document |
| Servo cable with 5264 plugs, 160 mm and 200 mm | cable | 6 | all | any | unknown | Hiwonder's document |
| Servo cable with PH2.0 plugs, 200 mm | cable | 3 | all | any | unknown | Hiwonder's document |
| Six-microphone array | sensor | 1 | Ultimate | any | unknown | Hiwonder's document |
| USB-C data cable, 280 mm | cable | 1 | Advanced; Ultimate | any | unknown | Hiwonder's document |
| Waste sorting cards, 40 x 40 mm | object | 12 | all | any | unknown | Hiwonder's document |
| Wireless gamepad with its receiver | electronics | 1 | all | any | unknown | Hiwonder's document |
| WonderEcho Pro voice box | sensor | 1 | Advanced | any | off the shelf | Hiwonder's document |
<!-- END GENERATED -->

</details>

<details>
<summary>All 20 items: what each is for, and its record in the parts list</summary>

<!-- BEGIN GENERATED table file=data/hardware/kits.yaml columns=item,used_for,quantity_received,component,known_by sort=item notes=no -->
| Item | Used for | In the examined box | Record of the part | Known by |
|---|---|---|---|---|
| Accessory bag | Assembly. | not recorded | does not apply | Hiwonder's document |
| Bracket of the depth camera | Holds the camera on the arm. | not recorded | arm | Hiwonder's document |
| Card reader | Writes the system image to the memory card on another computer. | not recorded | does not apply | Hiwonder's document |
| Cards with printed tags, 65 x 65 mm | Markers for the camera examples. | not recorded | does not apply | Hiwonder's document |
| Charger, 12.6 V, 2 A, with a round plug of 5.5 x 2.5 mm | Charges the battery through the jack on the control board. | not recorded | charger | Hiwonder's document |
| Color camera without depth (USB) | Color pictures. | not recorded | usb-camera | Hiwonder's document |
| Data cable, 550 mm | Connects the depth camera to the computer (inferred from the kits it is in). | not recorded | does not apply | Hiwonder's document |
| Data cable, 650 mm | Connects the USB camera to the computer (inferred from the kit it is in). | not recorded | does not apply | Hiwonder's document |
| Depth camera Aurora930 Pro | Color, depth and infrared pictures. | not recorded | depth-camera | Hiwonder's document |
| Printed user manual | First steps. | not recorded | does not apply | Hiwonder's document |
| ROSpider, assembled, with the lidar | The robot itself. | not recorded | body-and-legs | Hiwonder's document |
| Red block, 30 x 30 mm | An object for the camera and grasping examples. | not recorded | does not apply | Hiwonder's document |
| Robotic arm | Carries the camera and the gripper. | not recorded | arm | Hiwonder's document |
| Servo cable with 5264 plugs, 160 mm and 200 mm | Spare cables for servos with this kind of socket. | not recorded | does not apply | Hiwonder's document |
| Servo cable with PH2.0 plugs, 200 mm | Spare cables for servos with this kind of socket. | not recorded | does not apply | Hiwonder's document |
| Six-microphone array | Sound from all directions, wake word and direction of the speaker. | not recorded | six-microphone-array | Hiwonder's document |
| USB-C data cable, 280 mm | Connects the voice device to the computer (inferred from the kits it is in). | not recorded | does not apply | Hiwonder's document |
| Waste sorting cards, 40 x 40 mm | Pictures for the waste sorting example. | not recorded | does not apply | Hiwonder's document |
| Wireless gamepad with its receiver | Drives the robot by hand. | not recorded | gamepad | Hiwonder's document |
| WonderEcho Pro voice box | Microphone, loudspeaker and voice commands. | not recorded | wonderecho-pro | Hiwonder's document |
<!-- END GENERATED -->

</details>

**Next:** [power](power.md), to charge the robot and switch it on safely, or [wiring](wiring.md), to see which cable joins which parts.

## Open questions

Most gaps are labels that nobody has read, because the robot has not been opened. Until somebody has, choose a replacement for the battery, the lidar or the carrier board by the label on your own robot and
not by this list.

<details>
<summary>What is not known about parts and kits</summary>

<!-- BEGIN GENERATED unknowns files=data/components.yaml,data/hardware/kits.yaml -->
**Photograph it during the teardown** (15)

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

**Look it up in the part maker's documents** (1)

- `data/components.yaml` memory-card, references

**Ask Hiwonder** (3)

- `data/components.yaml` usb-camera, made by
- `data/components.yaml` usb-camera, model: the maker's sheet covers three lens angles, 70, 130 and 170 degrees, and does not say which the kit has
- `data/components.yaml` control-board-firmware, model: the board cannot be asked for a version; the published file is ROSpiderControllerM4.hex, which states none
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **All hardware parts:** photograph the label or printed marking of every part and enter the model as printed.
- TODO(teardown-photo): **All hardware parts:** look on every part whose maker is unknown for a brand, a model number or an approval mark that names its manufacturer.
- TODO(ask-maker): **All hardware parts:** for each part that looks like the maker's own, whether it is sold separately and under which name.
- TODO(teardown-photo): **Kits:** lay out and count what came in the box of the examined robot, and enter how many of each item there are. No photograph of its packing list was found, so only the owner can answer it.
- TODO(ask-maker): **Kits:** whether parts were changed between production runs of the same kit, and how an owner can tell.
- TODO(teardown-photo): **Photographs:** one picture of all removed parts laid out flat with a ruler, each with a number, and a table under it that gives the name for each number.
- TODO(not-findable): **All hardware parts:** what is inside the servos, the lidar and the depth camera; they are not opened, because opening one would likely spoil it.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>53 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/sdk
  - src/simulations/rospider_description/meshes/body/base_link.STL
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual))
  - section 1.8.2.1
  - section 1.8.2.4
  - section 1.8.2.3
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - title block
  - sheet 2, BUZ1
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page))
  - section "Specifications"
  - the choice of kit and computer
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>7 places cited</summary>

  - section 1.1.2
  - section 1.8.2.7
  - section 1.8.2.6
  - section 1.3.1
  - page 91
  - section 1.3.5.1
  - section 1.8.2.5

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - section 2.10
  - page 71
- [Hiwonder's manual, chapter 4](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/4_Camera_Basic_Lesson.html) ([details](../overview/references.md#maker-manual-chapter-4))
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9))
- [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) ([details](../overview/references.md#maker-code-issue-1))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x08019538
- [Hiwonder's computer installation guide](https://drive.google.com/drive/folders/1HM3E9xxl7PZJHqrnvMKtVOu6GwA3-yYU#ROSpider%20Controller%20Installation%20Guide.pdf) ([details](../overview/references.md#maker-control-board-installation-guide))
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): pages 5 to 11
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](../overview/references.md#maker-ring-microphone-package))
- [WonderEcho Pro introduction](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#01%20Introduction%20to%20WonderEcho%20Pro.pdf) ([details](../overview/references.md#maker-wonderecho-pro-introduction)): pages 1 and 2
- [Hiwonder's depth camera introduction](https://drive.google.com/drive/folders/1bd7zg2JFq-uzFDHSLXaKPBB5euOoWMF-#1%20Introduction%20to%20Deptrum%20Depth%20Camera.pdf) ([details](../overview/references.md#maker-depth-camera-introduction))
- [Hiwonder's USB camera introduction](https://drive.google.com/drive/folders/11e-FhxtnCvKmplEkv_zn7u1UKFz-VsZ3#1.%20Monocular%20Camera%20Introduction.pdf) ([details](../overview/references.md#maker-usb-camera-introduction)): pages 1 to 3
- [Hiwonder's dimension drawing](https://cdn.shopify.com/s/files/1/0084/2799/5187/files/23_9e091d6f-2760-4c2a-b608-6fb70c047dba.jpg?v=1769676007) ([details](../overview/references.md#maker-dimension-drawing))
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual))
- [HTS-20H manual](https://drive.google.com/file/d/1UNgWBTKp3utgtp-Rukco7lT60LEUapnY/view) ([details](../overview/references.md#maker-hts-20h-user-manual))
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](../overview/references.md#maker-hx-12h-user-manual))
- [Hiwonder's servo folder](https://drive.google.com/drive/folders/1yaZ8iRYgWncdHPopioo7OYuHoGhrMxCi?usp=sharing) ([details](../overview/references.md#maker-servo-folder))
- [Hiwonder's page on the depth camera](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/1.Introduction_to_Depth_Camera.html) ([details](../overview/references.md#maker-aurora-930-introduction))
- [WonderEcho Pro overview](https://wiki.hiwonder.com/projects/rosorin-pro/en/latest/docs/10_Voice_Control_Course.html) ([details](../overview/references.md#maker-wonderecho-pro-overview))
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](../overview/references.md#maker-oled-module-manual))
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([details](../overview/references.md#maker-jetson-orin-nano-hardware-course))
- [JetAcker manual: expansion board](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md) ([details](../overview/references.md#maker-jetacker-getting-ready))
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3
- [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) ([details](../overview/references.md#nvidia-developer-kit-identification-post)): section "Background story"
- [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([details](../overview/references.md#nvidia-jetson-product-lifecycle))
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([details](../overview/references.md#oe4t-linux-tegra-source))
- [NVIDIA forum: fan control](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363) ([details](../overview/references.md#nvidia-jetson-nano-fan-thread))
- [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) ([details](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet))
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet))
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](../overview/references.md#ldrobot-ld19-data-sheet))
- [STL-19P data sheet](https://files.waveshare.com/wiki/D500-LiDAR-Kit/LDROBOT_STL-19P_Datasheet_EN_v1.0%281%29.pdf) ([details](../overview/references.md#ldrobot-stl-19p-data-sheet)): section 4.1
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 specification](https://www.deptrum.com/uploads/website/2026/10/d5ca0db15257d5bbcfced93d8b3a7d96.pdf) ([details](../overview/references.md#deptrum-aurora-930-data-sheet))
- [CI1302 data sheet](https://atta.szlcsc.com/upload/public/pdf/source/20250312/A2B8D7B94FED1AA041D797E19C07503C.pdf) ([details](../overview/references.md#chipintelli-ci1302-data-sheet))
- [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([details](../overview/references.md#iflytek-msc-api-documentation))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-power-guide))
- [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([details](../overview/references.md#ros-usb-cam-source))
- [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([details](../overview/references.md#maker-ps2-gamepad-product-page))
- [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([details](../overview/references.md#maker-oled-module-product-page))
- [Hiwonder's six-microphone array](https://www.hiwonder.com/products/6-microphone) ([details](../overview/references.md#maker-six-microphone-product-page))
- [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([details](../overview/references.md#hbiyik-hid-shanwan-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
