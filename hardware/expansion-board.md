<!--
title: Expansion board
description: "The board on the computer's 40-pin header -- its buttons and lights, its sockets with their pins and the header pin behind each one, rules for wiring to it, and how to recognize it."
part: hardware
status: draft
order: 8
group: Boards and buses
-->
# Expansion board

The expansion board joins the lidar, two buttons, a light and the parts that you add to the computer, a Jetson Nano. It plugs onto the computer's 40-pin header, a double row
of contacts for signals and supply, and covers all of it. The lidar's distances reach the computer through this board, and the light tells you how the robot is connected
to a network. Remember one thing before you plug anything in: nothing that would protect the computer can be seen between it and the sockets. A 5 V signal would land on a pin
made for 3.3 V, and a short circuit can switch the computer off.

The socket names and pins come from the maker's photograph of a board of this kind, not from the examined robot's own board. That one is seen on a single photograph of the robot, which shows some of the prints, and it was not measured.
What the buttons and the light do was read from the robot's programs; no button was pressed.

**Do not press `KEY1` to try it.** A tenth of a second is enough to end the network choice made in the phone app, and with it your connection over Wi-Fi.

## How the expansion board works

The board is a crossing between devices and the pins of the computer, as the drawing shows. Buttons, light and lidar socket each serve one program, and the other sockets
wait for parts of yours. Thick lines are supply and thin lines are signals; one thick line stands for both at the parts you add. The pin numbers are those of the header (inferred).

```mermaid
flowchart LR
  control[Control board]
  lidar[Lidar]
  yours[Parts you add]
  subgraph board [Expansion board]
    lsocket[Lidar socket]
    white["White sockets and J1"]
    key1[Button KEY1]
    key2[Button KEY2]
    led[Light LED1]
  end
  subgraph computer [Computer]
    driver[Lidar driver]
    supply["5 V and 3.3 V pins"]
    free["Signal and I2C pins"]
    scan[Service button_scan]
    wifi[Service wifi]
  end
  lidar -- distances --> lsocket -- "pin 10" --> driver
  lidar === lsocket === supply
  white --- free
  yours == "supply and signals" === white === supply
  key1 -- "pin 22" --> scan
  key2 -- "pin 7" --> scan
  led -- "pin 18" --- wifi
  supply == "5 V" === control
  scan -- "beep, over USB" --> control
```

