<!--
title: Storage and boot
description: "The computer's memory devices and what is stored where -- which one holds the running system, the partitions, swap, what the computer starts from, how to start another system from a second card, what happens without a card, what to check after a loss of power, and what a backup must hold."
part: software
status: draft
order: 2
group: From power-on to the last program
-->
# Storage and boot

Two memories hold the software of the robot's computer, a Jetson Nano, and the robot needs both. The computer starts from the one that is built into
its module. Then it changes over to a memory card, which holds the system that runs: Ubuntu and, in a [container](container.md) (a second, closed-off
Linux system), ROS 2 and the maker's programs. Every other layer of the [software stack](software-stack.md) on the computer depends on these two, and
[start-up](startup.md) goes on where this page ends. The built-in memory also holds a second system, which is not the one that runs. An edit there does
not change the robot's programs, so check which memory a file is on before you change it.

This page rests on readings of the examined robot of 2026-12-28 to 2026-12-30 and on NVIDIA's guide for the computer module. That the kernel comes from the built-in
memory was tried with a card that has none on its first partition. Of the start-up code only the version and some settings of its last part were read. No start was tried without a card, and no backup has been restored.

The drawing shows that the first four stages of the start are read from the built-in memory and only the running system comes from the memory card. A
dashed arrow marks what is inferred or taken from NVIDIA's guide, the solid one what was measured.

![The partitions of the built-in memory and of the memory card, and from which one each stage of the start is read](../images/storage-and-boot/memory-devices-and-partitions.svg)

## How one start passes from the built-in memory to the card

Follow one start through the five stages of the drawing. First NVIDIA's start-up code runs, a chain of small programs that each start the next. The first
is read from two small start-up areas of the built-in memory. The later ones use its partitions, the sections into which a memory is divided. They read the device tree, a
description of the hardware for the kernel, from the partition `DTB`. From `TOS` they load the secure operating system, which runs beside Linux. The last of the chain is U-Boot,
in the partition `LNX`.

U-Boot loads the kernel, the part of Linux that runs the hardware, together with the options for its start. It takes both from the folder `/boot` of the
built-in memory's largest partition, `APP`. That is the system partition, the place of a Linux system's files. So far nothing has come from the card.

One of the options tells the kernel to use the card. About 3 seconds after its own start, the kernel mounts the card's system partition as the root of the system,
the folder `/` in which all others lie. From here on the computer runs from the card. The kernel starts systemd, Ubuntu's service manager, and systemd starts everything else, up to
the robot's programs.

This has four consequences:

