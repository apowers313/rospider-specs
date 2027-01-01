<!--
title: The control board's firmware
description: "The program inside the control board -- what it does by itself, which commands it carries out, the file the maker publishes, how it would be written to the board, and where related source code is."
part: software
status: draft
order: 9
group: From power-on to the last program
-->
# The control board's firmware

The firmware is the program inside the [control board](../hardware/control-board.md). It turns the computer's packets (short messages of
bytes) into commands for the 24 servos, and it reports battery, motion sensor, buttons and gamepad back to the computer. Every movement
depends on it, because no servo is wired to the computer. At the other end of the USB cable sits its partner, the board driver
(`/ros_robot_controller`). Remember one consequence: the firmware carries out orders, but it does not look after the robot. It does not lower
the robot when the battery runs low, and it does not stop the servos when the computer falls silent.

This page describes the finished file that the maker publishes, read by examining its bytes, because the source is not public. **The examined
board probably runs another version (inferred), and the file does not fit the maker's own programs**
([comparison](#the-published-file-and-the-examined-board)). On the examined robot the reports of the battery, the motion sensor and the gamepad, the answers to requests and the
walking were seen. Later came two presses of a button, the release and hold of servos, and the answer for a servo that is not there. Tones of the buzzer were heard (reported by its owner), and most likely
[the alarm, once](../hardware/power.md#voltages-at-which-something-happens). The light, the display and the other failures were not tried, and nothing was written to a board.

You do not need this page to program the robot: the commands are on
[control board serial protocol](../api/control-board-serial-protocol.md). To write a firmware of your own, use
[control board firmware design](../rebuild/control-board-firmware-design.md), which describes the inside step by step and says which behavior a copy needs.

<!-- BEGIN GENERATED hazards id=flashing-control-board form=short -->
- HAZARD: Do not write firmware to the control board, not even the file that the maker publishes for the ROSpider. ([full text](../hardware/control-board.md#firmware-start-up-mode-and-recovery))
<!-- END GENERATED -->

The drawing shows the jobs inside the firmware and the parts they serve; the small names are the firmware's own. The computer stands in it twice, at the top as the sender
of commands and at the bottom as the receiver of reports. Note that only one job talks to the servos.

```mermaid
flowchart TB
  PC1["Computer"] -->|commands| RX
  BAT["Battery, buttons"] ---> TIM
  IMU["Motion sensor"] ---> IMUT
  PAD["Gamepad receiver"] ---> USB
  subgraph FW ["Firmware"]
    RX["Carry out commands<br/><small>packet_rx_task</small>"]
    TIM["Timers<br/><small>Tmr Svc</small>"]
    IMUT["Read the sensor<br/><small>imu_task</small>"]
    USB["Read the gamepad<br/><small>USBH_Queue</small>"]
    OLED["Draw the display<br/><small>oled_task</small>"]
    TX["Send to the computer<br/><small>packet_tx_task</small>"]
  end
  RX -->|text| OLED
  RX -->|light, tone| TIM
  RX -->|replies| TX
  RX <----> SERVO["24 servos"]
  TIM -->|voltage| OLED
  OLED --> DISP["Display"]
  TIM ---> LIGHT["Light, buzzer"]
  TIM --> TX
  IMUT --> TX
  USB --> TX
  TX -->|reports, replies| PC2["Computer"]
```

## How the firmware runs, from power-on to power-off

Follow the board from the moment it gets power. The firmware is a set of small jobs, called tasks. They take turns under FreeRTOS, a small
real-time system, which is a program that decides which job runs next. Each task sleeps until there is work for it, and the more urgent one goes first.

At power-on the light `LED1` goes on. Then `app_task` sets up the buzzer, the buttons and the servo bus, the one wire that all servos share. Another task,
`defaultTask`, starts the USB socket into which the gamepad's receiver is plugged. No servo gets a command, so the first
movement of the robot comes from the computer.

From now on the board reports, whether anybody listens or not. A timer measures the battery and orders the beeps when it is low. `imu_task` reads the motion sensor each time the
sensor signals. `packet_tx_task` sends the results to the computer, and `oled_task` draws the display.

Then the robot's programs start on the computer, and through the board driver they send the first move. `packet_rx_task` takes the packet and commands the servos one after another. While
it works through a command to many servos it does not take the next packet.

At the end the computer halts, or its cable is pulled. The firmware does not notice, and the servos keep their last command until the
power goes. The firmware has stored nothing, so the next start is the same as the first.

This has three consequences:

- The computer has to watch the battery itself, because the board only beeps; see [power](../hardware/power.md#reading-the-battery-from-a-program).
- A program that ends leaves the servos as they are and under power. So bring the robot onto a support before you end the robot's programs.
- Light, buzzer and display start afresh after each power-on. A servo's ID, offset and limits survive, because they are kept in the servo.

How this is known: Hiwonder's firmware file (the task table and addresses are under [tasks](#tasks-and-timers)). That nothing is stored rests on the
search of the whole file: no code that writes the chip's flash memory was found. That the servos go on holding was also measured: after the robot's programs were stopped on
2026-12-28, all 24 still reported their [holding force](../api/servo-control.md#holding-force) on.

## What the board does by itself

Much of that run happens without a command from the computer. The table goes through it once more, for the moment when you see a light, hear a beep or have a fault and want to know whether the
firmware is behind it.

| Situation | What the firmware does |
|---|---|
| Power on | Lights `LED1` and leaves it on until the first light command arrives. No sound, and no command to a servo |
| After that | Reports the battery voltage about once a second and each reading of the motion sensor to the computer, asked or not |
| A button, `K1` or `K2`, is clicked | Reports it and beeps once (2000 Hz, 50 ms). Nothing else |
| `K2` is held for about 2 seconds | By the published file: only reports it. The examined board reported it too, but **its legs then moved for about 7 seconds**; see below |
| The battery stays below 9.6 V for about 10 seconds | Beeps five times (1900 Hz, 0.8 s on, 0.2 s off), and again about every 10 seconds. **It does not stop, lower or release the servos** |
| The supply is below 4.9 V, as on USB power alone | Stays silent |
| The computer is silent or its cable is pulled | Nothing. No code was found that watches for it, so the servos keep their last command |
| The firmware crashes | Stays stopped until the board is reset: no use of either watchdog of the chip was found |

The battery row matters most: series of five beeps are the only warning, and nothing but more beeps follows.

<!-- BEGIN GENERATED hazards id=low-battery-only-beeps form=short -->
- HAZARD: By the published firmware file the control board only beeps on a low battery; nothing switches off or lowers the robot. ([full text](../hardware/power.md#voltages-at-which-something-happens))
<!-- END GENERATED -->

The examined robot did one thing that this file does not explain. After button `K2` was held, its legs moved although no program had ordered it, so its board probably runs another
version of the firmware:

<!-- BEGIN GENERATED hazards id=button-k2-moves-legs -->
- HAZARD: **Holding button K2 on the control board can make the legs move.** Do not hold button `K2` of the control board while the servos have power. The legs moved as in walking although the program at the serial port had sent no new angle, so the motion most likely comes from the control board itself. A program that does not expect it cannot prevent it, and it loses sight of the joints, because meanwhile most questions to the servos bring no value. Hands or cables near the legs can be caught. Leave `K2` alone. A short press of `K1` was tried, and nothing moved; a long press of `K1` was not tried. To recover: Keep away from the legs. The motion ended by itself after about 7 seconds. The power switch ends it at once, but then the robot drops. Afterward the legs stand in another stance than before, so read all positions before you order the next move. One press on one robot, on a box. That the board orders the motion is inferred. The published firmware file holds no such reaction to a button, so the examined board probably runs another version. (Known by: measured.)
<!-- END GENERATED -->

All 18 leg joints took part, while arm and gripper stayed still. For about 5 seconds the legs stepped with a beat of about 0.6 seconds, and then faster and about 3.6 times as strongly until the end. Hips swung by up to 15 degrees from their place, upper legs rose by up to 12 degrees, and lower legs moved by up to
12 degrees. Each joint was read only 5 to 12 times meanwhile, so the real way may be longer. The servos worked hard even with the feet in the air: the battery voltage fell from 11.18 to 10.73 V and came back afterward. Keep as much room around the legs as for a walk.

The legs do not return to where they stood. They came to rest in a stance that is not the maker's [standing pose](../hardware/servos.md#which-way-a-joint-moves-and-where-it-stands), and that no program had ordered:

| Leg joint | Count at rest, left and right | Standing pose, left and right |
|---|---|---|
| Hip | front 460 and 540, middle 500 and 501, rear 541 and 458 | front 470 and 530, middle 500 and 500, rear 530 and 470 |
| Upper leg | 321 to 327 and 668 to 677 | 320 and 680 |
| Lower leg | front and rear 627 and 369 to 373, middle 651 and 346 | 660 and 340 |

By the lengths of the legs the front and rear feet then stand about 16 mm farther out than before, the middle feet about 5 mm, and the body as high as before (worked out, not measured). So a program must not go on from the last positions that it sent. Let it read all 18 positions first and order the standing pose slowly from there.

While the legs move, a program at the serial port is nearly blind. In those 7 seconds 386 questions to the servos brought no value, and only about 19 positions a second came in place of 300. The reports of the motion sensor went on at their full rate, so the board and its cable were not stuck. This fits a board that
uses the servo bus for orders of its own (inferred). So do not trust a joint's position in this time, and do not take the servos for broken: afterward all answered again.

How this is known: measured once, on 2026-12-30, with the robot on a box and on its battery, while [another program than the maker's](../overview/as-examined.md#readings-under-another-system) held the port: the [leg angles](../evidence/2026-12-30-button-k2/README.md) and [what the board still answered](../evidence/2026-12-30-control-board-after-k2/README.md), with the ranges, the beat, the battery and the stance at the end. That the stance is stored in the board is inferred. The long
press reached that program as the report 0x06 with the button 2 and the event 0x02 (inferred; the bytes were not recorded).

Any other beep is ordered by the computer. An example is the single beep about 100 seconds after the robot's programs were started; see
[start-up](startup.md#how-to-tell-that-the-robot-is-ready).

The firmware also draws three lines of text on the display. Lines 1 and 2 show what the computer sends, and the firmware writes the battery voltage into
line 3 itself. What the lines show, the type of the display and its limits are on
[display and controls](../hardware/display-and-controls.md#display).

How this is known: [Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware), at these places in the microcontroller's memory, in the
order of the table: 0x080087E4 and 0x0800EF64; 0x0800F0D4 and 0x0800FAF6; 0x0800F38C; 0x0800F16E; 0x0800F196; 0x080113C0; 0x08007E00.

## Which commands it carries out

Everything else the board does only when the computer asks. The board driver asks through the maker's library, which can send more kinds of command than this firmware has code for.
The firmware carries out four: light, buzzer, servos and text. In two of these, light and servos, it looks for the numbers in other places than the library puts them. The table shows for each kind
whether it can have an effect; the number is the one that stands in the packet.

| Number | Kind of command | In this firmware |
|---|---|---|
| 1 | Light | Carried out, for light 1 only; the times are expected one byte later than the maker's library puts them |
| 2 | Buzzer | Carried out |
| 3 | Motor | Ignored without a reply |
| 4 | Hobby (PWM) servo, a small servo steered by the width of a pulse | Ignored without a reply. The examined board did answer requests for its state; see [below](#the-published-file-and-the-examined-board) |
| 5 | Serial bus servo | Carried out, but the fields of a move command are expected in other places than the maker's library puts them |
| 10 | Text on the display | Carried out, for lines 1 and 2 |
| 11 and above | Used by other robots of the maker | Refused |

An ignored command gives no error, so a program cannot tell from silence that the board lacks the code. This matters most for kind 4: with this firmware a request about a hobby servo would leave the maker's library
[waiting forever](../hardware/control-board.md#known-limits). There is also no command that asks for the firmware's version.

If you order a light or a tone, know that their times are kept in steps of 30 ms, because a timer looks at both only that often.

How a program uses the display, the buzzer, the lights and the buttons is on [its own page](../api/using-display-and-controls.md). The bytes of each command are on
[control board serial protocol](../api/control-board-serial-protocol.md#command-index).

How this is known: Hiwonder's firmware file (0x080113C0, where the four commands are entered; 0x080115D4, the check of the number; 0x0801149C, the light's times).

## The published file and the examined board

A firmware that misreads the move commands of the maker's own library could send servos to wrong positions, and yet the examined robot walks with that library. So is the file what the robots really run? The board cannot be asked for its version, so
its answers and its behavior were compared with the file. Three points differ. One is the motion of the legs after `K2` was held, told [above](#what-the-board-does-by-itself). The table shows the other two; bytes are counted from 0 behind the packet's length:

| Point | Examined board, 2026-12-28 | Published file |
|---|---|---|
| Request for position and offset of the hobby servos 1 to 4 | Answered every time, in two readings: position 1500, offset 0 | No code for this kind of command, and nothing in the file sets a position of 1500 |
| A command to move servos, as the maker's library sends it: time at bytes 1 and 2, number of servos at byte 3, then 3 bytes for each servo | Carried out: the robot walks | Reads the time at bytes 2 and 3, the number at byte 4, and 4 bytes for each servo from byte 6 on |

So the board probably holds another version (inferred). The second row is the one that matters: with the published file in the board, the robot's own programs could
send servos to wrong positions. This is why the file is not a spare copy of what your board holds.

The first row is only a clue. A program gains nothing from it, because the ROSpider's control board has no socket for hobby servos. But other firmware of the maker's board family does have code for this
command and starts those servos at 1500 ([firmware source for board version 1.2](../overview/references.md#maker-rrc-v1-2-firmware-source)).

In everything else that was compared the two agree: the serial speed, the form of the packets, the battery report every 1.05 s and the gamepad report. They also agree on the two packets that
[release a servo and make it hold](../api/control-board-serial-protocol.md#releasing-and-holding-the-names-are-reversed), the status -1 when a servo does not answer, and the buzzer command, which sounds (reported by the robot's owner).
About 114 motion sensor packets a second arrived, which fits the 112.1 a second that the file sets. What else this page describes, such as the light, the display and the voltage of the alarm, was not compared, so test on your board what you rely on.

Only reading the chip can settle which version it holds; the [next section](#writing-the-firmware-to-the-board) says what that involves.

How this is known: the board's answers were measured with the robot's programs stopped, and its walking was seen on the robot; the file's side is from 0x080113C0 and 0x080117DE to 0x080117F8.
The [battery's rhythm and the silent servo](../evidence/2026-12-30-control-board-timing/README.md) and the [release and hold](../evidence/2026-12-30-servo-holding/README.md) were measured on 2026-12-30 with another program than the maker's.

## Writing the firmware to the board

Reading the chip and writing to it use the same ways in, so this section covers both. You need it only for a board that no longer works, or to save the program that a board holds. To program the robot you need neither.

HAZARD: Do not write anything to the board except a copy that you read out of this same board before.
If the board no longer works and you have no copy, write nothing and ask Hiwonder which file fits it; the published file is no safe substitute.
The published file is probably not the version your board was delivered with, and with it the board would misread the move commands of the robot's own programs and could
send servos to wrong positions. A write replaces the whole program, and a failed or wrong one leaves a robot that cannot move. Nobody commands the servos from the moment the board restarts, so put the body on a stand and support
the arm first.

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

### The ways into the chip

To take a new program, the microcontroller has to leave the firmware and start its loader. The loader is a small program in the chip's own fixed memory, so it is there even after a failed write. The chip
starts it in place of the firmware if the pin `BOOT0` is high at a restart.

The drawing shows this and the third state, a crash. Only in the state "Firmware runs" does anybody command the servos.

```mermaid
stateDiagram-v2
  loader: Loader waits for a new program
  runs: Firmware runs
  stopped: Firmware stopped
  [*] --> runs: power on
  runs --> stopped: crash
  stopped --> runs: button RST
  runs --> loader: restart with BOOT0 high
  loader --> runs: restart with BOOT0 low
```

The board offers three ways to the chip, none of them tried on the robot. The first two start the loader. The third goes through a debug probe, a small tool that
[controls the chip from outside](../hardware/control-board-microcontroller.md#debug-access).

| Way | How | Needs |
|---|---|---|
| Over the normal USB data cable | DTR and RTS, two control lines of the serial chip that a program on the computer can switch, drive the chip's reset and its start-up pin `BOOT0` through two transistors | nothing opened |
| By hand | Hold the button `BOOT`, press and release `RST`; the chip then starts its built-in loader | access to the board |
| Debug header `J1` | Pin 1 is 3.3 V, 2 ground, 3 `SWDIO`, 4 `SWDCLK` | a debug probe |

The first way has a side effect: any program that opens the port wrongly can put the board into the loader, where it is silent (not tried on the robot).

<!-- BEGIN GENERATED hazards id=serial-port-reset-lines form=short -->
- HAZARD: Opening the control board's serial port the wrong way can stop the board. ([full text](../api/control-board-serial-protocol.md#link-settings))
<!-- END GENERATED -->

How this is known: [Hiwonder's schematic](../overview/references.md#maker-schematic) sheet 1 for the ways; ST's notes on the
[start-up mode](../overview/references.md#st-stm32-boot-mode-application-note) and the
[serial loader](../overview/references.md#st-stm32-usart-bootloader-application-note) for the loader; that it works on the ROSpider is inferred.

### What the maker and others describe

Which way the maker uses for the ROSpider itself is not known. Beside the published file lies a Windows program, ATK-XISP, that writes STM32 chips over a serial port, but no
instructions for the ROSpider were found in its manual or folder.

For its general-purpose control board, a different board, the maker describes the steps in
[loading a program](../overview/references.md#maker-rrc-program-loading-lesson) pages 4 to 7. They use a USB cable to the socket marked
`UART1`, 115200 baud, and in the writing program the choice that resets the chip with the line DTR low and enters the loader with RTS high.

For Linux, somebody has published how to save, compare and write the program of the maker's smaller "Lite" board over the USB cable
with the free program `stm32flash`: [reading and writing the Lite board](../overview/references.md#hmarthens1-rrc-lite-firmware-lab).
The Lite's circuit for this is drawn like the ROSpider's, so the way could work here too (inferred, not tried on the robot). Two of its warnings matter here as well:

- The chip may be protected against reading. Taking the protection off erases the whole program. Whether the examined board is protected is not
  known.
- A program that opens the port with RTS on holds `BOOT0` high. If the board restarts at that moment it stays in the loader, silent,
  until it is restarted with the port closed.

Never load a file made for another board, also not one for the maker's general-purpose board. On that board the servo bus is switched the
opposite way round, the computer is on another serial port, and older versions have another crystal, the part that sets the chip's clock.

How this is known: the documents linked above; the differences of the general-purpose board from its [firmware source for board version
1.2](../overview/references.md#maker-rrc-v1-2-firmware-source) and the [control board](../hardware/control-board.md#firmware-start-up-mode-and-recovery) page.

## Where related source code is

If you want to understand the firmware rather than replace it, source code of related boards helps. The source of the ROSpider's own firmware was not found in public.
These are the nearest relatives, and which of them it was made from is not known. The Mini, the Lite and the general-purpose board are other control boards of the maker. Pick a row by the part you want to understand.

| Source | What it helps to understand | What differs |
|---|---|---|
| [Mini firmware](../overview/references.md#jacksonw1025-rrc-mini-firmware-source), the maker's, published by somebody else | The display, the display command, the tasks | Wheel motors, another motion sensor, other alarm tone |
| [General-purpose board, version 1.2](../overview/references.md#maker-rrc-v1-2-firmware-source), published by the maker | Servo bus, battery, buttons, gamepad | No display; servo bus switched the opposite way |
| [Lite firmware](../overview/references.md#grzegorzewskiszymon-rrc-lite-firmware-source), the maker's, published by somebody else | Buttons, lights, I2C made by software | Servo bus on other pins, wheel motors |
| [SensorLib](../overview/references.md#lewisxhe-sensorlib-source), a public library | How the motion sensor is set up | Not the maker's |

The Mini and the Lite firmware state no license: read them, copy nothing. A statement about one of
these boards is not a statement about the ROSpider's board. The maker's own lessons on the
general-purpose board are in its [tutorial folder](../overview/references.md#maker-rrc-tutorial-folder).

The finished [factory firmware for board version 1.2](../overview/references.md#maker-rrc-v1-2-factory-firmware) has the same display task and alarm
tone as the ROSpider's file, but no source. It is of use for comparison only: never load it on a ROSpider.

How this is known: the linked sources and Hiwonder's firmware file.

## Reference

These tables identify the published file and name its inner parts. You need them to compare a file or a chip with what this page describes.

### The published file

Only a checksum identifies the file, because it holds no version, date or author. Compare yours before you rely on this page.

| Property | Value |
|---|---|
| Name | `ROSpiderControllerM4.hex` |
| Where | [Hiwonder's download folder](../overview/references.md#maker-download-folder), under "2. Softwares", "4. Firmware Download Tool" |
| Size | 295853 bytes as a text file in Intel HEX form; 105168 bytes of program |
| SHA-256 of the file | `d5cac1d133d90ec6110f015cfd20cb748b33c4870a4348913efe112984a1e923` |
| SHA-256 of the program in it | `62b60bc81e36935ceff8ce02f92728631e3760acb838da042e1d91c93fc0ae21` |
| Place in the chip's memory | 0x08000000 to 0x08019ACF, one block |
| Which robots | The folders for the Jetson Nano and the Jetson Orin editions hold the same file |

The file is linked here, not stored. It is made for the STM32F407 microcontroller.

How this is known: computed from the file on 2026-12-29; the chip from [Hiwonder's schematic](../overview/references.md#maker-schematic) sheet 1
([STM32F407 data sheet](../overview/references.md#st-stm32f407-data-sheet)).

### Tasks and timers

These are the tasks of the drawing at the top and the few that it leaves out. The priority decides which one runs when two have work, and the higher number goes first. So the
motion sensor's task comes before all others, and the timers come last. FreeRTOS counts time in 1000 ticks a second.

| Task | Job | Priority |
|---|---|---|
| `imu_task` | Waits for the motion sensor's signal, reads it, reports it | 32 |
| `packet_rx_task` | Carries out the computer's commands, one at a time | 24 |
| `packet_tx_task` | Sends reports and replies to the computer | 24 |
| `app_task` | Sets up servo bus, light, buzzer and buttons, then sleeps | 24 |
| `USBH_Queue` | Serves the USB socket and with it the gamepad's receiver | 24 |
| `sbus_rx_task`, `bluetooth_task` | For a radio receiver and a Bluetooth module, which the schematic does not show | 24 |
| `oled_task` | Draws the display | 16 |
| `defaultTask` | Starts the USB host at power-on, then does nothing | 16 |
| `Tmr Svc` | Runs the four timers | 2 |

The timers look at buttons, light and buzzer every 30 ms and at the battery every 50 ms.

How this is known: Hiwonder's firmware file (task table at 0x08018BBC, USB task at 0x0800BD56, timer task at 0x0801815C, timers at 0x0800EF98).

### Parts of the microcontroller in use

Look here if you trace a signal from a pin to the job that uses it. All pins of the chip in use are on
[control board microcontroller](../hardware/control-board-microcontroller.md#microcontroller-pins-in-use).

<details>
<summary>The parts of the microcontroller that the firmware uses, with pins and settings (8 rows)</summary>

| Part | Pins | Set to | For |
|---|---|---|---|
| USART1 | PA9, PA10 | 1000000 baud | the computer |
| USART6 | PC6, PC7 | 115200 baud | the servo bus |
| Outputs | PE7, PE8 | PE7 high to send, PE8 high to listen, both low when idle | the direction of the servo bus |
| I2C made by software | PB10, PB11 | address 0x3C for the display | motion sensor and display |
| Interrupt input | PB12 | rising edge | the motion sensor's signal |
| Analog input | PB0 | read every 50 ms | the battery voltage, over a divider by 11 |
| Output | PD9 | low is on | the light `LED1` |
| USB host | PB14, PB15 | host | the gamepad's receiver |

</details>

Two things on the board stay without service. The lights `LED2` and `LED3` and the second I2C socket, `P01`, are in the schematic, but the firmware does not
prepare their pins. A display or sensor plugged into `P01` would therefore not be served.

The USB socket serves a gamepad only if its receiver reports the USB vendor 2563 and the product 0526 or 0575 (hexadecimal). How the motion sensor is set is on
[IMU](../hardware/imu.md).

How this is known: Hiwonder's firmware file (USART1 at 0x08008E18, USART6 at 0x08008E8C, battery at 0x0800EFE8, pin set-up at 0x080087CE, gamepad at 0x0800AED0); the pins' purposes from the
schematic, sheet 1 and sheet 2.

### Off the shelf or custom

The firmware is the maker's own program, with two public parts in it, the real-time system and a [display library](../overview/references.md#olikraus-u8g2-source). Only the finished file is published, not the source, and
which version your board holds is not known.

<details>
<summary>The firmware in the list of components (1 row)</summary>

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,origin,public_design,known_by where=page:software/control-board-firmware.md notes=no -->
| Name | Made by | Origin | Source or design public | Known by |
|---|---|---|---|---|
| Firmware of the control board | Hiwonder | custom (Hiwonder) | no | Hiwonder's firmware file |
<!-- END GENERATED -->

</details>

**Next:** this is the last program of the chain, so go on with [network](network.md), to log in and work with the robot, or with
[control board serial protocol](../api/control-board-serial-protocol.md), to talk to the firmware from a program.

## Open questions

The main gap is which version your board holds. Until somebody reads a chip or the maker answers, treat this page as the description of a close relative of your board's program, and do not count on
having a safe file to restore a board from.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The published file and the examined board:** on a stand, arm supported, the robot's programs and `button_scan.service` stopped and the owner present, read the chip's 512 KiB without writing and compare the first 105168 bytes with the checksum on this page. It shows how the board's version differs from the published file and whether the chip is protected against reading. If the read is refused, stop there: the chip is protected, and any option that takes the protection off erases the program that drives the servos. The board restarts, and nothing commands the servos meanwhile. To go back, close the port and press `RST`; if the board stays silent, switch the robot off, pull the data cable and switch on again.
- TODO(ask-maker): **The published file and the examined board:** the version and date of the file, a list of changes, and which version the robots are delivered with; the examined board answers requests for hobby servos and takes the move commands of the maker's library, the file does neither.
- TODO(ask-maker): **Writing the firmware to the board:** the maker's own procedure for the ROSpider, and whether it is needed after an exchange of the board.
- TODO(ask-maker): **Where related source code is:** whether the source will be published, and under which license.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>18 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position (time at bytes 1 and 2, number at byte 3, servos from byte 4)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheet 1
  - sheet 1, buttons BOOT and RST
  - sheet 1, serial download circuit and buttons
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.3.1.1
- [Hiwonder's download folder](https://drive.google.com/drive/folders/16146f_RCAapVrkL4OKF5-CwgUN1dSrgG?usp=sharing) ([details](../overview/references.md#maker-download-folder))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x08008E18 (USART1)
  - address 0x080117DE (move command: time at bytes 2 and 3, number at byte 4, servos from byte 6)
  - address 0x0800F16E
  - address 0x080113C0
- [Sister board: download folder](https://drive.google.com/drive/folders/1XBL2pdDXOVoiNNGgitFoBGrAt86nP8Ex) ([details](../overview/references.md#maker-rrc-tutorial-folder))
- [Sister board: loading a program](https://drive.google.com/drive/folders/1UEWBc_WsQfAEktpN9uxKva2REhd_cugR#Lesson%203%20Project%20Compilation%20and%20Download.pdf) ([details](../overview/references.md#maker-rrc-program-loading-lesson)): pages 4 to 7
- [Sister board v1.1: lessons and source](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t) ([details](../overview/references.md#maker-rrc-v1-1-lesson-sources))
- [Sister board v1.2: firmware source](https://drive.google.com/drive/folders/1aiteOKENV2LRGudNa0ktd-nDvCHS4nhR#RosRobotControllerM4-armclang.rar) ([details](../overview/references.md#maker-rrc-v1-2-firmware-source))
- [Sister board v1.2: factory firmware](https://drive.google.com/drive/folders/1Tv_p8UivuweyRRbqFKGUDKg1OQ-9QI7N#RosRobotControllerM4.hex) ([details](../overview/references.md#maker-rrc-v1-2-factory-firmware))
- [STM32F407 data sheet](https://www.st.com/resource/en/datasheet/stm32f407vg.pdf) ([details](../overview/references.md#st-stm32f407-data-sheet))
- [STM32 boot mode note (AN2606)](https://www.st.com/resource/en/application_note/cd00167594-stm32-microcontroller-system-memory-boot-mode-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-boot-mode-application-note))
- [STM32 serial loader note (AN3155)](https://www.st.com/resource/en/application_note/cd00264342-usart-protocol-used-in-the-stm32-bootloader-stmicroelectronics.pdf) ([details](../overview/references.md#st-stm32-usart-bootloader-application-note))
- [SensorLib](https://github.com/lewisxhe/SensorLib/tree/v0.2.1) ([details](../overview/references.md#lewisxhe-sensorlib-source))
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [Community copy of the maker's Mini firmware](https://github.com/JacksonW1025/JetAuto_RCM) ([details](../overview/references.md#jacksonw1025-rrc-mini-firmware-source))
- [Community copy of the Lite firmware](https://github.com/GrzegorzewskiSzymon/RosRobotController) ([details](../overview/references.md#grzegorzewskiszymon-rrc-lite-firmware-source))
- [Reading and writing the Lite board from Linux](https://github.com/hmarthens1/rpi5-ros2-rrclite/blob/4991dc22cedf46aa15f900b19e5c4e4ce6d7d5d1/Lab_02/index.md) ([details](../overview/references.md#hmarthens1-rrc-lite-firmware-lab)): (reading protection; written for a related board)

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
