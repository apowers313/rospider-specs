<!--
title: Computer
description: "The Jetson Nano module and the carrier board under it -- the 40-pin header, supply input, USB devices, connectors, free ports, chips, power modes, fan and temperatures, recovery mode, storage and identity."
part: hardware
status: draft
order: 7
group: Boards and buses
-->
# Computer

The computer runs every program of the robot except the one inside the control board. The camera's pictures and the lidar's distances end here, and the
commands that move the servos start here. It gets its 5 V from the control board and sends its commands back to that board over a USB cable. It is made of two
boards: a Jetson Nano module from NVIDIA with the processor and the memory, and under it a carrier board, which gives the module its sockets. The carrier board is
probably not NVIDIA's own (inferred). So look at your own board before you wire anything by a guide for NVIDIA's developer kit: its sockets and pins may
be in other places.

What this page says about the running system was read on the examined robot. The sockets come from the maker's manual and the header pins from documents about
NVIDIA's own carrier board, because the examined board has not been photographed or measured yet.

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](power.md#charge))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

## How the computer works

The drawing shows the two boards and what the robot plugs into them. Every path from outside passes the carrier board, and all of them meet at the
processor. Thick arrows are the supply, thin arrows are data.

```mermaid
flowchart TB
  board[Control board]
  camera[Depth camera]
  lidar[Lidar] --> expansion[Expansion board]
  subgraph carrier [Carrier board]
    supply[Round supply socket]
    hub[USB hub, four sockets]
    header[40-pin header]
    card[Memory card]
  end
  subgraph module [Jetson Nano module]
    power[Power management chip]
    storage[Built-in storage]
    processor[Processor and memory]
  end
  board == "5 V" ==> supply ==> power ==> processor
  board <-- "commands and readings, USB" --> hub
  camera -- "pictures, USB" --> hub
  hub <--> processor
  expansion -- "distances, pin 10" --> header --> processor
  storage -- "start-up code" --> processor
  card -- "running system" --> processor
```

Follow the computer from the power switch to its first command. When you switch the robot on, the control board sends 5 V through a cable into the round supply
socket of the carrier board. The carrier board hands it to the module through a socket with 260 contacts. On the module, the power management chip makes
most of the lower voltages that the chips there need.

With its supply up, the processor most likely takes its first code from the storage built into the module. Then it changes over to the memory card. The card holds the system that runs: Ubuntu,
and in it the Docker container, a closed-off second system. In the container run ROS 2, which carries messages between programs, and the programs that move the robot.

Now a reading can come in. The lidar sends its distances over a serial wire to the [expansion board](expansion-board.md), which sits on the 40-pin header of the carrier
board and passes them to pin 10 (inferred). Programs find them at the device `/dev/lidar`. Pictures from the camera come in by USB, through a hub on the carrier
board. When a program in the container decides on a movement, its command leaves through the same hub to the [control board](control-board.md), and that board
drives the servos.

This has three consequences:

- The robot needs both memories (inferred). The card holds the programs, but a robot with a good card can still fail to start if the built-in storage is damaged.
- The camera and the control board hang on the same USB hub, so a USB device that you add joins the path of the pictures and of every movement.
- The module fixes what signals exist, but the carrier board fixes where they come out. NVIDIA's data sheet settles the first; its drawings of its own carrier board are only a hint for the second.

How this is known: the hub, the devices on it, the lidar's port, the power management chip and the memory card in use were measured
on 2026-12-29. The 260 contacts are from NVIDIA's [data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet). The supply cable is from the maker's manual
([maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.2.4). Pin 10 and the first code from the built-in storage are inferred;
[what starts from where](../software/storage-and-boot.md#what-starts-from-where) gives the reasons.

## At a glance

These are the parts that make up the computer, for when you need a spare or a document. The module is known exactly. The maker of the carrier board is not,
and the fan was measured but has not been looked at.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,origin,known_by where=page:hardware/computer.md -->
| Name | Made by | Model | Origin | Known by |
|---|---|---|---|---|
| Computer module | NVIDIA | Jetson Nano, P3448-0002, 4 GB memory, 16 GB built-in storage | off the shelf | measured |
| Carrier board under the computer module | unknown (photograph it during the teardown) | unknown (photograph it during the teardown) | unknown | inferred |
| Wi-Fi and Bluetooth radio of the computer | Realtek (the chip) | chip RTL8822CE (measured) | off the shelf | measured |
| Cooling fan of the computer | unknown (photograph it during the teardown) | unknown (photograph it during the teardown) | unknown | measured |

- **Computer module:** NVIDIA's part number, as the module reports it, is 699-13448-0002-402 B.0. The system calls itself NVIDIA Jetson Nano Developer Kit, but this is the version of the module that NVIDIA sells to makers of carrier boards.
- **Carrier board under the computer module:** Probably not NVIDIA's own board. The device tree names NVIDIA's carrier P3449-0000 revision B00, but that is only what the software was built for. Reasoning: The module is the kind with built-in storage, which NVIDIA's staff say is sold alone and not with NVIDIA's own carrier board, and the robot runs from a memory card besides, for which this kind of module has no slot.
- **Wi-Fi and Bluetooth radio of the computer:** Whether it is a plug-in card or soldered to the carrier board has not been seen; who made the card is not known. It works with two antennas: it received and sent two streams at once on 2026-12-30, under another system than the maker's. Under that system it was also in a network and offered one of its own at the same time, on one channel, on 2026-12-31; the maker's driver was not tried.
- **Cooling fan of the computer:** It turns and reports its speed: 1114, 2903 and 5888 turns a minute at the settings 64, 128 and 255, read on 2026-12-29 while the computer ran another system than the maker's from a wall supply. Nobody has looked at it yet. The maker's system shows a speed of 0 even while it drives the fan, so do not judge the fan by that.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The first row matters when you buy a spare. It should be the same kind of module, P3448-0002, because this computer takes its kernel from the module's built-in storage.
That storage must also hold the right start-up files, or the spare will not find the memory card (inferred). How to write them is on
[computer system image](../rebuild/computer-system-image.md#write-the-built-in-memory). What runs on the computer is on [operating system](../software/operating-system.md). The documents for each part are in the [reference section](#documents-for-the-parts).

## Supply input

These parts are fed through one round socket on the carrier board. In normal use a cable from the socket `5V5A-OUT` of the [control board](control-board.md)
feeds it. The module takes 4.75 V to 5.25 V, may draw up to 5 A, and may be damaged above 5.5 V. The battery charger gives 12.6 V on a similar
round plug, so it must never go in here.

The maker's wiring pictures show a second way to feed a computer, from a servo socket of the control board. It is for the Jetson Orin computers of other versions of the robot. Do not
copy it, because by the schematic that socket carries the battery's voltage, up to 12.6 V.

For work on the software you can also run the computer from a wall supply, without the battery. That was done on the examined robot on 2026-12-29;
[supply of the computer](computer-supply.md#run-the-computer-without-the-battery) says which supply to look for and what to unplug first. The robot is not dead while you do it, because the USB cable to the
control board carries 5 V:

<!-- BEGIN GENERATED hazards id=usb-cable-keeps-board-live form=short -->
- HAZARD: While the computer has its own supply, the USB cable keeps the control board and its servo sockets under voltage. ([full text](power.md#what-the-data-cable-keeps-alive))
<!-- END GENERATED -->

Which contact of the socket is plus is not known for this board. On NVIDIA's own board it is the center one. Measure it before you make a cable; what
is still open is in the [list of supply contacts](#contacts-of-the-supply-socket).

How this is known: the voltages are NVIDIA's ([data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) table 28), the cables the maker's
([maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.2.2.4). The voltage of the servo sockets is read from the
[maker's schematic](../overview/references.md#maker-schematic) sheet 2.

## Connectors

The supply socket is only one of the sockets on the carrier board. Use the table to find what belongs in each and which ones are free; the cables themselves are on
[wiring](wiring.md).

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,plugged_in,known_by where=board:computer-carrier -->
| Designator | Purpose | What plugs in | Known by |
|---|---|---|---|
| 40-pin header | Signal and supply pins for added boards. | the expansion board | Hiwonder's document |
| round supply socket (barrel jack) | 5 V supply of the computer. | unknown (photograph it during the teardown) | Hiwonder's document |
| USB socket, upper left | USB device; by the manual the depth camera. | the depth camera (inferred) | Hiwonder's document |
| USB socket, upper right | USB device; by the manual the control board's data cable. | the control board (inferred) | Hiwonder's document |
| USB socket, lower left | Free for your own devices. | nothing that belongs to the robot (measured) | Hiwonder's document |
| USB socket, lower right | The microphone array or the voice box of the kits that have one. | nothing that belongs to the robot (measured) | Hiwonder's document |
| HDMI and DisplayPort sockets | A monitor. | nothing (measured) | Hiwonder's document |
| Ethernet socket | Wired network, device `eth0`. | nothing (measured) | Hiwonder's document |
| small USB socket | Connects the computer to another computer, to which it appears as a network device and a serial port. | nothing (measured) | Hiwonder's document |
| memory card slot | Holds the memory card from which the robot runs. | a card of 58.2 GiB | inferred |
| socket of the computer module | Holds the computer module. | the computer module | part maker's document |
| slot of the radio card | PCI Express and USB for the radio. | the radio | inferred |
| camera ribbon sockets (2) | Cameras with a ribbon cable (CSI). The robot does not use them. | nothing (measured) | Hiwonder's document |

- **round supply socket (barrel jack):** HAZARD: Plug nothing but a 5 V supply into it, never the battery charger. The charger gives 12.6 V on a similar round plug (5.5 mm outer diameter), and NVIDIA states 5.5 V as the most the computer module survives. Drawn in the maker's manual; the examined board has not been compared with the drawing. NVIDIA's own board takes a plug of 5.5 mm outer and 2.1 mm inner diameter; that is not established for this one. At the reading of 2026-12-29 a wall supply fed the computer instead of the control board.
- **USB socket, upper left; USB socket, upper right:** Which socket is which port of the hub follows from the manual's wiring; it has not been traced.
- **USB socket, lower right:** No voice device answered on USB on 2026-12-29.
- **HDMI and DisplayPort sockets, camera ribbon sockets (2):** Drawn in the maker's manual; the examined board has not been compared with the drawing.
- **Ethernet socket:** In the manual's figure of the Jetson Nano, the number that its list calls the Ethernet port points at the small USB socket beside it.
- **small USB socket:** Whether it is a Micro-USB or a Type-C socket is open: the manual draws the one and writes of the other.
- **memory card slot:** Reasoning: The system sees the module's built-in storage and a card at the same time. NVIDIA's staff say that a module with built-in storage has no card slot, so the slot must be on the carrier board. Another source says: Hiwonder's installation guide for the control board (page 1) shows the slot on the computer module, under the heat sink. That is the other module type; the examined module has built-in storage instead.
- **slot of the radio card:** Reasoning: NVIDIA's own carrier has an M.2 Key E slot with PCI Express and USB, the two buses on which the radio answers here. Whether this carrier has a slot has not been seen.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

On a robot without a voice device, these are free for you: the two lower USB sockets, HDMI, DisplayPort, Ethernet, the small USB socket and the two camera
ribbon sockets. Choose a USB device that draws little current. On NVIDIA's own carrier each stack of two USB sockets gives at most 1 A in all, and the camera
and the control board already hang on them. If your device needs more, give it a supply of its own.

The ribbon sockets are for cameras with the sensor IMX219, such as the Raspberry Pi Camera Module V2. The system looks for one behind each socket at every start,
and found none on 2026-12-29. Such a camera would be read on the computer, not in the container as it is set up (not tried on the robot). A USB camera is the
easier way.

How this is known: the sockets are drawn in the maker's manual, and what is plugged in was read from the system. The current and the ribbon cameras are NVIDIA's statements
about its own board ([user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3). The search for ribbon cameras is in the
[reading of the hardware](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt).

## USB devices

The table above names the sockets; this one names what answers behind them. Compare it with what `lsusb` prints on your robot when the camera or the control board seems
to be missing. "Address" is the pair of numbers that `lsusb` shows, and "USB port" is the place on the hub.

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,address,port_path,driver,known_by where=address_kind:usb-vendor-product -->
| Device | Address | USB port | Driver | Known by |
|---|---|---|---|---|
| USB hub of the computer, USB 2 half | 0bda:5411 | 1-2 | kernel driver hub | measured |
| USB hub of the computer, USB 3 half | 0bda:0411 | 2-1 | kernel driver hub | measured |
| Depth camera Aurora 930 | 3251:1930 | 1-2.1 | the camera node of the maker's workspace, through usbfs; the kernel has no driver for it | measured |
| USB serial chip of the control board | 1a86:55d4 | 1-2.3 | kernel driver cdc_acm, device /dev/ttyACM0 | measured |
| Bluetooth half of the radio | 0bda:c822 | 1-3 | kernel driver rtk_btusb | measured |
| Receiver of the gamepad | unknown (read it from the robot while it is switched on) | does not apply | the control board's firmware | measured |

- **Depth camera Aurora 930:** It is not a standard USB camera: the computer has no `/dev/video` device, and the robot reads it through the manufacturer's driver.
- **USB serial chip of the control board:** The chip, and the microcontroller behind it, answered over USB while the control board had no battery power.
- **Receiver of the gamepad:** The computer does not see it as a USB device: the control board reads it and passes the reports on. Whether the gamepad itself was on at the readings was not noted.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The two rows to look for are the [depth camera](depth-camera.md) and the USB serial chip of the [control board](control-board.md): without the first there are no pictures,
and without the second nothing moves. Both are plugged in from outside. The hub and the Bluetooth half of the radio are inside the computer. A voice device of the
Advanced or Ultimate kit would add to the list, but none answered on the examined robot. The gamepad's receiver is not on the list of `lsusb`, because it is
plugged into the control board; see [display and controls](display-and-controls.md).

All buses, device names and base addresses are on [buses and registers](buses-and-registers.md).

## The 40-pin header

The camera and the control board reach the computer over USB. The lidar, the two buttons and the light use this double row of 40 pins instead. The expansion board sits on it and
covers all of it. The robot itself needs only a few of the pins.

The [drawing of all 40 pins](expansion-board.md#sockets-and-pins) on the next page marks the ones in use and the ones that are led to a socket for parts of your own.
Pins 7 and 22 read the two buttons, and pin 18 switches the light (inferred). They belong to two of the maker's services on the computer;
[expansion board](expansion-board.md#buttons-and-lights) tells how to take them over. Pins 8 and 10 are the serial port of the lidar, `/dev/ttyTHS1`. The lidar only sends, so
it needs nothing from pin 8. No program was seen to use any of the other signal pins, and nothing answered on the two pairs of pins for I2C, a two-wire bus for small devices. But leave pin 15 alone. The kernel watches its signal, `gpio194`, to see whether a card is in the [memory card slot](../rebuild/computer-system-image.md#switch-on-the-card-slot). If this board leads that signal to pin 15 as NVIDIA's does (inferred), a part that drives the pin could make the kernel believe that the card with the running system was taken out.

One pin has several numbers, so check which one a program or a guide means. The pin number counts along the header. The BCM number is what a Python program gives to the library
Jetson.GPIO. The `gpio` number is the kernel's own. Pin 7, for example, is BCM 4 and `gpio216`. The [table of the header pins](#pins-of-the-40-pin-header) has all three.

How this is known: the names and places of the pins are inferred from the pin list of NVIDIA's own carrier board; this board has not been measured. The buttons and the
light are from Hiwonder's code. That no program uses the other pins, and that the kernel uses `gpio194`, was measured on 2026-12-29 ([reading of the card slot](../evidence/2026-12-29-computer-fan-load-and-restarts/card-slot.txt)).

### Wire a part to the header

You need this when you add a sensor or a switch of your own. Only the pins that the expansion board leads to a socket are easy to reach, so the steps are on
[its page](expansion-board.md#before-you-wire-something-to-it). Whichever way you reach a pin, the computer sets the limits. None of them was tried on the robot:

- **Signals are 3.3 V.** Put no 5 V on a signal pin, the serial pins 8 and 10 included, because NVIDIA's staff advise against it.
- **A signal pin gives almost no current.** The module's signal pins are specified for 1 mA: enough for a logic input, not for a lamp or a relay.
- **The I2C pins stand at most 3.63 V.** So add no pull-up resistors to 5 V. Those to 3.3 V, 2.2 kiloohm, are on the module already.
- **The 3.3 V and 5 V pins are live whenever the computer has supply,** and no program can switch them. So switch the robot off before you plug a part in or take it out.

How much current the 3.3 V and 5 V pins may give to an added part was not found. NVIDIA's guide names 2.5 A for each 5 V pin, but that is for feeding the
computer through the pin, not for taking current out.

How this is known: the voltages and currents of the signal pins are from the [data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) pages 34 and 35, and NVIDIA's staff confirm the
1 mA for general pins ([forum topic](../overview/references.md#nvidia-jetson-header-drive-strength-thread)). The warning about 5 V is their advice for the like
header of the Xavier NX ([forum topic](../overview/references.md#nvidia-jetson-uart-level-thread)); that it holds here too is inferred. The supply pins are described for NVIDIA's own
carrier board ([user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 4).

### Give a pin another job

As the computer is set up, pins 3, 5, 27 and 28 are I2C, pins 8 and 10 are the serial port, and all others are plain signal pins. There is no SPI (a faster bus for small
devices) on the header, and the robot has no `/dev/spidev` device.

NVIDIA offers a tool that changes this ([guide to setting the pins' functions](../overview/references.md#nvidia-jetson-expansion-header-guide)). It writes to the start-up files on the memory
card. But this robot starts from the files on the [built-in storage](../software/storage-and-boot.md#what-starts-from-where), so the change may have no
effect (inferred; not tried on the robot).

Two more documents help here, both for NVIDIA's own carrier board: a [drawing of the header](../overview/references.md#jetsonhacks-jetson-nano-header-pinout), and the source of
[Jetson.GPIO](../overview/references.md#nvidia-jetson-gpio-source), the Python library that the maker's button and light programs use.

## Storage and working memory

The sockets bring data in; the memories decide what the computer can keep. There are two storage devices, and it matters which one you are looking at. The robot runs from an SD card of 58.2 GiB,
`/dev/mmcblk1`. The storage built into the module, 14.7 GiB, is `/dev/mmcblk0`; it holds a second set of system partitions. An edit there does not change the robot's programs, and erasing
it can stop the computer from starting. The partitions and the start are on [storage and boot](../software/storage-and-boot.md).

The card was nearly full on 2026-12-29, with 5.3 GiB of 58 GiB free. The working memory is 3963 MiB in all. While the maker's programs ran, 1379 MiB of it were still available, so about a
third is left for your own programs. Check both before you install or start something large. These commands only read, and both programs were run on the examined robot:

```sh
df -h /
free -m
```

The card was read at 65 to 70 MB/s, but [under another system](computer-under-another-system.md#check-the-clock-of-the-memory-card). Its speed under the maker's system, and that of the built-in storage, have not been measured. You can take the card out and use another one. The owner of the examined robot took the maker's card out of the switched-off computer and put a card of 119.4 GiB in, and the computer started from it (the exchange reported by its owner). So keep the maker's card untouched and try a [system of your own](computer-under-another-system.md) on a second one. Whether you need a tool, or have to take a part of the robot off first, was not recorded.

How this is known: measured on 2026-12-29 ([storage](../evidence/2026-12-29-computer-and-container/storage.txt),
[memory](../evidence/2026-12-29-computer-and-container/memory.txt), [speed of the card](../evidence/2026-12-29-computer-fan-load-and-restarts/card-read-speed.txt)), the second card on 2026-12-30 ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/second-card-in-the-slot.txt)). That the kernel comes from the built-in storage was measured on 2026-12-30 too ([start from another card](../evidence/2026-12-30-start-from-another-card/README.md)); that the computer cannot start without that storage is inferred.

## Wi-Fi and Bluetooth

Besides its sockets the computer has two ways out without a cable, and one Realtek chip, RTL8822CE, serves both. Wi-Fi joins your network or makes the robot's own. It works in the 2.4 and 5 GHz bands, with
channels up to 80 MHz wide. No program of the maker that uses Bluetooth was found, so that half is free for you. How to connect is on
[network](../software/network.md). The radio works with two antennas: it received and sent two streams at once. So if you work on the card, connect both of its antenna leads again. Under Linux's own driver the radio's power saving held messages back by up to 0.9 seconds; [computer under another system](computer-under-another-system.md#switch-the-power-saving-of-the-radio-off) tells how to switch it off. With that driver the radio can also [do both at once](computer-under-another-system.md#join-a-network-and-offer-one-at-the-same-time), join your network and offer its own; the maker's program does only one of the two.

How this is known: measured on 2026-12-29 ([network hardware](../evidence/2026-12-29-computer-and-container/network-hardware.txt)); the two streams and the delay on 2026-12-30 under [another system than the maker's](../overview/as-examined.md#readings-under-another-system) ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/wifi-link-and-delay.txt)), the two networks at once on 2026-12-31 under that system too ([reading](../evidence/2026-12-31-computer-radio-two-networks/README.md)). That the maker's program does one of the two is from its code. Whether the radio is a plug-in card or soldered to the carrier board has not been seen.

## Power mode

When the robot's programs run unusually slowly, check the power mode. It decides how many processor cores work and how fast. The system offers two: `MAXN` (number 0), without an upper limit, and `5W` (number 1), with fewer and
slower processor cores ([what each switches](../software/operating-system.md#power-mode)). `MAXN` is the standard setting and was set on the examined robot. This command shows the mode and changes nothing. It was run on the examined robot on 2026-12-29:

```sh
nvpmodel -q
```

Look for the line `NV Power Mode: MAXN`, with the number 0 below it. Lines that begin with `NVPM WARN` or `NVPM ERROR` appeared on the examined robot as well. How to change
the mode is in NVIDIA's [power guide](../overview/references.md#nvidia-jetson-nano-power-guide); no change was tried on the robot. In the mode `MAXN` the computer drew up to 0.91 A at 5 V with the maker's programs and up to 1.07 A with
all four cores busy ([readings](computer-supply.md#what-the-computer-draws-from-a-wall-supply)); in the other mode it was not measured. What
is known of the robot's supply and its limits is on [power](power.md#budget).

For a program of your own the graphics processor is the larger reserve. At its highest clock, 921 MHz, it did about 171 billion additions and multiplications of 32-bit numbers a second, and 115 billion at 614 MHz with all four processor cores busy beside it. Full clock on both
needs a strong supply: on a weak one the [over-current alarm](computer-supply.md#when-the-supply-is-too-weak-for-the-computer) went off thousands of times, although no result was wrong. [Lower the clock](computer-supply.md#when-the-supply-is-too-weak-for-the-computer) before you blame your program. This was measured outside the maker's container, which as shipped
[cannot use the graphics processor](../software/container.md#no-graphics-processor-as-shipped).

How this is known: measured ([reading of the power mode](../evidence/2026-12-29-computer-and-container/power-mode.txt), [reading of the current](../evidence/2026-12-29-power-computer-input/maker-system.txt)); the computing speed under another system than the maker's ([test](../evidence/2026-12-29-power-computer-input/another-system.txt)).

## Temperature sensors and cooling

Speed also depends on heat: the system watches the computer's temperature, steers a fan output by it, and slows the processor when it gets too hot. With the maker's programs running,
the temperatures lay between 40 and 50 degrees Celsius on 2026-12-29. That is far from the limits. Software begins to slow the processor cores at 97 degrees, and the hardware does so
at 100.5 degrees. The computer shuts down at 102 and is cut off at 102.5. Each limit of the graphics unit is half a degree higher, so its hardware limits are 101 and 103.
Running long does not change that: after 20 hours of the maker's programs the four sensors of the processor chip read 40 to 46 degrees, and that was right after 20 seconds with all four cores busy. Full load leaves room too, as long as the clocks stay within NVIDIA's limits ([readings under another system](computer-under-another-system.md#temperatures-that-were-seen)).

The system reports five places: `CPU-therm`, `GPU-therm`, `PLL-therm`, `AO-therm` (the processor's always-on part) and `PMIC-Die` (the power management chip). A sixth entry,
`thermal-fan-est`, is an estimate for the fan. Do not rely on `PMIC-Die`, because it read exactly 50 degrees every time. To see them when your robot feels hot, print the names and then the values, in thousandths of a degree. The same
files were read on the examined robot by a script; the lines as they stand here were not run there:

```sh
paste /sys/class/thermal/thermal_zone*/type
paste /sys/class/thermal/thermal_zone*/temp
```

The system sets the fan by itself, from the mean of the processor's and the graphics unit's temperature. It works in four steps, and each step ends at a lower temperature than it
began:

| On at (Celsius) | Off again below | Fan setting, 0 to 255 |
|---|---|---|
| 51 | 36 | 80 |
| 61 | 52 | 120 |
| 71 | 62 | 160 |
| 82 | 72 | 255 |

A robot that has just started therefore has its fan setting at 0 until it reaches 51 degrees. The examined robot fits the table: on 2026-12-28 the setting was still 0 at 50.75 degrees, and
still 80 at 37.75 on the way down. The two upper temperatures were not reached.

A fan is fitted, it obeys its setting, and it has a wire that reports its speed. Another system than the maker's set it to 64, 128 and 255 and counted 1114, 2903 and 5888 turns a minute (two pulses taken as one turn, as is usual). Under full load it turned at about 1000 to 1055 turns a minute. It probably helps (inferred): two packing jobs of about 100 seconds each left the processor at 53 and 54 degrees with the fan at 64, and two more with the fan at 0 left it at 59 and 61. Part of that rise may be heat left from the first two. The jobs without the fan took no longer, so a fan that stands still does not show at once. Nobody has looked at the fan yet. A photograph of 2026-12-27 (not published yet) shows red and yellow wires beside the heat sink, probably its lead (inferred), but no fan can be seen on it.

Do not judge the fan by the speed that the maker's system shows. `rpm_measured` was 0 even while the fan was driven at 80, most likely because that system does not count the fan's signal (inferred). If you build a system of your own, have it count the falling edges on the processor's line `gpio202`.
These lines show the setting, who holds it (1: the system, 0: a program or person) and that useless speed. They only read; the first and the third file were read on the examined robot:

```sh
cat /sys/devices/pwm-fan/target_pwm
cat /sys/devices/pwm-fan/temp_control
cat /sys/devices/pwm-fan/rpm_measured
```

An administrator can take the fan over by writing 0 to `temp_control` and then a value to `target_pwm` (not tried on the robot). Think twice: until 1 is written back or the
computer restarts, nothing speeds the fan up when the computer gets hot.

How this is known: temperatures, load and fan were measured on 2026-12-29, with the computer on a wall supply and the servos without supply ([first reading](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt), [after 20 hours](../evidence/2026-12-29-computer-fan-load-and-restarts/temperatures-after-20-hours.txt), [load](../evidence/2026-12-29-computer-fan-load-and-restarts/load.txt), [fan](../evidence/2026-12-29-computer-fan-load-and-restarts/fan-speed.txt)). The four limits are from NVIDIA's
[power guide](../overview/references.md#nvidia-jetson-nano-power-guide) section "Thermal Specifications". On the examined robot the kernel's own messages name the two hardware
limits, the four fan settings, and the steps at 51 and 61 degrees. The table is from
[NVIDIA's kernel source](../overview/references.md#oe4t-linux-tegra-source), file `tegra210-porg-thermal-fan-est.dtsi`, and the way to take the fan over from its driver `pwm_fan.c`.

## Recovery mode

If the built-in storage is ever damaged, recovery mode is the way back. In this mode another computer can write that storage. You need it only for that, as in a
[rebuild of the system image](../rebuild/computer-system-image.md#write-the-built-in-memory). Leave it alone on a working robot, because writing in this mode replaces what is on the built-in storage.

The mode needs two pins joined while the supply is switched on. On NVIDIA's own carrier board they are pins 3 and 4 of an 8-pin header, `J40`; pins 5 and 6 of it reset the computer. A later
version of that board has a 12-pin header with other places. Where the pins are on this robot's carrier has not been seen, so do not join pins by NVIDIA's drawing. Nothing of this was
tried on the robot.

There are two ways that do not depend on the carrier's pins (neither was tried on the robot):

- **By a command,** as long as the computer still starts: `sudo reboot forced-recovery`. The kernel then leaves a mark for the module's first start-up code, which waits for the PC instead of starting Linux. HAZARD: this ends all of the robot's programs, and the computer stays without a
  system until you switch its supply off and on again. Rest the robot on a support first, and do not try it on a working robot without need.
- **By the module's own contact,** if you make a carrier board: contact 214 of the module's edge, `FORCE_RECOVERY*`, joined to ground while the supply comes on.

On the PC, `lsusb` shows whether it worked: a device `0955:7f21` of NVIDIA appears, which is any Jetson Nano module in this mode. The mode uses the module's USB device port, so the cable must go to the carrier's socket for it, not to one of the four sockets for devices.

The version of the start-up firmware is on [operating system](../software/operating-system.md), with the other versions.

How this is known: NVIDIA's [user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 4, and for the later version a
[photograph in the maker's Jetson Nano lesson](../overview/references.md#maker-jetson-nano-basic-lesson). The command is read in
[NVIDIA's kernel source](../overview/references.md#oe4t-linux-tegra-source), file `drivers/soc/tegra/pmc.c`; the contact is from the [module's data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) table 1, and the USB number from the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide) topic "Quick Start".

## Which carrier board you have

Much of this page would be certain if the carrier board were known, so look at yours when you open the robot. NVIDIA's own carrier shows NVIDIA's logo and the name P3450 on its underside.

Do not trust what the software says about it. The running system calls itself "NVIDIA Jetson Nano Developer Kit" and names the carrier P3449-0000-B00, but these names come with the system
software and do not show who made the board. The module speaks against them. It reports itself as P3448-0002, the version with built-in storage, and yet the robot runs from a memory card besides.
NVIDIA's staff say that a board with both is another maker's. The maker's own pictures do not settle it either, because they show NVIDIA's kit. One place on the robot may still hold the answer: a second small memory answers at address 0x57 of [I2C bus 2](buses-and-registers.md#devices-and-addresses), where NVIDIA's kit most likely keeps the number of its carrier board (inferred). Nobody has read it yet.

This prints the name that the system gives itself; the same file was read on the examined robot:

```sh
cat /proc/device-tree/model
```

Size, height and mounting holes are on [mechanical](mechanical.md). There are no photographs of the examined computer yet.

How this is known: the names were measured ([reading of the board's names](../evidence/2026-12-29-computer-and-container/board-device-tree.txt)), and so was the second memory, under another system than the maker's ([reading of 2026-12-30](../evidence/2026-12-30-computer-identity-memories/identity-memories.txt)). That the carrier is not NVIDIA's is inferred from
[how to recognize NVIDIA's board](../overview/references.md#nvidia-developer-kit-identification-post). The maker's pictures are in the
[maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 29.

## Limits and known problems

The worst limit is the unknown carrier board: no drawing of sockets or pins can be trusted until somebody has looked at it. The two problems below come from the same gap. If you plan
to buy spares, look up NVIDIA's dates for the module in its [list of product lifecycles](../overview/references.md#nvidia-jetson-product-lifecycle).

<!-- BEGIN GENERATED problems page=hardware/computer.md -->
### The manual leaves open which small USB socket the computer has

- **Affects:** USB device socket of the Jetson Nano
- **What you see:** The manual's figure of the Jetson Nano draws a Micro-USB socket, and labels it as the Ethernet port; its text tells you to use the Type-C port of the Jetson board.
- **What to do:** Look at the socket before you buy a cable.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.2.2.1 (figure); [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2 and section 1.4.2.3

### The computer calls its carrier board NVIDIA's, but the card slot speaks against it

- **Affects:** carrier board under the Jetson Nano module
- **What you see:** The system describes the board as NVIDIA's P3449, revision B00. But the module is the kind with built-in memory (P3448-0002), and the robot runs from a memory card, for which NVIDIA's board has no slot of its own.
- **What to do:** Do not rely on NVIDIA's drawings of its carrier board until the board has been looked at.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/board-device-tree.txt](../evidence/2026-12-29-computer-and-container/board-device-tree.txt) compatible; [evidence/2026-12-29-computer-and-container/storage.txt](../evidence/2026-12-29-computer-and-container/storage.txt) mmcblk0 and mmcblk1
<!-- END GENERATED -->

## Reference

These are the complete lists behind the sections above. The chips stand open, because their names are what you search data sheets by; the rest is folded.

### Chips of the module

These are the chips that a programmer or a person with a meter will meet. All of them are bought parts, and none of their printed names has been read: the part numbers come from
the system or from documents. One of them acts by itself: the watchdog of the power management chip [can restart a computer that hangs](../software/operating-system.md#why-the-computer-last-restarted).

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,part_number,function,known_by where=board:computer-module -->
| Designator | Part number | Function | Known by |
|---|---|---|---|
| processor (printed name not read) | Tegra X1 (T210, chip identity 0x21) | Runs all programs of the computer: four Cortex-A57 cores (revision r1p1, at most 1479 MHz) and a graphics processor. | measured |
| working memory (printed names not read) | unknown (photograph it during the teardown) | Working memory of 4 GB, of which the system can use 3963 MiB. (measured) | part maker's document |
| built-in storage (printed name not read) | DG4016 (measured) | Built-in storage (eMMC) of 14.7 GiB. It holds a second set of system partitions; the robot does not run from it. | measured |
| power management chip (printed name not read) | MAX77620 | Makes most of the module's supply voltages. It also holds a clock, a watchdog, eight more signal pins and the temperature sensor that the system lists as PMIC-Die. | measured |
| power monitor (printed name not read) | INA3221 | Measures voltage and current on three supplies of the module: its 5 V input, the graphics processor and the processor cores. (part maker's document) | measured |
| Ethernet controller (printed name not read) | RTL8119I-CG (inferred) | Wired network at 10, 100 or 1000 Mbit/s, network device `eth0`. (part maker's document) | measured |
| identity memory (printed name not read) | unknown (photograph it during the teardown) | Small memory (EEPROM) that holds the module's part number and its network addresses. | inferred |

- **processor (printed name not read):** The system calls the chip tegra210; the name Tegra X1 comes from the PCI numbers of its two built-in ports (10de:0fae and 10de:0faf) in the PCI ID database. The list of buses leaves out those that lead nowhere on this robot.
- **working memory (printed names not read):** The size was read from the system. That the memory is of the LPDDR4 type, 64 bits wide in all, is NVIDIA's statement about the module. The number of chips has not been counted.
- **built-in storage (printed name not read):** Never erase it, although the robot runs from the memory card. The computer starts from this storage. On 2026-12-30 it started with a card that has no start-up partitions and, on its first partition, no kernel. The small partitions here carry the names of NVIDIA's start-up code.
- **power management chip (printed name not read):** The part number is the one the system's driver was set to and found working; the marking has not been read. Its watchdog was running on 2026-12-29 and restarted the computer after another kernel than the maker's had hung.
- **power monitor (printed name not read):** The system's driver is attached to the chip. Only an administrator can read voltage and current from it; a reading without these rights got none, and NVIDIA's `tegrastats` printed none.
- **Ethernet controller (printed name not read):** No network cable was plugged in at the reading, so the speed of 100 Mbit/s that the system lists for it is not a measured link.
- **identity memory (printed name not read):** NVIDIA's own carrier board has a second such memory with the number 3449. The maker's system lists only the module's number, one sign that the carrier is another maker's. But a second small memory answers at 0x57, the place of the carrier's memory on NVIDIA's board; nobody has read it yet. Reasoning: At start-up the system had the module's number 3448-0002-402. NVIDIA describes a small memory on the module that holds it. A memory answered at the address that NVIDIA gives for it, 0x50, but its content was not read.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Chips of the carrier board and the radio

Two more chips are known outside the module, the USB hub on the carrier board and the radio chip. Both are Realtek's.

<details>
<summary>The USB hub chip and the radio chip, with their buses and documents</summary>

The carrier board:

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,made_by,part_number,function,bus,references,known_by where=board:computer-carrier -->
| Designator | Made by | Part number | Function | On bus | Documents | Known by |
|---|---|---|---|---|---|---|
| USB hub (printed name not read) | Realtek | RTS5411 (inferred) | Makes the four USB sockets from one USB port of the module. The system sees it twice, once for USB 2 and once for USB 3. | computer USB 2.0 bus; computer USB 3 bus | [RTS5411 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/usb/realtek%2Crts5411.yaml) ([entry](../overview/references.md#linux-rts5411-binding)) | measured |
<!-- END GENERATED -->

The radio card:

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,made_by,part_number,function,bus,references,known_by where=board:radio-card -->
| Designator | Made by | Part number | Function | On bus | Documents | Known by |
|---|---|---|---|---|---|---|
| radio chip (printed name not read) | Realtek | RTL8822CE | Wi-Fi in the 2.4 GHz and 5 GHz bands, two streams, up to 867 Mbit/s; and Bluetooth. | computer PCI Express, radio; computer USB 2.0 bus | [PCI ID database](https://pci-ids.ucw.cz/v2.2/pci.ids) ([entry](../overview/references.md#pci-id-database)) | measured |

- **radio chip (printed name not read):** One chip on two buses: Wi-Fi is on PCI Express, Bluetooth on USB. The part number is the name that the PCI ID database gives to 10ec:c822.
<!-- END GENERATED -->

</details>

### Makers, buses and documents of the module's chips

"On bus" names the data bus by which a program reaches the chip; the buses are on [buses and registers](buses-and-registers.md#buses).

<details>
<summary>Maker, bus and documents of the module's 7 chips</summary>

<!-- BEGIN GENERATED table file=data/hardware/chips.yaml columns=designator,made_by,bus,references,origin,known_by where=board:computer-module notes=no -->
| Designator | Made by | On bus | Documents | Origin | Known by |
|---|---|---|---|---|---|
| processor (printed name not read) | NVIDIA | computer I2C bus 4; computer I2C bus 6; computer PCI Express, radio; computer PCI Express, Ethernet; computer USB 2.0 bus; computer USB 3 bus | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)); [Tegra X1 white paper](https://images.nvidia.com/content/pdf/tegra/Tegra-X1-whitepaper-v1.0.pdf) ([entry](../overview/references.md#nvidia-tegra-x1-white-paper)) | off the shelf | measured |
| working memory (printed names not read) | unknown (photograph it during the teardown) | does not apply | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)) | off the shelf | part maker's document |
| built-in storage (printed name not read) | unknown (photograph it during the teardown) | computer eMMC bus | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)) | off the shelf | measured |
| power management chip (printed name not read) | Maxim (inferred) | computer I2C bus 4 | [MAX77620 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt) ([entry](../overview/references.md#linux-max77620-binding)) | off the shelf | measured |
| power monitor (printed name not read) | Texas Instruments (part maker's document) | computer I2C bus 6 | [INA3221 data sheet](https://www.ti.com/lit/ds/symlink/ina3221.pdf) ([entry](../overview/references.md#ti-ina3221-data-sheet)); [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)) | off the shelf | measured |
| Ethernet controller (printed name not read) | Realtek | computer PCI Express, Ethernet | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)); [Forum thread on the Jetson Nano's network chip](https://forums.developer.nvidia.com/t/ethernet-phy-for-jetson-nano/121832) ([entry](../overview/references.md#nvidia-jetson-nano-ethernet-chip-thread)); [PCI ID database](https://pci-ids.ucw.cz/v2.2/pci.ids) ([entry](../overview/references.md#pci-id-database)) | off the shelf | measured |
| identity memory (printed name not read) | unknown (photograph it during the teardown) | computer I2C bus 2 | [Jetson identity memory layout](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/jetson_eeprom_layout.html) ([entry](../overview/references.md#nvidia-jetson-eeprom-layout)); [Forum thread on Jetson identity memories](https://forums.developer.nvidia.com/t/need-clarification-about-eeprom-on-jetson-nano/163780) ([entry](../overview/references.md#nvidia-jetson-nano-eeprom-thread)) | off the shelf | inferred |
<!-- END GENERATED -->

</details>

### Pins of the 40-pin header

Every signal pin is a 3.3 V pin. Pins 2 and 4 give 5 V, pins 1 and 17 give 3.3 V, and eight pins are ground. "Name in programs" says which numbering it gives, and direction is as seen from the
carrier board.

<details>
<summary>All 40 pins, with signal, voltage, user and names in programs</summary>

The whole table is inferred: it is the pin list of NVIDIA's own carrier board, and this board has not been measured. A use that is known in another way says so in its cell. The highest allowed
voltage and the current of the pins are not recorded.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,voltage_mv,direction,used_by,software_name,goes_to where=connector:computer-header notes=no -->
| Pin | Signal | Voltage (mV) | Direction | Used by | Name in programs | Goes to |
|---|---|---|---|---|---|---|
| 1 | 3.3 V | 3300 | power-out | not recorded | does not apply | not recorded |
| 2 | 5 V | 5000 | power-out | not recorded | does not apply | not recorded |
| 3 | I2C_2_SDA | 3300 | both | no device answers (measured) | /dev/i2c-1 | not recorded |
| 4 | 5 V | 5000 | power-out | not recorded | does not apply | not recorded |
| 5 | I2C_2_SCL | 3300 | both | no device answers (measured) | /dev/i2c-1 | not recorded |
| 6 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 7 | AUDIO_MCLK | 3300 | in | button KEY2 of the expansion board (Hiwonder's code) | BCM 4 in Jetson.GPIO; gpio216 in the kernel | signal GPIO9 of the module |
| 8 | UART_2_TX | 3300 | out | unknown (measure it during the teardown) | /dev/ttyTHS1 | not recorded |
| 9 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 10 | UART_2_RX | 3300 | in | data from the lidar (inferred) | /dev/ttyTHS1, /dev/lidar | not recorded |
| 11 | UART_2_RTS | 3300 | both | no program seen (measured) | BCM 17 in Jetson.GPIO; gpio50 in the kernel | signal UART1_RTS of the module |
| 12 | I2S_4_SCLK | 3300 | both | no program seen (measured) | BCM 18 in Jetson.GPIO; gpio79 in the kernel | signal I2S0_SCLK of the module |
| 13 | SPI_2_SCK | 3300 | both | no program seen (measured) | BCM 27 in Jetson.GPIO; gpio14 in the kernel | signal SPI1_SCK of the module |
| 14 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 15 | LCD_TE | 3300 | both | the kernel, to see whether a card is in the memory card slot; not free (inferred) | BCM 22 in Jetson.GPIO; gpio194 in the kernel | signal GPIO12 of the module |
| 16 | SPI_2_CS1 | 3300 | both | no program seen (measured) | BCM 23 in Jetson.GPIO; gpio232 in the kernel | signal SPI1_CS1 of the module |
| 17 | 3.3 V | 3300 | power-out | not recorded | does not apply | not recorded |
| 18 | SPI_2_CS0 | 3300 | out | light LED1 of the expansion board (Hiwonder's code) | BCM 24 in Jetson.GPIO; gpio15 in the kernel | signal SPI1_CS0 of the module |
| 19 | SPI_1_MOSI | 3300 | both | no program seen (measured) | BCM 10 in Jetson.GPIO; gpio16 in the kernel | signal SPI0_MOSI of the module |
| 20 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 21 | SPI_1_MISO | 3300 | both | no program seen (measured) | BCM 9 in Jetson.GPIO; gpio17 in the kernel | signal SPI0_MISO of the module |
| 22 | SPI_2_MISO | 3300 | in | button KEY1 of the expansion board (Hiwonder's code) | BCM 25 in Jetson.GPIO; gpio13 in the kernel | signal SPI1_MISO of the module |
| 23 | SPI_1_SCK | 3300 | both | no program seen (measured) | BCM 11 in Jetson.GPIO; gpio18 in the kernel | signal SPI0_SCK of the module |
| 24 | SPI_1_CS0 | 3300 | both | no program seen (measured) | BCM 8 in Jetson.GPIO; gpio19 in the kernel | signal SPI0_CS0 of the module |
| 25 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 26 | SPI_1_CS1 | 3300 | both | no program seen (measured) | BCM 7 in Jetson.GPIO; gpio20 in the kernel | signal SPI0_CS1 of the module |
| 27 | I2C_1_SDA | 3300 | both | no device answers (measured) | /dev/i2c-0 | not recorded |
| 28 | I2C_1_SCL | 3300 | both | no device answers (measured) | /dev/i2c-0 | not recorded |
| 29 | CAM_AF_EN | 3300 | both | no program seen (measured) | BCM 5 in Jetson.GPIO; gpio149 in the kernel | signal GPIO01 of the module |
| 30 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 31 | GPIO_PZ0 | 3300 | both | no program seen (measured) | BCM 6 in Jetson.GPIO; gpio200 in the kernel | signal GPIO11 of the module |
| 32 | LCD_BL_PWM | 3300 | both | no program seen (measured) | BCM 12 in Jetson.GPIO; gpio168 in the kernel | signal GPIO07 of the module |
| 33 | GPIO_PE6 | 3300 | both | no program seen (measured) | BCM 13 in Jetson.GPIO; gpio38 in the kernel | signal GPIO13 of the module |
| 34 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 35 | I2S_4_LRCK | 3300 | both | no program seen (measured) | BCM 19 in Jetson.GPIO; gpio76 in the kernel | signal I2S0_FS of the module |
| 36 | UART_2_CTS | 3300 | both | no program seen (measured) | BCM 16 in Jetson.GPIO; gpio51 in the kernel | signal UART1_CTS of the module |
| 37 | SPI_2_MOSI | 3300 | both | no program seen (measured) | BCM 26 in Jetson.GPIO; gpio12 in the kernel | signal SPI1_MOSI of the module |
| 38 | I2S_4_SDIN | 3300 | both | no program seen (measured) | BCM 20 in Jetson.GPIO; gpio77 in the kernel | signal I2S0_DIN of the module |
| 39 | ground | not recorded | ground | not recorded | does not apply | not recorded |
| 40 | I2S_4_SDOUT | 3300 | both | no program seen (measured) | BCM 21 in Jetson.GPIO; gpio78 in the kernel | signal I2S0_DOUT of the module |
<!-- END GENERATED -->

</details>

### Contacts of the supply socket

Only the two contacts themselves are known, from the maker's manual. What each carries must be measured on the board.

<details>
<summary>The two contacts of the round supply socket, and what is still to be measured</summary>

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=pin,signal,direction,voltage_mv,max_voltage_mv,known_by where=connector:computer-supply-input -->
| Pin | Signal | Direction | Voltage (mV) | Highest allowed (mV) | Known by |
|---|---|---|---|---|---|
| center contact | unknown (measure it during the teardown) | unknown (measure it during the teardown) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | Hiwonder's document |
| outer contact | unknown (measure it during the teardown) | unknown (measure it during the teardown) | unknown (measure it during the teardown) | unknown (photograph it during the teardown) | Hiwonder's document |

- **center contact:** On NVIDIA's own board the center contact is positive; do not assume it here. The module itself takes 4.75 V to 5.25 V.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Plugs and labels of the sockets

"Pin table" is the name under which the pins of a socket are recorded: `computer-header` is the table of the header, `computer-supply-input` that of the supply socket.

<details>
<summary>Number of pins, socket family, printed label and side of each of the 13 sockets</summary>

Few cells are filled, because the board has not been photographed. Contact spacing, latch and the number in a picture are recorded for none of the sockets. Pin 1 of the header and the plug size
of the supply socket are not known.

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,pin_count,pin_table,family,printed_label,side,origin where=board:computer-carrier notes=no -->
| Designator | Pins | Pin table | Family | Printed label | Side | Origin |
|---|---|---|---|---|---|---|
| 40-pin header | 40 | computer-header | not recorded | unknown (photograph it during the teardown) | not recorded | unknown |
| round supply socket (barrel jack) | 2 | computer-supply-input | not recorded | unknown (photograph it during the teardown) | not recorded | unknown |
| USB socket, upper left | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| USB socket, upper right | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| USB socket, lower left | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| USB socket, lower right | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| HDMI and DisplayPort sockets | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| Ethernet socket | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
| small USB socket | not recorded | does not apply | unknown (photograph it during the teardown) | not recorded | not recorded | unknown |
| memory card slot | not recorded | does not apply | slot for a microSD card (inferred) | not recorded | top (seen) | unknown |
| socket of the computer module | 260 | does not apply | SO-DIMM edge socket with 260 contacts | not recorded | not recorded | unknown |
| slot of the radio card | not recorded | does not apply | unknown (photograph it during the teardown) | not recorded | not recorded | unknown |
| camera ribbon sockets (2) | not recorded | does not apply | not recorded | not recorded | not recorded | unknown |
<!-- END GENERATED -->

</details>

### Contacts of the module

All supplies and signals pass between module and carrier board through 260 edge contacts. You need the ones listed here if you repair a carrier board or put the module on another one; the
[data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) has them all.

<details>
<summary>Supply, reset, recovery, fan and debug contacts of the module</summary>

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,plugged_in,family,pin_count,pin_table,known_by where=board:computer-module notes=no -->
| Designator | Purpose | What plugs in | Family | Pins | Pin table | Known by |
|---|---|---|---|---|---|---|
| edge contacts of the module | All supplies and signals between the module and its carrier board. | the carrier board | SO-DIMM, 260 contacts | 260 | computer-module-edge | part maker's document |
<!-- END GENERATED -->

The contacts, all from NVIDIA's data sheet:

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,direction,voltage_mv,goes_to where=board:computer-module -->
| Connector | Pin | Signal | Direction | Voltage (mV) | Goes to |
|---|---|---|---|---|---|
| computer-module-edge | 208 | GPIO08, fan speed input | in | 1800 | processor line Z.2, gpio202 in the kernel (inferred) |
| computer-module-edge | 214 | FORCE_RECOVERY* | in | 1800 | strap that puts the module into recovery mode |
| computer-module-edge | 230 | GPIO14, fan control output | out | 1800 | not recorded |
| computer-module-edge | 235 | PMIC_BBAT, supply of the clock while the module is off | both | not recorded | power management chip |
| computer-module-edge | 236 | UART2_TXD, debug console output | out | 1800 | not recorded |
| computer-module-edge | 238 | UART2_RXD, debug console input | in | 1800 | not recorded |
| computer-module-edge | 239 | SYS_RESET* | both | 1800 | not recorded |
| computer-module-edge | 251 to 260 | VDD_IN, the module's only supply | power-in | 5000 | not recorded |

- **computer-module-edge:** Only some of the 260 contacts are listed here: the supply, reset, recovery, fan and debug contacts. The data sheet has them all.
- **computer-module-edge:** NVIDIA allows 4.75 V to 5.25 V in use; 5.5 V is the limit beyond which damage may follow. The module may draw up to 5 A.
<!-- END GENERATED -->

</details>

### Documents for the parts

These are the data sheets and guides for the parts of "At a glance". For the carrier board and the fan they describe NVIDIA's parts or a similar product, not the parts in the robot.

<details>
<summary>Documents of the module, the carrier board, the radio and the fan</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,references where=page:hardware/computer.md notes=no -->
| Name | Role | Documents |
|---|---|---|
| Computer module | Runs the operating system, the container and all ROS 2 programs. | [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-module-data-sheet)); [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([entry](../overview/references.md#nvidia-jetson-product-lifecycle)) |
| Carrier board under the computer module | Gives the module its ports, storage card slot and 40-pin header. | [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) ([entry](../overview/references.md#nvidia-developer-kit-identification-post)); [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([entry](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)); [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) ([entry](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation)) |
| Wi-Fi and Bluetooth radio of the computer | Connects the computer to a Wi-Fi network, or makes the robot's own; the Bluetooth half is not known to be used by the maker's programs. | does not apply |
| Cooling fan of the computer | Cools the computer module; the kernel sets its speed by the temperature. | [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([entry](../overview/references.md#nvidia-jetson-nano-power-guide)); [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([entry](../overview/references.md#oe4t-linux-tegra-source)); [NVIDIA forum: fan control](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363) ([entry](../overview/references.md#nvidia-jetson-nano-fan-thread)) |
<!-- END GENERATED -->

</details>

**Next:** [expansion board](expansion-board.md), the board on this header, above all if you want to add a part, or [software stack](../software/software-stack.md), for what runs on this computer.

## Open questions

Most gaps have one cause: nobody has opened the examined robot and looked at the carrier board. Until then treat the place of every pin and socket here as a good guess, and check it on your own board. What
was read from the running system does not depend on it.

<details>
<summary>Values still unknown in the tables above</summary>

About the carrier board:

<!-- BEGIN GENERATED unknowns files=data/hardware/chips.yaml,data/hardware/connectors.yaml,data/hardware/pins.yaml,data/hardware/controls-and-lights.yaml where=board:computer-carrier -->
**Photograph it during the teardown** (10)

- `data/hardware/chips.yaml` computer-carrier-usb-hub, marking as read
- `data/hardware/chips.yaml` computer-carrier-usb-hub, package
- `data/hardware/connectors.yaml` computer-carrier-header, computer-carrier-supply, printed label
- `data/hardware/connectors.yaml` computer-carrier-header, pin 1 mark
- `data/hardware/connectors.yaml` computer-carrier-supply, plugged in: by the manual, the cable from the control board's 5 V output
- `data/hardware/connectors.yaml` computer-carrier-usb-device, family: the manual draws a Micro-USB socket and writes of a Type-C port
- `data/hardware/connectors.yaml` computer-carrier-radio-slot, family
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, max voltage mv: the carrier board's maker and documents

**Measure it during the teardown** (8)

- `data/hardware/connectors.yaml` computer-carrier-supply, mates with: inner and outer diameter of the plug
- `data/hardware/pins.yaml` computer-header-08, used by: the lidar only sends, so it needs no data from here
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, signal: whether this contact is 5 V or ground
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, direction
- `data/hardware/pins.yaml` computer-supply-input-center, computer-supply-input-outer, voltage mv
<!-- END GENERATED -->

About the module:

<!-- BEGIN GENERATED unknowns files=data/hardware/chips.yaml,data/hardware/connectors.yaml,data/hardware/pins.yaml,data/hardware/controls-and-lights.yaml where=board:computer-module -->
**Photograph it during the teardown** (19)

- `data/hardware/chips.yaml` computer-module-processor, computer-module-memory, computer-module-emmc, computer-module-power-management, computer-module-power-monitor, computer-module-ethernet, computer-module-identity-memory, marking as read
- `data/hardware/chips.yaml` computer-module-processor, computer-module-memory, computer-module-emmc, computer-module-power-management, computer-module-power-monitor, computer-module-ethernet, computer-module-identity-memory, package
- `data/hardware/chips.yaml` computer-module-memory, computer-module-identity-memory, part number
- `data/hardware/chips.yaml` computer-module-memory, computer-module-identity-memory, made by
- `data/hardware/chips.yaml` computer-module-emmc, made by: the chip reports the manufacturer number 0x45
<!-- END GENERATED -->

About the radio card:

<!-- BEGIN GENERATED unknowns files=data/hardware/chips.yaml,data/hardware/connectors.yaml,data/hardware/pins.yaml,data/hardware/controls-and-lights.yaml where=board:radio-card -->
**Photograph it during the teardown** (2)

- `data/hardware/chips.yaml` radio-card-wifi-bluetooth, marking as read
- `data/hardware/chips.yaml` radio-card-wifi-bluetooth, package
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **At a glance:** add rows for the storage card, the radio card, and any fan, heat sink, antenna, USB hub or adapter.
- TODO(teardown-photo): **Which carrier board you have:** enter the module's name and part number from its label, with the serial number covered.
- TODO(teardown-photo): **Which carrier board you have:** enter the carrier board's printed name, manufacturer, revision and date, and say whether the module's manufacturer makes it too.
- TODO(teardown-photo): **Which carrier board you have:** the computer in the robot with every cable plugged in.
- TODO(teardown-photo): **Which carrier board you have:** top and bottom of the carrier board, clean and annotated, as `images/computer/computer-top-full-01.jpg` and `images/computer/computer-bottom-full-01.jpg`, with alt text.
- TODO(teardown-photo): **Which carrier board you have:** the labels of the module, the radio card and the storage card, with serial numbers and network addresses covered.
- TODO(teardown-photo): **Chips of the carrier board and the radio:** enter the carrier board's chips for USB, network and supply, with their markings as read.
- TODO(teardown-photo): **Connectors:** enter every port and header of the carrier board, with what is plugged into it on the examined robot.
- TODO(part-document): **The 40-pin header:** find how much current the 3.3 V and 5 V pins may give to added parts. NVIDIA's carrier board specification, which could not be opened, may say it for its own board.
- TODO(teardown-photo): **Supply input:** photograph the round supply socket with the cable from the control board in it, and enter the plug's size and polarity; look for a jumper beside it that chooses between this socket and the small USB socket.
- TODO(teardown-photo): **Wi-Fi and Bluetooth:** enter the radio card's label, its slot and its antenna sockets, with the network addresses covered.
- TODO(robot-on): **USB devices:** enter how the USB devices change when each optional part of the kit is plugged in.
- TODO(teardown-photo): **Storage and working memory:** enter the brand, size and speed class of the storage card, where its slot is, and whether the card comes out without a tool and without taking a part off.
- TODO(robot-on): **Storage and working memory:** under the maker's system, measure the read speed of the memory card, the speed of writing a file to it, and the read speed of the built-in storage.
- TODO(teardown-photo): **Temperature sensors and cooling:** photograph the fan at the heat sink, and enter its label, its connector and its number of wires.
- TODO(robot-on): **Temperature sensors and cooling:** enter the temperatures at rest, with the maker's programs stopped, and the temperature of the room with every reading.
- TODO(robot-on): **Temperature sensors and cooling:** read `trip_point_*_temp` and `trip_point_*_hyst` in `/sys/class/thermal/thermal_zone5/`, and `/sys/devices/pwm-fan/temp_control`. It settles whether the two upper steps and the switch-off temperatures of the fan are NVIDIA's too, and whether the system steers it.
- TODO(robot-on): **Temperature sensors and cooling:** if the owner agrees: as administrator write 0 to `temp_control` and 255 to `target_pwm`, listen, then write 1 back to `temp_control`. It settles whether the maker's system can be made to hold the fan at a speed; that the fan itself obeys is known.
- TODO(teardown-photo): **Recovery mode:** show the pins or button for recovery mode on the examined carrier board, and say whether they can be reached in the assembled robot.
- TODO(teardown-photo): **Which carrier board you have:** enter every button, jumper and light on the carrier board, with its printed name and each jumper's position as found.
- TODO(robot-on): **Which carrier board you have:** enter the color and meaning of each light.
- TODO(robot-on): **Which carrier board you have:** read the memories at 0x50 and 0x57 of I2C bus 2, only reading. Say whether their contents differ and which board number the second one names, and leave out serial numbers and network addresses.
- TODO(part-document): **Limits and known problems:** enter the newest system release that the module's manufacturer offers for it. What ran on it without the manufacturer is on [operating system](../software/operating-system.md#a-newer-system-on-this-computer).
- TODO(ask-maker): **Limits and known problems:** ask how the hardware differs in the kits sold with other computers.
- TODO(ask-maker): ask who makes the carrier board and whether its schematic is public.
- TODO(teardown-photo): **Which carrier board you have:** find the carrier board's manual and schematic once its maker is known. One [example of such a board](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation) from another company takes the same module and has a card slot of its own; nothing shows that it is this one.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>27 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/sdk/sdk/button.py KEY2_PIN
  - src/driver/sdk/sdk/led.py LED_PIN
  - src/driver/sdk/sdk/button.py KEY1_PIN
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 2
  - sheet 1, UART socket (diode D3)
  - sheet 2, voltage sensing (R26, R27) and servo sockets (both on net VIN)
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>9 places cited</summary>

  - section 1.2.2.4
  - page 29
  - section 1.1.2
  - section 1.2.1.1
  - section 1.2.2.1, figure of the Jetson Nano
  - section 1.2.1.2
  - section 1.3.2.2
  - section 1.2.2.1 (figure)
  - section 1.3.2.2 and section 1.4.2.3

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x0800AED6
- [Hiwonder's Jetson Nano lesson](https://github.com/Hiwonder-docs/Jetson-Nano-Development-Board/blob/main/source/docs/1_Jetson_Nano_Basic_Lesson.md) ([details](../overview/references.md#maker-jetson-nano-basic-lesson))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet))

  <details>
  <summary>10 places cited</summary>

  - table 28
  - pages 34 and 35
  - table 1
  - section 3.0
  - page 10
  - section 4.7.4
  - table 25
  - tables 1 and 28
  - table 26
  - tables 1, 27 and 28

  </details>

- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide))
  - page 3
  - page 4
- [How to recognize NVIDIA's carrier board](https://forums.developer.nvidia.com/t/guidance-to-tell-if-you-are-using-a-nv-developer-kit/316012) ([details](../overview/references.md#nvidia-developer-kit-identification-post)): section "Background story"
- [Forum thread on Jetson identity memories](https://forums.developer.nvidia.com/t/need-clarification-about-eeprom-on-jetson-nano/163780) ([details](../overview/references.md#nvidia-jetson-nano-eeprom-thread))
- [Jetson product lifecycle](https://developer.nvidia.com/embedded/lifecycle) ([details](../overview/references.md#nvidia-jetson-product-lifecycle))
- [Tegra X1 white paper](https://images.nvidia.com/content/pdf/tegra/Tegra-X1-whitepaper-v1.0.pdf) ([details](../overview/references.md#nvidia-tegra-x1-white-paper))
- [INA3221 data sheet](https://www.ti.com/lit/ds/symlink/ina3221.pdf) ([details](../overview/references.md#ti-ina3221-data-sheet)): page 1
- [MAX77620 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/mfd/max77620.txt) ([details](../overview/references.md#linux-max77620-binding)): line 1
- [RTS5411 kernel description](https://www.kernel.org/doc/Documentation/devicetree/bindings/usb/realtek%2Crts5411.yaml) ([details](../overview/references.md#linux-rts5411-binding)): section compatible
- [PCI ID database](https://pci-ids.ucw.cz/v2.2/pci.ids) ([details](../overview/references.md#pci-id-database))
- [Forum thread on the Jetson Nano's network chip](https://forums.developer.nvidia.com/t/ethernet-phy-for-jetson-nano/121832) ([details](../overview/references.md#nvidia-jetson-nano-ethernet-chip-thread))
- [Jetson Nano header pinout](https://jetsonhacks.com/nvidia-jetson-nano-j41-header-pinout/) ([details](../overview/references.md#jetsonhacks-jetson-nano-header-pinout))
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source)): lib/python/Jetson/GPIO/gpio_pin_data.py JETSON_NANO_PIN_DEFS
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([details](../overview/references.md#oe4t-linux-tegra-source))
- [NVIDIA forum: fan control](https://forums.developer.nvidia.com/t/jeston-nano-devtree-for-fan-temp-control/144363) ([details](../overview/references.md#nvidia-jetson-nano-fan-thread))
- [NVIDIA forum: header pin current](https://forums.developer.nvidia.com/t/regarding-jetson-nano-gpio-drive-strength-level-translator/157701) ([details](../overview/references.md#nvidia-jetson-header-drive-strength-thread))
- [NVIDIA forum: serial pin voltage](https://forums.developer.nvidia.com/t/is-uart1-rxd-pin-10-5v-tolerant/187796) ([details](../overview/references.md#nvidia-jetson-uart-level-thread))
- [Waveshare's Jetson Nano kit](https://www.waveshare.com/wiki/JETSON-NANO-DEV-KIT) ([details](../overview/references.md#waveshare-jetson-nano-dev-kit-documentation))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](../overview/references.md#nvidia-jetson-linux-developer-guide)): topic "Quick Start"
- [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-power-guide))
  - section "Thermal Specifications"
  - section "Power Monitor Information"
- [Jetson identity memory layout](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/jetson_eeprom_layout.html) ([details](../overview/references.md#nvidia-jetson-eeprom-layout)): section "Jetson Module EEPROM Layout"
- [Jetson header set-up guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/hw_setup_jetson_io.html) ([details](../overview/references.md#nvidia-jetson-expansion-header-guide))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