- A robot whose card is good can still fail to start if the built-in memory is damaged.
- A new kernel on the card may change nothing, because the kernel that runs comes from the built-in memory.
- Another card with another system can be started in the same slot, and [the maker's card stays untouched](#start-another-system-from-a-second-card).
- Writing the card again repairs the card only. The built-in memory has [its own way back](#memory-devices).

How this is known: the last stage, with its time, was measured on 2026-12-29, and that kernel and options come from the built-in memory on 2026-12-30. That the kernel file is the one in the folder `/boot` of `APP`, and
from which partition each earlier stage is read, is inferred; [what starts from where](#what-starts-from-where) gives the reasons. What each partition is for is from the [Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide) topic "Partition Configuration".

## Memory devices

The start has touched both memories. This table tells them apart by their device path, the name that Ubuntu's tools print, and says what you lose with each.

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,device_path,size_mib,holds,if_lost where=kind:device -->
| Name | Device path | Size (MiB) | Holds | If it is lost |
|---|---|---|---|---|
| memory card | /dev/mmcblk1 | 59638 | The running system: Ubuntu, Docker, the container with ROS 2, and the maker's programs. | The robot's programs are gone. The maker's system image, written to a card, brings back the state as sold. |
| built-in memory | /dev/mmcblk0 | 15028 | NVIDIA's start-up code in 16 small partitions, and a second system partition that is not the running one. | The computer would not start, even with a good memory card. NVIDIA's flashing tool writes it again from another computer. (inferred) |

- **memory card:** An SD card of 62,534,975,488 bytes, which the system shows as 58.2 GiB. A card for a whole copy of it must have at least as many bytes. The reading also shows a 16 MiB read-only file as a device (loop0); it is no memory device. Who made the card is not recorded.
- **built-in memory:** Flash memory of type eMMC on the computer module, reported as DG4016. Writing the maker's image to the card does not change it. It has 15,758,000,128 bytes, which the system shows as 14.7 GiB.
<!-- END GENERATED -->

The last column is the one to remember, because the two memories have different ways back. [The maker's image](#the-makers-system-image) restores the card. The built-in memory
cannot be taken out. It has to be written with NVIDIA's tool from another computer, which [computer system image](../rebuild/computer-system-image.md#write-the-built-in-memory) describes (not tried on the robot).

While the robot runs, you can meet files of both memories side by side. If you open the system partition of the built-in memory on the desktop, Ubuntu puts it into a
folder under `/media`. Files there are not part of the running system. So before you edit a file, check that its path does not begin with `/media`.

How this is known: measured on 2026-12-29 (`evidence/2026-12-29-computer-and-container/storage.txt`), the exact sizes on 2026-12-28 with the [backup](../evidence/2026-12-28-storage-backup/README.md). Where the card slot is, and whether you can reach the card without
tools, has not been seen.

## Commands to inspect it

To see whether your robot is laid out in the same way, type these on the computer, not in the container. They change nothing. The examined robot was asked the same
questions with a longer form of the commands.

| Question | Command | Answer on the examined robot |
|---|---|---|
| Which devices and partitions are there? | `lsblk -o NAME,SIZE,TYPE,FSTYPE` | `mmcblk0` with 17 partitions, `mmcblk1` with 14 |
| Which device holds the running system, and how full is it? | `df -hT /` | `/dev/mmcblk1p1`, 91 percent |
| Which swap areas are in use? | `swapon --show` | `/swapfile` and four areas named `zram` |

If the second answer names `mmcblk0`, your robot is laid out differently, and the paths on this page do not fit it. By the maker's script for the
[first start](#the-first-start), the card has that name on a robot with another kind of computer module.

How this is known: measured on 2026-12-29 (`storage.txt` and `memory.txt` in `evidence/2026-12-29-computer-and-container/`).

## Partitions

The commands print more than thirty partitions, but only two of them are large, and only those two hold files that you can open. They are the first partition of each memory.

- **On the card,** the system partition `/dev/mmcblk1p1` holds the whole running system and fills the card except for the first 14 MiB. The 13 small partitions
  there hold start-up code for the other Jetson Nano module, the one of NVIDIA's developer kit, which has no built-in memory (inferred). This robot does not need them: it starts from a card that has none.
- **In the built-in memory,** the system partition `/dev/mmcblk0p1` holds a system of release R32.7.5 (inferred), one version of L4T, NVIDIA's Linux for the Jetson. The 16 small
  partitions follow NVIDIA's standard layout. Four hold what the start needs or may need: `DTB`, `TOS`, `EKS` and `LNX`. Four more, the names that end in `-1`, are their spare copies. The rest hold
  start pictures, the firmware of the USB controller, space reserved by NVIDIA and a place for user data.

For someone who changes files this means: work on the card, and leave the built-in memory alone. The name, size and content of every partition are in
[all partitions](#all-partitions).

How this is known: paths and sizes, and the names in the built-in memory, were measured on 2026-12-29. What its small partitions hold is NVIDIA's description, not a reading of their
content, except for U-Boot in `LNX`. What the card's small partitions hold is inferred, because their number, order and sizes agree with
[NVIDIA's card image](../overview/references.md#nvidia-jetpack-461-card-image) for the other module. That the robot starts without them was [tried on 2026-12-30](../evidence/2026-12-30-start-from-another-card/README.md) with another card; they
were not deleted from the maker's.

## What starts from where

If you plan to change the kernel or its options, you need to know which copy counts. It is the one in the built-in memory. Nobody has watched the first stages of the start, but one trial and four readings say so.

The trial is the strongest. The maker's card was taken out, and another card was put into the slot. Its first partition held a small start program under `/sbin/init`, but no kernel, no device tree and
no `extlinux.conf`. The card had no start-up partitions either. The computer started from it at the first try, and the built-in memory had not been changed. So the kernel, its device tree and its options came from there, and the
kernel then ran `/sbin/init` from the first partition of the card that it found in the slot. The four readings fit this:

1. The module reports itself as P3448-0002, the kind with built-in memory. NVIDIA keeps the start-up code of this kind there.
2. The kernel in use is the one of NVIDIA's release R32.7.5, while the card holds R32.7.6.
3. The kernel was told to use the card as its root. The card's own settings file, `/boot/extlinux/extlinux.conf`, names another root, the built-in memory. So the options did not come from that file.
4. The settings file in the built-in memory has one entry, and its line of options is word for word what the kernel was started with. The kernel file beside it is not the card's: both are 34,707,464 bytes long, but their checksums differ.

So be careful with a kernel update. A kernel package is installed on the memory card, and the kernel in the built-in memory stays as it was. If the package has the same version
number, the update may change nothing; [limits and known problems](#limits-and-known-problems) has the check to make. If it has another number, the card's
kernel modules, the drivers that the kernel loads when it needs them, no longer fit the kernel that runs. Then Wi-Fi, graphics and Docker would be missing (inferred); see
[support and updates](operating-system.md#support-and-updates).

NVIDIA's stock files alone do not make such a start. They leave the card slot of this module switched off, yet the robot runs from its card. The device tree in the built-in memory is
therefore a changed one (inferred). If you write that memory again, you need the change too. How to make it is on
[computer system image](../rebuild/computer-system-image.md#switch-on-the-card-slot), and so is [why the two memories hold different releases](../rebuild/computer-system-image.md#how-the-system-came-to-be).

How this is known: the [trial with another card](../evidence/2026-12-30-start-from-another-card/README.md) was made on 2026-12-30 on one robot, and the first kernel's messages were not saved. The readings were made on 2026-12-29, the fourth as the [reading of the start-up settings](../evidence/2026-12-29-start-up-settings/README.md).
From which partition each of the first stages is read is inferred from the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide) topic "Partition Configuration". The stages are also described, for a carrier board that
is not NVIDIA's, in the [Jetson Nano bring-up guide](../overview/references.md#nvidia-jetson-nano-bring-up-guide).

### What U-Boot looks for

If a start fails, or you want the computer to start from something else, you need to know the last start-up program. It is U-Boot 2020.04, and both of its copies, `LNX` and `LNX-1`, hold the same version text,
`U-Boot 2020.04-g4335beb692 (Jun 11 2024 - 16:04:16 -0700)`. NVIDIA's kernel of release R32.7.5 was built less than three minutes later, so this U-Boot is most likely NVIDIA's own of that release (inferred).

By the settings built into it, U-Boot waits 2 seconds and then goes through this list until something starts:

| Order | U-Boot's name | What it means |
|---|---|---|
| 1, 2 | `mmc1`, `mmc0` | two memories of the kind of the card and the built-in memory |
| 3 | `usb0` | a drive at a USB socket |
| 4 | `nvme0` | a solid-state drive |
| 5, 6 | `pxe`, `dhcp` | the network |

On each it looks in the folders `/` and `/boot/`, first for the settings file `extlinux.conf`, then for a start script, and last for a start file of the kind that PCs use (EFI). The maker's card holds such a settings file, and yet the robot starts with the one in the
built-in memory. So `mmc1` is probably not the card slot, or U-Boot cannot read the slot (inferred). Do not count on U-Boot finding a kernel on the card. Nobody has tried a start from a USB drive.

This command, on the computer, shows the version and only reads (a short form of the one that was run):

```sh
sudo head -c 8M /dev/mmcblk0p5 | strings | grep '^U-Boot 20'
```

How this is known: [read from the two partitions](../evidence/2026-12-29-start-up-code/README.md) on 2026-12-29. These are the settings built into the program; whether stored ones replace them was not looked for, and no start was watched on a console.

### Start another system from a second card

Because the card only has to hold the running system, you can try another system without touching the maker's. Shut the computer down, take the maker's card out, keep it safe, and put the other card into the slot. On
the examined robot a card of 119.4 GiB started in this way at the first try, and again after a restart. It has to meet one condition: the kernel in the built-in memory must find on its first partition, in the format ext4, a program `/sbin/init` that it can run.

That kernel is the old 4.9.337. A system with a newer kernel therefore needs a small program in that place, which loads the new kernel and hands over to it. The Linux tool `kexec` does this, and the kernel in the built-in memory
allows it. So nothing in the built-in memory has to change, and as long as the second system does not write to that memory, the maker's card stays a way back (inferred). Take care with device names: under a newer kernel the
card is `mmcblk0`, the name that the built-in memory has under the maker's system.

Three things are needed for such a handover:

- **The tool.** The maker's system has no `kexec`. The one from Ubuntu 18.04's package kexec-tools, version 2.0.16, works with the old kernel.
- **A device tree that states the working memory.** U-Boot fills this in only for the kernel that it starts itself. The maker's kernel got two areas: 0x7EE00000 bytes from address 0x80000000, and 0x7F200000 bytes from 0x100000000. The device tree that was handed over held the same two. The card slot must be
  switched on in it as well.
- **A kernel that can take over from a running one.** An unchanged kernel 7.2.11 froze, because the old kernel leaves parts of the computer switched on. [What to repair](operating-system.md#what-the-makers-kernel-leaves-switched-on) is on operating system.

HAZARD: When you put the maker's card back, its programs start with the computer and move the legs and the arm. Keep the main power switch off or the robot on a stand for that start.

Putting the maker's card back should bring the maker's system back, because neither memory was changed (inferred; no such start is recorded). Which devices of the robot work under a newer system is on
[operating system](operating-system.md#a-newer-system-on-this-computer). What that system must set on the computer, first of all the clock limit, is on [computer under another system](../hardware/computer-under-another-system.md).

How this is known: [measured on 2026-12-30](../evidence/2026-12-30-start-from-another-card/README.md), on one robot, with the computer on a supply of its own and the main power switch off. That card held [another system than the maker's](../overview/as-examined.md#readings-under-another-system), not a copy of the maker's card. The missing tool, the kernel's option and the two areas of memory were [read on 2026-12-29](../evidence/2026-12-29-another-kernel-by-kexec/README.md). A handover to one of NVIDIA's own kernels was not completed.

### If there is no card in the slot

Without a card the computer should not fall back on the system in its built-in memory, although that is a complete one. It should stop with the message `ERROR: mmcblk1p1 not found` after about 10 seconds (inferred; no such start was made). The reason is a small script of NVIDIA's that the kernel runs before it changes over to the card. It lies in the
file `/boot/initrd` of the built-in memory. The script waits for `/dev/mmcblk1p1` in 50 rounds of 0.2 seconds. If the card has not appeared by then, it writes the message to the kernel's messages, and the start goes no further. Another message comes if the
card is there but its first partition cannot be mounted.

So with a missing or badly seated card you get no network and none of the robot's programs, and waiting does not help. A screen on the computer should show the message. Switch the computer off, seat the card and start again.

How this is known: the script `init` in `/boot/initrd` of the built-in memory, read on the examined robot on 2026-12-29, and the [options of the kernel](../evidence/2026-12-29-start-up-settings/kernel-command-line.txt), which name `/dev/mmcblk1p1` as the root.

### After a loss of power

An empty battery or a pulled plug stops the computer in the middle of its work, and the file systems in the two memories are then not closed properly. The kernel repairs them by itself at the next start. To see whether it had to, type this on the computer. It only reads, and it was run on the examined robot:

```sh
dmesg | grep EXT4-fs
```

A line with `recovery complete` means that this file system had not been closed and that the kernel has put it in order (inferred). On one start of the examined robot it came for both memories:

| Seconds after the kernel started | Memory | What the kernel said |
|---|---|---|
| 4.2 | memory card, `mmcblk1p1` | `14 orphan inodes deleted`, `recovery complete`, then `mounted filesystem` |
| 25.7 | built-in memory, `mmcblk0p1` | `recovery complete`, then `mounted filesystem` |

The system came up after this repair, and nothing more had to be done. But what a program had not yet written to the memory is lost (inferred). So look at files that were being written, such as a recording or a map. That one repair went well
does not show that every one will, so [shut the computer down](operations.md#shut-down-and-switch-off) before you cut its power.

How this is known: the messages were [measured on 2026-12-28](../evidence/2026-12-28-storage-backup/README.md) on one robot and one start, with the computer alone on a power bank. That a loss of power came before is inferred: the computer's supply had just been moved
from a wall outlet to the power bank. Messages of a start after a proper shutdown were not read for comparison.

## Free space on the card

Because everything runs from the card, your programs and recordings share its free space with the whole system. On 2026-12-29 the card was nearly full: 50 GiB of 58 GiB
were in use and 5.3 GiB were free. Look with `df -hT /` before you install or record something large.

A large part of the space in use goes to the container with its image, 19.7 GB by Docker's count. The robot also fills the card by running. Each start of a ROS launch file, a list
of programs to start together, leaves small files in the container's folder `/tmp`, and a restart does not empty that folder. It held 27,883 of them; see
[files that pile up](container.md#files-that-pile-up).

How this is known: measured on 2026-12-29 (`storage.txt` and `container-size.txt` in `evidence/2026-12-29-computer-and-container/`).

## Swap

The card also helps out when the working memory is full. Swap is the space to which the kernel then moves memory pages, the pieces in which it hands out memory. The robot has two
kinds, and only one of them is on the card. The table says where each lies and how much it can take.

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,device_path,size_mib,holds where=kind:swap -->
| Name | Device path | Size (MiB) | Holds |
|---|---|---|---|
| swap file | /swapfile | 4096 | Memory pages that do not fit in the working memory, after the compressed swap is full. |
| compressed swap in working memory | /dev/zram0 to /dev/zram3 | 1982 | Memory pages in compressed form (method lzo). It lies in the working memory itself, not on a memory device. |

- **swap file:** A file on the system partition, not a partition. None of it was in use at the reading. The file /etc/fstab lists it four times; the system uses it once.
- **compressed swap in working memory:** Four areas of 495.5 MiB, made at every start by nvzramconfig.service. They have priority 5 and the swap file -1, so these are filled first. The size is the most they can hold before compression.
<!-- END GENERATED -->

The kernel fills the compressed swap first, and that takes its space from the working memory itself. The swap file on the card comes second. So if `swapon --show` reports that
`/swapfile` is in use, the compressed swap was full at some time. At the reading the kernel had not needed the file, although the maker's programs were running.

How this is known: measured on 2026-12-29. The compressed swap is NVIDIA's; who made the swap file is not known.

## What a backup must hold

The two memories are not the only places where your robot keeps something. The servos hold their own settings, and the control board, which drives them, holds its firmware, a program of its own.
So a copy of the card alone is not a complete backup. That needs all four rows of this table.

| What | Why |
|---|---|
| The whole memory card | It holds the running system and the container. The container's own changes are in no image; see [the container](container.md#what-survives) |
| The whole built-in memory | It holds the start-up code and the kernel in use. The maker's image does not bring it back |
| The settings of the 24 servos: ID, offset, limits | They are in the servos, not on the computer; see [servos](../hardware/servos.md) |
| The control board's firmware | It is in the control board, and the published file is probably another version and does not fit the robot's programs; see [the control board's firmware](control-board-firmware.md) |

The first two rows were copied from the examined robot in under an hour and take about 25 GB. The commands, and what they leave out, are on
[operations](operations.md#back-up). For the last two rows no tested way exists yet.

How this is known: the list is inferred from what is stored where; the [copy of both memories](../evidence/2026-12-28-storage-backup/README.md) was made and checked on 2026-12-28. No restore has been tried.

## The maker's system image

Without a backup of your own, the way back for a damaged card is the maker's system image, a file with the whole content of a card. It is written to the memory card for the
computer's card slot. Writing it erases that card and everything you changed on it. The steps are in
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.9 (not tried on the robot).

<!-- BEGIN GENERATED hazards id=disk-program-erases-wrong-disk form=short -->
- HAZARD: A program that writes a card image or changes a partition erases whatever disk you name, also the one your PC runs from. ([full text](../rebuild/computer-system-image.md#write-the-card))
<!-- END GENERATED -->

Ask the maker for the image before you need it, because it is sent only on request and is not in the maker's [download folder](../overview/references.md#maker-download-folder). The
image belongs to the maker and is never stored or linked here ([NOTICE](../NOTICE.md)). The maker's own [notice](../overview/references.md#maker-system-image-notice)
allows customers personal use only and forbids passing the image on.

The image replaces the card only. It does not change the built-in memory, the control board's firmware or what is stored in the servos.

How this is known: the steps and the terms from the maker's documents; what the image leaves alone is inferred from what is stored where.

## The first start

A card with a freshly written maker's image starts differently once, because its system partition first has to be fitted to the size of the card. A service of the maker,
`expand_rootfs.service`, makes the partition as large as the card, switches itself off and restarts the computer. So the first start takes longer and includes a restart.

HAZARD: Do not cut the power during this start, and do not run the script of this service by hand. It rewrites the partition table, the list of the partitions, of the running
system, and an error or a power cut can make the card unreadable. The way back is to write the card again.

HAZARD: The robot's programs start as well, and the restart can cut off the movement into the start pose (inferred). Make this start with the robot on a
stand or the servos without power; the details are on [the start-up chain](../rebuild/start-up-chain.md#the-first-start-of-a-new-memory-card).

After the restart, two commands on the computer show whether it worked. Both only read. The examined robot was in the state that the table describes, but its first start was over before anyone looked.

| Command | What you should see |
|---|---|
| `systemctl is-enabled expand_rootfs.service` | `disabled` |
| `df -h /` | About the size of the card |

If the first prints `disabled` and the size is still small, the enlarging failed: the service switches itself off in that case too.

How this is known: Hiwonder's code on the robot, `/home/ubuntu/software/.expand_rootfs.sh`; the state of the service measured on 2026-12-29. A first start was not watched.

## Limits and known problems

One known problem belongs to this page: a new kernel can be installed on the card and still not be the one that runs. The entry gives the dates of both and the check to make.

<!-- BEGIN GENERATED problems page=software/storage-and-boot.md -->
### Replacing the kernel file on the memory card may change nothing

- **Affects:** kernel of the computer
- **What you see:** The running kernel was built on 2024-06-11, while the kernel file in `/boot` on the memory card is dated 2024-11-05.
- **Why:** The start-up code takes the kernel and its options from the built-in memory, and only then does the kernel change over to the card. A card whose first partition holds no kernel, no device tree and no extlinux.conf starts the computer. (measured)
- **What to do:** After a kernel update compare `uname -v` with what you installed. Another kernel can be started from a card without a change to the built-in memory, by a handover with `kexec` (software/storage-and-boot.md, section "Start another system from a second card").
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/kernel.txt](../evidence/2026-12-29-computer-and-container/kernel.txt); robot:/boot/Image, file date
<!-- END GENERATED -->

## Reference

The rest of the page is for looking up one partition, or a part that you want to replace.

### All partitions

Look here when a tool prints a device path and you want to know what is behind it. Paths with `mmcblk0` are in the built-in memory, paths with `mmcblk1` on the card. The path, name and size of
each were measured; a mark in the last column says how its content is known.

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,device_path,size_mib,holds where=kind:partition -->
| Name | Device path | Size (MiB) | Holds |
|---|---|---|---|
| start-up areas of the built-in memory | /dev/mmcblk0boot0 and /dev/mmcblk0boot1 | 8 | NVIDIA's first start-up code. (inferred) |
| system partition of the memory card | /dev/mmcblk1p1 | 59624 | Everything of the running system: Ubuntu 18.04, NVIDIA's software, Docker with the container, the home folder with the maker's scripts, and the swap file. |
| 13 small partitions of the memory card | /dev/mmcblk1p2 to /dev/mmcblk1p14 | 3.8 | NVIDIA's start-up code for the other Jetson Nano module, the one of the developer kit, which has no built-in memory. (inferred) |
| system partition of the built-in memory | /dev/mmcblk0p1 | 14336 | A system of NVIDIA's release R32.7.5, whose kernel is the one that runs. (inferred) |
| built-in memory, DTB | /dev/mmcblk0p2 | 1 | The kernel's description of the hardware (device tree). (part maker's document) |
| built-in memory, TOS | /dev/mmcblk0p3 | 6 | The secure operating system that runs beside Linux. (part maker's document) |
| built-in memory, EKS | /dev/mmcblk0p4 | 0.078 | Place for encrypted keys; NVIDIA calls it optional. (part maker's document) |
| built-in memory, LNX | /dev/mmcblk0p5 | 64 | U-Boot 2020.04, built on 2024-06-11: the last start-up program, which loads the kernel. (measured) |
| built-in memory, DTB-1 | /dev/mmcblk0p6 | 1 | Second copy of DTB. (part maker's document) |
| built-in memory, TOS-1 | /dev/mmcblk0p7 | 6 | Second copy of TOS. (part maker's document) |
| built-in memory, EKS-1 | /dev/mmcblk0p8 | 0.078 | Second copy of EKS. (part maker's document) |
| built-in memory, LNX-1 | /dev/mmcblk0p9 | 64 | Second copy of U-Boot, of the same version. (measured) |
| built-in memory, BMP | /dev/mmcblk0p10 | 0.188 | Pictures shown on the screen during the start; NVIDIA calls it optional. (part maker's document) |
| built-in memory, RP4 | /dev/mmcblk0p11 | 0.25 | Firmware of the computer's USB controller. (part maker's document) |
| built-in memory, recovery | /dev/mmcblk0p12 | 63 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, recovery-dtb | /dev/mmcblk0p13 | 0.5 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, kernel-bootctrl | /dev/mmcblk0p14 | 0.25 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, kernel-bootctrl_b | /dev/mmcblk0p15 | 0.25 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, RECROOTFS | /dev/mmcblk0p16 | 300 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, UDA | /dev/mmcblk0p17 | 185.4 | Place for user data; it takes the rest of the memory. (part maker's document) |

- **start-up areas of the built-in memory:** Two areas of 4 MiB each, read-only in the running system. The chip also has a protected area of 4 MiB (mmcblk0rpmb); nothing is known to use it.
- **system partition of the memory card:** On 2026-12-29, 50 GiB of 58 GiB were in use (91 percent) and 5.3 GiB were free. Docker reports 19.7 GB for the container with its image, 4.95 GB of it in the container's own layer. The container's folder /tmp is not emptied at a restart and held 27,883 small files launch_params_*, which each start of a ROS launch file adds to. The partition fills the card except for the first 14 MiB, in which the 13 small partitions lie. At one start of 2026-12-28, most likely after a loss of power, the kernel repaired this file system and that of the built-in memory's system partition by itself and then mounted both.
- **13 small partitions of the memory card:** Sizes in KiB from p2 to p14: 128, 448, 576, 64, 192, 384, 64, 448, 448, 768, 64, 192, 128. The size given is their sum.
- **system partition of the built-in memory:** Not the running system. It holds 167,452 files, 5.5 GiB in all, but not the maker's start script. If you open it on the desktop, it appears as a drive of its own. An edit in it does not change the robot's programs.
- **built-in memory, DTB:** For this partition and the 15 after it: name and size are measured and agree with NVIDIA's standard layout; what each holds is NVIDIA's description, not a reading of the content, except for LNX and LNX-1, in which U-Boot's version was read.
<!-- END GENERATED -->

NVIDIA describes the partitions of the Jetson Nano in the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide). The folded table adds where the start of the system mounts each one, by the kernel's settings and `/etc/fstab`, and what it does during the start. The last column
is almost empty, because what the loss of a single partition does is mostly not recorded.

<details>
<summary>All 20 partition entries: where mounted, label, file system, role in starting, backup, loss</summary>

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,mounted_at,partition_label,file_system,boot_role,in_backup,if_lost where=kind:partition notes=no -->
| Name | Mounted by the start at | Name in the partition table | File system | Role in starting | In the backup | If it is lost |
|---|---|---|---|---|---|---|
| start-up areas of the built-in memory | not mounted | does not apply | does not apply | The first program of the start is read from here. (inferred) | no | not recorded |
| system partition of the memory card | / | unknown (read it from the robot while it is switched on) | ext4 | The kernel mounts it as the root of the system, about 3 seconds after the kernel starts. | yes | See the memory card. |
| 13 small partitions of the memory card | not mounted | in the order p2 to p14: TBC, RP1, EBT, WB0, BPF, BPF-DTB, FX, TOS, DTB, LNX, EKS, BMP, RP4 (inferred) | does not apply | None on this module. (measured) | yes | The computer starts all the same: another card that has none of them started it. (measured) |
| system partition of the built-in memory | not mounted | APP | ext4 | The start-up code reads the kernel and its start-up settings from this partition's /boot folder. (inferred) | yes | The computer would not start, even with a good memory card. (inferred) |
| built-in memory, DTB | not mounted | DTB | does not apply | Read by the start-up code. (part maker's document) | yes | not recorded |
| built-in memory, TOS | not mounted | TOS | does not apply | Loaded by the start-up code before Linux. (part maker's document) | yes | not recorded |
| built-in memory, EKS | not mounted | EKS | does not apply | Optional. (part maker's document) | yes | not recorded |
| built-in memory, LNX | not mounted | LNX | does not apply | Started by the start-up code before it. (part maker's document) | yes | not recorded |
| built-in memory, DTB-1 | not mounted | DTB-1 | does not apply | Spare copy. (part maker's document) | yes | not recorded |
| built-in memory, TOS-1 | not mounted | TOS-1 | does not apply | Spare copy. (part maker's document) | yes | not recorded |
| built-in memory, EKS-1 | not mounted | EKS-1 | does not apply | Spare copy. (part maker's document) | yes | not recorded |
| built-in memory, LNX-1 | not mounted | LNX-1 | does not apply | Spare copy. (part maker's document) | yes | not recorded |
| built-in memory, BMP | not mounted | BMP | does not apply | Pictures only. (part maker's document) | yes | not recorded |
| built-in memory, RP4 | not mounted | RP4 | does not apply | Needed for USB. (part maker's document) | yes | not recorded |
| built-in memory, recovery | not mounted | recovery | does not apply | None. (part maker's document) | yes | not recorded |
| built-in memory, recovery-dtb | not mounted | recovery-dtb | does not apply | None. (part maker's document) | yes | not recorded |
| built-in memory, kernel-bootctrl | not mounted | kernel-bootctrl | does not apply | None. (part maker's document) | yes | not recorded |
| built-in memory, kernel-bootctrl_b | not mounted | kernel-bootctrl_b | does not apply | None. (part maker's document) | yes | not recorded |
| built-in memory, RECROOTFS | not mounted | RECROOTFS | does not apply | None. (part maker's document) | yes | not recorded |
| built-in memory, UDA | not mounted | UDA | not written up yet | None. (part maker's document) | yes | not recorded |
<!-- END GENERATED -->

</details>

### Off the shelf or custom

If you need a replacement, this table says what to look for. As far as is known, neither the card nor the start-up code is the maker's own work; both are off the shelf. Only the
device tree beside that code is [a changed one](#what-starts-from-where), and who changed it is not known.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,public_design,known_by where=page:software/storage-and-boot.md -->
| Name | Made by | Model | Source or design public | Known by |
|---|---|---|---|---|
| Memory card of the computer | unknown (photograph it during the teardown) | SD card, 58.2 GiB (measured) | does not apply | measured |
| Start-up code of the computer | NVIDIA | its last part: U-Boot 2020.04-g4335beb692, built 2024-06-11 (measured) | partly | inferred |

- **Memory card of the computer:** The maker states 64 GB on its product page.
- **Start-up code of the computer:** Reasoning: The partitions of the built-in memory have the names that NVIDIA's guide gives for this code. U-Boot was built less than three minutes before the kernel beside it, which is that of NVIDIA's release L4T R32.7.5, and NVIDIA's tool writes both together. So it is most likely NVIDIA's own of that release. Its content was not compared with NVIDIA's, and the versions of the programs before U-Boot were not read.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Next:** [operating system](operating-system.md) for the system on the card, or [start-up](startup.md) for what happens after the kernel has started.

## Open questions

Most gaps concern the way back. Nobody has written a copy back to a card or to the built-in memory, or watched what the computer does [without a card](#if-there-is-no-card-in-the-slot). Until then, treat the built-in memory as necessary,
and do not count on a restore that nobody has tested.

<details>
<summary>Values in the storage records that are still unknown</summary>

<!-- BEGIN GENERATED unknowns files=data/software/storage.yaml -->
**Photograph it during the teardown** (1)

- `data/software/storage.yaml` memory-card, removable: where the card slot is on the examined unit and whether the card can be reached without tools; the system does not report the card as removable, but its owner has taken it out and put another one in; how was not recorded

**Read it from the robot while it is switched on** (1)

- `data/software/storage.yaml` card-system-partition, partition label: `lsblk -o NAME,PARTLABEL /dev/mmcblk1`; in NVIDIA's image it is APP, but the maker's script that enlarged it makes the entry anew without a name

**Write it up from the author's saved copies** (1)

- `data/software/storage.yaml` built-in-uda, file system: the reading shows no file system on it
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Off the shelf or custom:** add a row in `data/components.yaml` for the maker's system image.
- TODO(teardown-photo): **Memory devices:** photograph every removable memory card and its slot, and enter the card's make, capacity and speed class; cover its serial number.
- TODO(part-document): **What starts from where:** link the computer manufacturer's description of each stage and of its recovery mode.
- TODO(robot-on): **What starts from where:** start the computer with its removable memory card taken out and a screen connected, and record whether it stops with an error message after about 10 seconds.
- TODO(robot-on): write a copy of the maker's card to a second memory card of at least 62,534,975,488 bytes and record whether the robot starts from it; a second card with another system does start.
- TODO(robot-on): put the maker's card back after another card was used, and record whether the maker's system starts as before.
- TODO(robot-on): **What U-Boot looks for:** watch one start on U-Boot's console and enter which memory it calls `mmc1` and which `mmc0`.
- TODO(teardown-photo): photograph how the computer is put into its recovery mode (which button, pins or jumper, if any).
- TODO(saved-files): **What U-Boot looks for:** compare the partition `LNX` with the U-Boot file in NVIDIA's package of R32.7.5; this settles whether U-Boot is NVIDIA's own, as its build time suggests.
- TODO(ask-maker): whether the start-up code before U-Boot is the computer manufacturer's own or was changed.
- TODO(robot-on): **Partitions:** try with the system partition of the built-in memory whether the computer starts from it when `extlinux.conf` there names it as root.
- TODO(saved-files): **The maker's system image:** say which file and version the image is, and from which address of the maker it is requested.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.9
- [Hiwonder's download folder](https://drive.google.com/drive/folders/16146f_RCAapVrkL4OKF5-CwgUN1dSrgG?usp=sharing) ([details](../overview/references.md#maker-download-folder))
- [Hiwonder's notice on the system image](https://drive.google.com/drive/folders/1QUbFZpGfYVjWeUPN7r8Nz1EgTxNAuO9s#Important%20Notice.pdf) ([details](../overview/references.md#maker-system-image-notice))
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image)): section "partition table"
- [Jetson Linux R32.7.5 page](https://developer.nvidia.com/embedded/linux-tegra-r3275) ([details](../overview/references.md#nvidia-jetson-linux-r3275-package)): section "kernel file"
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](../overview/references.md#nvidia-jetson-linux-developer-guide))
  - topic "Partition Configuration"
  - topic "Partition Configuration", Jetson Nano Production Module (P3448-0002)
  - topic "Partition Configuration", Jetson Nano Production Module (P3448-0002), the row of this partition
  - topic "Jetson Nano Boot Flow"
- [Jetson Nano bring-up guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/adaptation_and_bringup_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-bring-up-guide))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
