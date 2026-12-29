<!--
title: Storage and boot
description: "The computer's memory devices and what is stored where -- which one holds the running system, the partitions, swap, what the computer starts from, and what a backup must hold."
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

This page rests on readings of the examined robot of 2026-12-29 and on NVIDIA's guide for the computer module. That the computer starts from its built-in
memory is inferred from both. The start-up code itself was not read, no other way of starting was tried, and no backup has been restored.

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

This has three consequences:

- A robot whose card is good can still fail to start if the built-in memory is damaged.
- A new kernel on the card may change nothing, because the kernel that runs seems to come from the built-in memory.
- Writing the card again repairs the card only. The built-in memory has [its own way back](#memory-devices).

How this is known: the last stage, with its time, was measured on 2026-12-29. That the stages before it are read from the built-in memory is inferred;
[what starts from where](#what-starts-from-where) gives the reasons. What each partition is for is from the [Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide) topic "Partition Configuration".

## Memory devices

The start has touched both memories. This table tells them apart by their device path, the name that Ubuntu's tools print, and says what you lose with each.

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,device_path,size_mib,holds,if_lost where=kind:device -->
| Name | Device path | Size (MiB) | Holds | If it is lost |
|---|---|---|---|---|
| memory card | /dev/mmcblk1 | 59597 | The running system: Ubuntu, Docker, the container with ROS 2, and the maker's programs. | The robot's programs are gone. The maker's system image, written to a card, brings back the state as sold. |
| built-in memory | /dev/mmcblk0 | 15053 | NVIDIA's start-up code in 16 small partitions, and a second system partition that is not the running one. | The computer would not start, even with a good memory card. NVIDIA's flashing tool writes it again from another computer. (inferred) |

- **memory card:** An SD card. The size is the 58.2 GiB that the system shows, turned into MiB, so it is right to about 50 MiB. The reading also shows a 16 MiB read-only file as a device (loop0); it is no memory device. Who made the card is not recorded.
- **built-in memory:** Flash memory of type eMMC on the computer module, reported as DG4016. Writing the maker's image to the card does not change it. The size is 14.7 GiB turned into MiB.
<!-- END GENERATED -->

The last column is the one to remember, because the two memories have different ways back. [The maker's image](#the-makers-system-image) restores the card. The built-in memory
cannot be taken out. It has to be written with NVIDIA's tool from another computer, which [computer system image](../rebuild/computer-system-image.md#write-the-built-in-memory) describes (not tried on the robot).

While the robot runs, you can meet files of both memories side by side. If you open the system partition of the built-in memory on the desktop, Ubuntu puts it into a
folder under `/media`. Files there are not part of the running system. So before you edit a file, check that its path does not begin with `/media`.

How this is known: measured on 2026-12-29 (`evidence/2026-12-29-computer-and-container/storage.txt`). Where the card slot is, and whether you can reach the card without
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

- **On the card,** the system partition `/dev/mmcblk1p1` holds the whole running system and fills the card except for about 4 MiB. The 13 small partitions
  beside it hold start-up code for the other Jetson Nano module, the one of NVIDIA's developer kit, which has no built-in memory (inferred). This robot does not use them (inferred).
- **In the built-in memory,** the system partition `/dev/mmcblk0p1` holds a system of release R32.7.5 (inferred), one version of L4T, NVIDIA's Linux for the Jetson. The 16 small
  partitions follow NVIDIA's standard layout. Four hold what the start needs or may need: `DTB`, `TOS`, `EKS` and `LNX`. Four more, the names that end in `-1`, are their spare copies. The rest hold
  start pictures, the firmware of the USB controller, space reserved by NVIDIA and a place for user data.

For someone who changes files this means: work on the card, and leave the built-in memory alone. The name, size and content of every partition are in
[all partitions](#all-partitions).

How this is known: paths and sizes, and the names in the built-in memory, were measured on 2026-12-29. What its small partitions hold is NVIDIA's description, not a reading of their
content. What the card's small partitions hold is inferred, because their number, order and sizes agree with
[NVIDIA's card image](../overview/references.md#nvidia-jetpack-461-card-image) for the other module.

## What starts from where

If you plan to change the kernel or its options, you need to know which copy counts. Nobody has watched the first stages of the start, but four readings say that they come
from the built-in memory:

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

How this is known: the readings were made on 2026-12-29, the fourth as the [reading of the start-up settings](../evidence/2026-12-29-start-up-settings/README.md); that the first stages and the kernel file come from the built-in memory is inferred from them and from the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide) topic "Partition Configuration". The stages are also described, for a carrier board that
is not NVIDIA's, in the [Jetson Nano bring-up guide](../overview/references.md#nvidia-jetson-nano-bring-up-guide).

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
| The whole built-in memory | It holds the start-up code and, it seems, the kernel in use. The maker's image does not bring it back |
| The settings of the 24 servos: ID, offset, limits | They are in the servos, not on the computer; see [servos](../hardware/servos.md) |
| The control board's firmware | It is in the control board, and the published file is probably another version and does not fit the robot's programs; see [the control board's firmware](control-board-firmware.md) |

On 2026-12-29 about 50 GiB of the card were in use. There are no tested commands for a backup yet;
[operations](operations.md#back-up) says what to do until then.

How this is known: the list is inferred from what is stored where; no restore has been tried.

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
- **Why:** The start-up code seems to take the kernel from the built-in memory and only then change over to the card. (inferred)
- **What to do:** After a kernel update compare `uname -v` with what you installed.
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
| system partition of the memory card | /dev/mmcblk1p1 | 59597 | Everything of the running system: Ubuntu 18.04, NVIDIA's software, Docker with the container, the home folder with the maker's scripts, and the swap file. |
| 13 small partitions of the memory card | /dev/mmcblk1p2 to /dev/mmcblk1p14 | 3.8 | NVIDIA's start-up code for the other Jetson Nano module, the one of the developer kit, which has no built-in memory. (inferred) |
| system partition of the built-in memory | /dev/mmcblk0p1 | 14336 | A system of NVIDIA's release R32.7.5, whose kernel is the one that runs. (inferred) |
| built-in memory, DTB | /dev/mmcblk0p2 | 1 | The kernel's description of the hardware (device tree). (part maker's document) |
| built-in memory, TOS | /dev/mmcblk0p3 | 6 | The secure operating system that runs beside Linux. (part maker's document) |
| built-in memory, EKS | /dev/mmcblk0p4 | 0.078 | Place for encrypted keys; NVIDIA calls it optional. (part maker's document) |
| built-in memory, LNX | /dev/mmcblk0p5 | 64 | U-Boot, the last start-up program, which loads the kernel. (part maker's document) |
| built-in memory, DTB-1 | /dev/mmcblk0p6 | 1 | Second copy of DTB. (part maker's document) |
| built-in memory, TOS-1 | /dev/mmcblk0p7 | 6 | Second copy of TOS. (part maker's document) |
| built-in memory, EKS-1 | /dev/mmcblk0p8 | 0.078 | Second copy of EKS. (part maker's document) |
| built-in memory, LNX-1 | /dev/mmcblk0p9 | 64 | Second copy of U-Boot. (part maker's document) |
| built-in memory, BMP | /dev/mmcblk0p10 | 0.188 | Pictures shown on the screen during the start; NVIDIA calls it optional. (part maker's document) |
| built-in memory, RP4 | /dev/mmcblk0p11 | 0.25 | Firmware of the computer's USB controller. (part maker's document) |
| built-in memory, recovery | /dev/mmcblk0p12 | 63 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, recovery-dtb | /dev/mmcblk0p13 | 0.5 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, kernel-bootctrl | /dev/mmcblk0p14 | 0.25 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, kernel-bootctrl_b | /dev/mmcblk0p15 | 0.25 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, RECROOTFS | /dev/mmcblk0p16 | 300 | Reserved by NVIDIA for later use. (part maker's document) |
| built-in memory, UDA | /dev/mmcblk0p17 | 185.4 | Place for user data; it takes the rest of the memory. (part maker's document) |

- **start-up areas of the built-in memory:** Two areas of 4 MiB each, read-only in the running system. The chip also has a protected area of 4 MiB (mmcblk0rpmb); nothing is known to use it.
- **system partition of the memory card:** On 2026-12-29, 50 GiB of 58 GiB were in use (91 percent) and 5.3 GiB were free. Docker reports 19.7 GB for the container with its image, 4.95 GB of it in the container's own layer. The container's folder /tmp is not emptied at a restart and held 27,883 small files launch_params_*, which each start of a ROS launch file adds to. The partition fills the card except for about 4 MiB.
- **13 small partitions of the memory card:** Sizes in KiB from p2 to p14: 128, 448, 576, 64, 192, 384, 64, 448, 448, 768, 64, 192, 128. The size given is their sum.
- **system partition of the built-in memory:** Not the running system. If you open it on the desktop, it appears as a drive of its own. An edit in it does not change the robot's programs.
- **built-in memory, DTB:** For this partition and the 15 after it: name and size are measured and agree with NVIDIA's standard layout; what each holds is NVIDIA's description, not a reading of the content.
<!-- END GENERATED -->

NVIDIA describes the partitions of the Jetson Nano in the
[Jetson Linux developer guide](../overview/references.md#nvidia-jetson-linux-developer-guide). The folded table adds where the start of the system mounts each one, by the kernel's settings and `/etc/fstab`, and what it does during the start. Its last two columns
are almost empty, because no backup procedure is written yet and what the loss of a single partition does is mostly not recorded.

<details>
<summary>All 20 partition entries: where mounted, label, file system, role in starting, backup, loss</summary>

<!-- BEGIN GENERATED table file=data/software/storage.yaml columns=name,mounted_at,partition_label,file_system,boot_role,in_backup,if_lost where=kind:partition notes=no -->
| Name | Mounted by the start at | Name in the partition table | File system | Role in starting | In the backup | If it is lost |
|---|---|---|---|---|---|---|
| start-up areas of the built-in memory | not mounted | does not apply | does not apply | The first program of the start is read from here. (inferred) | not recorded | not recorded |
| system partition of the memory card | / | unknown (read it from the robot while it is switched on) | ext4 | The kernel mounts it as the root of the system, about 3 seconds after the kernel starts. | not recorded | See the memory card. |
| 13 small partitions of the memory card | not mounted | in the order p2 to p14: TBC, RP1, EBT, WB0, BPF, BPF-DTB, FX, TOS, DTB, LNX, EKS, BMP, RP4 (inferred) | does not apply | None on this module. (inferred) | not recorded | unknown (cannot be found without special equipment) |
| system partition of the built-in memory | not mounted | APP | ext4 | The start-up code reads the kernel and its start-up settings from this partition's /boot folder. (inferred) | not recorded | not written up yet |
| built-in memory, DTB | not mounted | DTB | does not apply | Read by the start-up code. (part maker's document) | not recorded | not recorded |
| built-in memory, TOS | not mounted | TOS | does not apply | Loaded by the start-up code before Linux. (part maker's document) | not recorded | not recorded |
| built-in memory, EKS | not mounted | EKS | does not apply | Optional. (part maker's document) | not recorded | not recorded |
| built-in memory, LNX | not mounted | LNX | does not apply | Started by the start-up code before it. (part maker's document) | not recorded | not recorded |
| built-in memory, DTB-1 | not mounted | DTB-1 | does not apply | Spare copy. (part maker's document) | not recorded | not recorded |
| built-in memory, TOS-1 | not mounted | TOS-1 | does not apply | Spare copy. (part maker's document) | not recorded | not recorded |
| built-in memory, EKS-1 | not mounted | EKS-1 | does not apply | Spare copy. (part maker's document) | not recorded | not recorded |
| built-in memory, LNX-1 | not mounted | LNX-1 | does not apply | Spare copy. (part maker's document) | not recorded | not recorded |
| built-in memory, BMP | not mounted | BMP | does not apply | Pictures only. (part maker's document) | not recorded | not recorded |
| built-in memory, RP4 | not mounted | RP4 | does not apply | Needed for USB. (part maker's document) | not recorded | not recorded |
| built-in memory, recovery | not mounted | recovery | does not apply | None. (part maker's document) | not recorded | not recorded |
| built-in memory, recovery-dtb | not mounted | recovery-dtb | does not apply | None. (part maker's document) | not recorded | not recorded |
| built-in memory, kernel-bootctrl | not mounted | kernel-bootctrl | does not apply | None. (part maker's document) | not recorded | not recorded |
| built-in memory, kernel-bootctrl_b | not mounted | kernel-bootctrl_b | does not apply | None. (part maker's document) | not recorded | not recorded |
| built-in memory, RECROOTFS | not mounted | RECROOTFS | does not apply | None. (part maker's document) | not recorded | not recorded |
| built-in memory, UDA | not mounted | UDA | not written up yet | None. (part maker's document) | not recorded | not recorded |
<!-- END GENERATED -->

</details>

### Off the shelf or custom

If you need a replacement, this table says what to look for. As far as is known, neither the card nor the start-up code is the maker's own work; both are off the shelf. Only the
device tree beside that code is [a changed one](#what-starts-from-where), and who changed it is not known.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,public_design,known_by where=page:software/storage-and-boot.md -->
| Name | Made by | Model | Source or design public | Known by |
|---|---|---|---|---|
| Memory card of the computer | unknown (photograph it during the teardown) | SD card, 58.2 GiB (measured) | does not apply | measured |
| Start-up code of the computer | NVIDIA | from L4T R32.7.5, by the kernel that it starts (the copy in use was not read) | partly | inferred |

- **Memory card of the computer:** The maker states 64 GB on its product page.
- **Start-up code of the computer:** Reasoning: The partitions of the built-in memory have the names that NVIDIA's guide gives for this code. The kernel beside it is that of R32.7.5, and NVIDIA's tool writes both together. Its content was not compared with NVIDIA's.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Next:** [operating system](operating-system.md) for the system on the card, or [start-up](startup.md) for what happens after the kernel has started.

## Open questions

Most gaps concern the built-in memory. Nobody has looked into its folder `/boot`, or tried what the computer does without its card. Until then, treat the built-in memory as necessary,
and do not count on a restore that nobody has tested.

<details>
<summary>Values in the storage records that are still unknown</summary>

<!-- BEGIN GENERATED unknowns files=data/software/storage.yaml -->
**Photograph it during the teardown** (1)

- `data/software/storage.yaml` memory-card, removable: where the card slot is on the examined unit and whether the card can be reached without tools; the system does not report the card as removable

**Read it from the robot while it is switched on** (1)

- `data/software/storage.yaml` card-system-partition, partition label: `lsblk -o NAME,PARTLABEL /dev/mmcblk1`; in NVIDIA's image it is APP, but the maker's script that enlarged it makes the entry anew without a name

**Write it up from the author's saved copies** (2)

- `data/software/storage.yaml` built-in-app, if lost: compare its /boot folder with the settings the kernel was started with
- `data/software/storage.yaml` built-in-uda, file system: the reading shows no file system on it

**Cannot be found without special equipment** (1)

- `data/software/storage.yaml` card-start-up-partitions, if lost: expected to change nothing on this module; it was not tried
<!-- END GENERATED -->

</details>

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Off the shelf or custom:** add rows in `data/components.yaml` for the start-up code (boot loader) and for the maker's system image.
- TODO(teardown-photo): **Memory devices:** photograph every removable memory card and its slot, and enter the card's make, capacity and speed class; cover its serial number.
- TODO(part-document): **What starts from where:** link the computer manufacturer's description of each stage and of its recovery mode.
- TODO(robot-on): **What starts from where:** say what the computer does when it is started with its removable memory card taken out.
- TODO(robot-on): test a restore on a second memory card and record whether the robot starts from it.
- TODO(teardown-photo): photograph how the computer is put into its recovery mode (which button, pins or jumper, if any).
- TODO(ask-maker): whether the start-up code on the computer is the computer manufacturer's own or was changed.
- TODO(robot-on): **Partitions:** list the top folders of the system partition of the built-in memory, and try whether the computer starts from it when `extlinux.conf` there names it as root.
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
