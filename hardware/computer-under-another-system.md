<!--
title: Computer under another system
description: "What a system of your own must set on the computer -- clock limit, memory ranges to leave alone, Wi-Fi power saving, bus numbers, and the temperatures that were seen."
part: hardware
status: draft
order: 8
group: Boards and buses
-->
# Computer under another system

The computer is not tied to the system that the maker ships. It also runs a newer Linux, but that system does not know what the maker's system has set for this board. Three things then go wrong without a warning: the processor runs faster than NVIDIA allows, messages over Wi-Fi arrive late, and a part of the
working memory is missing. The first two have a small remedy; for the third, plan with less memory. If you keep the maker's system, you need none of this page, and the [computer](computer.md) page is the one to read. If you build your own, set the clock limit first, because the one failure with damaged data happened without it.

What this page rests on: [readings under another system](../overview/as-examined.md#readings-under-another-system) of one robot from 2026-12-29 to 2026-12-31. Its computer ran Ubuntu 26.04 with the Linux kernels 7.2.11 and 7.3.11 on a wall supply, and the servos had no supply. None of the maker's programs ran. Read first: [computer](computer.md).

## How another system came to run

The maker's system stays as it is; the other one comes from a second memory card. At first that card was in a USB reader, and the running kernel of the maker loaded the new kernel and handed the computer over to it. Later the owner of the examined robot took the maker's card out of the computer's own slot and put the
second card in, and the computer came up with the system on that card (the exchange reported by its owner). The new kernel gets its description of the hardware, the device tree, from the same card.

Two things follow from this. The maker's card is your way back, so keep it untouched. And everything that the maker's device tree and start scripts set must be in yours, or it is not set.

How this is known: the start from the second card in the slot was measured on 2026-12-30 ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/second-card-in-the-slot.txt)).

## Limit the clock of the processor

NVIDIA's system stops the processor at 1479 MHz. Linux's own kernel (7.2.11) offers it 1555.5 MHz, and used it without being asked. Under that kernel a job that packed files stopped once with `xz uncompress failed with error code 9`, which means damaged data.

The failure never came again. Four repeats of the job gave the same file each time, and tests of the processor at 1555 MHz and of 2700 MB of memory found no error. So the cause is not known. The clock is one suspect. The supply is another, because the kernel reported over-current under load that evening.

Set the limit yourself, as administrator, at every start. The limit was used on the examined robot; this line was not run there as it stands:

```sh
echo 1479000 | sudo tee /sys/devices/system/cpu/cpufreq/policy0/scaling_max_freq
```

With this limit the computer got through nearly 20 minutes of [full load](#temperatures-that-were-seen) without a wrong result.

How this is known: measured on 2026-12-29 ([clock limits](../evidence/2026-12-29-computer-clock-and-memory/clock-limits.txt), [failed job and checks](../evidence/2026-12-29-computer-clock-and-memory/packing-job.txt)).

## Switch the power saving of the radio off

The next setting decides how fast the robot answers you. With Linux's driver for the radio, `rtw88_8822ce`, power saving was on by itself, and it held messages back. Sixty messages to the robot and back were timed in each state:

| Power saving | Mean | Longest |
|---|---|---|
| on | 218 ms | 899 ms |
| off | 2.2 ms | 6.0 ms |

A robot steered over Wi-Fi would obey about 0.2 seconds late on average, and at worst almost a second. So switch power saving off at every start; the command was run on the examined robot:

```sh
sudo iw dev wlan0 set power_save off
```

The maker's system has another driver, `rtl88x2ce`. Whether it delays messages too has not been measured.

How this is known: measured on 2026-12-30, with the robot in an existing network and a strong signal ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/wifi-link-and-delay.txt)).

## Join a network and offer one at the same time

With the same driver the radio can do what the maker's program does not: stay in your network and open one of the robot's own beside it. A person without access to your network could then still reach the robot. The driver allows one client and one access point together, but both must be on the same channel.

In a trial of about 16 seconds the robot's own network came up, and the robot was still in the other one when that was looked at once. Three things are needed:

1. **A second interface.** `sudo iw dev wlan0 interface add ap0 type __ap` makes it.
2. **A hardware address of its own for it.** With the address of `wlan0` the system refused to switch the interface on. In the trial it got a random one with the first byte 02, by `ip link set ap0 address`.
3. **The channel of the other network.** `iw dev wlan0 link` prints its frequency; give that to the program that runs the access point, in the trial `wpa_supplicant` 2.11.

The second network depends on the first: if the robot joins a network on another channel, its own must move there too. Alone, the access point also ran, for about a minute. No device joined in the trial with both, so test range and speed before you rely on it.

The maker's driver, `rtl88x2ce`, was not tried.

How this is known: measured on 2026-12-31 ([both at once](../evidence/2026-12-31-computer-radio-two-networks/two-networks-at-once.txt), [access point alone](../evidence/2026-12-31-computer-radio-two-networks/own-network-alone.txt)). That the network must move with the channel follows from the driver's limit to one channel.

## Check the clock of the memory card

The memory card can be slow for one reason alone, the clock of its bus. The maker's card was read at 65 to 70 MB/s in the fast mode SDR104 with a clock of 199.68 MHz, at its beginning and at 20 GiB. With the clock at 35.84 MHz the same card in the same mode gave only 14 to 17 MB/s. So if the card seems slow, look at the clock first.
As administrator, `cat /sys/kernel/debug/mmc0/ios` prints it.

How this is known: measured on 2026-12-29 under Linux 7.2.11 ([speed of the card](../evidence/2026-12-29-computer-fan-load-and-restarts/card-read-speed.txt)). Writing was not measured.

