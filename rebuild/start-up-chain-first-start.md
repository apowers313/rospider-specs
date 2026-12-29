<!--
title: "Start-up chain: first start of a memory card"
description: "Making the system partition fill a freshly written memory card -- the unit and the script, each step, what can go wrong, a simpler way, and tests on a file instead of a card."
part: rebuild
status: draft
order: 32
group: The computer and its software base
-->
# Start-up chain: first start of a memory card

One unit and one script make the system partition fill the memory card, once in the life of the card. A card written from an image has a partition only as large as the image, so without this step the rest of a large card would stay unused. The unit `expand_rootfs.service` starts beside the [start-up chain](start-up-chain.md), runs the script `.expand_rootfs.sh`, switches itself off and restarts the computer. It is enabled only in a freshly written image. If you write your card with a partition of the right size, you need neither of the two.

This page rests on the unit file and the script read on the examined robot. Neither was seen running. That the script ran there once is inferred, because the partition fills the card and the unit is disabled.

HAZARD: The script rewrites the partition table of the running system. An error or a power cut can make the card unreadable. Try a copy on a spare card, never on a robot whose card you have not saved. The way back is to write the card again.

<!-- BEGIN GENERATED hazards id=disk-program-erases-wrong-disk form=short -->
- HAZARD: A program that writes a card image or changes a partition erases whatever disk you name, also the one your PC runs from. ([full text](computer-system-image.md#write-the-card))
<!-- END GENERATED -->

HAZARD: On this first start the robot's programs start too. `start_app_node.service` begins at the same moment, and nothing makes it wait. With a large card the forced restart comes before the launch. When all 20 rounds of the script run, it comes about when the legs and the arm take the start pose, and cuts it off (inferred). Do the first start of a new card with the servos without power or the robot on a stand, or enable `start_app_node.service` only afterwards.

## How the partition grows

Follow the end of the partition. An image written to a larger card brings a partition table that ends where the image ends, not where the card ends. The script first moves the second copy of this table to the true end of the card. Then it deletes the entry of the partition and enters it again with the same beginning and a later end. The data in between stay where they are. Last it lets the file system grow into the new space.

It cannot be sure that the running system takes over the new end of a partition in use. So it asks for the size after each round and tries again, up to 20 times. In the end it restarts the computer in any case.

How this is known: the maker's code, not tried.

## What you need

The programs that the script calls are stock software for the computer: `gdisk` 1.0.3, `parted` 3.2, `fdisk` 2.31.1 and `resize2fs` from `e2fsprogs` 1.44.1, all from Ubuntu's archive. For the tests on a file you also need `losetup` and administrator rights on any Linux computer.

How this is known: the [list of packages](../evidence/2026-12-29-computer-and-container/packages.txt) of the computer, read on 2026-12-29.

## The unit `expand_rootfs.service`

The unit only has to run the script once. The file `/etc/systemd/system/expand_rootfs.service` is like that of the [start unit](start-up-chain.md#the-unit-that-starts-the-robots-programs): the same After, Type, KillMode, output to `null` and WantedBy. The Description is `expand rootfs`, ExecStart is `/home/ubuntu/software/.expand_rootfs.sh`, and Restart is not set. The script changes the partition table, so it has to run as root. systemd does that by itself for a unit that names no account.

How this is known: the unit file read on the robot.

## The script `.expand_rootfs.sh`

The unit runs `/home/ubuntu/software/.expand_rootfs.sh`, a bash script. Let yours belong to root and have mode 755, and keep it in a folder that only root can write; then name that place in ExecStart. The script does this (not tried on the robot):

1. Wait 5 s.
2. If it is not run as root, print an error and call itself again with administrator rights and the same arguments. (The first call then goes on as well; do not copy that.)
3. Read `/proc/device-tree/compatible` without its zero bytes. If it contains `p3449-0000-b00+p3448-0002-b00`, the module has built-in memory and the card is `/dev/mmcblk1`. In every other case the card is `/dev/mmcblk0`. The examined robot is of the first kind. The partition is number 1.
4. Do the following up to 20 times:
   1. Have `gdisk` write the table again and answer yes to its two questions: the lines `w`, `y`, `y`, then empty ones. This moves the second copy of the table to the true end of the card.
   2. Flush the disk buffers (`sync`).
   3. Read the first sector of partition 1 with `parted`, in sectors, with its options `-m` (output for programs) and `-s` (ask no questions). If there is none, leave out the next two steps.
   4. With `fdisk`, delete partition 1 and make a new partition 1 with the same first sector and the proposed (largest) last sector; keep the file system signature that `fdisk` finds; write the table. The lines given to it are `d`, `1`, `n`, `1`, the first sector, an empty one, `N`, an empty one, `w`. (On a card with a single partition `fdisk` does not ask which one to delete, takes the first `1` for an unknown command and goes on; inferred.)
   5. Flush, wait 0.5 s, enlarge the file system with `resize2fs`, flush.
   6. Read the size of partition 1 in GiB, rounded up: call `df -BG` without a device name, so that it lists all mounted file systems, and take the second column of the line that holds the partition's name. If the size is more than 29, stop repeating. Otherwise, and also if there is no such line, wait 2 s.
5. Unless the word `no_reboot` is among the arguments, disable `expand_rootfs.service` and restart the computer at once by force (`reboot -d -f`).

Three details matter to a copy:

- The text in step 3 is compared as it stands, as part of a longer text, not as a pattern.
- Do not give `df` the partition's name in step 4. For a partition that is not mounted it would then answer with the size of the file system that holds `/dev`, which has nothing to do with the card.
- The size in step 4 is the one that the running system sees. Whether it takes over the new end of a partition in use at once is not known, so a copy should not count on it.

How this is known: the maker's code, not tried.

### What can go wrong with it

The script reports no failure. Step 5 is done even if all 20 tries failed. On a card whose file system comes out at 29 GiB or less, as on some cards of 32 GB, all 20 rounds run, which costs about a minute (inferred).

It also changes how the partition can be found. The new entry made in step 4 gets `fdisk`'s standard type and a new identity, and loses the partition's name. The examined robot starts all the same, because it finds its system by the device name `/dev/mmcblk1p1`. A start that looks for the name or the identity would fail (inferred).

A better copy uses one tool that only moves the end of the partition, such as `growpart` of Ubuntu's package `cloud-guest-utils`.

How this is known: the maker's code, not tried. When the restart meets the start pose is inferred from the times on [the start-up chain](start-up-chain.md#the-whole-chain).

## Check your copy

Begin with a file and not with a card, because a mistake then cannot harm a running system. The original knows only its two card names and cannot do this test. So let your copy take the name of the disk as a second argument, and enlarge the file with `truncate -s +1G`. `losetup -P --find --show` with the file's name then makes a disk of it, for example `/dev/loop0` with the partition `/dev/loop0p1`. HAZARD: check that name twice, because the script rewrites the partition table of whatever disk you name. Always add `no_reboot` in this test, or the script restarts the computer on which you test.

The last test is needed all the same: no running system has the file's partition in use, so the first one does not show whether the new size arrives. The two hazards at the top of this page apply to it.

| Test | Expected result |
|---|---|
| Your script with `no_reboot` on the enlarged image of a small card with one partition, not mounted | the first sector of partition 1 is unchanged, its last sector has moved to the new end, and `e2fsck -f` finds no error; all 20 rounds run, whatever the size, because `df` lists only what is mounted. If your script stops after round 1, it asks `df` for the partition by name |
| The same with the partition mounted | shows whether your tools can enlarge a partition in use: `df` gives the new size, or the old one until the next start |
| Your script on a spare card, then `df -h /` after its restart | about the size of the card |

How this is known: worked out from the script; the tests were not run.

**Next:** [the start-up chain](start-up-chain.md), which this unit runs beside, or [the computer's system](computer-system-image.md) to write a card with a partition of the right size.

## Open questions

Nothing here stops a rebuild, because you can write a card with the right partition instead.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **How the partition grows:** on a spare card with a freshly written image, watch the first start and note whether `df` shows the new size before the restart, how many rounds run, and when the restart comes.

</details>

## References

<!-- BEGIN GENERATED references -->
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