Follow one distance reading. It begins with a supply: the [control board](control-board.md), the maker's board between battery, servos and computer, makes 5 V for the computer.
The computer's header hands this 5 V on to the lidar socket (inferred), so the lidar also runs when the computer has a supply of its own and [the robot's switch is off](lidar.md#connector-and-cable). The lidar runs on it and sends its readings back as serial data, over one wire of the same cable.
That wire arrives at the contact `RX`, which leads to pin 10 of the header (inferred). There the computer receives the data on its serial port `/dev/ttyTHS1`, which also has the name
`/dev/lidar`. The lidar driver, the program that turns the bytes into scans, reads them from that port.

The buttons and the light take a shorter way. A pressed button makes its pin low, that is, close to 0 V. The maker's service `button_scan`, a program that the computer runs in the
background, watches both pins. When a button is held long enough, the service acts on it and orders a beep from the control board over USB. The light works the other way round:
the service `wifi` makes pin 18 low, and `LED1` lights.

Little on the board could change a signal or a supply on its way. The maker's photograph of the top side shows no integrated circuit, and no regulator, fuse or level
converter (a part that turns a 5 V signal into a 3.3 V one). It shows only two small three-legged parts, `Q1` and `Q2`, and five resistors, `R1` to `R5`, and what they do is
not known. The underside is not shown.

This has three consequences:

- What you plug into a socket probably acts on the computer directly, so its voltage and its current are for you to check.
- Two services hold the buttons and the light. If your own program is to have them, stop the service first.
- The buttons depend on the control board too, because `button_scan` opens the board's serial port before it sets up the buttons. Without the control board on USB, `KEY1` and `KEY2`
  probably do nothing (inferred).

How this is known: the buttons and the light from Hiwonder's code on the robot (`button_scan.py` and `wifi.py`); the lidar's port measured on 2026-12-29; the way through the board
to pins 7, 10, 18 and 22 and the way of the 5 V inferred; the parts from the photograph in the [Jetson Orin Nano course](../overview/references.md#maker-jetson-orin-nano-hardware-course) section 5.2.

## At a glance

All that follows holds for one board of the maker's, the one with the print `JetsonAdapter` `V1.0`. So look for that print on yours before you use a pin name from this page. The table
says who made the board of this robot and whether its design is public.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,public_design,origin,known_by where=page:hardware/expansion-board.md -->
| Name | Made by | Source or design public | Origin | Known by |
|---|---|---|---|---|
| Expansion board on the computer's 40-pin header | Hiwonder (Hiwonder's document) | no | custom (Hiwonder) | inferred |

- **Expansion board on the computer's 40-pin header:** No schematic of it was found. Reasoning: The maker lists it as part of the kit, its own software reads the board's buttons, and its manuals for other robots of its own show the same board; no other seller of this board was found.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The name and the version on the examined board have not been read yet. But a photograph of the examined robot (2026-12-27, not published yet) shows the same outline, the same places of the sockets and the same print at three of them:
`IO20 IO26 GND 5V` with the number `P4`, `IO6 IO10 GND 5V`, and `5V GND RX TX` at `P1` beside the lidar's socket, all counted from the end away from the buttons. Three more sources agree. The [ROSpider manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 94
shows a board with the same name, version and outline, on another computer. The [manual of another of the maker's robots](../overview/references.md#maker-jetacker-getting-ready) section 1.11.1 says
that the Jetson Nano uses it too. An owner of the Orin Nano version of the ROSpider also calls the board "JetsonAdapter" and names two buttons on it, `KEY1` and
`KEY2` ([forum topic 244](../overview/references.md#maker-forum-topic-244)).

Two boards are easily taken for this one but have other pins: the maker's older "Jetson Nano Expansion Board" with servo sockets, and the expansion board of the Raspberry Pi version
([maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 95). Be careful with instructions for other robots, too. The
[manual of the maker's older six-legged robot](../overview/references.md#maker-jethexa-manual-source) shows the `JetsonAdapter` board, but there `KEY2` serves a menu. On the ROSpider, holding `KEY2`
halts the computer.

If you want to replace the board, its size and holes, worked out from the photograph, are on [mechanical](mechanical.md). The place of every socket, what the board must do, and a circuit of this spec's own
are on [small devices](../rebuild/small-devices-integration.md#expansion-board). Its height was not measured; by the maker's pictures it is
[11 to 14 mm above the computer's carrier board](../rebuild/small-devices-integration.md#shape) (inferred).

How this is known: the documents named in the text, and one photograph of the examined robot, on which the board is partly seen.

## Buttons and lights

The buttons and the light are the part of the board that you can use without wiring anything. `KEY1` changes the network, `KEY2` halts the computer, and `LED1` shows the state of the
Wi-Fi. The table says how long to hold each button, and what each pattern of the light means. By the maker's code, neither button moves the robot.

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,what_it_does,controlled_by where=board:expansion-board notes=no -->
| Name | What it does | Controlled by |
|---|---|---|
| Button KEY1 of the expansion board | Held for about a tenth of a second: the control board beeps (1900 Hz, 0.2 s), the network choice made in the phone app ends and the robot sets its network up anew by the settings file `wifi_conf.py`: as shipped its own hotspot, or your network if you set `WIFI_MODE` to 2 there. A connection over Wi-Fi is lost. It does not move the robot. (Hiwonder's code) | the maker's program `button_scan.py` on the computer, service `button_scan` |
| Button KEY2 of the expansion board | Held for about one and a half seconds: the control board beeps (2500 Hz, 0.5 s) and the computer halts its system. A shorter press does nothing. No command goes to the servos. Whether the computer also switches its supply off has not been tried. (Hiwonder's code) | the maker's program `button_scan.py` on the computer, service `button_scan` |
| Light LED1 of the expansion board | Shows the state of the Wi-Fi. Half a second on, half a second off: the robot runs its own hotspot. Fast flicker (about ten times a second): it is joining a network. On without a break: it has joined one. One second on, one second off: the service has just started. (Hiwonder's code) | the maker's program `wifi.py` on the computer, service `wifi` |
<!-- END GENERATED -->

The row to remember is `KEY1`, because the manual proposes holding it as a [test of the hardware](#the-button-test-in-the-manual-changes-the-network) (page 40), and elsewhere says to hold it until the
light flashes. By the program that reads it, a tap is already enough to lose the network you chose in the phone app; the way back is on [changing the network](../software/network.md#changing-the-network). `KEY2` is useful when you cannot log in:
it halts the computer, and [operations](../software/operations.md#shut-down-and-switch-off) has the steps that belong before and after it.

`LED1` is blue. On a new robot it flashes, half a second on and half a second off, because the robot is shipped running its own hotspot. How to join a network of yours is on [network](../software/network.md).

How this is known: Hiwonder's code (`button_scan.py` and `wifi.py` on the robot); the names, the color and the state as shipped from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2.
On 2026-12-29 both services were running, the robot had joined a network and the light's pin was low, which is the lit state.

### Use them from your own program

You can give the buttons and the light another job. They belong to two of the maker's services, so first stop the service that holds them. Do this on the computer itself, not in the
container (the Docker container with the robot's ROS programs), because both services run on the computer. None of this was tried on the robot.

- **For the two buttons:** `sudo systemctl stop button_scan.service`. If you leave it running, a press of `KEY1` still ends the network choice, and holding `KEY2` still halts the computer.
- **For the light:** `sudo systemctl stop wifi.service`. If you leave it running, it writes the light about a hundred times a second, so your value does not last. Do this only once the
  robot is on its network, because this service also sets up the hotspot or the connection. Stopping it can cost you the connection to the robot; once the network is up, the stop should
  only freeze the light (inferred).

Your program then reaches the three through the Python library [Jetson.GPIO](../overview/references.md#nvidia-jetson-gpio-source), under their BCM numbers, one of the ways in which
that library numbers the pins: 25 for `KEY1`, 4 for `KEY2` and 24 for `LED1`. All three are active low: a pressed button reads 0, and writing 0 lights the light. The
computer has this library (version 2.0.17). The container lacks it, so the maker's files `button.py` and `led.py` should not work there (inferred).

To undo it, start the service again with `sudo systemctl start` and its name. Until `button_scan` runs again, you cannot go back to the hotspot or halt the computer by button. Starting `wifi`
takes the network down and sets it up anew, so a login over Wi-Fi ends (inferred); see [the services on the computer](../software/systemd-services.md).

How this is known: Hiwonder's code ([maker's code](../overview/references.md#maker-code), folder `src/driver/sdk/sdk`, and the two programs on the robot); the library measured
([computer](../evidence/2026-12-29-computer-and-container/packages-other.txt), [container](../evidence/2026-12-29-computer-and-container/container-python.txt)).

## Sockets and pins

The rest of the board is sockets. To find one, look at the board with the two buttons toward you. The four white sockets then stand in a row along the right edge, and the small
cream-colored lidar socket is at the far left. This page counts sockets and contacts from the end away from the buttons, because no pin 1 mark was read. The table says which socket
is for what, and what is printed beside its contacts in that order.

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,purpose,printed_label,family,known_by where=board:expansion-board notes=no -->
| Designator | Purpose | Printed label | Family | Known by |
|---|---|---|---|---|
| socket for the computer's header | Joins the board to the computer's 40-pin header. | not recorded | not recorded | Hiwonder's document |
| lidar socket | Supply and serial data of the lidar. | 5V / GND / RX / TX (inferred) | ZH, 1.5 mm (JST), or compatible, upright (inferred) | Hiwonder's document |
| third and fourth white socket (two I2C sockets) | I2C for added devices. | SCL / SDA / GND / 5V (inferred) | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | Hiwonder's document |
| first white socket (signal pins) | Two single signal pins for added devices. | IO20 / IO26 / GND / 5V (inferred) | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | Hiwonder's document |
| second white socket (signal pins) | Two single signal pins for added devices. | IO6 / IO10 / GND / 5V | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | inferred |
| J1 | Supply pins for small added parts. | GND / 5V / GND / 3.3V | 2 x 2 pin header | inferred |
<!-- END GENERATED -->

All four white sockets follow one pattern: two signals, then ground, then 5 V. The signals are 3.3 V. So in every white socket 5 V is only two contacts away from a signal made for 3.3 V.
`J1` has no signals, only two grounds, 5 V and 3.3 V.

The white sockets have two slanted corners on the long side toward the header. On this robot's servo sockets that shape marks the family 5264, so these are most likely 5264 too and not JST XH, which has the same spacing (inferred).
Before you order a plug, switch the robot off and hold a servo cable with a [5264 plug](wiring.md#plugs) against the socket and compare the shapes. Only look, because that plug has three contacts and another order.

The slanted corners also tell the direction. Look into the mouth of a white socket and turn them up: 5 V is then on the left, followed by ground and the two signals (inferred).
**The servo sockets have ground at that place, not 5 V,** so do not carry their rule over. Measure the contacts before you wire anything.

Behind each contact is a pin of the computer's header, and the drawing shows which one. The robot itself uses only the dark blue pins: 7 and 22 for the buttons, 10 for the lidar and 18 for
the light. The pale blue ones lead to sockets, but no program of the robot needs them. Orange marks the supply. Dashed boxes mark the two pairs of pins of which one serves the I2C sockets (all inferred).

![The computer's 40-pin header: number and signal of every pin, with the pins that the expansion board leads to its buttons, light and sockets marked](../images/expansion-board/header-pins-used.svg)

To find a pin on the board itself, turn the buttons toward you again. Pins 1 and 2 are then the last pair, next to the buttons, and the numbers rise away from you. The odd pins are the right row, beside the white
sockets, and the even pins the left row. So the board as you hold it shows the drawing turned upside down. This follows from the numbers printed beside the header of NVIDIA's carrier board; the examined robot's
carrier has not been looked at (inferred).

A program does not know the print on the board, so look up here which name it must use for a contact. In the table, `expansion-board-io-1` is the first white socket, `expansion-board-io-2` the
second, and `expansion-board-i2c` stands for the third and the fourth.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,goes_to,software_name where=board:expansion-board,direction:both notes=no -->
| Connector | Pin | Signal | Goes to | Name in programs |
|---|---|---|---|---|
| expansion-board-io-1 | 1 | IO20 | probably pin 38 of the computer's header | BCM 20 in Jetson.GPIO; gpio77 in the kernel |
| expansion-board-io-1 | 2 | IO26 | probably pin 37 of the computer's header | BCM 26 in Jetson.GPIO; gpio12 in the kernel |
| expansion-board-io-2 | 1 | IO6 | probably pin 31 of the computer's header | BCM 6 in Jetson.GPIO; gpio200 in the kernel |
| expansion-board-io-2 | 2 | IO10 | probably pin 19 of the computer's header | BCM 10 in Jetson.GPIO; gpio16 in the kernel |
| expansion-board-i2c | 1 | SCL | unknown (measure it during the teardown) | unknown (measure it during the teardown) |
| expansion-board-i2c | 2 | SDA | unknown (measure it during the teardown) | unknown (measure it during the teardown) |
<!-- END GENERATED -->

The four signals `IO20`, `IO26`, `IO6` and `IO10` are free: no program was seen to use them on 2026-12-29. Their printed numbers are taken as BCM numbers, and the header pins
follow from that. The I2C sockets are free too, but which header pins they lead to is not known; [the section on I2C](#i2c) tells how to find out.

How this is known: names, order and positions inferred from the maker's photograph of `JetsonAdapter` `V1.0` ([Jetson Orin Nano course](../overview/references.md#maker-jetson-orin-nano-hardware-course) section 5.2);
that the board has sockets for the lidar, for I2C and for signal pins from the [maker's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.1. The side of the odd pins from the picture of the ports in the
maker's [Nano lesson](../overview/references.md#maker-jetson-nano-basic-lesson) and a photograph of the fitted board in the same course.
The slanted corners were seen in that photograph and in a closer one in the [manual of another robot](../overview/references.md#maker-rosorin-manual) section 1.5.2.2; the servo sockets are on [servos](servos.md#wiring). The maker's [manual of its older six-legged robot](../overview/references.md#maker-jethexa-manual-source) section 6.2.3.2 names 5264 for the I2C sockets of an older board. Nothing was checked with a meter.

### Lidar socket

Of all these sockets the robot itself needs only this one for a cable. Counted from the end away from the buttons, its contacts are 5 V, ground, `RX` and `TX`, named as seen from this board: `RX`
takes in the lidar's data and leads to pin 10, and `TX` leads out from pin 8. The lidar only sends, so it needs no more than supply, ground and one data wire.

If you make a cable of your own, do not join the contacts one to one. They stand in another order at the lidar, and a straight cable would
[put 5 V on a signal contact](lidar.md#connector-and-cable). Also measure first which contact leads to pin 10. The owner of an Orin Nano version found a lidar cable that uses the contacts
printed `TX`, `GND` and `5V`, which does not fit the reading given here. On the examined robot all four places of the plug hold a wire, all black, so its cable reaches `RX` and `TX` alike and does not decide the question. How to measure it is on
[lidar and camera integration](../rebuild/lidar-and-camera-integration.md#wire-the-lidar), and the cables are on [wiring](wiring.md).

Beside the socket the photographed board has an empty place for a larger one, `P1`, with the same four names.

How this is known: inferred from the same photograph; the owner's cable, and that the larger white sockets were unused there, from
[forum topic 244](../overview/references.md#maker-forum-topic-244).

## Before you wire something to it

When you have chosen a socket for a part of your own, check the part against it before the two meet. The robot must be off for the wiring itself, because the supply pins are live whenever
the computer has power, and no program can switch them. None of these steps was tried on the robot.

1. **Check the voltage.** Signals are 3.3 V, and 5 V stands right beside them. A part that sends 5 V, or that pulls the I2C wires up to 5 V, does not belong on these sockets without a
   level converter. The module's I2C pins tolerate at most 3.63 V.
2. **Check the current.** Drive only inputs, not loads, because the module's pins are specified for 1 mA. A lamp, relay or buzzer needs a transistor.
3. **Compare the names, not the order.** Many modules on sale have another order of pins, and a wrong one can put 5 V on a signal.

The next step takes the power from the servos, so support the body and the arm first.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

4. **Shut the computer down and switch the robot off** as [operations](../software/operations.md#shut-down-and-switch-off) describes.
5. **Plug the part in and switch on.** Stay clear of the legs and the arm, because the joints move during the [start-up](../software/startup.md). To take the part out again, switch off
   first, with the body and the arm supported as before.

How this is known: the limits from the [data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) pages 34 and 35 of the computer module; that no level converter sits in between is
inferred from the photograph.

### Read a signal pin

Once your part is on one of the four signal pins, a program can read it. This example runs on the computer, only reads, and stops by itself; it has not been run on the robot. The number is the printed one, taken as a BCM number (inferred).

```python
import Jetson.GPIO as GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setup(20, GPIO.IN)      # the pin printed IO20
print(GPIO.input(20))        # 0 or 1; without a resistor to 3.3 V or ground the value means nothing
GPIO.cleanup(20)
```

You should see 0 or 1, and the other number if you run it again after your part has changed its signal.

## I2C

A part with an I2C connection belongs in the third or the fourth white socket instead. I2C is a bus of two wires, `SCL` and `SDA`, on which several small devices can answer, each at its
own address.

The computer has two such buses on its header, 0 and 1, and which of them the sockets belong to is not known. So after you plug in a module, search both on the computer, with
`i2cdetect -y -r 1` and `i2cdetect -y -r 0` (not tried on the robot with a module in the socket). The bus that shows your module's address is the one to use in your program.
Begin with bus 1, because the maker's own lesson uses it for an added module (inferred). That is only a hint: the lesson is for a Jetson Orin Nano, and its module hangs on pins 3 and 5 of the header, not on these sockets.

Any address that you see should be your module's, because a search of both buses found no device on 2026-12-29. The robot's display does not answer here either: it hangs on the
[control board](control-board.md#display-and-i2c-headers).

How this is known: the empty buses measured ([reading](../evidence/2026-12-29-computer-and-container/hardware-inventory.txt)); the sockets from the maker's manual and the photograph; bus 1 from the
[Jetson Orin Nano course](../overview/references.md#maker-jetson-orin-nano-hardware-course) section 5.5.

## Power

Whichever signal it uses, a part that you add also needs a supply. It seems to share this supply with the computer: the 5 V and 3.3 V contacts probably come straight from the supply pins of the
computer's header, because the photograph shows no regulator and no fuse (inferred; the underside is not shown).

The 5 V of the header is the computer's own supply, which the control board makes ([power](power.md)). So a short circuit here can switch the computer off, and with it every program that
runs there. How much current the contacts may give to added parts was not found in any document that could be opened. So do not count on them for a part that draws much.

How this is known: inferred from the photograph; nothing was measured.

## Limits and known problems

The worst trap of this board is a button test in the manual that changes the network, described below. The board also limits what you can add. It has no pins on top, so a free pin of the
computer's header that has no socket here can only be reached by soldering, or with an extender between the two. And no schematic of the board was found, so nothing on this page could be
compared with the maker's own drawing.

How this is known: the missing pins on top from the maker's photograph.

<!-- BEGIN GENERATED problems page=hardware/expansion-board.md -->
### The button test in the manual changes the network

- **Affects:** button KEY1 of the expansion board
- **What you see:** The manual lists holding KEY1 as a check of the hardware. By the code it ends the network choice made in the phone app and sets the network up anew. The robot then opens its own hotspot, unless `WIFI_MODE` was set to 2 in `wifi_conf.py`, the way the manual describes in section 1.4.2.2.
- **What to do:** Press KEY1 only when you want the hotspot back, and set up the Wi-Fi again afterwards.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.3.2.2; robot:/home/ubuntu/wifi_manager/button_scan.py; robot:/home/ubuntu/wifi_manager/wifi.py
<!-- END GENERATED -->

## Reference

These are the complete tables behind the sections above, for looking up one value. Every contact, by socket:

<details>
<summary>All 20 contacts of the sockets: signal, direction, voltage, header pin and name in programs</summary>

`expansion-board-lidar` is the lidar socket and `expansion-board-supply-pins` is `J1`. All rows are inferred.

<!-- BEGIN GENERATED table file=data/hardware/pins.yaml columns=connector,pin,signal,direction,voltage_mv,goes_to,software_name where=board:expansion-board -->
| Connector | Pin | Signal | Direction | Voltage (mV) | Goes to | Name in programs |
|---|---|---|---|---|---|---|
| expansion-board-io-1 | 1 | IO20 | both | 3300 | probably pin 38 of the computer's header | BCM 20 in Jetson.GPIO; gpio77 in the kernel |
| expansion-board-io-1 | 2 | IO26 | both | 3300 | probably pin 37 of the computer's header | BCM 26 in Jetson.GPIO; gpio12 in the kernel |
| expansion-board-io-1 | 3 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-io-1 | 4 | 5V | power-out | 5000 | probably a 5 V pin of the computer's header | does not apply |
| expansion-board-io-2 | 1 | IO6 | both | 3300 | probably pin 31 of the computer's header | BCM 6 in Jetson.GPIO; gpio200 in the kernel |
| expansion-board-io-2 | 2 | IO10 | both | 3300 | probably pin 19 of the computer's header | BCM 10 in Jetson.GPIO; gpio16 in the kernel |
| expansion-board-io-2 | 3 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-io-2 | 4 | 5V | power-out | 5000 | probably a 5 V pin of the computer's header | does not apply |
| expansion-board-i2c | 1 | SCL | both | 3300 | unknown (measure it during the teardown) | unknown (measure it during the teardown) |
| expansion-board-i2c | 2 | SDA | both | 3300 | unknown (measure it during the teardown) | unknown (measure it during the teardown) |
| expansion-board-i2c | 3 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-i2c | 4 | 5V | power-out | 5000 | probably a 5 V pin of the computer's header | does not apply |
| expansion-board-lidar | 1 | 5V | power-out | 5000 | probably a 5 V pin of the computer's header | does not apply |
| expansion-board-lidar | 2 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-lidar | 3 | RX | in | 3300 | probably pin 10 of the computer's header | /dev/ttyTHS1, /dev/lidar |
| expansion-board-lidar | 4 | TX | out | 3300 | probably pin 8 of the computer's header | /dev/ttyTHS1 |
| expansion-board-supply-pins | 1 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-supply-pins | 2 | 5V | power-out | 5000 | probably a 5 V pin of the computer's header | does not apply |
| expansion-board-supply-pins | 3 | GND | ground | not recorded | ground of the computer's header | does not apply |
| expansion-board-supply-pins | 4 | 3.3V | power-out | 3300 | probably a 3.3 V pin of the computer's header | does not apply |

- **expansion-board-io-1, expansion-board-io-2:** Counted from the end of the socket away from the buttons, because no pin 1 mark has been read. Reasoning: Read in the maker's photograph of the expansion board JetsonAdapter V1.0 in another manual. That the examined robot carries the same version has not been seen. The header pin follows from the printed name, taken as a BCM number; it has not been measured.
- **expansion-board-io-1, expansion-board-io-2, expansion-board-i2c, expansion-board-lidar:** Counted from the end of the socket away from the buttons, because no pin 1 mark has been read. Reasoning: Read in the maker's photograph of the expansion board JetsonAdapter V1.0 in another manual. That the examined robot carries the same version has not been seen.
- **expansion-board-supply-pins:** Contacts of a 2 x 2 header, numbered here row by row from the end away from the buttons, left to right with the buttons toward you. Reasoning: Read in the maker's photograph of the expansion board JetsonAdapter V1.0 in another manual. That the examined robot carries the same version has not been seen.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

What each socket is, for choosing a plug. The families are judged by size and shape on the photograph, so measure before you buy.

<details>
<summary>The 6 sockets: pins, plug family, pitch, and what is plugged in</summary>

Side, latch, pin 1 mark and a plug that was tried are not recorded for any of them. What the shape of the white sockets tells is under [sockets and pins](#sockets-and-pins).

<!-- BEGIN GENERATED table file=data/hardware/connectors.yaml columns=designator,plugged_in,pin_count,pin_table,family,pitch_mm,origin where=board:expansion-board -->
| Designator | What plugs in | Pins | Pin table | Family | Pitch (mm) | Origin |
|---|---|---|---|---|---|---|
| socket for the computer's header | the computer's 40-pin header | 40 | does not apply | not recorded | not recorded | custom (Hiwonder) |
| lidar socket | a white plug with four black wires; by the manual the lidar's cable (seen) | 4 (inferred) | expansion-board-lidar | ZH, 1.5 mm (JST), or compatible, upright (inferred) | 1.5 (inferred) | custom (Hiwonder) |
| third and fourth white socket (two I2C sockets) | nothing that answers (measured) | 4 (inferred) | expansion-board-i2c | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | 2.5 (inferred) | custom (Hiwonder) |
| first white socket (signal pins) | unknown (photograph it during the teardown) | 4 (inferred) | expansion-board-io-1 | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | 2.5 (inferred) | custom (Hiwonder) |
| second white socket (signal pins) | unknown (photograph it during the teardown) | 4 | expansion-board-io-2 | 5264, 2.5 mm (Molex), or compatible, upright (inferred) | 2.5 (inferred) | custom (Hiwonder) |
| J1 | unknown (photograph it during the teardown) | 4 | expansion-board-supply-pins | 2 x 2 pin header | not recorded | custom (Hiwonder) |

- **socket for the computer's header:** Which of the 40 contacts the board uses, passes on or leaves open has not been measured.
- **lidar socket:** The small cream-colored socket. An empty place for a larger socket, P1, lies beside it with the same four names, which were read on the examined robot too (photograph of 2026-12-27); on the maker's photograph the plug's edge hides the last name of the small one. The holes of P1 are 2.54 mm apart, and its square one, by custom pin 1, is 5V.
- **third and fourth white socket (two I2C sockets):** Counted along the long edge from the end away from the buttons. Which I2C bus of the computer they are on is not established; the maker's lesson for another Jetson computer uses bus 1 for an added module, which is only a hint. The sockets offer 5 V, but NVIDIA allows at most 3.63 V on such signal pins of the computer module, so do not connect a part that pulls SCL or SDA up to 5 V.
- **first white socket (signal pins):** Counted along the long edge from the end away from the buttons.
- **second white socket (signal pins):** Counted along the long edge from the end away from the buttons. Reasoning: Read in the maker's photograph of the expansion board JetsonAdapter V1.0 in another manual. That the examined robot carries the same version has not been seen.
- **J1:** Reasoning: Read in the maker's photograph of the expansion board JetsonAdapter V1.0 in another manual. That the examined robot carries the same version has not been seen.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

How the buttons and the light are joined to the computer:

<details>
<summary>The 2 buttons and the light: print, color, header pin and active level</summary>

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,printed_label,kind,color,connected_to,active_level,known_by where=board:expansion-board -->
| Name | Printed on the board | Kind | Color | Connected to | Active level | Known by |
|---|---|---|---|---|---|---|
| Button KEY1 of the expansion board | KEY1 (Hiwonder's document) | button | does not apply | pin 22 of the computer's header (BCM 25, gpio13) (inferred) | low | Hiwonder's code |
| Button KEY2 of the expansion board | KEY2 (Hiwonder's document) | button | does not apply | pin 7 of the computer's header (BCM 4, gpio216) (inferred) | low | Hiwonder's code |
| Light LED1 of the expansion board | LED1 (Hiwonder's document) | light | blue (Hiwonder's document) | pin 18 of the computer's header (BCM 24, gpio15) (inferred) | low | Hiwonder's code |

- **Button KEY1 of the expansion board:** Read from the program; not pressed on the examined robot. The manual says to hold KEY1 until the light flashes.
- **Button KEY2 of the expansion board:** Read from the program; not pressed on the examined robot.
- **Light LED1 of the expansion board:** The patterns are read from the program. On 2026-12-29 the robot had joined a network and the pin was low, which is the lit state.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

A program of yours can use all three once the service that holds them is stopped:

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,own_program_can_use,controlled_by where=board:expansion-board notes=no -->
| Name | Usable by your program | Controlled by |
|---|---|---|
| Button KEY1 of the expansion board | yes (Hiwonder's code) | the maker's program `button_scan.py` on the computer, service `button_scan` |
| Button KEY2 of the expansion board | yes (Hiwonder's code) | the maker's program `button_scan.py` on the computer, service `button_scan` |
| Light LED1 of the expansion board | yes (Hiwonder's code) | the maker's program `wifi.py` on the computer, service `wifi` |
<!-- END GENERATED -->

</details>

Where the maker writes about the board:

<details>
<summary>What the board is for, and the 3 documents about it</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,model,references where=page:hardware/expansion-board.md notes=no -->
| Name | Role | Model | Documents |
|---|---|---|---|
| Expansion board on the computer's 40-pin header | Carries buttons and lights for the computer and sockets for the lidar, I2C and general-purpose pins. (Hiwonder's document) | unknown (photograph it during the teardown) | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([entry](../overview/references.md#maker-jetson-orin-nano-hardware-course)); [JetAcker manual: expansion board](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md) ([entry](../overview/references.md#maker-jetacker-getting-ready)) |
<!-- END GENERATED -->

</details>

**Next:** [display, buzzer, lights, buttons and gamepad](display-and-controls.md), for everything on the robot that you see, hear or press, or [buses and registers](buses-and-registers.md#where-you-can-add-a-device), to compare
this board with the other places for an added device.

## Open questions

Until somebody looks at the examined board and measures it, every contact of the sockets here is inferred. If you wire something, first confirm with a meter the contacts you use.

<details>
<summary>Values still unknown in the tables above</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/chips.yaml,data/hardware/connectors.yaml,data/hardware/pins.yaml,data/hardware/controls-and-lights.yaml where=board:expansion-board -->
**Photograph it during the teardown** (3)

- `data/hardware/connectors.yaml` expansion-board-gpio, expansion-board-gpio-2, expansion-board-j1, plugged in

**Measure it during the teardown** (4)

- `data/hardware/pins.yaml` expansion-board-i2c-1, goes to: pin 5 or pin 28 of the computer's header
- `data/hardware/pins.yaml` expansion-board-i2c-1, expansion-board-i2c-2, software name: /dev/i2c-1 or /dev/i2c-0
- `data/hardware/pins.yaml` expansion-board-i2c-2, goes to: pin 3 or pin 27 of the computer's header
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(teardown-photo): **At a glance:** photograph the examined board from above and at an angle: is it `JetsonAdapter V1.0`, and do its printed pin names agree with the tables here? Enter name, revision and date exactly as printed.
- TODO(teardown-photo): **At a glance:** the board in the robot with every cable plugged in.
- TODO(teardown-photo): **At a glance:** top and bottom, clean and annotated, as `images/expansion-board/expansion-board-top-full-01.jpg` and `images/expansion-board/expansion-board-bottom-full-01.jpg`, with alt text.
- TODO(teardown-photo): **At a glance:** one close-up of each socket with its printed pin names and pin 1 marked.
- TODO(teardown-photo): **How the expansion board works:** enter every part on the underside with its marking as read, or state that there is none.
- TODO(teardown-photo): **Sockets and pins:** enter family, latch, pin 1 mark and what is plugged in for every socket, and which of the printed numbers (`P2`, `P3` and `P5` were legible) belongs to which white socket.
- TODO(teardown-measure): **Sockets and pins:** measure the pitch of every socket and name the plug housing that fits.
- TODO(teardown-measure): **Sockets and pins:** with the battery out and all supply off, find with a meter which header pin each contact leads to. Expected: `IO20`, `IO26`, `IO6`, `IO10` at pins 38, 37, 31 and 19; `RX` and `TX` at 10 and 8; the I2C wires at 3 and 5 or at 27 and 28; the supplies at 1, 2, 4 and 17. It settles the whole pin table and whether both I2C sockets share one bus.
- TODO(robot-on): **I2C:** by the five steps above, with the body and the arm supported and the robot switched off, plug an I2C module that works at 3.3 V into one of the I2C sockets, start, and search bus 1 and then bus 0. Prove the supply and ground contacts of the socket with a meter first, because their order is only read from the print. It settles the bus.
- TODO(robot-on): **Sockets and pins:** check from a program that each signal pin found with the meter answers under its name in programs.
- TODO(teardown-measure): **Power:** with the battery out, find with a meter where each supply pin of the sockets comes from, and whether there is a fuse or regulator in between.
- TODO(robot-on): **Power:** measure the voltage at the supply pin of each socket.
- TODO(ask-maker): ask for the board's schematic, and how much current its supply pins may give.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>13 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/sdk
  - src/driver/sdk/sdk/button.py get_button_status
  - src/driver/sdk/sdk/led.py on and off
- [Hiwonder's manual](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/) ([details](../overview/references.md#maker-manual)): section 1.8.2.1
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>6 places cited</summary>

  - page 94
  - page 95
  - section 1.3.2.2
  - section 1.8.2.1
  - section 1.2.1.1
  - section 1.3.2.2, photograph of the light

  </details>

- [HX-35H manual](https://drive.google.com/file/d/1NM7Qvqyyc-qNU054FJVZveecqaI4n8qw/view) ([details](../overview/references.md#maker-hx-35h-user-manual)): page 3
- [Hiwonder's expansion board course](https://github.com/Hiwonder-docs/Jetson-Orin-Nano/blob/Offical-Version/source/docs/5_Hardware_Control_Course.md) ([details](../overview/references.md#maker-jetson-orin-nano-hardware-course))
  - section 5.2
  - section 5.5
  - section 5.2, photograph of the expansion board
- [JetAcker manual: expansion board](https://github.com/Hiwonder-docs/JetAcker-vite/blob/main/content/jetacker-jetson-nano/docs/1.getting_ready.md) ([details](../overview/references.md#maker-jetacker-getting-ready)): section 1.11.1
- [JetHexa manual](https://github.com/Hiwonder-docs/JetHexa-vite) ([details](../overview/references.md#maker-jethexa-manual-source)): section 6.2.3.2
- [ROSOrin manual, chapter 1](https://github.com/Hiwonder-docs/ROSOrin-vite/blob/main/content/jetson-nano-version/docs/1_ROSOrin_User_Manual.md) ([details](../overview/references.md#maker-rosorin-manual))
  - section 1.5.2.2
  - section 1.5.2.2, photograph of the light
- [Hiwonder's Jetson Nano lesson](https://github.com/Hiwonder-docs/Jetson-Nano-Development-Board/blob/main/source/docs/1_Jetson_Nano_Basic_Lesson.md) ([details](../overview/references.md#maker-jetson-nano-basic-lesson))
- [Forum topic 244: cables](https://forum.hiwonder.com/t/rospider-jetson-orin-nano-cable-connector-guide-things-the-written-manual-leaves-out/244) ([details](../overview/references.md#maker-forum-topic-244))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet))
  - pages 34 and 35
  - table 28
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source)): lib/python/Jetson/GPIO/gpio_pin_data.py JETSON_NANO_PIN_DEFS

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
