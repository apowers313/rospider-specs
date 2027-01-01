<!--
title: Operating system
description: "The computer's own operating system -- release, kernel and board support software, the commands to inspect it, why it last restarted, the power mode, the packages worth knowing, updates, and a newer system in its place."
part: software
status: draft
order: 3
group: From power-on to the last program
-->
# Operating system

The computer's operating system runs the hardware for all of the robot's software. It starts the computer, joins the network and starts Docker, the program
that runs containers. ROS 2, the framework of the robot's programs, and the programs themselves live one level up in [the container](container.md), a second Linux system with releases of its own. So
everything that moves the robot depends on this system, and ends when Docker stops. Below it lies the [computer](../hardware/computer.md), a
Jetson Nano. The system is Ubuntu 18.04, an old release past its standard support, with a kernel and drivers from NVIDIA. Remember which of the two systems you are in, because a package that you
install here does not reach the container.

This page rests on readings of the examined robot, most of them taken while the maker's programs ran. No update of the maker's system was installed, so what an update does was
not tried. The sections on [restarts](#why-the-computer-last-restarted) and on [a newer system](#a-newer-system-on-this-computer) rest on trials of 2026-12-29 and 2026-12-30, in which other kernels ran on the same computer. How to make this system from NVIDIA's files is on [computer system image](../rebuild/computer-system-image.md).

The drawing shows one kernel, the part of Linux that runs the hardware, under two systems. Follow the arrows up from it: the programs in the container reach the devices only through the computer's kernel.

```mermaid
flowchart BT
  devices[Control board, camera, lidar, Wi-Fi] <-- drivers --> kernel[Linux kernel from NVIDIA]
  kernel -- starts --> systemd
  subgraph card [Computer: Ubuntu 18.04]
    systemd[Service manager systemd]
    systemd --> network[NetworkManager]
    systemd --> docker[Docker]
    systemd --> script[The maker's start script]
    systemd --> desktop[Desktop]
  end
  subgraph box [Container: Ubuntu 22.04]
    programs[ROS 2 and the robot's programs]
  end
  docker -- runs --> box
  script -- starts --> programs
  kernel <-- "device files in /dev" --> programs
```

## How one start reaches the robot's programs

Follow one start. NVIDIA's start-up code loads the kernel from the memory that is built into the computer. After about 3 seconds the kernel changes over to the memory card, which holds
Ubuntu, and starts systemd, Ubuntu's service manager.

systemd then starts the services, the programs that run in the background. NVIDIA's services set up the hardware, choose the power mode and make compressed swap, a reserve for when the working memory
is full. NetworkManager runs Wi-Fi and cable, and takes its orders from the maker's network program. Another service brings up the desktop. Docker starts the container. Then the maker's start script
restarts Docker and starts the robot's programs in the container; [start-up](startup.md) tells that part in full.

On the examined robot systemd reported this start as finished after about 39 seconds. The robot was not ready then, because its programs began only
[58 seconds after the kernel](startup.md#the-steps-in-order).

The container has no kernel of its own, so its programs go on using the computer's. Take the board driver (`/ros_robot_controller`), the program in the container that talks to the control board. It
opens `/dev/rrc`, a device file that the computer shares with the container. The computer's kernel driver `cdc_acm` then sends the bytes over USB to the board.

This has three consequences. A driver must fit the computer's kernel, not the newer Ubuntu in the container. A library that you install on the computer is missing for a ROS 2 program, because the container has its own.
And whatever stops Docker stops the robot's programs, which do not come back until the start script runs again.

How this is known: the services, the driver and the times measured on 2026-12-29 ([start-up time](../evidence/2026-12-29-computer-and-container/start-up-timing.txt)). That the
kernel comes from the built-in memory was measured on 2026-12-30 ([what starts from where](storage-and-boot.md#what-starts-from-where)). That the programs need the start script to come back is inferred.

## At a glance

Which release of each part do you have to look for when you search for help? The start above passed the first two rows; the other two are tools for you. All four are off the shelf, so their
publishers' documents apply. The versions were measured.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,made_by,model,public_design where=page:software/operating-system.md -->
| Name | Role | Made by | Model | Source or design public |
|---|---|---|---|---|
| Linux kernel of the computer | Runs the hardware for the computer's system and for the container, which has no kernel of its own. | NVIDIA | 4.9.337-tegra | yes |
| Operating system of the computer | Starts the computer, the network and Docker. ROS 2 does not run here. | Canonical and NVIDIA | Ubuntu 18.04.6 with NVIDIA L4T R32.7.6 | partly |
| jtop (jetson-stats) | Shows load, temperatures and power of the computer. | Raffaello Bonghi | 4.2.7 on the computer, 4.3.2 in the container | yes |
| NoMachine | Shows the desktop of the robot on another computer. | NoMachine | 7.17.1-3 | no |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

The second row matters most. L4T, also named Jetson Linux, is NVIDIA's board support software: Ubuntu 18.04 with NVIDIA's own kernel and drivers. Its release therefore
decides the kernel version. What belongs to the release is in the
[Jetson Linux R32.7.6 release notes](../overview/references.md#nvidia-jetson-linux-release-notes) and the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide).

## Commands to inspect it

To see whether your robot has the same system, type these on the computer, not in the container. They change nothing. The examined robot was asked the same
questions, some with a longer form of the command.

| Question | Command | Answer on the examined robot |
|---|---|---|
| Which Ubuntu release? | `cat /etc/os-release` | 18.04.6 LTS |
| Which kernel? | `uname -r` | 4.9.337-tegra |
| Which NVIDIA release? | `head -1 /etc/nv_tegra_release` | R32, revision 7.6 |
| Which packages, in which version? | `dpkg-query -W` | [the list](../evidence/2026-12-29-computer-and-container/packages.txt) |
| How long did the start take? | `systemd-analyze` | about 39 s |
| Which power mode? | `nvpmodel -q` | `MAXN` |
| How much memory is in use? | `free -m` | 2352 of 3963 MiB |
| Why did the computer last restart? | `sudo dmesg \| grep "reset source"` | [one of four causes](#why-the-computer-last-restarted) |
| What has the kernel reported since the start? | `sudo dmesg` | many lines; pick from them with `grep`, as in the row above |
| How warm is the computer? | `cat /sys/class/thermal/thermal_zone*/temp` | 40 to 46 degrees Celsius in the processor chip, given in thousandths of a degree ([which line is which](../hardware/computer.md#temperature-sensors-and-cooling)) |

If one of the first three answers differs from yours, treat exact versions on this page as unconfirmed; [as examined](../overview/as-examined.md) has the full comparison. Commands for the storage are on
[storage and boot](storage-and-boot.md#commands-to-inspect-it), those for services on
[systemd services](systemd-services.md#commands-to-inspect-and-control-a-service). How to read the computer's temperatures, and as administrator its voltage and current, is on
[sensors](../hardware/sensors.md#the-computers-own-sensors).

How this is known: measured on 2026-12-29 ([system](../evidence/2026-12-29-computer-and-container/operating-system.txt), [NVIDIA release](../evidence/2026-12-29-computer-and-container/board-release.txt),
[memory](../evidence/2026-12-29-computer-and-container/memory.txt), [temperatures](../evidence/2026-12-29-computer-fan-load-and-restarts/temperatures-after-20-hours.txt)).

## Why the computer last restarted

If the computer has restarted while nobody looked, its kernel can still tell you why. Ask it as administrator; the command only reads, and it was run on the examined robot:

```sh
sudo dmesg | grep -E "reset source|last reset"
```

Find the word after `PMC reset source:` in this table. Each of the four was seen after the event named beside it:

| Word | What had happened |
|---|---|
| `TEGRA_POWER_ON_RESET` | The supply had been cut. |
| `TEGRA_SOFTWARE_RESET` | A program or person had restarted the computer. |
| `PMIC_WATCHDOG_POR` | The computer had hung, and the watchdog of its power management chip had restarted it. |
| `TEGRA_WATCHDOG` | The computer had hung, and the processor's own watchdog had restarted it. That one had been switched on by hand for a test. |

A watchdog is a clock that restarts the computer unless the running system keeps setting it back. The one in the power management chip is the kernel's `/dev/watchdog0`. It was running without anybody having switched it on, probably because of a setting in
the start-up data that the kernel prints as `enable-pmic-wdt` (inferred).

HAZARD: after such a restart the robot's programs start by themselves, so stay clear of the legs and the arm while you wait. If the servos have power, the joints then move to the start pose, as after [every start](startup.md) (inferred; the servos had no supply in the test).

So give a computer that hangs about three minutes before you cut its supply. In the two cases that were timed, the maker's system was starting again about one and a half and two and a half minutes after the test began that made the computer hang.
What hung was each time another kernel that had just been started in place of the maker's. A hang of the maker's own system has not been seen, so that the watchdog ends one too is inferred.

After a restart by software you can also read the last messages of the kernel that ran before:

```sh
sudo cat /sys/fs/pstore/console-ramoops-0
```

They are kept in 2 MiB of working memory at 0xB0000000. After `PMIC_WATCHDOG_POR` the file was missing, so do not count on it after a hang. After a cut of the supply it must be missing too, because working memory then loses its content (inferred).

How this is known: measured on 2026-12-29 under the maker's system, with the computer on a wall supply ([causes](../evidence/2026-12-29-computer-fan-load-and-restarts/reset-causes.txt), [kept messages](../evidence/2026-12-29-computer-fan-load-and-restarts/kept-kernel-messages.txt)).

## Kernel and device support

The kernel from the commands above decides which devices your programs can use, in the container too. Before you look for a driver, find your device here. A module is a part of the kernel that
is loaded when it is needed. I2C, SPI and CAN are kinds of wiring over which chips and boards exchange data.

| Device | What the kernel has for it |
|---|---|
| The control board's USB serial chip | Its own driver `cdc_acm`; no other is needed |
| USB serial adapters with the chips CH340 and CP210x | Modules `ch341` and `cp210x` |
| I2C from programs | Built in |
| SPI and CAN from programs | Modules |
| Wi-Fi, Bluetooth, the control board and Docker | Modules, all from NVIDIA's kernel package |

The first row is the one that can stop the robot. Do not install a driver made for the control board's chip family, because it would change the port's name. Then `/dev/rrc` would be missing (inferred), and
the board driver would not find the control board. The fixed device names are on [configuration](configuration.md#stable-device-names). The pins you can reach from a program are on
[computer](../hardware/computer.md#the-40-pin-header).

If your device needs a module that is not there, you have to build it for the kernel that runs, because the kernel cannot load modules of another version (inferred). That kernel is 4.9.337-tegra, built by NVIDIA on
2024-06-11 with the option PREEMPT and 250 clock ticks a second. The source is on the [Jetson Linux R32.7.6 page](../overview/references.md#nvidia-jetson-linux-release-page).

Do not expect a new kernel package to replace it. The installed package has the same version number but is another build, and it lies on the memory card, while the running kernel comes from the
[built-in memory](storage-and-boot.md#what-starts-from-where). That memory is [written from another computer](../rebuild/computer-system-image.md#write-the-built-in-memory). The options with which the kernel is started
are explained on [computer system image](../rebuild/computer-system-image.md#start-from-the-card).

How this is known: measured on 2026-12-29 ([`evidence/2026-12-29-computer-and-container/kernel.txt`](../evidence/2026-12-29-computer-and-container/kernel.txt) and the kernel's list of modules). That the running kernel comes from the built-in memory was measured on 2026-12-30 ([trial](../evidence/2026-12-30-start-from-another-card/README.md)).

## Power mode

How fast the kernel and all programs run depends on the power mode, which limits the processor cores and their speed. The computer was in the mode `MAXN`, which is also the one set at the start. The only other
mode that is set up is `5W`, and the table shows what you would lose with it.

| Mode | Processor cores | Limit of the processor | Limit of the graphics processor |
|---|---|---|---|
| `MAXN` | 4 | none | none |
| `5W` | 2 | 918 MHz | 640 MHz |

So if the robot's programs run unusually slowly, check with `nvpmodel -q` that the mode is still `MAXN`. What its answer looks like is on [computer](../hardware/computer.md#power-mode), and how to change the mode is in NVIDIA's
[power guide for the Jetson Nano](../overview/references.md#nvidia-jetson-nano-power-guide). No change was tried on the robot.

How this is known: the mode measured on 2026-12-29, with the computer on its own wall supply ([`evidence/2026-12-29-computer-and-container/power-mode.txt`](../evidence/2026-12-29-computer-and-container/power-mode.txt)); the limits from NVIDIA's settings file in its
[card image](../overview/references.md#nvidia-jetpack-461-card-image).

## Packages worth knowing

On top of the kernel lie about 3,500 packages, and most of them you can ignore. Which version do you have to write or build for? This table holds the 11 packages whose version matters to a programmer.

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,purpose,version where=runs_on:computer,why_listed:version-matters -->
| Package | Purpose | Version |
|---|---|---|
| nvidia-l4t-kernel | The Linux kernel and its drivers. | 4.9.337-tegra-32.7.6-20241104234540 |
| nvidia-l4t-kernel-headers | Files needed to build a driver for the kernel. | 4.9.337-tegra-32.7.6-20241104234540 |
| nvidia-l4t-core | The base of NVIDIA's board support software; its version is the release, R32.7.6. | 32.7.6-20241104234540 |
| Jetson.GPIO | Python library for the pins of the 40-pin header; the maker's button and network light programs use it. | 2.0.17 |
| pyserial | Python library for serial ports; button_scan.py reaches the control board through it. | 3.5 |
| python3.6 | Python 3 on the computer; the maker's network and button programs run on it. | 3.6.9-1~18.04ubuntu1.12 |
| python2.7 | Python 2; the command python starts it on the computer. | 2.7.17-1~18.04ubuntu1.11 |
| docker.io | Docker, which runs the container with ROS 2. | 20.10.21-0ubuntu1~18.04.3 |
| containerd | The part under Docker that runs containers. | 1.6.12-0ubuntu1~18.04.1 |
| unity | The computer's graphical desktop. | 7.5.0+18.04.20190304-0ubuntu1 |
| network-manager | Manages Wi-Fi and cable; the maker's network program gives it orders through the command nmcli. | 1.10.6-2ubuntu1.4 |

- **nvidia-l4t-kernel:** The running kernel has the same version, 4.9.337-tegra, but was built on 2024-06-11: it is the kernel of release R32.7.5, while this package is of R32.7.6.
- **nvidia-l4t-core:** 26 more packages whose names begin with nvidia-l4t- have the same release. NVIDIA's collective package nvidia-jetpack is not installed.
- **Jetson.GPIO:** The packages are python3-jetson-gpio and, for Python 2, python-jetson-gpio. pip lists the library too, because it also shows Python packages that apt installed. Not in the container's list of Python packages.
- **python3.6:** Much older than the container's Python 3.10: a program written for one may not run on the other.
- **python2.7:** Always type python3.
- **unity:** GNOME and LXDE desktops are installed too.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

For a programmer the Python rows matter most. The command `python` starts Python 2, so always type `python3`, and expect version 3.6: a program written for the container's Python 3.10 may not run here.

The maker added two packages as tools for you: `jetson-stats`, which brings the monitoring program jtop, and `nomachine`, the remote desktop.

Much of the rest is idle: ROS 1 Melodic (the older ROS), the simulator Gazebo 9, NVIDIA's CUDA and TensorRT for computing on the graphics processor, and several libraries for neural networks. The robot's
programs cannot use them, because they run in the container, which has its own libraries and does not share these folders. So do not take a library's presence here as a sign that your ROS 2 program
can use it. The idle packages are listed under [installed, but not used](#installed-but-not-used-by-the-robot).

How this is known: measured on 2026-12-29 ([packages](../evidence/2026-12-29-computer-and-container/packages.txt), [Python packages and software from outside the package system](../evidence/2026-12-29-computer-and-container/packages-other.txt)).
That the robot uses none of the idle packages is partly inferred; the complete list marks where.

## Support and updates

Do not count on fixes for these packages. Ubuntu's standard support for 18.04 [has ended](accounts-and-security.md#end-of-support); the dates are on
[Ubuntu's release cycle page](../overview/references.md#canonical-ubuntu-release-cycle). NVIDIA calls R32.7.6 the last release of its line ([Jetson Linux R32.7.6 page](../overview/references.md#nvidia-jetson-linux-release-page)).

Do not upgrade the whole computer without a backup ([operations](operations.md#update-the-software)), because no update was tried, and some can stop the robot's programs or disturb the lidar. Nothing
blocks such an update: Ubuntu's package tool `apt` can hold a package at its version, but it holds none of those it installed from this page's lists. The table names the updates whose effect can be told beforehand.

| Update of | What it does | What to do |
|---|---|---|
| `docker.io` | Restarts Docker, which ends the robot's programs. They come back only after the start script is run again (inferred) | Rest the body and the arm on a stand or a support first, because the legs and the arm move when the programs [start again](operations.md#start-the-robots-programs-again) |
| `nvidia-l4t-kernel`, same version number | Writes a kernel file to the memory card, while the running kernel comes from the built-in memory; so it may change nothing (inferred) | Compare `uname -v` before and after; see [storage and boot](storage-and-boot.md#what-starts-from-where) |
| `nvidia-l4t-kernel`, another version number | Changes the modules but not the kernel that runs, so Wi-Fi, graphics and Docker would be missing (inferred) | Keep the kernel version the same on both memories; see [how the system came to be](../rebuild/computer-system-image.md#how-the-system-came-to-be) |
| `nvidia-l4t-init` | Enables `nvgetty.service` again, a login console on the serial port that the lidar uses | [Disable that service](systemd-services.md#stock-services-that-matter) afterward, because the lidar needs the port |

No update comes without you, although two timers of Ubuntu look like it. `apt-daily` only fetches package lists. `apt-daily-upgrade` starts Ubuntu's own installing of updates once a day, but the package that does the installing, `unattended-upgrades`, is not on the robot,
so nothing is installed (inferred). If you add that package, updates can come by themselves, among them the ones in this table.

How this is known: the timers and the [packages](../evidence/2026-12-29-computer-and-container/packages.txt) measured on 2026-12-29 ([timers](../evidence/2026-12-29-computer-and-container/service-timers.txt)); the ends of support from the publishers' pages. The effects in the table were not tried on the robot; the page linked in each row says what they rest on.

### A newer system on this computer

The hardware itself is not tied to Ubuntu 18.04. On the examined robot a current system ran from [a second memory card](storage-and-boot.md#start-another-system-from-a-second-card): Ubuntu 26.04 with the Linux kernels 7.2.11 and 7.3.11. ROS 2 Lyrical ran on it directly,
without a container. So if the age of the maker's system stops your project, you have a way out. But it is a project of its own, because none of the maker's programs comes with it.

Before you load such a system with work, [limit the clock of the processor](../hardware/computer-under-another-system.md#limit-the-clock-of-the-processor). The one job that failed with damaged data ran without that limit, though the cause is not known. The same page
has the other settings that your system must make itself.

These parts worked under the newer kernels:

| Part | What was seen |
|---|---|
| memory card slot | the system ran from it |
| Wi-Fi, Bluetooth | Wi-Fi in use; the Bluetooth radio loaded its firmware, nothing was paired |
| USB hub and control board | the control board's port appeared as `/dev/ttyACM0` |
| depth camera | color, infrared and depth pictures, about 10 a second each, with [the camera maker's public library 1.1.19](../rebuild/third-party-software.md) |
| lidar | its data on `/dev/ttyTHS1` at 230,400 baud, about 10 turns a second |
| graphics processor | a CUDA test program, no wrong results |
| power monitor, temperatures, clock of the working memory | readings of the supply's voltage and current; 1600 MHz |

The standard kernel is not enough. These kernels were patched, and they needed a device tree of their own, the description of the hardware, in which the card slot, the power monitor and the lidar's port are entered. Under these kernels the card in the slot is called
`mmcblk0`, not `mmcblk1`, so a script with a fixed name can hit the wrong memory. Sound and the wired network were not tried.

How this is known: [measured on 2026-12-29 and 2026-12-30](../evidence/2026-12-30-start-from-another-card/README.md) on one robot, with the computer on a supply of its own and the servos without power.

#### What the maker's kernel leaves switched on

You need this only if you start another kernel [from the maker's one](storage-and-boot.md#start-another-system-from-a-second-card), by a handover with `kexec`. Such a handover does not reset the computer's parts, so the new kernel finds them as the old one left them. A current kernel does not expect that. Linux 7.2.11
stopped or failed at four places until each was repaired in its source:

| What the old kernel leaves | What happened in the new kernel | What helped |
|---|---|---|
| The processor cores run from the clock generator DFLL | The computer froze about 0.4 s after the new kernel's start, when its DFLL driver began; that driver resets the generator | Move the cores to the clock PLLP before |
| Address translation for devices (SMMU) is still on, with tables that are gone | The USB controller could not load its program, and the kernel waited in vain for the card in a USB reader | Switch all of it off at the start |
| An interrupt of the PCI Express controller can be pending | After 21 s the kernel stopped with `SError`, because the interrupt's handler read a controller without power | Ask for the interrupt only once the controller has power |
| The graphics processor is blocked in the memory controller (register offset 0x970, bit 2) | Its driver ended with a timeout in `bar1_bind` | Clear the block at the start |

The first row is the one to know, because the computer freezes without a message. Without such repairs switch on a watchdog before the handover, a timer that restarts a frozen computer. In most of the trials the tester had switched on one in the processor. In the first two nobody had, and the one in the computer's power chip
restarted it all the same, but do not count on that. After most of the failures a watchdog brought the maker's system back, because the built-in memory had not been changed.

How this is known: [measured on 2026-12-29](../evidence/2026-12-29-another-kernel-by-kexec/README.md) in a handover from 4.9.337-tegra to 7.2.11, on one robot; the resets are in [the readings after the restarts](../evidence/2026-12-29-makers-system-after-restarts/README.md). For the USB controller the message was not kept; its cause is from the notes of that work.

## What survives a restart

A restart, unlike an update, leaves the packages, settings and files on the computer as they are. Three things are made again at every start: the four areas of compressed swap, `/dev/shm` and the clock. `/dev/shm` holds files
that programs share in working memory, so do not keep anything there.

The clock is wrong until the network is up. On 2026-12-29 it jumped by about two and a half hours, 20 to 40 seconds after the kernel started. So do not trust times in logs from the first minute, and
wait for the network before you record anything ([more](startup.md#the-clock-is-wrong-for-a-while-after-the-start)).

Logs of the two systems need one more correction. The computer's time zone is Hong Kong while the container uses UTC, so the same moment has two times in their logs, eight hours apart.

How this is known: measured on 2026-12-29.

## Limits and known problems

The worst limit is age, because you cannot update your way out of it: NVIDIA has [no newer system for this module](../rebuild/computer-system-image.md#what-a-rebuild-should-not-copy-and-what-it-must), and [a newer one without NVIDIA](#a-newer-system-on-this-computer) has to be built. The problem below can
mislead you when you look for help. Instructions for Ubuntu 22.04 are for the container's system, not for the computer's own.

<!-- BEGIN GENERATED problems page=software/operating-system.md -->
### The manual gives the wrong operating system for the Jetson Nano version

- **Affects:** operating system of the computer
- **What you see:** The manual and product page say Ubuntu 22.04; the examined Jetson Nano runs Ubuntu 18.04, and 22.04 exists only inside the container.
- **What to do:** Trust the robot. See software/software-stack.md.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/operating-system.txt](../evidence/2026-12-29-computer-and-container/operating-system.txt) VERSION; [evidence/2026-12-29-computer-and-container/container-system.txt](../evidence/2026-12-29-computer-and-container/container-system.txt) VERSION; [maker-manual-chapter-1](../overview/references.md#maker-manual-chapter-1) section 1.8.2.1; [maker-product-page](../overview/references.md#maker-product-page) section "Specifications"
<!-- END GENERATED -->

## Reference

These tables cover the 25 packages of the computer that this spec describes. Open the first for an exact version or a manual, the second before you update or install a package again. Licenses, and changes by the maker,
are not recorded for any of them.

<details>
<summary>All 25 packages: exact version, why it is listed, documents</summary>

`not-used` in the column "Why listed" means installed, but used by nothing on the robot.

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,purpose,version,why_listed,references,origin,known_by where=runs_on:computer notes=no -->
| Package | Purpose | Version | Why listed | Documents | Origin | Known by |
|---|---|---|---|---|---|---|
| nvidia-l4t-kernel | The Linux kernel and its drivers. | 4.9.337-tegra-32.7.6-20241104234540 | version-matters | [Jetson Linux R32.7.6 page](https://developer.nvidia.com/embedded/linux-tegra-r3276) ([entry](../overview/references.md#nvidia-jetson-linux-release-page)); [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([entry](../overview/references.md#nvidia-jetson-linux-developer-guide)) | off the shelf | measured |
| nvidia-l4t-kernel-headers | Files needed to build a driver for the kernel. | 4.9.337-tegra-32.7.6-20241104234540 | version-matters | [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([entry](../overview/references.md#nvidia-jetson-linux-developer-guide)) | off the shelf | measured |
| nvidia-l4t-core | The base of NVIDIA's board support software; its version is the release, R32.7.6. | 32.7.6-20241104234540 | version-matters | [Jetson Linux R32.7.6 release notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf) ([entry](../overview/references.md#nvidia-jetson-linux-release-notes)); [Jetson Linux R32.7.6 page](https://developer.nvidia.com/embedded/linux-tegra-r3276) ([entry](../overview/references.md#nvidia-jetson-linux-release-page)) | off the shelf | measured |
| Jetson.GPIO | Python library for the pins of the 40-pin header; the maker's button and network light programs use it. | 2.0.17 | version-matters | [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([entry](../overview/references.md#nvidia-jetson-gpio-source)) | off the shelf | measured |
| pyserial | Python library for serial ports; button_scan.py reaches the control board through it. | 3.5 | version-matters | [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([entry](../overview/references.md#pyserial-documentation)) | off the shelf | measured |
| jetson-stats | The monitoring program jtop and its service. | 4.2.7 | maker-added | not recorded | off the shelf | measured |
| python3.6 | Python 3 on the computer; the maker's network and button programs run on it. | 3.6.9-1~18.04ubuntu1.12 | version-matters | not recorded | off the shelf | measured |
| python2.7 | Python 2; the command python starts it on the computer. | 2.7.17-1~18.04ubuntu1.11 | version-matters | not recorded | off the shelf | measured |
| docker.io | Docker, which runs the container with ROS 2. | 20.10.21-0ubuntu1~18.04.3 | version-matters | [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/) ([entry](../overview/references.md#docker-engine-release-notes)) | off the shelf | measured |
| docker | Nothing on this robot. It is another program with the same name; Docker is the package docker.io. (inferred) | 1.5-1build1 | not-used | not recorded | off the shelf | measured |
| containerd | The part under Docker that runs containers. | 1.6.12-0ubuntu1~18.04.1 | version-matters | not recorded | off the shelf | measured |
| nvidia-container-toolkit | Would give a container access to the graphics processor and to the computer's CUDA. | 1.7.0-1 | not-used | [NVIDIA Container Toolkit 1.7.0](https://github.com/NVIDIA/nvidia-container-toolkit/releases/tag/v1.7.0) ([entry](../overview/references.md#nvidia-container-toolkit-source)); [NVIDIA Container Toolkit manual](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/index.html) ([entry](../overview/references.md#nvidia-container-toolkit-documentation)) | off the shelf | measured |
| cuda-toolkit-10-2 | NVIDIA's CUDA 10.2, for computing on the graphics processor. | 10.2.460-1 | not-used (inferred) | not recorded | off the shelf | measured |
| libcudnn8 | NVIDIA's library for neural networks on CUDA. | version 8.2.1.32-1+cuda10.2 | not-used (inferred) | not recorded | off the shelf | measured |
| tensorrt | NVIDIA's TensorRT, which runs neural networks on the graphics processor. | version 8.2.1.8-1+cuda10.2 | not-used (inferred) | [TensorRT manual](https://docs.nvidia.com/deeplearning/tensorrt/latest/index.html) ([entry](../overview/references.md#nvidia-tensorrt-documentation)) | off the shelf | measured |
| libvisionworks | NVIDIA's VisionWorks, a computer vision library. | 1.6.0.501 | not-used (inferred) | not recorded | off the shelf | measured |
| libopencv | The computer vision library OpenCV. | 4.1.1-2-gd5a58aa75 | not-used (inferred) | [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([entry](../overview/references.md#opencv-source)) | off the shelf | measured |
| torch, tensorflow, mediapipe, onnxruntime-gpu | Libraries for neural networks, on the computer itself. | 1.10.0a0+git36449ea, 2.4.1, 0.8.5-cuda102, 1.10.0 | not-used (inferred) | not recorded | off the shelf | measured |
| ros-melodic-desktop-full | ROS 1 Melodic, the older ROS. | 1.4.1-0bionic.20230621.055320 | not-used (inferred) | not recorded | off the shelf | measured |
| gazebo9 | The simulator Gazebo 9. | 9.0.0+dfsg5-3ubuntu1+ppa2 | not-used (inferred) | not recorded | off the shelf | measured |
| jupyterlab | Notebooks in a web browser. | 3.2.9 | not-used | not recorded | off the shelf | measured |
| unity | The computer's graphical desktop. | 7.5.0+18.04.20190304-0ubuntu1 | version-matters | not recorded | off the shelf | measured |
| nomachine | Remote desktop: shows the robot's desktop on another computer. | 7.17.1-3 | maker-added | [NoMachine support dates](https://kb.nomachine.com/AR06P00985) ([entry](../overview/references.md#nomachine-product-lifecycle)); [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([entry](../overview/references.md#maker-manual-chapter-1)) | off the shelf | measured |
| tigervnc-standalone-server | Another remote desktop server. | 1.7.0+dfsg-8ubuntu2 | not-used | not recorded | off the shelf | measured |
| network-manager | Manages Wi-Fi and cable; the maker's network program gives it orders through the command nmcli. | 1.10.6-2ubuntu1.4 | version-matters | not recorded | off the shelf | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>All 25 packages: where each comes from, and whether updates are blocked</summary>

For two of these packages the effect of an update is recorded, and [support and updates](#support-and-updates) says what to do about it.

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,installed_with,source,held_back,update_effect,known_by where=runs_on:computer notes=no -->
| Package | Installed with | Where it comes from | Held back | Effect of an update | Known by |
|---|---|---|---|---|---|
| nvidia-l4t-kernel | apt | NVIDIA's package archive for R32.7 (repo.download.nvidia.com/jetson) | no | It writes a new kernel file to the memory card, while the running kernel comes from the built-in memory; the two may then differ in more than the build date. (inferred) | measured |
| nvidia-l4t-kernel-headers | apt | NVIDIA's package archive for R32.7 (repo.download.nvidia.com/jetson) | no | not recorded | measured |
| nvidia-l4t-core | apt | NVIDIA's package archive for R32.7 (repo.download.nvidia.com/jetson) | no | not recorded | measured |
| Jetson.GPIO | apt | NVIDIA's package archive for R32.7, part t210 (repo.download.nvidia.com/jetson); already in NVIDIA's card image | not recorded | not recorded | measured |
| pyserial | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| jetson-stats | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| python3.6 | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| python2.7 | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| docker.io | apt | Ubuntu 18.04's package archive | no | Restarts Docker, which ends the robot's programs. They come back only after the start script is run again. (inferred) | measured |
| docker | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| containerd | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| nvidia-container-toolkit | apt | NVIDIA's package archive for R32.7 (repo.download.nvidia.com/jetson) | no | not recorded | measured |
| cuda-toolkit-10-2 | apt | a local archive that NVIDIA's package puts on the computer | no | not recorded | measured |
| libcudnn8 | apt | NVIDIA's package archive for R32.7, part common (repo.download.nvidia.com/jetson); already in NVIDIA's card image | no | not recorded | measured |
| tensorrt | apt | NVIDIA's package archive for R32.7, part common (repo.download.nvidia.com/jetson); already in NVIDIA's card image | no | not recorded | measured |
| libvisionworks | apt | a local archive that NVIDIA's package puts on the computer | no | not recorded | measured |
| libopencv | apt | NVIDIA's package archive for R32.7, part common (repo.download.nvidia.com/jetson); already in NVIDIA's card image | no | not recorded | measured |
| torch, tensorflow, mediapipe, onnxruntime-gpu | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| ros-melodic-desktop-full | apt | the ROS 1 package archive (packages.ros.org/ros/ubuntu) | no | not recorded | measured |
| gazebo9 | apt | the ROS 1 package archive (packages.ros.org/ros/ubuntu), which carries this very version | no | not recorded | measured |
| jupyterlab | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| unity | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| nomachine | apt | not written up yet | no | not recorded | measured |
| tigervnc-standalone-server | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
| network-manager | apt | Ubuntu 18.04's package archive | no | not recorded | measured |
<!-- END GENERATED -->

</details>

### Installed, but not used by the robot

Look here before you build on a package that you found on the computer. If it is in this list, nothing on the robot uses it, and a program in the container cannot reach it. For most rows this is inferred; the first
table above marks which.

<details>
<summary>12 unused packages: ROS 1, the simulator, CUDA and libraries for neural networks, remote desktop, notebooks</summary>

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,purpose,version where=runs_on:computer,why_listed:not-used -->
| Package | Purpose | Version |
|---|---|---|
| docker | Nothing on this robot. It is another program with the same name; Docker is the package docker.io. (inferred) | 1.5-1build1 |
| nvidia-container-toolkit | Would give a container access to the graphics processor and to the computer's CUDA. | 1.7.0-1 |
| cuda-toolkit-10-2 | NVIDIA's CUDA 10.2, for computing on the graphics processor. | 10.2.460-1 |
| libcudnn8 | NVIDIA's library for neural networks on CUDA. | version 8.2.1.32-1+cuda10.2 |
| tensorrt | NVIDIA's TensorRT, which runs neural networks on the graphics processor. | version 8.2.1.8-1+cuda10.2 |
| libvisionworks | NVIDIA's VisionWorks, a computer vision library. | 1.6.0.501 |
| libopencv | The computer vision library OpenCV. | 4.1.1-2-gd5a58aa75 |
| torch, tensorflow, mediapipe, onnxruntime-gpu | Libraries for neural networks, on the computer itself. | 1.10.0a0+git36449ea, 2.4.1, 0.8.5-cuda102, 1.10.0 |
| ros-melodic-desktop-full | ROS 1 Melodic, the older ROS. | 1.4.1-0bionic.20230621.055320 |
| gazebo9 | The simulator Gazebo 9. | 9.0.0+dfsg5-3ubuntu1+ppa2 |
| jupyterlab | Notebooks in a web browser. | 3.2.9 |
| tigervnc-standalone-server | Another remote desktop server. | 1.7.0+dfsg-8ubuntu2 |

- **nvidia-container-toolkit:** The robot's container was made with Docker's ordinary runtime (runc), so it does not use this. A program in the container reached the graphics processor without it, once the driver's library files were supplied. Belongs with nvidia-container-runtime 3.7.0-1 and nvidia-docker2 2.8.0-1.
- **cuda-toolkit-10-2:** There is no CUDA in the container.
- **tensorrt:** The container has no TensorRT. A tracking example of the maker that asks for it there (large_models_examples/tracker.py) cannot start as installed.
- **libopencv:** Two more versions are on the computer: 3.2.0 from Ubuntu, and the Python package opencv-contrib-python 4.6.0.66.
- **torch, tensorflow, mediapipe, onnxruntime-gpu:** Versions in the order of the names. The container has its own, newer versions of torch, mediapipe and onnxruntime.
- **ros-melodic-desktop-full:** It is under /opt/ros/melodic, with about 400 packages. No program of ROS 1 was running. Do not write programs for it.
- **jupyterlab:** The unit jupyter.service, which would start it, is written for another robot of the maker.
- **tigervnc-standalone-server:** The maker's manual uses NoMachine. Ubuntu's own remote desktop server, vino 3.22.0, is installed as well.
<!-- END GENERATED -->

</details>

**Next:** [start-up](startup.md) follows the chain from this system's first service to the last robot program; [the container](container.md) shows how to get into the system where ROS 2 runs.

## Open questions

The main gap concerns updates: nobody has counted how many are pending. Of the computer's start-up firmware only [the last part, U-Boot](storage-and-boot.md#what-u-boot-looks-for), has a known version.

<!-- BEGIN GENERATED unknowns files=data/software/system-packages.yaml where=runs_on:computer -->
**Write it up from the author's saved copies** (1)

- `data/software/system-packages.yaml` nomachine-host, source: NoMachine's own package; where it was fetched from is not recorded
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **At a glance:** add rows in `data/components.yaml` for the computer manufacturer's board support software and the desktop.
- TODO(saved-files): **At a glance:** enter the versions of the start-up programs that run before U-Boot, and the command that shows them.
- TODO(robot-on): **Support and updates:** enter how many updates are pending, with the date counted and the command that counts them (`apt list --upgradable`).
- TODO(part-document): **Kernel and device support:** say which topic of NVIDIA's developer guide holds the build instructions for this kernel.
- TODO(robot-on): **Commands to inspect it:** add tested commands for loaded modules and processor load.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>19 documents cited on this page</summary>

- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](../overview/references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.8.2.1
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source))
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([details](../overview/references.md#oe4t-linux-tegra-source))
- [jetson_stats](https://github.com/rbonghi/jetson_stats/tree/4.2.7) ([details](../overview/references.md#rbonghi-jetson-stats-source))
- [Ubuntu release cycle](https://ubuntu.com/about/release-cycle) ([details](../overview/references.md#canonical-ubuntu-release-cycle))
- [Ubuntu 18.04 release notes](https://documentation.ubuntu.com/release-notes/18.04/) ([details](../overview/references.md#canonical-ubuntu-18-04-release-notes))
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image))
- [Jetson Linux R32.7.6 page](https://developer.nvidia.com/embedded/linux-tegra-r3276) ([details](../overview/references.md#nvidia-jetson-linux-release-page))
- [Jetson Linux R32.7.6 release notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf) ([details](../overview/references.md#nvidia-jetson-linux-release-notes))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](../overview/references.md#nvidia-jetson-linux-developer-guide))
- [Jetson Nano power guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/power_management_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-power-guide))
- [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/) ([details](../overview/references.md#docker-engine-release-notes))
- [NVIDIA Container Toolkit manual](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/index.html) ([details](../overview/references.md#nvidia-container-toolkit-documentation))
- [NVIDIA Container Toolkit 1.7.0](https://github.com/NVIDIA/nvidia-container-toolkit/releases/tag/v1.7.0) ([details](../overview/references.md#nvidia-container-toolkit-source))
- [NoMachine support dates](https://kb.nomachine.com/AR06P00985) ([details](../overview/references.md#nomachine-product-lifecycle))
- [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([details](../overview/references.md#pyserial-documentation))
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([details](../overview/references.md#opencv-source))
- [TensorRT manual](https://docs.nvidia.com/deeplearning/tensorrt/latest/index.html) ([details](../overview/references.md#nvidia-tensorrt-documentation))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
