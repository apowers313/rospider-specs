<!--
title: Buses and registers
description: "Every address on every data bus, and the registers in use -- drawing, how a reading crosses the buses, commands to list them, device names, speeds, link settings, base addresses, and what the robot's own software sets."
part: hardware
status: draft
order: 10
group: Boards and buses
-->
# Buses and registers

The robot's data buses carry every reading and every command from chip to chip, so every program that senses or moves something
depends on them. A bus is a set of wires that devices share, and each device answers to its own address on it. The computer runs
the buses that lead to the camera, the lidar, the radio and the storage. The [control board](control-board.md) runs those that
lead to the servos, the motion sensor and the display. It also sets up the motion sensor, by writing numbered settings inside that
chip, its registers. One USB cable joins the two sides. Remember one consequence: no program on the computer can address a servo,
the motion sensor or the display itself. It has to ask the control board over that cable.

This page rests on readings of the examined robot for the computer's side. The control board's side comes from the maker's
schematic and from the firmware file that the maker publishes; the examined board probably runs another version (inferred;
[comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)). No signal was measured with an
oscilloscope, and no register was read back.

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

The drawing shows the two sides and the one cable between them: everything below the USB serial chip is out of the computer's
direct reach. A thick border marks the maker's own boards. The radio and the storage are left out. The supplies are on
[power](power.md#power-tree) and the cables on [wiring](wiring.md).

```mermaid
flowchart TB
  computer[Computer] -- "I2C buses 0 and 1" --- free[Header pins, no device found]
  computer -- "serial port ttyTHS1" --- expansion[Expansion board] --- lidar[Lidar]
  computer -- "USB" --- hub[USB hub]
  hub -- "USB" --- camera[Depth camera]
  hub -- "USB cable" --- serial
  subgraph board [Control board]
    serial[USB serial chip] -- "USART1" --- mcu[Microcontroller]
    mcu -- "second I2C" --- p01[Header P01, not used by the firmware]
    mcu -- "I2C on PB10, PB11" --- imu[Motion sensor 0x6A]
  end
  mcu -- "the same I2C" ---- display[Display 0x3C]
  mcu -- "servo bus on USART6" ---- servos[24 servos]
  mcu -- "USB host" ---- receiver[Gamepad receiver]
  classDef custom stroke-width:4px
  class board,expansion custom
```

## How a reading crosses the buses

Follow one reading of the motion sensor, the chip that measures how the body turns and accelerates. It sits on the control board and
answers at address 0x6A on an I2C bus, a pair of wires with one clock and one data line. The board's microcontroller is a small
processor that runs the maker's program, the firmware. It fetches the reading over these two wires and puts the numbers into a packet.
Then it sends the packet through its serial unit USART1 to the USB serial chip beside it.

That chip is a USB device of the computer. The packet crosses the USB cable and the computer's USB hub, and the computer's system
hands it out at the serial port `/dev/ttyACM0`, which also has the fixed name `/dev/rrc`. The robot's programs run in the
[container](../software/container.md), and it sees the same port. There the board driver (`/ros_robot_controller`) reads the packet
and publishes the reading on the [topic](../api/ros2-basics.md) `/ros_robot_controller/imu_raw`, a named stream that any program can read.

A command to a servo takes the same way in the other direction. The microcontroller then passes it on through another unit, USART6,
to the one wire that all servos share.

This has three consequences:

- **The computer's own tools see only half of the robot.** `lsusb`, which lists USB devices, shows the USB serial chip and nothing behind it.
- **All traffic with the control board shares one port.** Only one program may read it, because two readers take bytes from each other.
- **An address means something only together with its bus.** 0x3C is the display on the control board and a power management chip inside the
  computer. The two never meet, because they are on different buses.

How this is known: the computer's side and the port names measured on 2026-12-29; the control board's side from the
[maker's schematic](../overview/references.md#maker-schematic) and the
[published firmware file](../overview/references.md#maker-control-board-firmware); the port inside the container inferred from the container's
settings, which hand it the computer's whole `/dev` folder.

## List the buses of your own robot

To see how far your robot matches this page, start with the half that the computer reaches. The robot only has to be switched on.
[Log in to the computer](../software/network.md#connect-to-the-robot) and type these commands there, not in the container. They only
read, so there is nothing to undo. The examined robot gave these lists on 2026-12-29:

```sh
lsusb                       # devices on USB
i2cdetect -l                # I2C buses, by number
ls -l /dev/rrc /dev/lidar   # names of the control board and the lidar
```

`lsusb` should show 1a86:55d4, the control board, and 3251:1930, the [depth camera](depth-camera.md). `i2cdetect -l` should name ten
buses. `/dev/rrc` should point to a port ttyACM, and `/dev/lidar` to ttyTHS1. The name `/dev/lidar` proves nothing about the lidar,
because it is there [without one too](../software/configuration.md#stable-device-names).

**The motion sensor, the display and the servos do not appear.** That is no fault: they hang on buses of the control board, and a
program reaches them only through the board's [serial protocol](../api/control-board-serial-protocol.md). Checks that do work for the
sensor, the display and the lidar are in the [table of devices](#devices-and-addresses).

## Buses that the computer runs

The commands above list many buses, but only two links of the computer carry the parts that sense and move: one USB bus and one serial
port. The Wi-Fi radio, the wired network and the storage have buses of their own. The system's kernel drives those by
itself, so they stand only in the [reference tables](#buses).

### USB: the camera and the control board

The USB 2.0 bus carries the two devices without which the robot neither sees in depth nor moves. The computer's hub gives port 1 to the depth camera and port 3
to the control board; the Bluetooth half of the radio is on the same bus. The bus runs at 480 Mbit/s, but a device may run
slower: the control board and the Bluetooth radio run at 12 Mbit/s. The USB 3 bus is there as well, and no part of the robot uses it.

The camera is not a standard USB camera, so there is no `/dev/video` device. A program gets its pictures from the
[camera's driver](depth-camera.md) instead.

How this is known: measured on 2026-12-29.

### Serial ports: the lidar and the control board

The lidar does not use USB: it sends to a serial port of the computer itself. A serial port is the simplest kind of bus here. It
joins exactly two devices, so it has no addresses, but both ends must be set to the same speed. The control board, and the voice device
of some kits, reach the computer over USB, but each brings a USB chip that appears as a serial port.

The table gives what a program needs to open each port. Use the names `/dev/rrc` and `/dev/lidar` in your programs, on the computer
and in the container alike, because the [number behind /dev/rrc can change](../software/configuration.md#stable-device-names).

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,speed_bps,settings,host_device,opened_by where=kind:uart notes=no -->
| Bus | Speed (bit/s) | Settings | Device on the computer | Opened by |
|---|---|---|---|---|
| lidar serial link | 230400 (measured) | 8 data bits, no parity, 1 stop bit, no flow control; the lidar only sends (part maker's document) | /dev/lidar, a link to /dev/ttyTHS1 | the lidar driver (ROS 2 node `/LD19`) in the container (Hiwonder's code) |
| control board serial link | 1000000 (Hiwonder's code) | 8 data bits, no parity, 1 stop bit, both directions; RTS and DTR off (Hiwonder's code) | /dev/rrc, a link to /dev/ttyACM0 | the node `/ros_robot_controller` in the container, and the maker's button program on the computer (measured) |
| computer serial console | 115200 (measured) | 8 data bits, no parity | /dev/ttyS0 | the system's own console (measured) |
| computer serial port ttyTHS2 | does not apply | not recorded | /dev/ttyTHS2 | unknown (read it from the robot while it is switched on) |
| voice device serial link | 115200 | 8 data bits, no parity, 1 stop bit; the maker's programs open it with RTS and DTR off | /dev/ring_mic, a second name of a port /dev/ttyUSB... (inferred) | wonder_echo_pro_node.py or awake_node.py, only with a voice device plugged in |
<!-- END GENERATED -->

The second row matters most. After a normal start two programs hold the control board's port open: the board driver, which reads and writes,
and the maker's button program on the computer, which only writes, to sound the buzzer. Two programs can thus hold the port at once, so
do not expect a warning when yours is one too many. Before you open it yourself, follow the steps under
[link settings](../api/control-board-serial-protocol.md#link-settings): support the body and the arm, then stop the robot's programs.
The bytes themselves are on [control board serial protocol](../api/control-board-serial-protocol.md) and
[lidar serial protocol](../api/lidar-serial-protocol.md).

How this is known: port names measured; speeds from the maker's code, but the console's speed measured; what the button program
does with the port from reading its code; the voice device from the maker's documents and code only, because none was connected.

### I2C: ten buses, and nothing of the robot on them

After USB and the serial ports, the I2C buses are quickly told, because none of the robot's sensors or servos is on them. Most serve the
computer itself, and two are free for parts of your own. A program opens one by the name `/dev/i2c-` and the number of the bus. By use they are:

- **Buses 0 and 1** lead to the computer's 40-pin header, where the expansion board sits. A search of every address on both found no device, so they are free.
- **Buses 2, 4 and 6** are the computer module's own: its identity memory, the chip that makes its supply voltages, and its power monitor.
- **Buses 3 and 101** belong to the outputs for a monitor.
- **Buses 7 and 8** are two branches of bus 6 and lead to the ribbon sockets for a camera. The robot's camera is on USB, and nothing answered here.
- **Bus 5** has no driver attached to any device, and it was not searched.

Do not write to bus 4, because the chip on it sets the module's supply voltages.

These numbers belong to the maker's system; another kernel counts the buses differently. Go by the base address then, which the [folded table of ports](#buses) gives. The power monitor, for example, is on the controller at 0x546C0000, [whatever the number](computer-under-another-system.md#find-a-bus-by-its-address-not-by-its-number).

How this is known: measured on 2026-12-29 ([reading](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt)); the power monitor's controller on 2026-12-30 under [another system than the maker's](../overview/as-examined.md#readings-under-another-system) ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/power-monitor-bus.txt)); the header pins and the identity
memory from documents about NVIDIA's own boards.

### SPI: present but not usable as set up

The last kind of bus on the computer is SPI, which picks a device by a select line instead of an address. The maker's system offers two such
units, but no program can use them as the robot is set up, because there is no `/dev/spidev` device. To use one, you would have to load
the kernel module `spidev` and set the [header pins](computer.md#the-40-pin-header) to SPI (not tried on the robot). Two pins of one
port, 18 and 22, already serve the light and a button of the expansion board, so that port is not free.

The processor has one more unit of this kind, QSPI, at 0x70410000. NVIDIA's developer kit keeps its start-up code in a flash chip there. On the examined robot no such chip was found, so do not plan to store anything in it. What another system
prints when it looks for the chip is on [computer under another system](computer-under-another-system.md#switch-off-the-search-for-a-start-up-chip).

How this is known: measured on 2026-12-29; the use of the two pins from the maker's code; the search on the QSPI unit under another system than the maker's ([reading](../evidence/2026-12-29-computer-qspi-controller/README.md)).

## Buses that the control board runs

Behind the USB cable the microcontroller runs buses of its own: one to the servos, one to the motion sensor and the display, and one to
the gamepad's receiver. You cannot open them from the computer, but the pace of the servo bus shows in every movement.

### Servo bus: one wire for all servos

The servo bus is the one that moves the robot. All 24 servos hang on its single data wire, so only one side may send at a time, and the
commands go out one after another. The bus runs at 115200 bits a second. A command that moves one servo has 10 bytes of 10 bits and
therefore takes 0.87 ms.

The firmware sends one such command for each servo. On the examined board each took 1.00 ms, a little more than the bytes need. Moving all 24 therefore keeps the bus busy for about 24 ms, at most
about 41 such moves fit in a second, and the last servo starts about 23 ms after the first (inferred). So if you command all joints at once, do not expect them to start together. The IDs are on [servos](servos.md), the
commands on [servo bus protocol](../api/servo-bus-protocol.md), and the circuit on [control board](control-board.md#servo-bus-circuit).

How this is known: speed and order of the commands from the maker's firmware file; the 0.87 ms worked out from the speed. The 1.00 ms was [measured](../evidence/2026-12-30-control-board-timing/times.txt) on 2026-12-30 at the computer, not on the wire: a question behind a move of 24 servos was answered 24.1 ms later than one without a move. 41 moves a second were not tried.

### The I2C bus that motion sensor and display share

While the servos have a wire of their own, the motion sensor shares its two with the display. PB10 of the microcontroller is the clock
and PB11 the data, each pulled up to 3.3 V by 1 kiloohm. The two devices do not clash, because their addresses differ. The sensor
answers at 0x6A, because its address pin is tied to 3.3 V. The display answers at 0x3C. The firmware file writes the display's address
as 0x78, which is the same address with the direction bit behind it.

The same wires reach the header `P02`, into which the display plugs (inferred). A device that you add there must use another address, and nothing in the maker's
firmware would speak to it. The second header, `P01`, has a bus to itself that the firmware leaves alone.

The firmware makes the signals by [switching the two pins itself](control-board-microcontroller.md#microcontroller-pins-in-use). It leaves the chip's own I2C units
unused, so with a debugger you would find nothing about this bus in their registers. The bus speed, and how sensor and display take turns, are on
[control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md#the-wires-shared-by-sensor-and-display).

How this is known: wires, resistors and the address pin from the [maker's schematic](../overview/references.md#maker-schematic) sheet 2; the two
addresses from the firmware file, at 0x0800EBBA (sensor) and 0x08007F10 (display). The display itself has not been examined.

### USB socket for the gamepad

The last bus of the control board is a USB port of its own. The board is a USB host here, which means that a USB device can be plugged
into it. Its socket `USB-1` takes the receiver of the gamepad, and the firmware file serves nothing else there. So the computer does not
see the receiver as a USB device. The board reads it and passes the reports on, and they arrive as the topic `/ros_robot_controller/joy`.

How this is known: the socket from the maker's schematic, what it serves from the firmware file, the topic measured.

## Where you can add a device

With both sides known, the free places are easy to pick out. The table answers where a part of your own can go and which program could
talk to it. Compare the signal voltage first: the signals of all these places are 3.3 V, except USB. On the computer's header this is
[inferred from NVIDIA's own board](computer.md#the-40-pin-header). A part that pulls its I2C wires up to 5 V therefore fits none of
the I2C sockets and headers, although each of them also offers 5 V as a supply.

| Place | Who can talk to the device | What to watch |
|---|---|---|
| The two lower USB sockets of the computer, [free without a voice device](computer.md#connectors) | programs on the computer and in the container | A second device that appears as a port ttyACM can [take over the name /dev/rrc](../software/configuration.md#another-usb-serial-device-can-take-over-the-name-devrrc) |
| I2C sockets of the [expansion board](expansion-board.md#i2c) | programs on the computer | Every address was free. Which of the buses 0 and 1 the sockets belong to is not known |
| Header `P02` of the control board | only firmware of your own | 0x6A and 0x3C are taken. A part that pulls the signals up to 5 V [does not fit](control-board.md#display-and-i2c-headers) |
| Header `P01` of the control board | only firmware of your own | Nothing else is on this bus |

For most purposes the first two rows are the answer, because the other two need a new program in the control board. Read
[before you wire something to it](expansion-board.md#before-you-wire-something-to-it) first if you use the expansion board.

How this is known: the free USB sockets and the empty buses measured; the headers from the maker's schematic and firmware file;
the contacts of the expansion board's sockets inferred from a photograph in another manual of the maker. No device was added on the
examined robot.

## What the firmware writes to the motion sensor

Once a bus address has picked the chip, a register picks one setting inside it. A register is a numbered storage place in a chip, one
byte wide in the motion sensor. What the firmware writes there decides how fast a turn the sensor can report, how often it reports and
how much it smooths. This section covers only the registers that the firmware uses. For everything else that the chip can do, use the
[QMI8658A data sheet](../overview/references.md#qst-qmi8658a-data-sheet). It is not established that the fitted chip is the A version.

### Register settings

The firmware writes seven registers, and only when the control board starts. The table says what each value makes the sensor do. The
restart in the first row is done twice before the other settings.

<!-- BEGIN GENERATED table file=data/hardware/registers.yaml columns=register,address,value_set,effect where=kind:setting notes=no -->
| Register | Address | Value written | Meaning |
|---|---|---|---|
| RESET | 0x60 | 0xB0 | Restarts the sensor. The firmware then waits up to 0.5 s for the value 0x80 in register 0x4D. |
| CTRL1 | 0x02 | 0x70 (inferred) | Bit 6: the address moves on by itself when several bytes are read. Bit 4: the output INT2 is on. Bit 5, on from the chip's own restart value, is named big-endian in the data sheet; the firmware leaves it on and all the same takes the byte at the lower address as the low one. |
| CTRL2 | 0x03 | 0x96 | Acceleration: range +-4 g; rate code 6, which is 112.1 readings a second by the data sheet of the A type; bit 7, the self-test, is set and never cleared. |
| CTRL3 | 0x04 | 0xA6 | Turning rate: range +-64 degrees per second; rate code 6, which is 112.1 readings a second by the data sheet of the A type; bit 7, the self-test, is set and never cleared. |
| CTRL5 | 0x06 | 0x71 (inferred) | Low-pass filters: on for acceleration at 2.66 percent of the reading rate, on for turning rate at 13.37 percent. |
| CTRL7 | 0x08 | 0x03 (inferred) | Both sensors on; the signal for each new reading goes to the output INT2. |
| CTRL8 | 0x09 | 0x80 | The sensor reports the end of a command in a status bit instead of on a pin. |
<!-- END GENERATED -->

CTRL2 and CTRL3 matter most, because they fix the range of every reading. Turning faster than 64 degrees per second about any axis is
cut off. You cannot change this from the computer, because the control board has no command for it. What the settings mean for a program
that reads the sensor is on [IMU](imu.md).

Both registers also leave the self-test bit on, and its effect while measuring is not established. At rest the examined robot read
1.00 g, so the acceleration has the right scale there. Its turns about z came out within about 2 percent of those that the lidar
showed ([IMU](imu.md#how-far-to-trust-the-numbers)). If you write firmware of your own, [leave the bit off](../rebuild/control-board-firmware-devices.md#what-to-do-better). The board sent about 114 readings a second,
which fits the rate of the A type.

How this is known: the maker's firmware file, with the meanings from the data sheet. The values of CTRL1, CTRL5 and CTRL7 are inferred, because the firmware changes only some bits and the others keep
the chip's restart value. The readings at rest and their rate were measured on 2026-12-28, the turns on 2026-12-31.

### Identity register

Besides the seven registers that it writes, the firmware reads one that tells which chip is fitted: WHO_AM_I, at address 0x00. A
QMI8658 answers 0x05, and the firmware checks for this value. What the chip on the examined robot answers has not been read, because
the control board has no command that reports it.

How this is known: the maker's firmware file and the data sheet, table 22.

## Known limits

The worst limit is the shared port. The control board has a single serial port for all programs, and a second reader takes bytes from
the first without a warning ([why](#how-a-reading-crosses-the-buses)). Four more can surprise you:

- **Servo bus:** it needs about 24 ms to move all 24 servos ([why](#servo-bus-one-wire-for-all-servos)).
- **Motion sensor, range:** it cannot report turning faster than 64 degrees per second ([why](#register-settings)).
- **Motion sensor, silence:** it sent nothing while the control board ran from the USB cable alone
  ([what is known](imu.md#the-motion-sensor-sent-nothing-while-the-board-ran-from-the-usb-cable)).
- **SPI:** no program can use it as the robot is set up ([why](#spi-present-but-not-usable-as-set-up)).

## Reference

The complete lists stand here, for looking up one address, port or setting: first the devices, then the buses, then the registers.

### Devices and addresses

Look up a device here to find its bus, its address and a way to see that it is there. An I2C address is the 7-bit address; a USB or PCI address is the maker's number and the
product's number. Where the address does not apply, the link has only one device. The servos have IDs on their own bus; they are on [servos](servos.md).

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,bus,address,driver,how_to_check sort=bus notes=no -->
| Device | Bus | Address | Driver | How to check |
|---|---|---|---|---|
| Identity memory of the computer module | computer I2C bus 2 | 0x50 | none attached; read by the start-up firmware | unknown (read it from the robot while it is switched on) |
| Second small memory on the computer's identity bus | computer I2C bus 2 | 0x57 | none attached under the maker's system | unknown (read it from the robot while it is switched on) |
| Power management chip of the computer module | computer I2C bus 4 | 0x3C | kernel driver max77620 | `ls /sys/bus/i2c/devices` on the computer lists 4-003c |
| Power monitor of the computer module | computer I2C bus 6 | 0x40 | kernel driver ina3221x | `ls /sys/bus/i2c/devices` on the computer lists 6-0040 |
| Ethernet controller of the computer module | computer PCI Express, Ethernet | 10ec:8168 | kernel driver r8168, version 8.045.08-NAPI | `lspci -nn` |
| Wi-Fi half of the radio | computer PCI Express, radio | 10ec:c822 | kernel driver rtl88x2ce (module rtl8822ce) | `lspci -nn` |
| Memory card from which the robot runs | computer SD card bus | does not apply | kernel driver sdhci-tegra | `lsblk` shows mmcblk1 |
| USB hub of the computer, USB 2 half | computer USB 2.0 bus | 0bda:5411 | kernel driver hub | `lsusb` |
| Depth camera Aurora 930 | computer USB 2.0 bus | 3251:1930 | the camera node of the maker's workspace, through usbfs; the kernel has no driver for it | `lsusb -d 3251:1930` |
| USB serial chip of the control board | computer USB 2.0 bus | 1a86:55d4 | kernel driver cdc_acm, device /dev/ttyACM0 | `lsusb -d 1a86:55d4`; `ls -l /dev/rrc` |
| Bluetooth half of the radio | computer USB 2.0 bus | 0bda:c822 | kernel driver rtk_btusb | `lsusb -d 0bda:c822`; `hciconfig` |
| USB hub of the computer, USB 3 half | computer USB 3 bus | 0bda:0411 | kernel driver hub | `lsusb` |
| Built-in storage of the computer module | computer eMMC bus | does not apply | kernel driver sdhci-tegra | `lsblk` shows mmcblk0 |
| Motion sensor (IMU) of the control board | control board I2C bus | 0x6A | the control board's firmware | in the container, `ros2 topic hz /ros_robot_controller/imu_raw` |
| Display of the robot | control board I2C bus | 0x3C | the control board's firmware, with the public library u8g2 set up for the driver chip SSD1306 | look at it after switching on: line 3 shows the battery voltage; the board does not report whether a display is there |
| Receiver of the gamepad | control board USB host | unknown (read it from the robot while it is switched on) | the control board's firmware | in the container, `ros2 topic hz /ros_robot_controller/joy` shows about 20 with the receiver plugged in |
| Lidar | lidar serial link | does not apply | the lidar driver `ldlidar_stl_ros2` in the container | in the container, `ros2 topic hz /scan_raw` shows about 10 |
<!-- END GENERATED -->

The last column splits at the USB cable. What the computer reaches on USB and PCI Express shows in its own lists, even with the
robot's programs stopped. The motion sensor, the gamepad and the lidar show only as topics, so for them the robot's programs must be running.

How this is known: the devices of the computer, the lidar and the gamepad's receiver were seen on the examined robot, the two small memories at 0x50 and 0x57
under another system than the maker's ([reading](../evidence/2026-12-30-computer-identity-memories/identity-memories.txt)). That the one at 0x50 is the module's identity memory is NVIDIA's statement. The addresses of the motion sensor and the display come from the maker's firmware file.

<details>
<summary>Board, chip, origin and remarks for each of the 17 devices</summary>

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,board,chip,page,origin,known_by sort=bus -->
| Device | Board | Chip | Page | Origin | Known by |
|---|---|---|---|---|---|
| Identity memory of the computer module | computer-module | computer-module-identity-memory | [hardware/computer.md](computer.md) | off the shelf | measured |
| Second small memory on the computer's identity bus | computer-carrier (inferred) | does not apply | [hardware/computer.md](computer.md) | unknown | measured |
| Power management chip of the computer module | computer-module | computer-module-power-management | [hardware/computer.md](computer.md) | off the shelf | measured |
| Power monitor of the computer module | computer-module | computer-module-power-monitor | [hardware/computer.md](computer.md) | off the shelf | measured |
| Ethernet controller of the computer module | computer-module | computer-module-ethernet | [hardware/computer.md](computer.md) | off the shelf | measured |
| Wi-Fi half of the radio | radio-card | radio-card-wifi-bluetooth | [hardware/computer.md](computer.md) | off the shelf | measured |
| Memory card from which the robot runs | computer-carrier | does not apply | [software/storage-and-boot.md](../software/storage-and-boot.md) | off the shelf | measured |
| USB hub of the computer, USB 2 half | computer-carrier | computer-carrier-usb-hub | [hardware/computer.md](computer.md) | off the shelf | measured |
| Depth camera Aurora 930 | depth-camera | does not apply | [hardware/depth-camera.md](depth-camera.md) | off the shelf | measured |
| USB serial chip of the control board | control-board | control-board-usb-serial | [hardware/control-board.md](control-board.md) | off the shelf | measured |
| Bluetooth half of the radio | radio-card | radio-card-wifi-bluetooth | [hardware/computer.md](computer.md) | off the shelf | measured |
| USB hub of the computer, USB 3 half | computer-carrier | computer-carrier-usb-hub | [hardware/computer.md](computer.md) | off the shelf | measured |
| Built-in storage of the computer module | computer-module | computer-module-emmc | [software/storage-and-boot.md](../software/storage-and-boot.md) | off the shelf | measured |
| Motion sensor (IMU) of the control board | control-board | control-board-imu | [hardware/imu.md](imu.md) | off the shelf | Hiwonder's firmware file |
| Display of the robot | does not apply | does not apply | [hardware/display-and-controls.md](display-and-controls.md) | unknown | Hiwonder's firmware file |
| Receiver of the gamepad | does not apply | does not apply | [hardware/display-and-controls.md](display-and-controls.md) | unknown | measured |
| Lidar | lidar | does not apply | [hardware/lidar.md](lidar.md) | off the shelf | measured |

- **Identity memory of the computer module:** A memory answered at this address on 2026-12-30, under another system than the maker's. That it is the module's identity memory is NVIDIA's statement about the address; the content was not read.
- **Second small memory on the computer's identity bus:** It answered on 2026-12-30, under another system than the maker's. Its content was not read; it may name the carrier board, and it may hold a serial number, so do not publish it. Some small memories answer at more than one address, so one chip at both addresses is not ruled out until the two contents are compared.
- **Power management chip of the computer module:** The system reserves a second address, 0x68, on this bus without a driver of its own; it probably belongs to the same chip (its clock).
- **Memory card from which the robot runs:** A card of 58.2 GiB. It reports the name SD and the manufacturer number 0xBC, which do not tell the brand.
- **Depth camera Aurora 930:** It is not a standard USB camera: the computer has no `/dev/video` device, and the robot reads it through the manufacturer's driver.
- **USB serial chip of the control board:** The chip, and the microcontroller behind it, answered over USB while the control board had no battery power.
- **Motion sensor (IMU) of the control board:** Not visible from the computer's own I2C buses. On 2026-12-29, with the control board supplied only by the data cable, no readings came; the cause is not known.
- **Display of the robot:** The address is the one the firmware file writes to; the display itself has not been examined.
- **Receiver of the gamepad:** The computer does not see it as a USB device: the control board reads it and passes the reports on. Whether the gamepad itself was on at the readings was not noted.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>What sets the address of each device, and its USB port</summary>

<!-- BEGIN GENERATED table file=data/hardware/bus-devices.yaml columns=device,address_kind,address_set_by,port_path sort=bus notes=no -->
| Device | Kind of address | Address set by | USB port |
|---|---|---|---|
| Identity memory of the computer module | i2c-7-bit | not recorded | does not apply |
| Second small memory on the computer's identity bus | i2c-7-bit | not recorded | does not apply |
| Power management chip of the computer module | i2c-7-bit | unknown (look it up in the part maker's documents) | does not apply |
| Power monitor of the computer module | i2c-7-bit | unknown (look it up in the part maker's documents) | does not apply |
| Ethernet controller of the computer module | pci-vendor-device | fixed in the chip | does not apply |
| Wi-Fi half of the radio | pci-vendor-device | fixed in the chip | does not apply |
| Memory card from which the robot runs | does not apply | not recorded | does not apply |
| USB hub of the computer, USB 2 half | usb-vendor-product | fixed in the chip | 1-2 |
| Depth camera Aurora 930 | usb-vendor-product | fixed in the device | 1-2.1 |
| USB serial chip of the control board | usb-vendor-product | fixed in the chip | 1-2.3 |
| Bluetooth half of the radio | usb-vendor-product | fixed in the chip | 1-3 |
| USB hub of the computer, USB 3 half | usb-vendor-product | fixed in the chip | 2-1 |
| Built-in storage of the computer module | does not apply | not recorded | does not apply |
| Motion sensor (IMU) of the control board | i2c-7-bit | pin 1 of the chip (SDO/SA0), which R16 ties to 3V3 (Hiwonder's schematic) | does not apply |
| Display of the robot | i2c-7-bit | unknown (photograph it during the teardown) | does not apply |
| Receiver of the gamepad | usb-vendor-product | fixed in the device | does not apply |
| Lidar | does not apply | not recorded | does not apply |
<!-- END GENERATED -->

</details>

### Buses

The sections above name the buses that matter. The two folded tables hold all of them, also those that the robot does not use. Outside USB and storage, every
signal level that is recorded is 3.3 V.

<details>
<summary>All 28 buses: kind, speed, device names and remarks</summary>

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,kind,controller,speed_bps,host_device,container_device,known_by -->
| Bus | Kind | Run by | Speed (bit/s) | Device on the computer | Device in the container | Known by |
|---|---|---|---|---|---|---|
| computer I2C bus 0 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-0 | /dev/i2c-0 (inferred) | measured |
| computer I2C bus 1 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-1 | /dev/i2c-1 (inferred) | measured |
| computer I2C bus 2 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-2 | /dev/i2c-2 (inferred) | measured |
| computer I2C bus 3 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-3 | /dev/i2c-3 (inferred) | measured |
| computer I2C bus 4 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-4 | /dev/i2c-4 (inferred) | measured |
| computer I2C bus 5 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-5 | /dev/i2c-5 (inferred) | measured |
| computer I2C bus 6 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-6 | /dev/i2c-6 (inferred) | measured |
| computer I2C bus 7 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-7 | /dev/i2c-7 (inferred) | measured |
| computer I2C bus 8 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-8 | /dev/i2c-8 (inferred) | measured |
| computer I2C bus 101 | i2c | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | /dev/i2c-101 | /dev/i2c-101 (inferred) | measured |
| lidar serial link | uart | computer module, Tegra X1 processor | 230400 (measured) | /dev/lidar, a link to /dev/ttyTHS1 | /dev/lidar (inferred) | measured |
| control board serial link | uart | computer, through the USB serial chip on the control board | 1000000 (Hiwonder's code) | /dev/rrc, a link to /dev/ttyACM0 | /dev/rrc (inferred) | measured |
| computer serial console | uart | computer module, Tegra X1 processor | 115200 (measured) | /dev/ttyS0 | /dev/ttyS0 (inferred) | measured |
| computer serial port ttyTHS2 | uart | computer module, Tegra X1 processor | does not apply | /dev/ttyTHS2 | /dev/ttyTHS2 (inferred) | measured |
| voice device serial link | uart | a USB serial chip of the CH340 kind inside the voice device (Hiwonder's document) | 115200 | /dev/ring_mic, a second name of a port /dev/ttyUSB... (inferred) | /dev/ring_mic (Hiwonder's code) | Hiwonder's code |
| computer USB 2.0 bus | usb | computer module, Tegra X1 processor | 480000000 | /dev/bus/usb/001/... (inferred) | /dev/bus/usb/001/... (inferred) | measured |
| computer USB 3 bus | usb | computer module, Tegra X1 processor | 5000000000 | /dev/bus/usb/002/... (inferred) | /dev/bus/usb/002/... (inferred) | measured |
| computer PCI Express, radio | pcie | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | does not apply | does not apply | measured |
| computer PCI Express, Ethernet | pcie | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | does not apply | does not apply | measured |
| computer eMMC bus | other | computer module, Tegra X1 processor | not recorded | /dev/mmcblk0 | /dev/mmcblk0 (inferred) | measured |
| computer SD card bus | sdio | computer module, Tegra X1 processor | not recorded | /dev/mmcblk1 | /dev/mmcblk1 (inferred) | measured |
| computer SPI bus 0 | spi | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | none; /dev/spidev* does not exist | none | measured |
| computer SPI bus 1 | spi | computer module, Tegra X1 processor | unknown (read it from the robot while it is switched on) | none; /dev/spidev* does not exist | none | measured |
| computer QSPI bus | spi | computer module, Tegra X1 processor | does not apply | none; /dev/mtd* does not exist | none | measured |
| servo bus | servo-bus | control board, microcontroller U1 (STM32F407VET6) | 115200 (Hiwonder's firmware file) | does not apply | does not apply | Hiwonder's schematic |
| control board I2C bus | i2c | control board, microcontroller U1 (STM32F407VET6) | unknown (read it from the robot while it is switched on) | does not apply | does not apply | Hiwonder's schematic |
| control board second I2C bus | i2c | control board, microcontroller U1 (STM32F407VET6) | does not apply | does not apply | does not apply | Hiwonder's schematic |
| control board USB host | usb | control board, microcontroller U1 (STM32F407VET6) | 12000000 (Hiwonder's firmware file) | does not apply | does not apply | Hiwonder's schematic |

- **computer I2C bus 0:** On NVIDIA's carrier this bus is on header pins 27 and 28. A probe of every address on 2026-12-29 found no device.
- **computer I2C bus 1:** On NVIDIA's carrier this bus is on header pins 3 and 5. A probe of every address on 2026-12-29 found no device.
- **computer I2C bus 2:** Under the maker's system no driver is attached to a device on this bus. NVIDIA places the module's identity memory here. Under another system small memories answered at 0x50 and at 0x57 on 2026-12-30.
- **computer I2C bus 3:** The control lines of the HDMI socket. The system reserves the addresses 0x3A, 0x50 and 0x54 for a monitor; they are not devices of the robot.
- **computer I2C bus 4:** Inside the module; do not write to it, it sets the module's supply voltages.
- **computer I2C bus 5:** No driver is attached to a device on this bus. It was not probed.
- **computer I2C bus 6:** Also feeds buses 7 and 8 through a selector switch. That the power monitor sits on the controller at 0x546C0000 was seen on 2026-12-30 under another system than the maker's, which looked for the chip there and read it.
- **computer I2C bus 7, computer I2C bus 8:** One of two branches of bus 6, for the ribbon sockets of a camera. The system looks for an IMX219 camera at address 0x10 when it starts; nothing answered, so no such camera is connected.
- **computer I2C bus 101:** Belongs to the second display output (tegradc.1). Nothing on the robot is known to use it.
- **lidar serial link:** The link works at these settings: scans arrived about 10 times a second on 2026-12-29. NVIDIA's data sheet warns that this processor's receiver tolerates little error in the speed when a sender uses only 1 stop bit, as the lidar does. No loss was seen: a lost packet leaves 12 readings out of its turn, and all 4443 scans of 2026-12-28 held 501 to 506. On 2026-12-30, read by another system than the maker's, 10 seconds of raw bytes held 4160 packets without a gap or a wrong checksum, and the port had counted 1 byte with a wrong stop bit and 2 breaks in 255296 bytes. The same counters showed that the computer had sent nothing on this port since its start, so the lidar needs no order to keep sending, and most likely none to begin (inferred). The packets fill about 85 percent of the line.
- **control board serial link:** Two programs hold this port after a normal start. The button program (service `button_scan`) opens it only to sound the buzzer; by its code it never reads from it, so it takes no replies away from the node. The maker's firmware file uses the same speed (address 0x08008E2C). By the schematic the lines DTR and RTS also lead to the reset pin and the BOOT0 pin of the microcontroller (sheet 1, Q5 and Q4): a program that holds RTS on while DTR is off stops the board's program, and the chip can start its loader instead. Keep both off, as the maker's library does.
- **computer serial console:** Where its pins are on this carrier board has not been found.
- **computer serial port ttyTHS2:** No program of the maker is known to use it. Where its pins are on this carrier board has not been found.
- **voice device serial link:** The same settings for the WonderEcho Pro and the six-microphone array, but other messages (rebuild/small-devices-integration.md).
- **computer USB 2.0 bus:** Bus 1 in `lsusb`. The camera, the control board and the Bluetooth radio are on it. A device may run slower than the bus: the control board and the Bluetooth radio run at 12 Mbit/s.
- **computer USB 3 bus:** Bus 2 in `lsusb`. No part of the robot uses it.
- **computer PCI Express, radio:** The Wi-Fi half of the radio is on it.
- **computer PCI Express, Ethernet:** Inside the module.
- **computer eMMC bus:** Inside the module; leads to the built-in storage.
- **computer SD card bus:** Leads to the slot of the memory card from which the robot runs. Under another system than the maker's, with the clock at 199.68 MHz, the maker's card was read here at 65 to 70 MB/s on 2026-12-29; at 35.84 MHz it gave 14 to 17 MB/s. The clock under the maker's system was not read. The slot's detect pin is gpio194, and its supply is the rail vdd-3v3-sys.
- **computer SPI bus 0:** Two devices (chip selects 0 and 1) are declared, but no program can open them until the kernel module `spidev` is loaded and the header pins are set to SPI.
- **computer SPI bus 1:** Two devices (chip selects 0 and 1) are declared, but no program can open them until the kernel module `spidev` is loaded and the header pins are set to SPI. Pins 18 and 22 of the header, which belong to one of the two SPI ports, serve the light and a button of the expansion board.
- **computer QSPI bus:** The module of NVIDIA's developer kit has its start-up flash chip here. On the examined robot no such chip was found. The maker's system does not list this controller. Another system than the maker's looked for the chip at four starts from 2026-12-29 to 2026-12-31, and each time the transfer ended with a timeout. A fault of the driver could give the same message, so the chip is not proved to be missing.
- **servo bus:** One wire reaches all ten servo sockets. The chip U2 connects it to the microcontroller: PE7 high lets the board send, PE8 high lets it listen (firmware file, addresses 0x0801400C and 0x0800A268). The enable levels are the opposite of those of the maker's general-purpose control board, so firmware written for that board does not drive this bus correctly.
- **control board I2C bus:** Joins the motion sensor and the header P02, to which the firmware writes the display. The computer cannot reach this bus: the control board's commands offer only the display's text and the sensor's readings.
- **control board second I2C bus:** Leads only to the header P01. Usable only with a firmware of your own.
- **control board USB host:** Leads to the socket USB-1. The firmware file serves the receiver of the gamepad and nothing else.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

<details>
<summary>Link settings, signal levels, ports and base addresses of the 28 buses</summary>

A base address is where the registers of a bus unit begin in the memory of the processor. It is given only for buses that the computer runs; those of the control board are with the
[units of its microcontroller](control-board-microcontroller.md#units-of-the-microcontroller-in-use).

<!-- BEGIN GENERATED table file=data/hardware/buses.yaml columns=name,settings,voltage_mv,opened_by,controller_port,controller_address,page notes=no -->
| Bus | Settings | Signal level (mV) | Opened by | Port of that chip | Base address | Page |
|---|---|---|---|---|---|---|
| computer I2C bus 0 | 7-bit addresses | 3300 (inferred) | unknown (read it from the robot while it is switched on) | I2C_1 (inferred) | 0x7000C000 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 1 | 7-bit addresses | 3300 (inferred) | unknown (read it from the robot while it is switched on) | I2C_2 (inferred) | 0x7000C400 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 2 | 7-bit addresses | not recorded | unknown (read it from the robot while it is switched on) | unknown (look it up in the part maker's documents) | 0x7000C500 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 3 | 7-bit addresses | not recorded | the kernel's HDMI driver | unknown (look it up in the part maker's documents) | 0x7000C700 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 4 | 7-bit addresses | not recorded | the kernel's driver max77620 | unknown (look it up in the part maker's documents) | 0x7000D000 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 5 | 7-bit addresses | not recorded | unknown (read it from the robot while it is switched on) | unknown (look it up in the part maker's documents) | 0x7000D100 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 6 | 7-bit addresses | not recorded | the kernel's driver ina3221x | VI_I2C, the I2C unit of the video input (part maker's document) | 0x546C0000 (measured) | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 7 | 7-bit addresses | not recorded | unknown (read it from the robot while it is switched on) | branch 0 of the switch on bus 6 | does not apply | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 8 | 7-bit addresses | not recorded | unknown (read it from the robot while it is switched on) | branch 1 of the switch on bus 6 | does not apply | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer I2C bus 101 | 7-bit addresses | not recorded | unknown (read it from the robot while it is switched on) | display unit tegradc.1 | unknown (read it from the robot while it is switched on) | [hardware/buses-and-registers.md](buses-and-registers.md) |
| lidar serial link | 8 data bits, no parity, 1 stop bit, no flow control; the lidar only sends (part maker's document) | 3300 (part maker's document) | the lidar driver (ROS 2 node `/LD19`) in the container (Hiwonder's code) | UART_2 (inferred) | 0x70006040 | [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md) |
| control board serial link | 8 data bits, no parity, 1 stop bit, both directions; RTS and DTR off (Hiwonder's code) | 3300 (Hiwonder's schematic) | the node `/ros_robot_controller` in the container, and the maker's button program on the computer (measured) | USB serial port of the control board, on hub port 3 | does not apply | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) |
| computer serial console | 8 data bits, no parity | not recorded | the system's own console (measured) | UARTA (part maker's document) | 0x70006000 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer serial port ttyTHS2 | not recorded | not recorded | unknown (read it from the robot while it is switched on) | UARTC (part maker's document) | 0x70006200 | [hardware/buses-and-registers.md](buses-and-registers.md) |
| voice device serial link | 8 data bits, no parity, 1 stop bit; the maker's programs open it with RTS and DTR off | does not apply | wonder_echo_pro_node.py or awake_node.py, only with a voice device plugged in | does not apply | does not apply | [hardware/sound.md](sound.md) |
| computer USB 2.0 bus | not recorded | not recorded | does not apply | 70090000.xusb (the system's name) | 0x70090000 | [hardware/computer.md](computer.md) |
| computer USB 3 bus | not recorded | not recorded | does not apply | 70090000.xusb (the system's name) | 0x70090000 | [hardware/computer.md](computer.md) |
| computer PCI Express, radio | not recorded | not recorded | the kernel's network driver | port 0, up to 4 lanes | 0x01003000 | [hardware/computer.md](computer.md) |
| computer PCI Express, Ethernet | not recorded | not recorded | the kernel's network driver | port 1, 1 lane | 0x01003000 | [hardware/computer.md](computer.md) |
| computer eMMC bus | eMMC in the mode HS400 with enhanced strobe | 1800 (part maker's document) | the kernel | sdhci-tegra.3 (the system's name) | 0x700B0600 (measured) | [software/storage-and-boot.md](../software/storage-and-boot.md) |
| computer SD card bus | SD card in the mode SDR104 | 1800 (measured) | the kernel | sdhci-tegra.2 (the system's name) | 0x700B0400 (measured) | [software/storage-and-boot.md](../software/storage-and-boot.md) |
| computer SPI bus 0 | not recorded | not recorded | none | unknown (look it up in the part maker's documents) | 0x7000D400 (inferred) | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer SPI bus 1 | not recorded | not recorded | none | unknown (look it up in the part maker's documents) | 0x7000D600 (inferred) | [hardware/buses-and-registers.md](buses-and-registers.md) |
| computer QSPI bus | not recorded | not recorded | none | QSPI | 0x70410000 (measured) | [hardware/buses-and-registers.md](buses-and-registers.md) |
| servo bus | 8 data bits, no parity, 1 stop bit; one wire, one direction at a time (Hiwonder's firmware file) | 3300 (inferred) | the control board's firmware | USART6 | does not apply | [api/servo-bus-protocol.md](../api/servo-bus-protocol.md) |
| control board I2C bus | 7-bit addresses; pulled up with 1 kohm (R7 and R11) | 3300 | the control board's firmware | pins PB10 and PB11, switched by the program; no I2C unit is used (Hiwonder's firmware file) | does not apply | [hardware/buses-and-registers.md](buses-and-registers.md) |
| control board second I2C bus | pulled up with 1 kohm (R13 and R1) | 3300 | none (Hiwonder's firmware file) | pins PB6 and PB7 | does not apply | [hardware/buses-and-registers.md](buses-and-registers.md) |
| control board USB host | USB host at full speed | does not apply | the control board's firmware | USB OTG HS | does not apply | [hardware/control-board.md](control-board.md) |
<!-- END GENERATED -->

</details>

### Registers

The meaning of each value is under [register settings](#register-settings); this list adds who writes it and where the data sheet defines it.

<details>
<summary>All 8 registers: chip, writer, place in the data sheet and remarks</summary>

<!-- BEGIN GENERATED table file=data/hardware/registers.yaml columns=register,address,chip,value_read,set_by,datasheet_place,known_by -->
| Register | Address | Chip | Value read | Written by | Data sheet | Known by |
|---|---|---|---|---|---|---|
| WHO_AM_I | 0x00 | control-board-imu | unknown (read it from the robot while it is switched on) | does not apply | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 22 | Hiwonder's firmware file |
| RESET | 0x60 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 28 | Hiwonder's firmware file |
| CTRL1 | 0x02 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |
| CTRL2 | 0x03 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |
| CTRL3 | 0x04 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |
| CTRL5 | 0x06 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |
| CTRL7 | 0x08 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |
| CTRL8 | 0x09 | control-board-imu | unknown (read it from the robot while it is switched on) | the control board's firmware, once when the board starts | [qst-qmi8658a-data-sheet](../overview/references.md#qst-qmi8658a-data-sheet) table 23 | Hiwonder's firmware file |

- **WHO_AM_I:** The names are those of the data sheet of the A type; the letter on the fitted chip has not been read.
- **RESET:** Done twice, 0.05 s apart, before the other settings.
- **CTRL2:** On 2026-12-28 the board sent about 114 readings a second, which fits the rate of the A type. The effect of the self-test bit while measuring is not established; at rest the examined robot read 1.00 g.
- **CTRL3:** Faster turning than 64 degrees per second about any axis is cut off. With the register as the examined board sets it, turns about z came out within about 2 percent of those that the lidar showed on 2026-12-31 (hardware/imu.md).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

**Next:** [servos](servos.md), the 24 devices on the servo bus, or [control board serial protocol](../api/control-board-serial-protocol.md), for the packets that
cross the USB cable. What the motion sensor's readings are worth is on [IMU](imu.md).

## Open questions

The gaps do not hinder a program that uses the names and speeds above. They matter if you replace a chip or listen to a bus: the speed of the I2C buses, the measured signal levels and the exact
version of the motion sensor are missing, and the register values are those of the published firmware, not of the examined board.

<details>
<summary>Values still unknown in the tables above</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/buses.yaml,data/hardware/bus-devices.yaml,data/hardware/registers.yaml -->
**Photograph it during the teardown** (1)

- `data/hardware/bus-devices.yaml` control-board-display-i2c, address set by: the maker and type of the display module

**Read it from the robot while it is switched on** (35)

- `data/hardware/bus-devices.yaml` computer-identity-memory, computer-identity-memory-second, how to check: `i2cdetect -r 2`; it only reads
- `data/hardware/bus-devices.yaml` gamepad-receiver-usb, address: plug it into a computer and run `lsusb`; the firmware file accepts only 2563:0526 and 2563:0575
- `data/hardware/buses.yaml` computer-i2c-0, computer-i2c-1, computer-i2c-2, computer-i2c-3, computer-i2c-4, computer-i2c-5, computer-i2c-6, computer-i2c-7, computer-i2c-8, computer-i2c-101, speed bps: clock-frequency of the bus in the system's device tree
- `data/hardware/buses.yaml` computer-i2c-0, computer-i2c-1, computer-i2c-2, computer-i2c-5, computer-i2c-7, computer-i2c-8, computer-i2c-101, computer-serial-ttyths2, opened by
- `data/hardware/buses.yaml` computer-i2c-101, controller address
- `data/hardware/buses.yaml` computer-pcie-radio, computer-pcie-ethernet, speed bps: `lspci -vv` as administrator
- `data/hardware/buses.yaml` computer-spi-0, computer-spi-1, speed bps
- `data/hardware/buses.yaml` control-board-i2c, speed bps: with an oscilloscope; the program makes the clock itself
- `data/hardware/registers.yaml` imu-who-am-i, imu-reset, imu-ctrl1, imu-ctrl2, imu-ctrl3, imu-ctrl5, imu-ctrl7, imu-ctrl8, value read: needs a debug probe on J1; the board has no command that reports it

**Look it up in the part maker's documents** (8)

- `data/hardware/bus-devices.yaml` computer-power-management, computer-power-monitor, address set by
- `data/hardware/buses.yaml` computer-i2c-2, computer-i2c-3, computer-i2c-4, computer-i2c-5, controller port: the processor's reference manual
- `data/hardware/buses.yaml` computer-spi-0, computer-spi-1, controller port
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Buses:** measure the signal level of each serial line with an oscilloscope, by the rules of [layer 11](../teardown/refitting-and-first-power-on.md#layer-11-powered-measurements-body-open), which also hold for the two lines below: robot on a stand, clips fitted with the battery out.
- TODO(robot-on): **Identity register:** read the motion sensor's identity on the examined robot, with a logic analyzer on the bus while the control board starts.
- TODO(robot-on): **Register settings:** record what the firmware in the examined board writes to the motion sensor at start, with a logic analyzer on the bus: range, output rate and filter. It confirms the values read from the published file.
- TODO(robot-on): **Servo bus:** robot on a stand, its programs stopped: send commands for all servos faster than about 41 times a second and see whether any is lost; seen from the computer one such command takes about 24 ms. Command each servo to the position it holds already, so that nothing moves.
- TODO(ask-maker): **Register settings:** which version of the motion sensor is fitted (A or C) and which data rate it is meant to have.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>13 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/peripherals/launch/include/ld19.launch.py port_baudrate
  - src/peripherals/launch/include/ld19.launch.py port_name
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py class Board
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>12 places cited</summary>

  - sheet 2
  - sheet 1, serial download circuit and buttons
  - sheet 2, U3 and R16
  - sheet 2, U2, Q2 and P1 to P10
  - sheet 2, U3, R7, R11 and P02
  - sheet 1, U1 pins 47 and 48
  - sheet 2, P01, R13 and R1
  - sheet 1, U1 pins 92 and 93
  - sheet 2, USB-1
  - sheet 1, U1 pins 53 and 54
  - sheet 1, U12, pins 5 and 6 joined by R3
  - sheet 2, R23, D4, Q2 and D2

  </details>

- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>30 places cited</summary>

  - address 0x0800EA54
  - address 0x0800EA80
  - address 0x0800EABC
  - address 0x0800EB8E
  - address 0x0800E910
  - address 0x0800E95A
  - address 0x0800E9BC
  - address 0x0800E6C6
  - address 0x0800E72C
  - address 0x0800E78E
  - address 0x0800E97E
  - address 0x0800E99C
  - address 0x0800E750
  - address 0x0800E768
  - address 0x0800E7D0
  - address 0x0800E9FC
  - address 0x0800E8B8
  - address 0x0800EB2C
  - address 0x0800EBBA
  - address 0x08007F10, 0x78, the address with the write bit
  - address 0x08019539
  - address 0x0800AED6
  - address 0x08008EA0
  - address 0x0800BF7C
  - address 0x08008EA6
  - address 0x08013FE8
  - address 0x0800889A
  - address 0x08008248
  - address 0x080086F0, the pin set-up leaves out PB6 and PB7
  - address 0x0800EB1C

  </details>

- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): page 26
- [WonderEcho Pro: writing its firmware](https://drive.google.com/drive/folders/1S47vnylPc1XAn9dw2Fh0oJ-lW4AABC5e#02%20Firmware%20Flashing.pdf) ([details](../overview/references.md#maker-wonderecho-pro-flashing-guide)): page 4
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet)): table 16
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 4
- [Linux's Tegra210 description](https://github.com/torvalds/linux/blob/v6.12/arch/arm64/boot/dts/nvidia/tegra210.dtsi) ([details](../overview/references.md#linux-tegra210-device-tree))
  - line 393
  - line 615
  - line 639
- [Jetson Nano header pinout](https://jetsonhacks.com/nvidia-jetson-nano-j41-header-pinout/) ([details](../overview/references.md#jetsonhacks-jetson-nano-header-pinout))
- [CH9102 data sheet](https://akizukidenshi.com/goodsaffix/ch9102.pdf) ([details](../overview/references.md#wch-ch9102-data-sheet)): page 4
- [QMI8658A data sheet](https://www.qstcorp.com/upload/pdf/202512/13-52-25%20QMI8658A%20Datasheet%20Rev%20D.pdf) ([details](../overview/references.md#qst-qmi8658a-data-sheet))
  - table 20
  - page 10
  - table 22
  - table 28
  - table 23
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual)): section 2
- [Jetson identity memory layout](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/jetson_eeprom_layout.html) ([details](../overview/references.md#nvidia-jetson-eeprom-layout)): section "Configuration of Vendor-Specified MAC Addresses"

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