## Memory that the maker's system keeps for itself

Some ranges of the working memory are set aside under the maker's system. This matters if the maker's kernel starts yours, because what it has locked may still be locked (inferred):

| Begins at | Size | What it is kept for |
|---|---|---|
| 0xD7000000 | 0x19000000 (400 MiB) | protected video, `vpr-carveout` |
| 0xB0000000 | 0x200000 (2 MiB) | the [last messages of the kernel](../software/operating-system.md#why-the-computer-last-restarted), `ramoops` |
| 0x83400000 and 0x83410000 | 0x10000 (64 KiB) each | tables for the clock of the working memory, `emc-table` (purpose inferred from the name) |

The first range is the one that costs you something. The newer kernel was told to leave the first two alone, and then had 3472 MiB in all, where the maker's system has 3963. The range for protected video explains 400 of the 491 MiB between them; the rest was not traced. Whether the newer kernel could use that range
was not tried, so plan with the smaller number.

How this is known: measured on 2026-12-29 ([ranges](../evidence/2026-12-29-computer-clock-and-memory/reserved-memory.txt), [memory under the newer kernel](../evidence/2026-12-29-computer-clock-and-memory/memory-under-another-kernel.txt)).

## Find a bus by its address, not by its number

Programs that read the chips of the computer need one more change, because each kernel counts the I2C buses in its own way. The power monitor is on bus 6 under the maker's system and was on bus 2 under the newer one. Its controller is the same, the one at 0x546C0000. So look for the base address; [buses and registers](buses-and-registers.md#buses)
lists it for every bus.

How this is known: measured on 2026-12-30 and 2026-12-31 ([reading](../evidence/2026-12-30-computer-radio-slot-and-power-monitor/power-monitor-bus.txt)). The newer system's device tree names this controller for the chip, and the chip answered there.

## Switch off the search for a start-up chip

One group of error messages at every start looks worse than it is. A device tree made for NVIDIA's developer kit tells the kernel that a flash chip with start-up code sits on the processor's QSPI controller, at 0x70410000. The kernel looks for it, gets no answer in time and gives up:

```
tegra-qspi 70410000.spi: transfer timeout
spi-nor spi0.0: probe with driver spi-nor failed with error -5
```

Nothing that the robot needs was missing because of it. This fits the module, which has built-in memory and [starts from that](../software/storage-and-boot.md#how-one-start-passes-from-the-built-in-memory-to-the-card). But a timeout does not prove that there is no chip, because a fault of the driver could look the same.

To be rid of the messages, keep the driver from loading. Put this line into a file in `/etc/modprobe.d`; on the examined robot the messages were gone at the next start:

```
blacklist spi_tegra210_quad
```

How this is known: measured at four starts from 2026-12-29 to 2026-12-31, and at one without the driver ([messages](../evidence/2026-12-29-computer-qspi-controller/kernel-messages.txt)). Nobody has looked at the module for the chip.

## Temperatures that were seen

To judge whether your own system cools the computer well enough, compare it with these readings of the four sensors in the processor chip. The clock was limited to 1479 MHz:

| Work | Lowest and highest of the four (Celsius) |
|---|---|
| little to do, 29 minutes after the start | 36 to 40 |
| just after recording the camera's pictures for a minute | 39.5 to 47 |
| just after 12 minutes of building software | 43.5 to 47.5 |

All are far from the 97 degrees at which NVIDIA's system begins to slow the processor. What the fan adds is on [computer](computer.md#temperature-sensors-and-cooling). The temperature of the room and the speed of the fan were not noted.

Full load leaves room, as long as the clocks stay within their limits. For nearly 20 minutes a test kept the four cores busy at 1479 MHz, the graphics unit at 614 MHz, and the camera. Both clocks had been limited by hand. The graphics unit can go to 921 MHz, so it needs a limit of its own; what each clock costs the supply is on [supply of the computer](computer-supply.md#when-the-supply-is-too-weak-for-the-computer). The processor rose from 49 degrees to at most 66 and no result was wrong. The computer drew at most 8.7 W. About four minutes after the load ended the processor was back at 48 degrees. With the processor at 1555 MHz, above its rated 1479, and the graphics unit at 768 MHz, it stood at 75 degrees after 10 minutes and was still rising. So do not raise the clocks. The temperature of the room was not noted, and the maker's programs did not run beside the load.

How this is known: the table was measured on 2026-12-31 ([reading](../evidence/2026-12-31-computer-temperatures/temperatures.txt)), the load on 2026-12-29 ([reading](../evidence/2026-12-29-computer-fan-load-and-restarts/load.txt)).

**Next:** [operating system](../software/operating-system.md) tells what the maker's system consists of, and [computer system image](../rebuild/computer-system-image.md) how to make that one again.

## Open questions

The cause of the damaged data is the gap that matters most: until it is found, keep the clock limit and use a supply that holds its voltage.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Limit the clock of the processor:** repeat the packing job many times at 1555 and at 1479 MHz on a supply that gives no over-current alarm, and enter how often it fails at each.
- TODO(robot-on): **Switch the power saving of the radio off:** under the maker's system, send 60 messages with `ping` from a computer in the same network, and enter the mean and the longest time; also what `iw dev wlan0 get power_save` prints.
- TODO(robot-on): **Join a network and offer one at the same time:** under the maker's system, enter what `iw list` prints under "valid interface combinations"; under another system, let a device join the robot's network while the robot stays in yours, and enter the speed of both.
- TODO(teardown-photo): **Switch off the search for a start-up chip:** photograph both sides of the computer module and say whether it carries a small flash chip beside the built-in memory, or an empty place for one.

</details>

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
