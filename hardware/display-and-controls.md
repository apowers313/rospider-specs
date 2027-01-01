<!--
title: Display, buzzer, lights, buttons and gamepad
description: "What the robot shows, how it beeps, and what each button and stick does -- where each is, what it is wired to, what works from a program and what does nothing."
part: hardware
status: draft
order: 9
group: Boards and buses
-->
# Display, buzzer, lights, buttons and gamepad

The display, the buzzer and the lights tell you how the robot is doing, and the buttons and the gamepad let you
command it without a program of your own. You will use them for three things: finding the robot on the network, noticing an empty
battery, and walking the robot by hand. Most of them belong to the control board, the maker's board between the battery, the servos and
the computer. Two buttons and one light sit on the [expansion board](expansion-board.md), a small board on the computer's pins. Remember
one thing: the gamepad is live as soon as the robot's programs run, so a touched stick makes the robot walk.

This page rests on the maker's programs, manual, schematic and published
[firmware file](../overview/references.md#maker-control-board-firmware), the program of the control board. On the examined robot the gamepad's reports
at rest and the pin of the Wi-Fi light were read, the buttons `K1` and `K2` were pressed once each, and the buzzer was heard. Nobody has read the display, moved the sticks or pressed the other buttons. The examined board probably runs
another version than the published file (inferred; [comparison](../software/control-board-firmware.md#the-published-file-and-the-examined-board)).

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](../api/using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

Follow the arrows in the drawing: most parts meet in the control board's firmware, the program inside that board. Only the buttons and the light of the expansion board are
joined straight to programs on the computer.

```mermaid
flowchart TB
  pad["Gamepad and<br/>its USB receiver"] -->|"20 reports a second"| fw["Control board<br/>firmware"]
  k["Buttons K1 and K2,<br/>control board"] -->|press| fw
  keys["Buttons KEY1 and KEY2,<br/>expansion board"] -->|pins| scan
  subgraph pc[Computer]
    scan["Button program"]
    progs["The maker's programs<br/>and yours"] <-->|"ROS topics"| drv["Board driver"]
    wifi["Wi-Fi program"]
  end
  scan -->|"a beep"| fw
  drv <-->|"USB data cable"| fw
  fw -->|"text, tone, light"| out["Display, buzzer, light LED1<br/>of the control board"]
  wifi -->|pin| wled["Light LED1 of the<br/>expansion board"]
```

## How a press of START becomes a beep

Follow one press of START on the gamepad, because it uses the way in and the way out. The gamepad sends the press by radio to its receiver, a small USB device
in the control board's socket. The firmware asks the receiver about 20 times a second and passes each report to the computer
over the USB data cable. There the board driver (`/ros_robot_controller`), the program that talks to the control board, publishes the report on the
[topic](../api/ros2-basics.md) `/ros_robot_controller/joy`, a named channel of ROS 2 that any of the robot's programs can read. The gamepad program (`/joystick_control`) reads it,
commands the legs and the arm, and publishes a request for one tone. The request goes back the same way: board driver, cable,
firmware. The firmware then drives the buzzer, and you hear a short beep.

This has four consequences:

- **The computer only asks; the firmware acts.** So your own program can use the display, the buzzer and one light through the same topics.
- **Some things need no computer.** The battery line of the display, the low-battery alarm and the click of `K1` and `K2` come from the firmware itself.
- **Nothing answers.** A program cannot tell whether a display is there or a tone was heard.
- **The expansion board is outside this path.** `KEY1`, `KEY2` and the Wi-Fi light hang on pins of the computer. They are on no ROS topic, and two
  [services of the computer](../software/scripts.md#what-each-script-does) hold them. Only the beep that answers a key comes from the control board.

How this is known: Hiwonder's code (`joystick_control.py` and the control board library) and firmware file, read; that the reports arrive and leave on the topic, measured on 2026-12-28.

## At a glance

With that path in mind, the table says where to look or press, and what each part does without any program of yours. To use a part from a program, follow the last column.

| Thing | Where it is | What it does by itself | Use it from a program |
|---|---|---|---|
| [Display](#display) | behind a window in the front plate, between the front legs | network name, network address, battery voltage | lines 1 and 2: [display](../api/using-display-and-controls.md#display) |
| [Lights of the control board](#lights) | control board | two show that a supply is up, one stays lit, two stay dark | one of five: [lights](../api/using-display-and-controls.md#lights) |
| [Light of the expansion board](#lights) | board on the computer's header | state of the Wi-Fi | not while the maker's Wi-Fi service runs |
| [Buzzer](#buzzer) | control board | start, low battery, button clicks | any tone: [buzzer](../api/using-display-and-controls.md#buzzer) |
| [Buttons `K1` and `K2`](#buttons-and-switches) | control board | a beep at a click; **after `K2` was held the legs moved** | yes, but do not hold `K2`: [buttons](../api/using-display-and-controls.md#buttons) |
| [Buttons `KEY1` and `KEY2`](#buttons-and-switches) | expansion board | `KEY1` ends the network choice made in the phone app, `KEY2` halts the computer | only with the maker's button service stopped |
| [Buttons `RST` and `BOOT`](#buttons-and-switches) | control board | `RST` restarts the control board, `BOOT` acts only during such a restart | no |
| [Power switch `S1`](#power-switch) | control board, on the robot's right side | cuts the battery from the servos and the computer | no |
| [Gamepad](#gamepad) | in your hand; its receiver is on the control board | walks the robot and moves the arm | yes: [gamepad](../api/using-display-and-controls.md#gamepad) |

Two pairs of names are easy to mix up. `K1` and `K2` report to the computer and sit on the control board; `KEY1` and `KEY2` act on the network and the computer and sit on
the expansion board. Both boards also have a light called `LED1`.

## Display

Look at the display first, because it gives you the robot's address without a second computer. It is a small one-color screen behind a window in the front plate. The
maker's pictures show it there, and the examined robot has one that shows three lines (reported by its owner). If yours has none, [find the address](../software/network.md#find-the-address-in-your-network)
another way. The display has three lines of text:

| Line | What it shows | Who writes it |
|---|---|---|
| 1 | `---.---.---.---` from power-on, then `SSID:` and the name of the robot's own hotspot | the computer |
| 2 | `---.---.---.---` from power-on, then `IP:` and the address of the Wi-Fi connection, `0.0.0.0` if there is none | the computer |
| 3 | the battery voltage in millivolts, for example `BAT:11031mv`; empty until the first report, about a second after power-on | the control board's firmware; a program cannot change it |

To reach the robot, use the address on line 2; [network](../software/network.md#connect-to-the-robot) has the steps. Line 1 names the robot's own hotspot even when the robot has joined
another network.

**Before you publish a photograph of the display, cover lines 1 and 2,** because the hotspot name is made from the computer's
serial number, and line 2 is a network address.

### When the text changes

The address on line 2 can be out of date, because the maker's programs write it only twice after a start. `oled_show` writes both lines
as soon as the servo program (`/controller_manager`) reports that it is ready. `startup_check` writes them again 100 seconds after it was started,
together with the start beep (50 seconds in the public code). After that nobody writes, so an address that the robot gets later is not shown. If the address on line 2 does not answer, look it up
[in your network](../software/network.md#find-the-address-in-your-network).

For the same reason a text of your own stays if you send it after the start beep. It stays until another text replaces it or the
control board restarts, even when the computer is switched off, as long as the board has power. About 18 characters fit in the width.
[Never send more than 23](../api/using-display-and-controls.md#display), because the firmware does not check the length and a longer text overwrites other memory.

### Where it hangs

You need this only to repair or replace the display. It hangs on the control board, not on the computer, and shares two wires (an I2C bus) with the [motion sensor](imu.md). By the firmware file and the schematic these
wires lead to the socket [`P02`](control-board.md#display-and-i2c-headers) (inferred). The socket `P01` carries the same print, but the firmware does not serve it. The window, the screws, the wiring and the text
lengths for making it again are on [small devices](../rebuild/small-devices-integration.md#display).

The maker sells a [display module](../overview/references.md#maker-oled-module-manual) of the same type and size, and it is probably the one in the robot (inferred). Its
board is 50 x 20 mm, and the maker's robot model draws a display board of just that size behind the front plate. The [module's schematic](../overview/references.md#maker-oled-module-schematic) gives its four pins as
supply, ground, `SDA` and `SCL`, which is the order of `P02`. The module makes its own 3.3 V, to which 5.1 kiloohm resistors pull the two
signal wires up.

How this is known: the lines and their times from Hiwonder's code, line 3 from the firmware file. The place in the front plate from the maker's
[motion control course](../overview/references.md#maker-manual-chapter-2) page 5, and the connection from the
[manual, chapter 1](../overview/references.md#maker-manual-chapter-1) page 91, which draws it at the board's I2C socket. The packing lists do not name a display. That the examined robot has one, with three lines, was reported by its owner. When the robot was read on 2026-12-29, no program offered to write to it
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)).

## Lights

Where the display gives numbers, the lights answer two questions at a glance: is there power, and has the Wi-Fi come up? For power look at the red `PWR1` and `PWR2` on the control
board. For the Wi-Fi look at the blue `LED1` on the **expansion board**. The blue `LED1` on the control board says nothing about the
network: it is lit from power-on until a program commands it.

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,what_it_does where=kind:light notes=no -->
| Name | What it does |
|---|---|
| Light LED1 of the expansion board | Shows the state of the Wi-Fi. Half a second on, half a second off: the robot runs its own hotspot. Fast flicker (about ten times a second): it is joining a network. On without a break: it has joined one. One second on, one second off: the service has just started. (Hiwonder's code) |
| Light PWR1 of the control board | On while the supply for the computer (5V5A) is there. |
| Light PWR2 of the control board | On while the board's 3.3 V is there, also when only the data cable supplies the board. |
| Light LED1 of the control board | Free for programs. After power-on it is on without a break and stays so until the computer sends the first command for the light; the maker's programs send none. On and off times go in steps of 30 ms. (Hiwonder's firmware file) |
| Light LED2 of the control board | Stays dark: the firmware file never sets up its pin and accepts light number 1 only. (Hiwonder's firmware file) |
| Light LED3 of the control board | Stays dark: the firmware file never sets up its pin and accepts light number 1 only. (Hiwonder's firmware file) |
| Light of the charger | Red while charging, green when the battery is full. |
| Light in each bus servo | Can be switched on and off, and can flash when the servo is too hot, gets a voltage outside its limits or is blocked; which of the three make it flash is a setting stored in the servo. |
<!-- END GENERATED -->

The row to remember is `PWR2`: because the data cable alone can keep it lit, it does not prove that the battery is connected. `PWR1` is the better sign, because the
data cable does not keep the [computer's supply](power.md#power-tree) up. More on the Wi-Fi patterns is on [network](../software/network.md#what-the-network-light-shows). The gamepad has a red and a green light of its
own. Both flash while it looks for its receiver, and steady green means connected.

How this is known: `PWR1` and `PWR2` from Hiwonder's schematic, `LED1` to `LED3` of the control board from the firmware file, the Wi-Fi patterns from the maker's code. All colors, the
charger's light and the servo lights are from the maker's documents. The colors of `LED2`, `LED3` and the servo lights are not known. The gamepad's
lights are in the [manual](../overview/references.md#maker-manual-chapter-1) page 56. On 2026-12-29 the examined robot had joined a network, and the pin of the Wi-Fi light was in the lit state.

## Buzzer

The buzzer reports what the lights do not: a low battery, the end of the start and a pressed button. It is a small sounder on the control board. The firmware makes
its tone, so a program can choose the pitch. Look up what you heard:

| Sound | Meaning | Made by |
|---|---|---|
| Five long tones, again about every 10 seconds | **Battery low:** below 9.6 V for about 10 seconds. The board only beeps; it switches nothing off. | firmware |
| One short tone about 100 seconds after the robot's programs started | The start-up program has run and the link to the control board works. It tests nothing else. | `startup_check` |
| One very short tone | `K1` or `K2` was clicked | firmware |
| One short tone, then the Wi-Fi drops | `KEY1` was pressed | `button_scan` on the computer |
| One longer, higher tone, then the computer halts | `KEY2` was held | `button_scan` on the computer |
| One short tone at START | The gamepad has put the robot back into its stance | `joystick_control` |
| Two short tones at SELECT and START | The gamepad now drives the arm; one tone: the body again | `joystick_control` |

The first row matters most, and it comes late: the manual asks you to stop and charge below 10 V, which is before the alarm
starts ([power](power.md#voltages-at-which-something-happens)). A missing start beep tells less than the maker says. The
[manual](../overview/references.md#maker-manual-chapter-1) page 39 takes it for a fault of the motion sensor, the buzzer or the buttons, but by the code
the program checks none of them. A beep that is not in the table may come from one of the maker's examples, several of which beep when they recognize something.

You can [send tones of your own](../api/using-display-and-controls.md#buzzer), but keep their times in range:

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](../api/using-display-and-controls.md#buzzer))
<!-- END GENERATED -->

How this is known: the board's own sounds from the firmware file, the others from Hiwonder's code. When `K2` was held on 2026-12-30, a beep was heard (reported by the person at the robot). The [program that held the port](../evidence/2026-12-30-control-board-after-k2/README.md) was written to order a tone at that press, so the beep does not show that the board makes one by itself. No other of these sounds was noted on the examined robot. That its buzzer works, and is very loud, was reported by its owner on 2026-12-30 and 2026-12-31, when [another program than the maker's](../overview/as-examined.md#readings-under-another-system) sent it tones.

## Buttons and switches

Some of those beeps answer a button. Read the table before you press one to see what it does, because three buttons interrupt your work. `KEY1` ends your Wi-Fi connection, `KEY2` halts the
computer, and `RST` restarts the control board, which meanwhile commands no servo. `K1` and `K2` are free for your program, because by the firmware file they only report and beep. But the examined
robot did more, so use `K1` and leave `K2` alone:

<!-- BEGIN GENERATED hazards id=button-k2-moves-legs form=short -->
- HAZARD: On the examined robot the legs moved for about 7 seconds after button `K2` of the control board was held for about 2 seconds; no program had ordered it. ([full text](../software/control-board-firmware.md#what-the-board-does-by-itself))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,what_it_does where=kind:button notes=no -->
| Name | What it does |
|---|---|
| Button KEY1 of the expansion board | Held for about a tenth of a second: the control board beeps (1900 Hz, 0.2 s), the network choice made in the phone app ends and the robot sets its network up anew by the settings file `wifi_conf.py`: as shipped its own hotspot, or your network if you set `WIFI_MODE` to 2 there. A connection over Wi-Fi is lost. It does not move the robot. (Hiwonder's code) |
| Button KEY2 of the expansion board | Held for about one and a half seconds: the control board beeps (2500 Hz, 0.5 s) and the computer halts its system. A shorter press does nothing. No command goes to the servos. Whether the computer also switches its supply off has not been tried. (Hiwonder's code) |
| Button RST of the control board | Restarts the control board's program. Meanwhile nobody commands the servos, so support the robot first. Texts on the display and the state of the light LED1 are lost. |
| Button BOOT of the control board | Held while the board restarts: the microcontroller starts the program loader of its manufacturer instead of the maker's program, and nobody commands the servos. Pressed at any other time it does nothing. |
| Button K1 of the control board | Each press, release, click, double click, triple click and long press (1.5 s) is reported to the computer. On a click the board also beeps once (2000 Hz, 0.05 s). Nothing else happens: no servo moves and nothing is switched off. It is button 1 on the ROS topic. (Hiwonder's firmware file) |
| Button K2 of the control board | **Do not hold it:** after a hold of about 2 s the legs moved for about 7 s (measured). By the firmware file each press, release, click, double click, triple click and long press (1.5 s) is reported to the computer, and a click beeps once (2000 Hz, 0.05 s). (Hiwonder's firmware file) |
<!-- END GENERATED -->

**Do not press `KEY1` as a test,** although the manual suggests it, because a tap is already enough to lose the network you chose in the phone app
([why, and the way back](expansion-board.md#buttons-and-lights)).

`KEY2` is of real use, because it [shuts the computer down](../software/operations.md#shut-down-and-switch-off) without a command. Both keys need the control board: the program that reads them first opens the
board's port, for the beep, so with the board unplugged they do nothing (inferred).

**Do not plan `K1` as an emergency stop.** It is a tiny button that sits back inside the chassis, so nobody can press it while the robot moves, and it is hard to find the first time (reported by its owner). It only sends a report, too, so it stops nothing unless your program is still running. Use it for things that a person does at
a robot at rest, such as "go on". To stop a robot that walks, use your program or, as the last resort, the [power switch](#power-switch).

If your program uses `K1` or `K2`, act on the press (`state` 1) and not on the click. The board reports press, release and click, but the
board driver keeps one report at a time and drops the click that follows directly on the release.

How this is known: `KEY1` and `KEY2` from the program `button_scan.py` on the robot, `K1` and `K2` from the firmware file and Hiwonder's code, `RST` and `BOOT` from the schematic. On the examined robot only `K1` (once, briefly; the robot stood, and [all 24 servos held their places](../evidence/2026-12-30-control-board-after-k2/joints-after-k1.csv) for the next half minute) and `K2` (once, held) were pressed,
on 2026-12-30, while [another program than the maker's](../evidence/2026-12-30-control-board-after-k2/README.md) held the serial port.

### Power switch

One switch cuts everything at once, the servos included, so hold or rest the body and the arm before you use it:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

The slide switch `S1` on the control board, on the right side of the robot, connects the battery to the servos, to the board's own 5 V and to the supply of the computer. Switched off, it also
stops the computer without shutting it down; [power](power.md#charge-switch-on-switch-off) has the order of steps that avoids this. ON is toward the robot's front and OFF toward the rear
(inferred). The switch is large and easy to reach from outside (reported by its owner), so it is the one thing on the robot with which a person beside it can end any motion. But the robot drops, so keep it low over the floor while you try something new.

Off does not mean dead. The battery input and the charger jack stay live, and the computer's USB port keeps the board under voltage as long as the
data cable is plugged in, although the board [may not answer then](power.md#what-the-data-cable-keeps-alive). The manual cannot help you tell the two positions apart, because its pages 34 and 37 print the same picture for OFF and for ON. Go by
the lights `PWR1` and `PWR2` instead. With the switch off `PWR1` is dark (inferred), but the data cable alone can keep `PWR2` lit.

How this is known: the maker's schematic for what the switch cuts, the manual for its place; the print beside it was read in a drawing of the maker's.

## Gamepad

The gamepad drives the robot by hand, and every kit has one. It is wireless. Its USB receiver belongs in the USB-A socket of the **control board**
(printed `USB-OTG`), not in the computer; the maker plugs it in before delivery.

To connect it, put the robot on the floor with free space around it, because the sticks work at once. Start the robot, wait for the start beep, then switch the gamepad on. A steady green light means
connected. The gamepad goes to sleep after 30 seconds without a connection and after 5 idle minutes, and START wakes it. Take care when two robots stand in one room, because two gamepads
there can connect to the wrong robot.

**To stop the robot, press START.** Letting go of the stick is not enough: the program then sends a velocity of zero,
and the robot goes on stepping on the spot until START is pressed. Pulling out the receiver [does not end a walk either](../rebuild/control-board-firmware-devices.md#gamepad) (not tried on the robot).
What the robot does when the gamepad is switched off during a walk is not known, so press START before you put it down. START also moves the arm and the gripper to a fixed pose within a second, so hold what the gripper carries and keep hands away.

The gamepad has two modes. In body mode it walks, turns, raises and tilts the robot. In arm mode the buttons move the arm's servos,
19 to 24, while the sticks still walk. To change the mode, hold SELECT and press START: two beeps mean the arm, one the body.
What each control does is in one table under [gamepad](../api/using-display-and-controls.md#gamepad).

A control that you hold acts again at every message, about 21 times a second, so tap a button if you want a small change. Take most care with R1, which lifts
the feet higher: it goes up to 80 mm, while the manual's walking lessons allow 50 mm.

A gamepad of another make will most likely not work, because the firmware accepts only receivers with the USB numbers `2563:0526` and
`2563:0575`. The right number alone is not enough either, because the receiver's report must also have the layout that the firmware reads. Both are on
[small devices](../rebuild/small-devices-integration.md#gamepad), byte by byte.

How this is known: Hiwonder's code (`joystick_control.py`) and the [manual](../overview/references.md#maker-manual-chapter-1) pages 56 to 59; the 50 mm from
[chapter 2](../overview/references.md#maker-manual-chapter-2) of the manual. Two rates were measured on 2026-12-28: about 20 reports a second arrive from the control board (counted twice over 3.5 seconds), and
about 21 messages a second leave on the topic `/ros_robot_controller/joy`. Reports came at a steady rate on both days on which the robot was read, all of them zero; the controls themselves have not been tried, and the
receiver was never identified.

## Reference

Look here when you repair, replace or wire one of these parts.

### Off the shelf or custom

The display, the buzzer and the gamepad are parts that you may have to buy again. Who made the fitted ones is not known for any of the three. The buzzer is an off the shelf part, so choose it by its model.
Whether the display and the gamepad are off the shelf too is not known, so compare the size of the display and the report of the gamepad's receiver before you buy.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,model,references,known_by where=page:hardware/display-and-controls.md -->
| Name | Model | Documents | Known by |
|---|---|---|---|
| Display of the robot (OLED) | Hiwonder's 0.91 inch display module, 128 x 32 dots, SSD1306, board 50 x 20 mm (inferred) | [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-2)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([entry](../overview/references.md#maker-oled-module-manual)); [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([entry](../overview/references.md#maker-oled-module-product-page)) | Hiwonder's document |
| Buzzer of the control board | MLT-8530 (Hiwonder's schematic) | [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([entry](../overview/references.md#huaneng-mlt-8530-data-sheet)); [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([entry](../overview/references.md#maker-schematic)) | Hiwonder's schematic |
| Wireless gamepad with its receiver | unknown (photograph it during the teardown) | [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)); [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([entry](../overview/references.md#maker-ps2-gamepad-product-page)); [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([entry](../overview/references.md#hbiyik-hid-shanwan-source)) | Hiwonder's document |

- **Display of the robot (OLED):** The maker sells the module under the order number 21090039. The maker's pictures show it in the front plate of the body, between the front legs, wired to the control board. The examined robot has one on its front, and it shows three lines (reported by its owner; not photographed yet). Where it sits and how it is held is on rebuild/small-devices-integration.md. After start-up it shows a network name and address that belong to the unit: cover them in photographs.
- **Buzzer of the control board:** A part on the control board. The data sheet listed here is from one manufacturer of this type; which one made the fitted part is not known.
- **Wireless gamepad with its receiver:** It takes two AAA cells, as the maker's picture of them shows. The published firmware file accepts only receivers with the USB numbers 2563:0526 and 2563:0575, and only one of the report layouts known for them (rebuild/small-devices-integration.md). The maker's shop sells a gamepad with a USB receiver under the order number 21090170. By the pictures it has the same case and buttons as the one in the manual, but its middle button is printed ANALOG and the manual's MODE; that it is this one has not been checked, and its shop page says that it works only with the maker's own servo controller. The examined robot's receiver sends the layout that the firmware reads, because its reports at rest arrived as zeros (inferred).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Wiring of every part

Use this table to find the pin or supply behind a part, and the level at which it counts as lit or pressed. `U1` is the control board's microcontroller; a BCM number is the
name by which the computer's programs call a header pin.

<details>
<summary>Color, control, connection and active level of all 17 lights, buttons and other parts</summary>

<!-- BEGIN GENERATED table file=data/hardware/controls-and-lights.yaml columns=name,color,controlled_by,connected_to,active_level,own_program_can_use,known_by -->
| Name | Color | Controlled by | Connected to | Active level | Usable by your program | Known by |
|---|---|---|---|---|---|---|
| Button KEY1 of the expansion board | does not apply | the maker's program `button_scan.py` on the computer, service `button_scan` | pin 22 of the computer's header (BCM 25, gpio13) (inferred) | low | yes (Hiwonder's code) | Hiwonder's code |
| Button KEY2 of the expansion board | does not apply | the maker's program `button_scan.py` on the computer, service `button_scan` | pin 7 of the computer's header (BCM 4, gpio216) (inferred) | low | yes (Hiwonder's code) | Hiwonder's code |
| Light LED1 of the expansion board | blue (Hiwonder's document) | the maker's program `wifi.py` on the computer, service `wifi` | pin 18 of the computer's header (BCM 24, gpio15) (inferred) | low | yes (Hiwonder's code) | Hiwonder's code |
| Power switch S1 of the control board | does not apply | the circuit alone | between J8 pin 1 and VIN | does not apply | no | Hiwonder's schematic |
| Button RST of the control board | does not apply | the circuit alone | reset pin of U1, to ground | low | no | Hiwonder's schematic |
| Button BOOT of the control board | does not apply | the circuit alone | BOOT0 pin of U1, to 3V3 through R35 (10 kohm) | high | no | Hiwonder's schematic |
| Button K1 of the control board | does not apply | the control board's firmware | between PE1 of U1 and ground; R20 (10 kohm) pulls the pin up to 3V3 | low | yes (Hiwonder's code) | Hiwonder's schematic |
| Button K2 of the control board | does not apply | the control board's firmware | between PE0 of U1 and ground; R19 (10 kohm) pulls the pin up to 3V3 | low | yes (Hiwonder's code) | Hiwonder's schematic |
| Light PWR1 of the control board | red (Hiwonder's document) | the circuit alone | 5V5A through R17 (3.3 kohm) | high | no | Hiwonder's schematic |
| Light PWR2 of the control board | red (Hiwonder's document) | the circuit alone | 3V3 through R22 (1 kohm) | high | no | Hiwonder's schematic |
| Light LED1 of the control board | blue (Hiwonder's document) | the control board's firmware, on command of the computer | between 3V3 (through R29, 1 kohm) and PD9 of U1 | low | yes (Hiwonder's code) | Hiwonder's schematic |
| Light LED2 of the control board | unknown (read it from the robot while it is switched on) | nothing | between 3V3 (through R40, 1 kohm) and PD10 of U1 | low | no | Hiwonder's schematic |
| Light LED3 of the control board | unknown (read it from the robot while it is switched on) | nothing | between 3V3 (through R41, 1 kohm) and PD11 of U1 | low | no | Hiwonder's schematic |
| Buzzer of the control board | does not apply | the control board's firmware | PA8 of U1 through the transistor Q3; supplied from 5V | does not apply | yes (Hiwonder's code) | Hiwonder's schematic |
| Display of the robot (OLED) | blue (inferred) | the control board's firmware, on command of the computer | P02 of the control board (inferred) | does not apply | yes (Hiwonder's code) | Hiwonder's document |
| Light of the charger | red or green | the charger alone | inside the charger | does not apply | no | Hiwonder's document |
| Light in each bus servo | unknown (read it from the robot while it is switched on) | the servo; the control board's firmware file has no command for it (Hiwonder's firmware file) | inside the servo | does not apply | no | Hiwonder's document |

- **Button KEY1 of the expansion board:** Read from the program; not pressed on the examined robot. The manual says to hold KEY1 until the light flashes.
- **Button KEY2 of the expansion board:** Read from the program; not pressed on the examined robot.
- **Light LED1 of the expansion board:** The patterns are read from the program. On 2026-12-29 the robot had joined a network and the pin was low, which is the lit state.
- **Power switch S1 of the control board:** Also with the switch off, the battery input and the charger jack stay live, and with the data cable plugged in the computer's USB port keeps the board under voltage, although it may not answer then. The manual places the switch on the right side of the robot. It is a slide switch, type SK22F12/G5 in the drawing, with its two contacts wired side by side. The current it is made for is not known: a dimension drawing of a switch of that name gives none. The manual prints one and the same picture, with the knob at the rear, both where it asks for OFF and where it asks for ON (pages 34 and 37), so do not go by that picture; go by the lights PWR1 and PWR2. On the examined robot the switch is large and easy to reach (reported by its owner).
- **Button BOOT of the control board:** Not tried on the examined robot.
- **Button K1 of the control board:** The robot's driver passes on only the press and the click. Read from the maker's published firmware file. On the examined robot one short press was reported to the computer, and all 24 servos held their places (2026-12-30, another program than the maker's); nothing else was tried. The button is tiny and sits back inside the chassis, so nobody can press it while the robot moves (reported by its owner). Do not plan it as an emergency stop. The examined board probably runs another version than the published file (inferred). Not the button KEY1 of the expansion board.
- **Button K2 of the control board:** It is button 2 on the ROS topic. The robot's driver passes on only the press and the click. What it reports is read from the maker's published firmware file. On the examined robot it was pressed once, for about 2 seconds, on 2026-12-30: the board reported it, and the legs moved, which the firmware file does not explain. A click was not tried. The examined board probably runs another version than the published file (inferred). Not the button KEY2 of the expansion board, which halts the computer.
- **Light LED1 of the control board:** The manual says that a blue light of the control board is on after power-on; its photograph shows one lit in the row of three beside the battery terminal. Read from the maker's published firmware file; not tried on the examined robot. The examined board probably runs another version than the published file (inferred). That file reads the times of a light command one byte later than the maker's library writes them, so with it the light would not follow the times you send. Not the light LED1 of the expansion board.
- **Buzzer of the control board:** Type MLT-8530, loudest at about 2700 Hz by its data sheet. The alarm switches nothing off; it is silent below 4.9 V, so that it does not sound when only the data cable supplies the board. Read from the maker's published firmware file. On the examined robot it beeps very loudly and plays a melody when a program sends the tones (reported by its owner, 2026-12-30 and 2026-12-31); when K2 was held on 2026-12-30 a beep was heard (reported by the person at the robot), but the program that held the port was written to order a tone at that press, so whether the board also made one is not known. No other of the board's own sounds was noted. The examined board probably runs another version than the published file (inferred).
- **Display of the robot (OLED):** The firmware file is written for a display of 128 x 32 dots with the driver chip SSD1306 (address 0x08019539). It redraws every half second. It keeps 24 bytes for a line and does not check the length, so never send more than 23 plain characters. In the maker's pictures the display sits behind a window in the front plate, between the front legs; it is in no packing list, and the examined robot's display has not been looked at. A photograph of it shows private data.
- **Light in each bus servo:** The maker's document numbers the state 0 as on and 1 as off.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### What the firmware expects of the display

A replacement display must match these values, because the firmware never asks what is connected. All come from Hiwonder's firmware file.

<details>
<summary>Display type, font, address, pins and line length</summary>

| Fact | Value |
|---|---|
| Display type | 128 x 32 dots, driver chip SSD1306, set up as the public library [U8g2](../overview/references.md#olikraus-u8g2-source) does |
| Font and lines | U8g2's `u8g2_font_synchronizer_nbp_tf`, base lines at pixel rows 9, 20 and 31; how the picture lies on the glass is on [control board firmware: sensor, display and controls](../rebuild/control-board-firmware-devices.md#display) |
| Address on the I2C bus | `0x3C` (7-bit) |
| Pins | PB10 and PB11 of the microcontroller, shared with the [IMU](imu.md); on the [maker's schematic](../overview/references.md#maker-schematic) sheet 2 this pair leads to socket `P02`, not `P01` |
| Characters in a line | 18 fit in the width; [never send more than 23](../api/using-display-and-controls.md#display) |

</details>

### Not on this robot

The board driver also has topics for motors, hobby (PWM) servos and a radio receiver. This robot has no hardware for them; see
[what looks usable and is not](../api/using-display-and-controls.md#what-looks-usable-and-is-not).

**Next:** [the same parts from a program](../api/using-display-and-controls.md), to write a text, beep or read the gamepad yourself, or
[buses and registers](buses-and-registers.md), for the wires and addresses by which these parts and all others are reached. What else the control board does without the computer is on
[its firmware](../software/control-board-firmware.md).

## Open questions

For the examined robot this spec has no record yet of what the display shows or which lights glow, and nobody has pressed the keys of the expansion board or moved a stick. So check three things on yours:
what the display shows (that the examined robot has one is reported by its owner), which lights are lit after power-on, and whether `KEY2` switches the computer off or only halts it. Until the receiver has been read, nobody can say for certain which gamepad to buy as a replacement.

<details>
<summary>Unknown markings and light colors</summary>

<!-- BEGIN GENERATED unknowns files=data/hardware/controls-and-lights.yaml where=board:control-board -->
**Photograph it during the teardown** (2)

- `data/hardware/controls-and-lights.yaml` control-board-rst, control-board-boot, printed label: two buttons beside the power switch; their print cannot be read in the maker's photograph

**Read it from the robot while it is switched on** (2)

- `data/hardware/controls-and-lights.yaml` control-board-led2, control-board-led3, color: it does not light with the maker's firmware file
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Display:** photograph the front plate between the front legs with the robot on, lines 1 and 2 covered. Its owner reports a display there that shows three lines; the photograph makes that evidence and shows what line 3 reads.
- TODO(teardown-photo): **Display:** the control board's sockets `P01` and `P02` with the display's cable in them, and the display from front and back with any marking, its text covered. This settles the socket, the type and whether it is the module that the maker sells; the firmware file needs `P02`.
- TODO(robot-on): **Lights:** with the robot supported, look at the row of lights beside the battery terminal right after switching on, before any command: which are lit, and in which color? By the firmware file `LED1` is steadily on and the other two stay dark. Note the color of `PWR1` and `PWR2` too, and leave the display out of any picture.
- TODO(robot-on): **Buttons and switches:** with the robot supported and all work saved, hold `KEY2` for two seconds: a beep, then the computer halts. Watch the computer's power light. This settles whether the computer switches off or only halts.
- TODO(robot-on): **Buttons and switches:** photograph the assembled robot from its right side, with a ruler, so that `K1`, `K2` and the switch `S1` can be seen. Its owner reports that `K1` is out of reach on a moving robot and that the switch is easy to reach; the photograph makes that evidence and shows how deep the buttons sit.
- TODO(robot-on): **Gamepad:** plug the receiver into any Linux computer and read its USB numbers with `lsusb`. By the firmware file they are `2563:0526` or `2563:0575`.
- TODO(teardown-photo): **Gamepad:** the gamepad and its receiver with their labels, and the size of the battery cells.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>16 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>10 places cited</summary>

  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/driver/sdk/sdk/button.py get_button_status
  - src/driver/sdk/sdk/led.py on and off
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py set_oled_text

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))

  <details>
  <summary>14 places cited</summary>

  - sheet 2
  - sheet 1, PWR1
  - sheet 1, PWR2
  - sheet 1, LED1
  - sheet 1, LED2
  - sheet 1, LED3
  - sheet 1, RST
  - sheet 1, BOOT, R35 and R6
  - sheet 1, K1
  - sheet 1, K2
  - sheet 2, BUZ1
  - sheet 2, S1
  - sheet 2, BUZ1 and Q3
  - sheet 2, P02

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))

  <details>
  <summary>12 places cited</summary>

  - page 91
  - page 56
  - page 39
  - pages 56 to 59
  - section 1.3.1.1
  - section 1.3.1.2
  - section 1.1.2
  - section 1.3.5.1
  - section 1.3.2.2
  - section 1.2.2.4
  - section 1.3.2.2, photograph of the lights
  - section 1.8.1

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - page 5
  - section 2.10
  - page 71
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>12 places cited</summary>

  - address 0x080087EC
  - address 0x0800FB70
  - address 0x0801146C
  - address 0x08008884, only PD9 is set up
  - address 0x0801147A
  - address 0x0800F42E
  - address 0x0800F390
  - address 0x0800F484
  - address 0x0800F444
  - address 0x08019538
  - address 0x08007F10
  - address 0x0801175E, the list of servo commands

  </details>

- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): pages 9 and 10, commands 33 to 36
- [Hiwonder's display module manual](https://wiki.hiwonder.com/projects/OLED-Display-Module/en/latest/docs/1_OLED_Display_Module_Manual.html) ([details](../overview/references.md#maker-oled-module-manual))
- [Hiwonder's display module schematic](https://drive.google.com/drive/folders/1f4Pgdm6XijGD6d7hDXVE1p-5W8wsKSsq#OLED%20sensor%20schematic.pdf) ([details](../overview/references.md#maker-oled-module-schematic))
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source)): lib/python/Jetson/GPIO/gpio_pin_data.py JETSON_NANO_PIN_DEFS
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [MLT-8530 data sheet](https://datasheet.lcsc.com/datasheet/pdf/429a3f1176f34fa8b02d5f08c113d47d.pdf) ([details](../overview/references.md#huaneng-mlt-8530-data-sheet)): page 2
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [Hiwonder's gamepad with USB receiver](https://www.hiwonder.com/products/ps2-wireless-handle-with-usb-receiver) ([details](../overview/references.md#maker-ps2-gamepad-product-page))
- [Hiwonder's display module in its shop](https://www.hiwonder.com/products/oled-display) ([details](../overview/references.md#maker-oled-module-product-page))
- [ShanWan gamepad: report descriptors](https://github.com/hbiyik/hid-shanwan) ([details](../overview/references.md#hbiyik-hid-shanwan-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
