<!--
title: Supply of the computer
description: "How to feed the computer and test its supply -- a wall supply in place of the battery, what the computer draws at rest and under load, what arrives from a wall supply and from the battery, and how the kernel log shows a supply that is too weak."
part: hardware
status: draft
order: 4
group: Power and wiring
-->
# Supply of the computer

The computer of the robot, a Jetson Nano, lives on 5 V and is the one part that notices when this voltage sags. On the battery the [control board](control-board.md) makes the 5 V. For work at the desk you can feed the computer from a
wall supply of your own. Either way the current passes a cable, two plugs and the board under the computer, and each of them takes a little of the voltage. The computer measures what is left. A weak supply does
not stop it at once, so nothing on the robot warns you. Remember one thing: look into the kernel log before you trust a new supply.

This page rests on readings of the computer's own sensor and log on the examined robot, from 2026-12-28 to 2026-12-31. None was compared with a meter. Most were taken while the robot ran [another system than the maker's](../overview/as-examined.md#readings-under-another-system), and the tables say which. Read first: [power](power.md), for
the way of the current and for what stays live when the switch is off.

<!-- BEGIN GENERATED hazards id=charger-in-computer-socket form=short -->
- HAZARD: Never plug the 12.6 V battery charger into the round supply socket of the computer; that input is made for 5 V. ([full text](power.md#charge))
<!-- END GENERATED -->

## How the 5 V reaches the computer

Follow the supply on the battery. The converter `U6` on the control board makes about 5.2 V, which leaves through the socket `5V5A-OUT`. A cable takes it to the round socket of the computer. From there it goes through the carrier board, the board with the sockets, to the
computer's module. The module asks for 4.75 to 5.25 V, and a chip on it, the power monitor, measures voltage and current right there.

Every ampere costs voltage on this way. So the more the computer works, the less arrives: about 5.2 V with little to do, and about 4.9 V at work on the battery. A wall supply takes the place of converter and socket, and its own weakness adds to the loss.

When the computer takes more than the supply can hold, the chip's guard against too much current raises an alarm (inferred), and the kernel writes it into its log. That is the only sign, because the computer goes on.

How this is known: the way of the current and the 5.2 V from the [maker's schematic](../overview/references.md#maker-schematic), sheets 1 and 2; the limits from the module's [data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) page 34; the voltages measured
([below](#what-arrives-from-the-battery)). That the alarm stands for too much current is inferred from its name and from when it came.

## Run the computer without the battery

For work on the software you do not need the battery: the computer can run from a wall supply of its own, and the servos then have no usable supply. The examined computer ran this way
on 2026-12-28 and 2026-12-29, with the maker's programs running.

On the first day its owner used the robot's own supply cable (reported by its owner). The round plug stayed in the computer, and the USB-C end was moved from the control board's socket `5V5A-OUT` to an outside 5 V source. The data cable
stayed plugged in. **A USB-C source gave nothing. A USB-A socket with an adapter from USB-A to USB-C started the computer.** A USB-C source switches on only when it finds a certain resistor in the plug, and this cable
probably lacks it (inferred), because the control board's socket is live without one. So with this cable plan for a USB-A source, and then [look for alarms](#when-the-supply-is-too-weak-for-the-computer). On the second
day the main switch was off and another supply fed the computer. Its owner called it USB-C power; its rating, the cable and the plug are not recorded.

What to look for in a supply is from documents:

- **Use a 5 V supply.** The computer's module takes 4.75 to 5.25 V and may be damaged above 5.5 V. On NVIDIA's own carrier board the round socket takes a supply of 5 V
  and 4 A with a plug of 5.5 x 2.1 mm, plus in the middle. This robot's carrier board is probably another one, so check its socket before you buy.
- **Measure before you plug in.** Which contact of this robot's socket is plus is not known, and a wrong polarity can destroy the computer. With everything unplugged, find the contact that has 0 ohm to the metal shell of a USB socket: that
  one is ground. Then switch the supply on alone and prove with the meter that its plug gives 4.75 to 5.25 V, plus on the other contact.
- **Unplug the control board's supply cable first,** because nothing may feed power into its other end, the socket [`5V5A-OUT`](power.md#the-computers-supply-can-rise-above-5-v).
- **Do not use a 19 V adapter.** The maker's staff advises one for the computer of the Jetson Orin NX version; on a Jetson Nano it is far too much. For the whole robot the same answer names the battery as the only supply.

The data cable now keeps the control board under voltage, whatever its switch says, but the board may send nothing ([what that means](power.md#what-the-data-cable-keeps-alive)).

**The depth camera and the lidar work in this state,** because both get their supply from the computer's side. With the main switch off they delivered 14.7 pairs of color and depth pictures (14.4 in the first minute) and 9.9 scans a second for an hour, and none was missing. With the maker's programs the lidar's
10 scans a second and the camera's pictures arrived too. What you lose is what comes from the control board on battery power: the servos, the motion sensor and the true battery voltage. So work on pictures and scans needs no battery.

How this is known: the runs were seen on the examined robot ([2026-12-28](../evidence/2026-12-28-power-over-current-alarms/README.md), [2026-12-29](../evidence/2026-12-29-computer-and-container/README.md)), how the cable was plugged is its
owner's report, and the missing resistor is inferred from the one source that gave nothing; the limits of the module from its
[data sheet](../overview/references.md#nvidia-jetson-nano-module-data-sheet) page 34; plug and supply from NVIDIA's [user guide](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide) page 3;
the hour of camera and lidar measured on 2026-12-30 under another system than the maker's ([counts](../evidence/2026-12-30-power-computer-without-battery/README.md)), the
scans and pictures with the maker's programs on [2026-12-29](../evidence/2026-12-29-computer-and-container/ros-graph.json), and that both hang on the computer's supply is inferred from it;
the adapter from [forum topic 348](../overview/references.md#maker-forum-topic-348).

## When the supply is too weak for the computer

Not every supply that starts the computer is good enough, and the computer does not tell you on its own. It runs on, but its kernel, the core of the system, writes this line into its log again and again:

```
soctherm: OC ALARM 0x00000001
```

"OC" most likely stands for over-current (inferred). Count the lines on the computer after some minutes of your usual work (run on the examined robot; it changes nothing):

```sh
dmesg | grep -c 'OC ALARM'
```

The same load gave very different counts on different supplies. Compare yours with these:

| Supply of the computer | Lines in the log |
|---|---|
| USB-A socket of a wall outlet marked 20 W, with an adapter | 59 in a minute with the maker's programs; with the programs stopped 20 in 30 seconds, and two minutes later 10 in 50 seconds |
| USB-A socket of a power bank, same adapter | 5 in the first minutes, then none in a minute at rest; 53 after an hour and a half in which both memories were read out |
| later wall supply, 4.80 to 4.83 V at the computer | none in 20 hours with the maker's programs |
| wall supply of 2026-12-30, about 4.58 V at the computer, under another system than the maker's | 280 in a start of 24 minutes, while a program was being compiled |
| the robot's battery, under another system than the maker's | none in half an hour, with walks |

The load counts as much as the supply. On the wall supply of 2026-12-29, under that other system, none came in 9 seconds with only the processor or only the graphics processor busy. With both at full speed the alarm went off 18593 times in 9 seconds.

If you cannot change the supply, lower the clock of the graphics processor, because that helps at once. This line sets its highest clock to 614 MHz, as a number in Hz. The same value was written to the same file on the examined robot under that other system (kernel 7.2), though not with this line as it stands:

```sh
echo 614400000 | sudo tee /sys/class/devfreq/57000000.gpu/max_freq
```

To undo it, write `921600000` in the same way. If the file is missing, start a program that uses the graphics processor first: after a start of that system the file was not there until one had run. None of this was tried under the maker's system.

The table is from one wall supply that sagged, with all four processor cores busy in every row; that system let them run at up to 1555 MHz, the maker's only at 1479 MHz. The depth camera adds its share: with it running, alarms came at clocks that gave none without it.

| Highest clock of the graphics processor | Alarms in 9 s without the camera | Alarms in about 12 s with the camera | Computing speed with the camera, billion operations a second |
|---|---|---|---|
| 921 MHz | 18593 | not tried | not tried |
| 768 MHz | 0 | 1826 | 139 |
| 691 MHz | not tried | 344 | 128 |
| 614 MHz | 0 | 227 | 114 |
| 460 MHz | not tried | 197 | 86 |
| 76 MHz, without work | 0 | 1 | none |

Going from 768 to 614 MHz cost a fifth of the speed and took away seven of eight alarms; below that little was gained. These are counts of the alarm's interrupts, of which the log holds only a part, so do not compare them with the lines in the table above. They belong to this supply, and on another one they will differ.
The maker's programs probably leave the graphics processor idle, so this concerns programs of your own. What it can compute is on [computer](computer.md#power-mode).

If the lines go on, take a stronger supply or a shorter and thicker cable, or [stop the robot's programs](../software/operations.md#stop-the-robots-programs). Do it before you write much to the memory card, because a supply that fails in the middle of a write can damage the files (advice).
But do not take an empty log as proof of a good supply: none was logged at 4.80 V either, only 0.05 V above the lower limit of the module, nor during short dips to 4.66 V on the battery. Read [the voltage itself](sensors.md#the-computers-own-sensors) to be sure.

The maker's system also keeps the lines of earlier starts, in `/var/log/kern.log`.

How this is known: measured on 2026-12-28 ([counts](../evidence/2026-12-28-power-over-current-alarms/README.md)), 2026-12-29 ([maker's system and loads](../evidence/2026-12-29-power-computer-input/README.md); the clocks and the camera under another system than the maker's) and 2026-12-30
([wall supply and battery](../evidence/2026-12-30-power-on-battery/alarm-counts.txt)). The voltage of the first two supplies was not read. At which voltage or current the alarm comes is not known.

## What the computer draws from a wall supply

The count tells you that a supply is weak; the sensor tells you by how much. Here the computer ran from a wall supply, and each row is another load. Compare the currents with the voltages: the voltage falls as the computer takes more.

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,voltage_mv,voltage_low_mv,current_ma,current_peak_ma where=rail:vdd-ac-bat -->
| Reading | Voltage (mV) | Lowest voltage (mV) | Current (mA) | Highest current (mA) |
|---|---|---|---|---|
| Maker's programs running | 4831 | 4816 | unknown (read it from the robot while it is switched on) | 912 |
| Maker's programs, all four processor cores busy | 4800 | 4792 | unknown (read it from the robot while it is switched on) | 1072 |
| At rest, other system | 4916 | 4856 | 540 | 700 |
| With little to do, other system, two days later | 4896 | does not apply | 488 | does not apply |
| Just after recording the camera's pictures, other system | 4880 | does not apply | 904 | does not apply |
| Graphics processor busy, other system | 4860 | 4800 | 1040 | 1210 |
| Four processor cores busy, other system | 4840 | 4784 | 1180 | 1210 |
| Processor, graphics processor and depth camera busy, other system | 4778 | 4760 | 1690 | 1720 |

- **Maker's programs running:** A second reading six hours later gave 4880 mV and 770 mA on average, 840 mA at most.
- **With little to do, other system, two days later:** The same moment gave 8 mA for the graphics processor and 64 mA for the processor cores.
- **Just after recording the camera's pictures, other system:** The current is worked out from the power, 4.41 W. After a second recording 4776 mV and 3.67 W were read.
- **Processor, graphics processor and depth camera busy, other system:** In a longer run at the same limits, nearly 20 minutes of it under this load, single readings fell to 4520 mV and the power peaked at 8.7 W. The computer ran on.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

That is 2.6 W at rest and 8.1 W in the last row. Two days later single readings gave 2.4 W with little to do, and 4.4 and 3.7 W just after the camera's pictures had been recorded. In the last row only 0.03 V were left above the 4.75 V that NVIDIA asks for. For each ampere the voltage fell by about 0.12 V, from 4.97 or 4.98 V without load. This loss arises in supply, cable and board together, so it
belongs to the wall supply of that day and not to the robot. A day later 4.58 V was read on a wall supply at only 0.75 A. So measure with your own supply and under your own load.

How this is known: measured with the computer's power monitor on 2026-12-29 ([readings](../evidence/2026-12-29-power-computer-input/README.md)); the single readings on [2026-12-31](../evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt); the 4.58 V on [2026-12-30](../evidence/2026-12-30-power-on-battery/alarm-counts.txt). The voltage without load is worked out from a straight line through all readings.

## What arrives from the battery

On the battery, where the control board feeds the computer, more arrives than from that wall supply. The typical voltage is the median of the lowest voltage of each second:

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,voltage_mv,voltage_low_mv,current_peak_ma where=rail:5V5A -->
| Reading | Voltage (mV) | Lowest voltage (mV) | Highest current (mA) |
|---|---|---|---|
| Lying, servos limp, after the start | 5184 | 4864 | 1048 |
| Standing and walking on a box | 4952 | 4864 | 1016 |
| Lying, servos limp, while the depth camera failed | 4952 | 4664 | 984 |
| Standing and walking on tiles, first time | 4888 | 4800 | 1008 |
| Standing and walking on tiles, second time | 4880 | 4744 | 1032 |

- **Lying, servos limp, after the start:** The typical voltage is the median of the lowest voltages of each second; the average current was not kept. The highest of these voltages was 5264 mV. 15 seconds lay above 5250 mV.
- **Standing and walking on a box; Standing and walking on tiles, first time:** The typical voltage is the median of the lowest voltages of each second; the average current was not kept.
- **Lying, servos limp, while the depth camera failed:** The typical voltage is the median of the lowest voltages of each second; the average current was not kept. The lowest value fell into the seconds in which the depth camera stopped sending and was started again; which came first is not known. Four seconds lay below 4750 mV.
- **Standing and walking on tiles, second time:** The typical voltage is the median of the lowest voltages of each second; the average current was not kept. One second lay below 4750 mV.
<!-- END GENERATED -->

With little to do the computer gets about 5.2 V, which agrees with the resistors of the converter `U6`. At work it gets about 4.9 V. Over all 31 minutes the lowest voltage of a second was 4.99 V on average. It lay between 4.66 and 5.26 V, at up to 1.05 A. It fell below 4.75 V in 5 of 1858 seconds,
and the computer ran on without an alarm. So the robot's own supply carries the computer while the robot walks, but it leaves little room for a large added load. The graphics processor at full load was not tried on the battery.

How this is known: measured with the computer's power monitor on 2026-12-30 and 2026-12-31 under another system than the maker's ([readings](../evidence/2026-12-30-power-on-battery/README.md)). The voltage at the control board's socket itself has not been measured.

## Limits and known problems

The one problem entered here is the one that hides itself:

<!-- BEGIN GENERATED problems page=hardware/computer-supply.md -->
### A supply that is too weak for the computer shows only in the kernel log

- **Affects:** the computer, mostly when it runs from a supply of its own
- **What you see:** The kernel log holds the line `soctherm: OC ALARM 0x00000001` again and again: about once a second with the maker's programs on one weak supply, and thousands of times in a few seconds under full load with another system than the maker's. The computer runs on as if nothing were wrong.
- **Why:** The supply cannot hold 5 V at the current that the computer takes. (inferred)
- **What to do:** Count the lines with `dmesg | grep -c 'OC ALARM'`. If they go on, take a stronger supply or a shorter cable, or lighten the load, before you write much to the memory card.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-power-over-current-alarms/alarm-counts.txt](../evidence/2026-12-28-power-over-current-alarms/alarm-counts.txt); [evidence/2026-12-29-power-computer-input/maker-system.txt](../evidence/2026-12-29-power-computer-input/maker-system.txt); [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt); [evidence/2026-12-30-power-on-battery/alarm-counts.txt](../evidence/2026-12-30-power-on-battery/alarm-counts.txt)
<!-- END GENERATED -->

## Reference

To repeat a reading you need the state of the robot and the instrument.

<details>
<summary>The 13 readings of the computer's 5 V: conditions, instrument and evidence</summary>

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,instrument,conditions,evidence where=rail:vdd-ac-bat notes=no -->
| Reading | Instrument | Conditions | Evidence |
|---|---|---|---|
| Maker's programs running | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. The maker's system with its programs running, robot still; 60 readings in about 6 s. | [evidence/2026-12-29-power-computer-input/maker-system.txt](../evidence/2026-12-29-power-computer-input/maker-system.txt) 17:39, as it runs now |
| Maker's programs, all four processor cores busy | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. As before, with an endless loop on each of the four cores; 130 readings in about 13 s. | [evidence/2026-12-29-power-computer-input/maker-system.txt](../evidence/2026-12-29-power-computer-input/maker-system.txt) 17:39, all four cores busy |
| At rest, other system | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. Under another system than the maker's (kernel 7.2), processor at most 1479 MHz, graphics processor at most 614 MHz. Nothing else running; 25 readings. | [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt) 23:44, rest |
| With little to do, other system, two days later | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-31, computer alone on a wall supply, main switch off. Under another system than the maker's, its own programs running but not used; one value. | [evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt](../evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt) 05:44 |
| Just after recording the camera's pictures, other system | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-31, computer alone on a wall supply, main switch off. Under another system than the maker's, 2.5 s after the camera's pictures had been recorded for about a minute, and while they were being sent over the network; one value. | [evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt](../evidence/2026-12-30-power-computer-without-battery/single-power-readings.txt) 07:32 and 12:10; [evidence/2026-12-30-power-computer-without-battery/README.md](../evidence/2026-12-30-power-computer-without-battery/README.md) |
| Graphics processor busy, other system | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. Under another system than the maker's (kernel 7.2), processor at most 1479 MHz, graphics processor at most 614 MHz. 25 readings. | [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt) 23:44, gpu |
| Four processor cores busy, other system | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. Under another system than the maker's (kernel 7.2), processor at most 1479 MHz, graphics processor at most 614 MHz. 25 readings. | [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt) 23:44, cpu |
| Processor, graphics processor and depth camera busy, other system | the computer's own power monitor (INA3221), not compared with a meter | 2026-12-29, computer alone on a wall supply, main switch off, servos without supply. Under another system than the maker's (kernel 7.2), processor at most 1479 MHz, graphics processor at most 614 MHz. 35 readings. | [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt) 23:44, all; [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt) 20:51 to 21:15; [evidence/2026-12-29-computer-fan-load-and-restarts/load.txt](../evidence/2026-12-29-computer-fan-load-and-restarts/load.txt) processor 1479 MHz, graphics processor 614 MHz |
<!-- END GENERATED -->

The same for the readings on the battery:

<!-- BEGIN GENERATED table file=data/hardware/power-measurements.yaml columns=name,instrument,conditions,evidence where=rail:5V5A notes=no -->
| Reading | Instrument | Conditions | Evidence |
|---|---|---|---|
| Lying, servos limp, after the start | the computer's own power monitor (INA3221), not compared with a meter | On the battery, fed by the control board; read about 50 times a second under another system than the maker's, with depth camera and lidar running for part of the time and the graphics processor without load. 2026-12-30, the first 343 s. | [evidence/2026-12-30-power-on-battery/computer-input.csv](../evidence/2026-12-30-power-on-battery/computer-input.csv) 23:52:01 to 23:57:43 |
| Standing and walking on a box | the computer's own power monitor (INA3221), not compared with a meter | On the battery, fed by the control board; read about 50 times a second under another system than the maker's, with depth camera and lidar running for part of the time and the graphics processor without load. 2026-12-30, feet in the air, 111 s. | [evidence/2026-12-30-power-on-battery/computer-input.csv](../evidence/2026-12-30-power-on-battery/computer-input.csv) 23:57:49 to 23:59:39 |
| Lying, servos limp, while the depth camera failed | the computer's own power monitor (INA3221), not compared with a meter | On the battery, fed by the control board; read about 50 times a second under another system than the maker's, with depth camera and lidar running for part of the time and the graphics processor without load. 2026-12-31, 262 s between box and floor. | [evidence/2026-12-30-power-on-battery/computer-input.csv](../evidence/2026-12-30-power-on-battery/computer-input.csv) 23:59:46 to 00:04:07 |
| Standing and walking on tiles, first time | the computer's own power monitor (INA3221), not compared with a meter | On the battery, fed by the control board; read about 50 times a second under another system than the maker's, with depth camera and lidar running for part of the time and the graphics processor without load. 2026-12-31, 109 s. | [evidence/2026-12-30-power-on-battery/computer-input.csv](../evidence/2026-12-30-power-on-battery/computer-input.csv) 00:04:13 to 00:06:01 |
| Standing and walking on tiles, second time | the computer's own power monitor (INA3221), not compared with a meter | On the battery, fed by the control board; read about 50 times a second under another system than the maker's, with depth camera and lidar running for part of the time and the graphics processor without load. 2026-12-31, 162 s. | [evidence/2026-12-30-power-on-battery/computer-input.csv](../evidence/2026-12-30-power-on-battery/computer-input.csv) 00:16:40 to 00:19:21 |
<!-- END GENERATED -->

</details>

**Next:** [Sensors](sensors.md#the-computers-own-sensors) gives the command that reads the voltage; [wiring harness](../rebuild/wiring-harness.md#supply-of-the-computer) tells how to make or buy the supply cable.

## Open questions

Nobody has yet measured at the control board's socket, and nobody has loaded the computer fully on the battery. Until then do not plan a large added load on this supply.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Run the computer without the battery:** repeat it with photographs of the supply's label, the cable and its plugs: the supply of 2026-12-29 is not recorded, and how the cable was plugged on 2026-12-28 rests on the owner's word.
- TODO(robot-on): **What arrives from the battery:** measure the voltage at the control board's supply output to the computer with a meter, at rest and at work, and read the computer's own sensor on the battery with processor, graphics processor and camera at full load.
- TODO(robot-on): **When the supply is too weak for the computer:** find the voltage and the current at which the alarm begins, with a laboratory supply that shows both.
- TODO(robot-on): **When the supply is too weak for the computer:** under the maker's system, see whether `/sys/class/devfreq/57000000.gpu/max_freq` exists, and whether a lower number in it lowers the clock of the graphics processor and the count of alarms.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheets 1 and 2
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.1.2
- [Forum topic 348: battery ratings](https://forum.hiwonder.com/t/rospider-jetson-orin-nx-recommended-bench-power-supply-for-development/348) ([details](../overview/references.md#maker-forum-topic-348))
- [Jetson Nano module data sheet](https://openzeka.com/en/wp-content/uploads/2022/08/JetsonNano_DataSheet_DS09366001v1.1-1.pdf) ([details](../overview/references.md#nvidia-jetson-nano-module-data-sheet))
  - page 34
  - table 28
- [Jetson Nano developer kit user guide](https://developer.download.nvidia.com/embedded/L4T/r32-3-1_Release_v1.0/Jetson_Nano_Developer_Kit_User_Guide.pdf) ([details](../overview/references.md#nvidia-jetson-nano-developer-kit-user-guide)): page 3

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
