<!--
title: Computer system image
description: "Turn NVIDIA's stock files into the robot's computer system -- built-in memory, card slot, card image, packages, account, sound, swap, Docker, home folder, with tests for a copy."
part: rebuild
status: draft
order: 30
group: The computer and its software base
-->
# Computer system image

The computer system starts the Jetson Nano, runs its devices and carries Docker, which runs the robot's programs. You make it by writing two memories: the one built into the computer module starts the computer, and a memory card holds the system that then runs.
The [container](../software/container.md), the [units and scripts of the start](start-up-chain.md) and the [device rules](helper-scripts.md#device-rules) go on top. You buy the hardware and download NVIDIA's and Ubuntu's files; hardly anything is the maker's own work. Remember one thing: NVIDIA's files leave the card slot switched off, so without your change the computer never finds its card.

What this page rests on: readings of the examined robot on 2026-12-29, compared with NVIDIA's public files, which were downloaded and opened on the same day. The recipe was worked out from that comparison. **It has not been run on a
Jetson**, and neither has any command of its steps. The maker's own steps are not known, and neither is the make of the robot's carrier board, the board with the sockets under the module.

Read first: [storage and boot](../software/storage-and-boot.md), for what each memory holds.

## The two memories in one drawing

Read the drawing from top to bottom, as the computer starts. The kernel comes from the upper memory and its modules from the lower one.

```mermaid
flowchart TB
  subgraph E["Built-in memory, /dev/mmcblk0, NVIDIA release R32.7.5"]
    B["Start-up code, last part: U-Boot"]
    D["Device tree with the card slot switched on"]
    X["extlinux.conf names the card as root"]
    K["Kernel 4.9.337-tegra"]
    B -->|loads| K
    D -->|describes the hardware| K
    X -->|gives the options| K
  end
  subgraph C["Memory card, /dev/mmcblk1, NVIDIA release R32.7.6"]
    R["System partition p1: Ubuntu 18.04"]
    M["Kernel modules 4.9.337-tegra"]
    O["Docker and the container"]
    H["/home/ubuntu"]
    R --> M
    R --> O
    R --> H
  end
  K -->|mounts as root| R
```

## How a start uses both memories

Follow one start. NVIDIA's start-up code runs from the built-in memory. Its last part, U-Boot, loads the kernel, the part of Linux that runs the hardware, from the same memory. The kernel gets two more things from there. One is the device tree, a description of the hardware that tells it which parts exist. The other is a line of options from the file `extlinux.conf`.

The device tree says that the card slot is there, and one option says that the root of the system, the folder `/`, is on the card. So the kernel mounts the card's first partition. From here on everything comes from the card: Ubuntu, its service manager systemd, the home folder, and Docker. Docker runs the container, a closed-off second Linux system that holds ROS 2 and the robot's programs.

The card also holds the kernel's modules, the drivers that are loaded only when they are needed. Those for Wi-Fi, for the graphics processor, for the control board and for Docker's storage are among them. The kernel cannot load modules of another version (inferred).

This has three consequences for your copy. With NVIDIA's stock device tree the kernel never finds the card. With the stock options it runs the system of the built-in memory instead of the card's. And with modules of another version it starts, but without Wi-Fi, graphics and Docker (inferred).

How this is known: the options of the running kernel and the root on the card measured on 2026-12-29; that kernel, device tree and options come from the built-in memory on 2026-12-30, with a card that has none of them on its first partition ([the trial](../software/storage-and-boot.md#what-starts-from-where)).

## How the system came to be

Why the two memories hold different releases is easier to see from the system's history. NVIDIA's system for the Jetson is called L4T, its releases have numbers such as R32.7.5, and JetPack is the name of NVIDIA's complete bundle. The examined system is a JetPack card image that was brought up to date and added to:

1. **The card began as the image of JetPack 4.6.1** (L4T R32.7.1, of February 2022), made for NVIDIA's developer kit. All 14 partitions of the robot's card have the sizes and the order of that image, and files that no update touched still have its size and
   date. The oldest files of the home folder date from June 2022, and many of its folders bear the names of other robots. So the maker carried one system along through several products (inferred).
2. **Packages were added** for ROS 1 (the generation of ROS before the ROS 2 in the container), sound, cameras and remote work. ROS 1 is left over from another robot; nothing uses it.
3. **All packages were brought to the newest version** in their archives, which turned R32.7.1 into R32.7.6. By their scripts, NVIDIA's installers end with an error on the robot's module ([why](#why-the-empty-file-is-needed)), and yet all packages are installed in full.
   So this was most likely done on a computer with the developer kit's module (inferred). The robot's `/etc/hosts` and language settings fit that, because they do not have the content that an update [with the detour below](#why-the-empty-file-is-needed) writes. The same card runs with either module: the maker's [partition script](start-up-chain.md#the-first-start-of-a-new-memory-card) provides for both, and a start entry of 2022 on the card names a file of the developer kit's module.
4. **The built-in memory was written separately**, from R32.7.5. The kernel that runs names the same build computer and the same second of building, on 2024-06-11, as the kernel in NVIDIA's package `32.7.5-20240611161210`. The kernel of R32.7.6 differs in both.

This has three consequences. You can make the same system from public files. The text `R32 REVISION 7.6` that the system prints is true for the card only. And an update on the card changes the modules but never the kernel that runs. A future kernel package with
another version number would therefore leave the robot without Wi-Fi, graphics and Docker (inferred).

How this is known: steps 1 and 3 measured, by comparing partition table, file sizes and the list of installed packages with the [card image](../overview/references.md#nvidia-jetpack-461-card-image) and the package archives. Step 4 measured, by comparing the text in the
kernel file of the [R32.7.5 package](../overview/references.md#nvidia-jetson-linux-r3275-package) with `/proc/version`. The order of steps 2 and 3 is inferred.

## What you need

To make this system you need the following hardware and files. All files can be downloaded without paying; NVIDIA's license applies to its files.

| Item | Version or size | Where from |
|---|---|---|
| Jetson Nano module with built-in memory, P3448-0002 | 4 GB, 16 GB built in | [computer](../hardware/computer.md) |
| Carrier board with a memory card slot on the module's third card interface (SDMMC3) | see [the card slot](#switch-on-the-card-slot) | [bill of materials](bill-of-materials.md) |
| Memory card | 64 GB; 50 GiB are in use on the robot | any maker |
| PC with Ubuntu 18.04, USB cable | for writing the built-in memory | -- |
| Supply, screen, keyboard, network cable for the computer | for the two first set-ups and the update | [commissioning](commissioning.md#what-you-need) |
| L4T driver package for the T210 family | R32.7.5, file `Jetson-210_Linux_R32.7.5_aarch64.tbz2` | [NVIDIA](../overview/references.md#nvidia-jetson-linux-r3275-package) |
| Sample root file system | R32.7.5, file `Tegra_Linux_Sample-Root-Filesystem_R32.7.5_aarch64.tbz2` of 1,527,551,065 bytes | the same page |
| Card image | JetPack 4.6.1, `jetson-nano-jp461-sd-card-image.zip`, holds `sd-blob-b01.img` of 13,816,037,376 bytes | [NVIDIA](../overview/references.md#nvidia-jetpack-461-card-image) |
| Packages on the PC for the built-in memory: `qemu-user-static`, `device-tree-compiler` and 15 others | any | NVIDIA's script `l4t_flash_prerequisites.sh` in the folder `tools` of the driver package installs them all |
| Packages on the PC for the card: `cloud-guest-utils`, `gdisk`, `unzip` | any | Ubuntu |

Do not skip the script. Without `qemu-user-static` the step `apply_binaries.sh` stops with an error, because it runs programs of the Jetson on the PC. `device-tree-compiler` brings the command `fdtput`. The checksums of NVIDIA's files stand with the [references](../overview/references.md#nvidia-jetson-linux-r3275-package).

You may also use R32.7.6 on the built-in memory. Its kernel has the same version number, and its device tree for this module differs from that of R32.7.5 in nothing but the build time. The robot uses R32.7.5.

How this is known: NVIDIA's scripts and the device trees of both releases read and compared on 2026-12-29; nothing was installed.

## The work in order

The rest of the page follows the work. Each step needs the ones before it:

1. On the PC, prepare NVIDIA's files and [switch on the card slot](#switch-on-the-card-slot) in them.
2. [Write the built-in memory](#write-the-built-in-memory) over USB and start it once without a card.
3. On the PC, [write the card](#write-the-card).
4. [Tell the kernel to use the card](#start-from-the-card).
5. Start from the card, [set up the account](#account-names-and-places) and [bring the packages up to date](#bring-the-packages-up-to-date).
6. Set up what an update would reset or does not touch: names, [swap](#swap-and-power), and the [services, device rules and home folder](#services-device-rules-and-files).
7. [Check your copy](#check-your-copy), before you put the container and the start-up chain on it.

## Switch on the card slot

The first change is made on the PC, before anything is written. NVIDIA's device tree has the card slot switched off for this module, because NVIDIA's own carrier board has none. With the stock file the kernel waits for `/dev/mmcblk1p1` for ever. The robot's file has the slot on.

The table compares the two. The slot is the entry ("node") `/sdhci@700b0400` of the device tree. The kernel calls it `sdhci-tegra.2`, the hardware manual SDMMC3. A regulator is a supply that the kernel can switch or set.

| Property | In NVIDIA's file | On the robot | How known |
|---|---|---|---|
| `status` | `disabled` | `okay` | measured: the kernel registers the slot |
| `cd-gpios` | missing | `5b c2 0`: line 194 of the main pin controller, signal `GPIO12`, low with a card in | measured |
| `vqmmc-supply` | regulator `sd3`, 1.8 V fixed | regulator `ldo6` (`vddio-sdmmc3-ap`), 1.8 to 3.3 V | measured: that regulator has one user and stands at 1.8 V |
| `vmmc-supply` | `vdd-3v3-sys` | the same | measured; nothing uses the other candidate, `vdd-3v3-sd` |
| `sd-uhs-sdr12`, `-sdr25`, `-sdr50`, `-sdr104` | missing | present | measured: the card runs in the mode SDR104 |

You have to change only the first two, because `vmmc-supply` stays as it is and the start-up code adds the others. NVIDIA's file carries a list of additions (`/plugin-manager`), and the start-up code applies those that fit the module's number. The addition for `3448-0002` from revision 300 on sets `vqmmc-supply`, the four speed properties, `no-sdio` and `no-mmc`. The robot's module is revision 402, so it gets them.

If the maker of your carrier board publishes a finished device tree, prefer that one. Otherwise make the change yourself (not tried on the robot):

1. Unpack the driver package, which makes the folder `Linux_for_Tegra`. As administrator, unpack the sample root file system into its folder `rootfs`, then run `sudo ./apply_binaries.sh` in `Linux_for_Tegra`. Check with `pwd` that you stand in the right folder before each of the two: unpacked in `/`, the sample system would overwrite the PC's own files.
2. The device tree is the file `kernel/dtb/tegra210-p3448-0002-p3449-0000-b00.dtb` in `Linux_for_Tegra`. Save it and switch the slot on, starting from the folder above `Linux_for_Tegra`:

   ```sh
   cd Linux_for_Tegra/kernel/dtb
   cp tegra210-p3448-0002-p3449-0000-b00.dtb original.dtb.saved
   fdtput -t s tegra210-p3448-0002-p3449-0000-b00.dtb /sdhci@700b0400 status okay
   ```

3. Tell the kernel how to learn that a card is there. Choose one way:
   - **You know the carrier's detect pin:** add `cd-gpios` with three numbers: the reference number of the main pin controller `/gpio@6000d000` (its property `phandle`, `0x5b` in this file), the pin's number, and `0`. The node already says `cd-inverted`. The command is `fdtput -t x FILE /sdhci@700b0400 cd-gpios 5b PIN 0`, with the device tree for `FILE` and the pin's number in hexadecimal for `PIN`. On the examined robot it is 194, so `PIN` is `c2`. Use that number only if your carrier is the same board; another carrier can have its switch on another pin.
   - **You do not know it:** add the empty property `non-removable`, which `fdtput FILE /sdhci@700b0400 non-removable` does, because without a value the command makes an empty property. The kernel then looks for the card once, at the start, which is enough for a card that holds the system. NVIDIA's staff give the same advice for a fixed card.
4. If your carrier board has a switch for the card's supply, make the property `vmmc-supply` name it.

This one file is enough. `flash.sh` writes it into the partitions from which the start-up code takes the device tree, and puts a copy into `/boot` and `/boot/dtb` of the system partition by itself. Nothing reads those copies (inferred): the entry in the built-in memory's `extlinux.conf` has no line `FDT` that would name them.

### How far the robot's own device tree is known

The robot's file was not read as a whole. But its entries for the card slot were, and the kernel reports much of the rest. Apart from the card slot, all of that agrees with NVIDIA's stock file:

- the same 24 supplies with voltages inside the same limits, and the same two unused ones;
- the same fixed outputs of the pin controller, 6, 151 and 152, and the same ten steps of the fan;
- the same serial ports, I2C buses and SPI devices, and the same numbered entries in the list of additions.

So a copy with only the slot changed should behave the same (inferred). One thing says that the file is not simply NVIDIA's with a value changed: it states that it was built on 27 June 2024, 16 days after NVIDIA's own (11 June 2024, 16:09:23). Who built it is not known.

The maker's kernel also lists no carrier board by its number, only the module, `3448-0002-402`. A second small memory does answer at 0x57 of [I2C bus 2](../hardware/buses-and-registers.md#devices-and-addresses), where NVIDIA's kit most likely keeps the number of its carrier (inferred), but nobody has read it yet. Until then you have to look at the board itself.

How this is known: NVIDIA's files of R32.7.5 and R32.7.6 taken apart, equal except for the build time; the robot's side from its kernel messages, [identifiers](../evidence/2026-12-29-computer-and-container/board-device-tree.txt), [devices](../evidence/2026-12-29-computer-and-container/platform-devices.txt), [regulators](../evidence/2026-12-29-computer-and-container/regulators.txt) and [card slot](../evidence/2026-12-29-computer-fan-load-and-restarts/card-slot.txt). NVIDIA's staff confirm node and method in a
[forum thread](../overview/references.md#nvidia-forum-nano-card-slot). The changed file was not tried.

## Write the built-in memory

With the changed device tree in place, NVIDIA's own flashing tool can write the memory that starts the computer. Nothing here was tried on the robot.

**HAZARD:** Writing erases everything in the built-in memory, and a wrong device tree leaves a computer that does not start. The way back is to put the computer into recovery mode ([how](../hardware/computer.md#recovery-mode)) and write it again. Never do it on a working robot without [a copy of that memory](../software/operations.md#back-up). Do it with the computer outside the robot, on a 5 V supply of its own whose voltage and polarity you [have measured](commissioning.md#7-prepare-the-computer-outside-the-robot), and do not cut that supply or pull the USB cable while the tool writes. If the writing breaks off, put the computer into recovery mode again and begin anew.

1. Put the computer into [recovery mode](../hardware/computer.md#recovery-mode), in which a PC can write its memory, and join it to the PC by USB. Where the pins for this mode are depends on the carrier board. If you cannot find them and the module still starts a Linux, `sudo reboot forced-recovery` on it does the same. Go on when `lsusb` on the PC lists a device `0955:7f21`.
2. Run in the folder `Linux_for_Tegra` on the PC:

   ```sh
   sudo ./flash.sh jetson-nano-devkit-emmc mmcblk0p1
   ```

   The board name selects NVIDIA's layout for this module: 17 partitions, of which `APP` with 14 GiB is the first. Names and sizes are on [storage and boot](../software/storage-and-boot.md#partitions).
3. Start the computer without a card and finish NVIDIA's [first set-up](#nvidias-first-set-up). This system is only a helper for the step that switches to the card, so any account will do. You can also skip the set-up: NVIDIA's script `l4t_create_default_user.sh`, in the folder `tools`, makes the account in `rootfs` before step 2, with `-u` for the name and `-p` for the password.

Do not update the packages of this helper system. Here the installer of `nvidia-l4t-bootloader` finds its module, so it should write NVIDIA's stock device tree over yours and switch the card slot off again (inferred from NVIDIA's scripts).

How this is known: read in NVIDIA's [driver package](../overview/references.md#nvidia-jetson-linux-r3275-package), whose board name for this module is the one in the command. That the maker used this command is inferred.

## Write the card

The computer now starts, but it still needs the system that the robot runs from. The card gets NVIDIA's finished image, which brings its partition table with it. Only the image's first partition matters here. The steps were not tried on the robot. All three are done on the PC, as administrator, and each of them can destroy the PC's own system if it hits the wrong place:

<!-- BEGIN GENERATED hazards id=disk-program-erases-wrong-disk -->
- HAZARD: **A program that writes a disk erases the disk you name.** Do not start a program that writes an image, changes a partition or enlarges a file system before you have proved which device name belongs to the memory card. Such a program asks for a device name such as `/dev/sdb` and does not know which disk you meant. The names can change each time a disk is plugged in, and what was overwritten cannot be brought back. Do it on a PC and never on the robot, whose system runs from its card. Unplug every other external disk. Run `lsblk -o NAME,SIZE,MODEL,TRAN,MOUNTPOINT` without the card and again with it: the device that is new and has the size of the card is the right one. Unmount its partitions, and look once more just before you press Enter. To recover: Stop the program at once with Ctrl+C and do not restart that computer. What was written over is lost and must come from a backup; the rest can sometimes be saved. A card can simply be written again. (Known by: inferred.)
<!-- END GENERATED -->

1. Unpack `sd-blob-b01.img`, prove the card's device name as above, and write the image to the whole card, that is, to the disk itself and not to a partition of it. This erases the card. Wait until the program has ended and `sync` has returned before you take the card out.
2. Prove the name again, because it can change when the card is plugged in anew. With the card's partitions not mounted, enlarge partition 1 to the end of the card and its file system with it, for example with `growpart` (Ubuntu package `cloud-guest-utils`), `e2fsck -f` and `resize2fs`. On the maker's images a [script at the first start](start-up-chain.md#the-first-start-of-a-new-memory-card) does this.
   NVIDIA's first set-up on the card also asks for the size of this partition and proposes the largest one, because `APP` is the last on the disk.
3. Copy the folder `/lib/modules/4.9.337-tegra` from the root file system that you flashed (`Linux_for_Tegra/rootfs/lib/modules/4.9.337-tegra`) to the same place on the card. Mount the card under a folder such as `/mnt` and write that folder in front of the target, because `/lib/modules` alone is the PC's own. Unmount the card afterwards. The image holds only the modules of 4.9.253, and the running kernel cannot load those (inferred). Without this step there are no graphics and no Wi-Fi at the first start.

Partitions 2 to 14 hold start-up code for the developer kit's module, which has no built-in memory. This robot does not need them: it [started from a card that has none](../software/storage-and-boot.md#what-starts-from-where). So a card with one ext4 partition numbered 1 would do as well (inferred; the card that was tried had three more). The folded table is for a copy that shall match the original in this too.

<details>
<summary>The 14 partitions of the card image, in the order of the disk: number, name, start and size</summary>

Start counts sectors of 512 bytes.

| Number | Name | Start | Size (KiB) |
|---|---|---|---|
| 2 | `TBC` | 2048 | 128 |
| 3 | `RP1` | 4096 | 448 |
| 4 | `EBT` | 6144 | 576 |
| 5 | `WB0` | 8192 | 64 |
| 6 | `BPF` | 10240 | 192 |
| 7 | `BPF-DTB` | 12288 | 384 |
| 8 | `FX` | 14336 | 64 |
| 9 | `TOS` | 16384 | 448 |
| 10 | `DTB` | 18432 | 448 |
| 11 | `LNX` | 20480 | 768 |
| 12 | `EKS` | 22528 | 64 |
| 13 | `BMP` | 24576 | 192 |
| 14 | `RP4` | 26624 | 128 |
| 1 | `APP` | 28672 | 13,475,840 in the image; the rest of the card on the robot |

</details>

How this is known: the table read from NVIDIA's image; that number, order, start sectors and sizes agree with the robot's card is measured ([storage](../evidence/2026-12-29-computer-and-container/storage.txt), [copy of the card](../evidence/2026-12-28-storage-backup/checking-the-copies.txt)). Of the names, `TBC`, `RP1`, `EBT`, `WB0`, `BPF`, `BPF-DTB` and `FX` were [read on the robot](../evidence/2026-12-29-makers-system-after-restarts/names-of-the-partitions.txt), in a list without their numbers; the others were not read on its card.

## Start from the card

Both memories are written, but the kernel still takes its root from the built-in one. One line in the helper system changes that (not tried on the robot).

**HAZARD:** From this change on, the computer needs the card to start. A wrong line leaves it without a system (inferred). The way back is to [write the built-in memory](#write-the-built-in-memory) again. Do this on a computer that you are building, not on a finished robot.

1. Put the card in and start the helper system. Go on only when `/dev/mmcblk1p1` exists and holds the system.
2. Save a copy of the file beside it first: `sudo cp /boot/extlinux/extlinux.conf /boot/extlinux/extlinux.conf.saved`. Then in `/boot/extlinux/extlinux.conf` of the helper system, change the line `APPEND` of the entry `primary` so that it reads as below, all in one line. After NVIDIA's flashing tool the line holds `${cbootargs} quiet` and then the options that begin with `root=/dev/mmcblk0p1`; replace all of it, and leave the lines `LINUX` and `INITRD` as they are:

```text
      APPEND ${cbootargs} quiet root=/dev/mmcblk1p1 rw rootwait rootfstype=ext4 console=tty0,115200n8,115200n8,115200n8 console=tty0 fbcon=map:0 net.ifnames=0 sdhci_tegra.en_boot_part_access=1 quiet splash
```

3. Start the computer again.

The table explains the line part by part. Two parts matter most: `root=/dev/mmcblk1p1` makes the computer run from the card, and `net.ifnames=0` is needed because the maker's programs use the name `wlan0`.

| Part of the line | Robot's value | What it does |
|---|---|---|
| handed on from the start-up code | `${cbootargs}` | memory layout, serial console, and the options that `flash.sh` stored, among them `root=/dev/mmcblk0p1` |
| root | `root=/dev/mmcblk1p1 rw rootwait rootfstype=ext4` | the later `root=` wins, so the system comes from the card |
| consoles | `console=tty0,115200n8,115200n8,115200n8 console=tty0` | messages go to the screen; the repeated speed means nothing on a screen, so `console=tty0` once is enough |
| other | `fbcon=map:0 net.ifnames=0 sdhci_tegra.en_boot_part_access=1` | text on the first screen; the names `eth0` and `wlan0`; access to the memory's start-up areas |
| look | `quiet splash` | few messages, start picture |

A word `quiet` stands also directly after `${cbootargs}`, as in NVIDIA's file.

How this is known: the options measured ([`/proc/cmdline`](../evidence/2026-12-29-start-up-settings/kernel-command-line.txt)), and the line read in the file of the built-in memory on 2026-12-29 ([reading](../evidence/2026-12-29-start-up-settings/start-up-files-in-the-built-in-memory.txt)). Which options `${cbootargs}` hands on is inferred from the order in which they appear and from NVIDIA's `p3449-0000+p3448-0002.conf` in the
[driver package](../overview/references.md#nvidia-jetson-linux-r3275-package).

## Bring the packages up to date

The computer now runs from the card, but with the packages of 2022. This step brings them to the robot's versions and adds the few that the robot's programs need.

### NVIDIA's first set-up

First finish NVIDIA's first set-up, with a network cable on `eth0`. With a screen connected it opens there. Without one it is a text dialog on the USB device socket: a PC joined to that socket shows a new port such as `/dev/ttyACM0`, at 115200 baud. The first start also fills in the processor family `t210` in NVIDIA's package source.

These answers matter for the robot; answer anything else that the set-up asks as you like. Only the account must be exact, and the rest can be changed later.

| Question | Answer |
|---|---|
| NVIDIA's license | accept |
| Language and keyboard | English; the keyboard is the one you type on |
| Time zone | Hong Kong gives the robot's zone, and together with English its language settings (inferred) |
| Name, computer name, account, password | account `ubuntu`, computer name `jetauto`, your own password ([why](#account-names-and-places)) |
| Size of the system partition | the largest, which is proposed |
| Power mode | `MAXN`, the default |

It does not ask about a swap file, because NVIDIA's set-up offers one only to modules with less than 4 GB of memory.

How this is known: the questions read in NVIDIA's package `nvidia-l4t-oem-config` of R32.7.1, the release of the image; the set-up was not run.

### The update and the added packages

**HAZARD:** Do not cure an error of the installers by entering `jetson-nano-devkit-emmc` in `/etc/nv_boot_control.conf`. The package holds start-up code for that name. Once the device names in the file fit as well, the installer writes NVIDIA's stock code over the built-in memory's, with the card slot switched off. The way back is to [write the built-in memory](#write-the-built-in-memory) again.

Then run these commands (not tried on a computer). They are for a new card in a computer outside the robot. Do not run them on a finished robot, and do not cut the supply while they work, because a half-finished update can leave a card that does not start; the way back is to [write the card](#write-the-card) again. If a package asks about a settings file, keep the installed one, which is the proposed answer; what the maker answered is not known.

```sh
sudo mkdir -p /opt/nvidia/l4t-packages
sudo touch /opt/nvidia/l4t-packages/.nv-l4t-disable-boot-fw-update-in-preinstall
sudo apt update
sudo apt full-upgrade
sudo rm /opt/nvidia/l4t-packages/.nv-l4t-disable-boot-fw-update-in-preinstall
sudo apt install zsh zsh-syntax-highlighting busybox curl python3-pip htop
sudo python3 -m pip install pip==21.3.1
sudo python3 -m pip install pyserial==3.5 netifaces==0.11.0 jetson-stats==4.2.7
sudo apt remove brltty
```

The last command is not from the robot, which has `brltty`, Ubuntu's program for Braille displays. It can take the serial port of a [voice device](voice-devices.md) away, and nothing on the robot needs it.

pip builds `netifaces` from source. It needs a compiler, which the image holds, and `python3-dev`, which `python3-pip` brings as a recommended package. `Jetson.GPIO` 2.0.17, which the button and network programs import, is in the image as the Ubuntu package `python3-jetson-gpio`.

### Why the empty file is needed

The second command makes an empty file, and it is there to get past two installers. Those of `nvidia-l4t-bootloader` and `nvidia-l4t-xusb-firmware` 32.7.6 want to write new start-up code. They read the kind of module from `/etc/nv_boot_control.conf`. On a card made from the developer kit's image that file names the board `jetson-nano-qspi-sd`, to which the number of your module, `3448-0002`, does not belong.

So the first package finds no start-up code that fits, and the second looks for a start-up chip that is not there. Both end with an error, and `nvidia-l4t-initrd`, which depends on the second, stays unfinished with them. The empty file is NVIDIA's own switch: while it exists the installers put their files in place and write no start-up code.

The switch has a side effect. While it exists, `nvidia-l4t-init` writes `/etc/fstab`, `/etc/hosts` and `/etc/hostname` anew, the last one empty, and adds the line `LANG=en_US.UTF-8` to `/etc/default/locale`. So set name, language and swap file after this step.
The update also enables `nvgetty.service` again; [switch it off](computer-system-services-and-files.md#services-to-switch-off-and-on) afterward, not before.

A later upgrade needs the file only if NVIDIA publishes a new version of one of the two packages, which is not to be expected. The installer then ends with its error again. Make the empty file, run `sudo dpkg --configure -a`, delete the file, and do these settings once more; without the file `nvidia-l4t-init` leaves them alone.

### What the commands leave out

The robot has 1285 packages that the image lacks, but it needs only those in the commands above, because its programs run in the container (inferred from what the maker's units and scripts call). The update gives the robot's versions, because its archives are closed; only the empty package `tensorrt` comes out newer.
One loss a user would notice: `nomachine`, the remote desktop of the maker's manual, is among them, so a copy is reached over SSH or at its own screen. What the other packages are, where they come from and how to install the whole set is on [computer system packages](computer-system-packages.md).

How this is known: the versions and the number measured, by comparing the robot's [package list](../evidence/2026-12-29-computer-and-container/packages.txt) with the image and with the archives' own lists of 2026-12-29. What the installers do is read in the scripts of [NVIDIA's packages of R32.7.6](../overview/references.md#nvidia-l4t-r3276-packages), whose list of modules was compared with
the robot's [board file](../evidence/2026-12-29-computer-and-container/board-release.txt); neither the error nor the way around it was tried on a computer.

## Account, names and places

You enter the account in the first set-up of the card, and it must be exact, because the scripts, the container's mounts and the sound path hold its name and number. Set the computer's name and the language after the update, which overwrites them.

| Setting | Value | Why |
|---|---|---|
| Account | `ubuntu`, number 1000, group 1000, home `/home/ubuntu` | the paths `/home/ubuntu/...` and `/run/user/1000/pulse` are written into scripts and container |
| Login shell | `/usr/bin/zsh` | comfort; the scripts name their shell themselves |
| Password | your own | nothing in the robot's programs needs the maker's |
| Computer name | `jetauto` in `/etc/hostname` | the maker's name for it, from another of its robots; no program on the computer was found to need it. It also needs a line in `/etc/hosts` (below) |
| Time zone | `Asia/Hong_Kong` | times in logs; the container uses UTC |
| Language | `LANG=en_HK.UTF-8` and `LANGUAGE=en_HK:en` in `/etc/default/locale` | texts and numbers; any UTF-8 setting serves |

In `/etc/hosts` write `jetauto` behind the address that Ubuntu uses for a computer's own name, which is `127.0.0.1` with a 1 in the third place, too. This writes the line: `printf '127.0.%d.1\tjetauto\n' 1 | sudo tee -a /etc/hosts`. The robot's own file has no line for its present name.

Do not set `LC_ALL`. The published reading shows `LC_ALL=en_US.UTF-8`, but that most likely came with the login for the reading, because an SSH client can hand its own `LC_` variables over (inferred). After the update `/etc/default/locale` holds a second line `LANG=`; delete it. If `locale -a` does not list `en_HK.utf8`, make it with `sudo locale-gen en_HK.UTF-8`.

Groups give the account the right to use devices and services. NVIDIA's first set-up puts the account into most of these. Add those that are missing:

| Group | For |
|---|---|
| `docker` | the desktop icons and your own login call `docker exec` without administrator rights |
| `dialout`, `tty` | serial ports: `/dev/ttyTHS1` for the lidar |
| `gpio`, `i2c` | the pins and I2C buses of the 40-pin header, for tests and programs that you start yourself |
| `video`, `audio` | graphics, cameras, sound |
| all others that the first set-up gives, such as `plugdev` and `cdrom` | Ubuntu's and NVIDIA's normal set for the first account; leave it as it is |
| `jtop` | made by jetson-stats, for its display |

Which commands the account may run as administrator, and how, is your decision; the [start-up chain](start-up-chain.md#the-unit-that-starts-the-robots-programs) says what its unit needs.

How this is known: the settings measured on 2026-12-29 ([system](../evidence/2026-12-29-computer-and-container/operating-system.txt), and `/etc/hosts` read the same day); the groups follow from what each is for (inferred); that the language stands in `/etc/default/locale` is inferred from NVIDIA's and Ubuntu's set-up.

## Desktop and sound

The account's graphical session is the next layer. The robot walks without it, but the maker's windows need the desktop, and the voice programs use the sound service that runs in it. NVIDIA's stock settings are right for both.

The start target is the graphical one: `systemctl get-default` gives `graphical.target`. The login program is `gdm3`, with the display system Wayland switched off, and the session is `unity` (`/usr/share/xsessions/unity.desktop`). Windows and sound work only while a session of the account `ubuntu` is open, so log in on the screen to open one. How a session opens on a copy that has no screen is your own choice.

One autostart entry of the maker sets the screen size when no screen is connected; it is on [the start-up chain](start-up-chain.md#the-screen-script). All other entries that start with the session are stock.

Sound is served by PulseAudio. It runs as a program of that session, not for the whole system, and offers its socket at `/run/user/1000/pulse/native`. The container gets the folder, which is why the number 1000 of the account matters. The maker's own unit `pulseaudio.service`, a system-wide service, exists and is disabled; do not make it.

The computer itself has two sound cards, HDMI (`tegrahda`) and the module's internal one (`tegrasndt210ref`). A voice module adds its own over USB.

How this is known: the login program, the sessions installed and the start target measured on 2026-12-29 ([displays](../evidence/2026-12-29-computer-and-container/displays.txt)); the stock settings read in NVIDIA's image.

## Swap and power

With the desktop and the robot's programs running, more than half of the computer's 4 GB of memory is in use. Swap, space to which the kernel moves memory pages when memory runs short, is the reserve. The robot has two kinds of it.

The first is compressed and lies in the memory itself. NVIDIA's `nvzramconfig.service` makes one area for each of the four cores, together half the memory (495.5 MiB each), with priority 5. You have nothing to do.

The second is a file of 4 GiB at `/swapfile`, which is not part of the image. The original has its line four times in `/etc/fstab`; systemd complains at each start and uses it once. Write it once, and only if `swapon --show` does not list `/swapfile` yet (not tried on the robot). Keep the `-a` in the second line: without it the command replaces `/etc/fstab`, the list of the file systems, and the computer may not start again:

```sh
sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile
echo '/swapfile swap swap defaults 0 0' | sudo tee -a /etc/fstab
sudo swapon /swapfile
```

The power settings can stay as NVIDIA made them. The power mode is `MAXN`, number 0, the default. NVIDIA's `/etc/nvpmodel.conf` leaves all four cores on in it and sets no upper limits. The other mode, `5W`, leaves two cores, at most 918 MHz, and 640 MHz for the graphics processor.

One value is not fully explained. The processor clock, which the kernel sets by the rule (governor) `schedutil`, lies between 1200 and 1479 MHz on the robot. NVIDIA's mode file sets no lower limit, and neither does its start script. The likely cause is NVIDIA's own service `nvphs.service`, which runs on the robot: it can raise the lower limit while programs run (inferred). It is part of the image, so your copy has it too. Set nothing by hand.

How this is known: measured ([memory](../evidence/2026-12-29-computer-and-container/memory.txt), [power mode](../evidence/2026-12-29-computer-and-container/power-mode.txt), [processor](../evidence/2026-12-29-computer-and-container/cpu.txt)); the limits of the modes read in NVIDIA's image. The maker's
command for the swap file is not known.

## Docker

Docker, which will run the container, is ready after the update: the image brings it, and the update takes it to `docker.io` 20.10.21 with containerd 1.6.12 and runc 1.1.4. Keep it at its default settings. The table is for comparing:

| Setting | Value |
|---|---|
| `/etc/docker/daemon.json` | one entry, NVIDIA's from the image: under `runtimes`, the name `nvidia` with `path` `nvidia-container-runtime` and an empty list `runtimeArgs` |
| Default runtime (the program that starts containers) | `runc`; the robot's container uses this one |
| Storage | `overlay2` on ext4, in `/var/lib/docker` |
| Control groups | version 1, driver `cgroupfs` |
| Log of a container | `json-file` without a size limit |
| Services | `docker.service`, `docker.socket` and `containerd.service` enabled |

The storage method needs the kernel module `overlay`, one more reason why kernel and modules must have the same version. How to make image and container is on [container image](../software/container.md).

One of the folders that the container shares, `/run/user/1000/pulse`, exists only while a session of the account is open. What follows for the sound is on [the start-up chain](start-up-chain.md#sound-needs-an-open-desktop-session).

How this is known: measured on 2026-12-29 (`docker info`, `docker inspect`); the file in NVIDIA's image is the same.

## Services, device rules and files

Docker is ready now, but the lidar's port is still taken and the devices have no fixed names. The last part of the work is on [computer system services and files](computer-system-services-and-files.md):

- switch off [`nvgetty.service`](computer-system-services-and-files.md#services-to-switch-off-and-on), which holds the lidar's port, after every update of NVIDIA's packages;
- write the [device rules](computer-system-services-and-files.md#device-rules);
- fill the [home folder](computer-system-services-and-files.md#the-home-folder);
- decide who makes the [wireless connection](computer-system-services-and-files.md#network).

Do these four before the tests, because the third group of tests looks at them.

## Check your copy

Type these commands on the computer, started from the card. They only read. The expected results are the examined robot's, unless a line says otherwise.

The first group shows whether the two memories fit together. If one of these fails, go back to [the card slot](#switch-on-the-card-slot) or [the start from the card](#start-from-the-card) before you look at anything else.

| Command | Expected |
|---|---|
| `uname -rv` | `4.9.337-tegra #1 SMP PREEMPT Tue Jun 11 16:07:05 PDT 2024` with R32.7.5 in the built-in memory; `Mon Nov 4 23:41:41 PST 2024` with R32.7.6 |
| `ls /lib/modules` | holds `4.9.337-tegra`, the same version as above |
| `tr '\0' ' ' < /proc/device-tree/compatible` | begins `nvidia,p3449-0000-b00+p3448-0002-b00` |
| `tr '\0' ' ' < /proc/device-tree/nvidia,dtbbuildtime` | `Jun 11 2024 16:09:23` with your changed file of R32.7.5; the robot's own file says `Jun 27 2024 06:56:33`. A date of another release means that NVIDIA's stock file has replaced yours |
| `cat /proc/device-tree/sdhci@700b0400/status` | `okay` |
| `dmesg \| grep mmc1:` | `SDHCI controller on sdhci-tegra.2`, then a new `ultra high speed SDR104` card (the speed depends on the card) |
| `findmnt -n -o SOURCE,FSTYPE /` | `/dev/mmcblk1p1 ext4` |
| `tr ' ' '\n' < /proc/cmdline \| grep ^root=` | two lines, `/dev/mmcblk0p1` first and `/dev/mmcblk1p1` last |
| `sed 's/.* quiet root=/root=/' /proc/cmdline` | everything from `root=/dev/mmcblk1p1` to `quiet splash`, as in [the finished line](#start-from-the-card) |
| `lsblk -o NAME,PARTLABEL /dev/mmcblk0` | 17 partitions, `APP` to `UDA` |

The second group shows whether the packages and the settings are right after the update.

| Command | Expected |
|---|---|
| `head -1 /etc/nv_tegra_release` | `R32 (release), REVISION: 7.6`, with `BOARD: t210ref` |
| `dpkg --audit` | nothing; it names `nvidia-l4t-bootloader`, `nvidia-l4t-xusb-firmware` or `nvidia-l4t-initrd` if the update ran without the empty file (inferred) |
| `head -1 /etc/nv_boot_control.conf` | `TNSPEC 3448-402-0002-B.0-1-0-jetson-nano-qspi-sd-mmcblk0p1`; the second and fourth part are your module's revision |
| `id ubuntu` | number 1000; on a copy also the groups that you chose from [the table](#account-names-and-places) |
| `cat /etc/hostname; grep -cE '^127[.0-9]+[[:space:]]+jetauto$' /etc/hosts` | `jetauto`, then `1` on a copy (`0` on the robot) |
| `cat /etc/default/locale` | one line `LANG=` and one line `LANGUAGE=`, with the values of [the table](#account-names-and-places) (the file was not read on the robot) |
| `dpkg-query -W brltty` | no such package on a copy; the robot has 5.5 |
| `swapon --show` | `/swapfile` 4G with a negative priority, four `zram` areas of 495.5M with priority 5 |
| `grep -c '^/swapfile' /etc/fstab` | `1` on a copy (4 on the robot) |
| `nvpmodel -q` | `MAXN` and `0`. A warning about the fan and two errors about `emc_iso_cap` are normal without administrator rights |
| `python3 -c "import Jetson.GPIO, serial, netifaces"` | no message |

The third group shows whether the services and devices are ready for the robot's programs.

| Command | Expected |
|---|---|
| `docker info --format '{{.ServerVersion}} {{.Driver}} {{.DefaultRuntime}}'` | `20.10.21 overlay2 runc` |
| `lsmod \| grep -E 'rtl8822ce\|cdc_acm\|overlay\|nvgpu'` | four modules (`cdc_acm` once the control board is joined) |
| `systemctl is-enabled nvgetty`, after the last package update | `disabled` |
| `systemctl is-active nvgetty`, after a restart | `inactive`; `active` means that the lidar's port is taken |
| `systemctl --failed`, on a copy without the left-over units | only `nv-l4t-bootloader-config.service` |
| `ls -l /dev/lidar /dev/rrc` | links to `ttyTHS1` and, with the control board joined, `ttyACM0` |

To compare all packages, take the [robot's list](../evidence/2026-12-29-computer-and-container/packages.txt), saved as `packages.txt`, to your computer and run:

```sh
export LC_ALL=C
grep 'ii $' packages.txt | cut -f1,2 | sort > robot.txt
dpkg-query -W -f='${Package}\t${Version}\t${Architecture}\t${db:Status-Abbrev}\n' | grep 'ii $' | cut -f1,2 | sort > mine.txt
join -t "$(printf '\t')" mine.txt robot.txt | awk -F'\t' '$2 != $3'
```

You should see one line, `tensorrt` with your newer version and the robot's 8.2.1.8. The blank after `ii` belongs to the search, because `dpkg-query` fills this field to three characters. The robot's 19 lines with `rc` are packages that were removed and left settings behind, so the search passes over them. A copy made with the short commands has more than a thousand packages fewer, and still holds most of the 135 that the robot lost; neither shows here.

How this is known: the results measured on 2026-12-29; the one for R32.7.6 read from NVIDIA's kernel file. The comparison was tried on a PC with the robot's list and a copy of it in which `tensorrt` was newer.

## What a rebuild should not copy, and what it must

A copy that passes these checks need not be the same in everything, because the robot carries much that nothing uses.

**Leave out** ROS 1, the Python packages for neural networks, the left-over units, the repeated line for the swap file and the repeated package sources. Leave out too the second entry `JetsonIO` in the card's `extlinux.conf`: an NVIDIA tool made it in 2022 for the pins of the 40-pin header, and nothing starts it. The packages are no trouble, but they fill a good part of a card that is 91 percent full.

**Copy exactly** what the robot's programs rely on: the account name `ubuntu` with number 1000, the paths under `/home/ubuntu`, the names `wlan0`, `/dev/rrc` and `/dev/lidar`, the kernel version on both memories, and the disabled `nvgetty.service`.

NVIDIA and Ubuntu have ended or are ending support for this base; see [operating system](../software/operating-system.md#support-and-updates). A newer system for this module does not exist from NVIDIA, which is why the robot runs its ROS 2 in a container. The hardware can do more: a system of 2026 with a patched kernel [ran on the examined robot](../software/operating-system.md#a-newer-system-on-this-computer), but the maker's programs are not part of it.

**Next:** the [start-up chain](start-up-chain.md), which makes this computer start the robot's programs, and [the container](../software/container.md), in which they run. Read [computer system packages](computer-system-packages.md) first only if you want the maker's whole set of packages.

## Open questions

The recipe leads to a system that the robot's programs cannot tell from the original as far as is known. What is open concerns mostly the carrier board and the content of the built-in memory, so look first at what your own carrier board needs for its card slot.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Switch on the card slot:** read the robot's own device tree with `dtc -I fs /proc/device-tree` and compare it with NVIDIA's file of R32.7.5 for every difference outside the card slot. Detect pin and supply of the slot are known.
- TODO(teardown-photo): **Switch on the card slot:** read the name of the carrier board, and look for its maker's device tree.
- TODO(robot-on): **Start from the card:** read `/etc/nv_tegra_release` and the checksum of `/boot/initrd` in the system partition of the built-in memory, `/dev/mmcblk0p1`.
- TODO(robot-on): **Write the card:** print the names of the partitions with their numbers, `sudo sfdisk -d /dev/mmcblk1`. Seven of the names were read; the order, and the names that the built-in memory has too, are open.
- TODO(robot-on): **Swap and power:** find what holds the processor clock at 1200 MHz or more: read the lower limit, stop `nvphs.service` for a minute, read it again, and start the service.
- TODO(robot-on): **Account, names and places:** print `/etc/default/locale`, and look whether any file sets `LC_ALL`: `grep -r LC_ALL /etc/default /etc/environment /etc/profile.d ~/.zshrc ~/.profile`.
- TODO(robot-on): **Bring the packages up to date:** on a second computer with this module, note whether the update without the empty file ends with the errors described, and look in `/opt/ota_package/bl_update_payload.log`.
- TODO(robot-on): **The work in order:** try the whole recipe on a second computer and card, and enter what had to be changed.

</details>

## References

<!-- BEGIN GENERATED references -->
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image))
- [Jetson Linux R32.7.5 page](https://developer.nvidia.com/embedded/linux-tegra-r3275) ([details](../overview/references.md#nvidia-jetson-linux-r3275-package))
- [NVIDIA's packages of R32.7.6](https://repo.download.nvidia.com/jetson/t210) ([details](../overview/references.md#nvidia-l4t-r3276-packages))
- [Forum thread on the Nano's card slot](https://forums.developer.nvidia.com/t/microsd-card-not-detected-on-jetson-nano-production-module/80776) ([details](../overview/references.md#nvidia-forum-nano-card-slot))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
