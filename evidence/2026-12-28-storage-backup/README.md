# A backup of both memories, read and checked, 2026-12-28

Both memories of the examined robot's computer were copied whole over the network, and the two copies were checked on a PC.

- `reading-the-memories.txt`: the command, the progress with time and speed, and the sizes of the two files.
- `checking-the-copies.txt`: unpacking, partition tables and the check of each system partition.
- `file-systems-at-the-next-start.txt`: the kernel's messages about both memories' file systems, read before the copying, one minute after the start of the computer.

**The start before the copying.** Shortly before, the computer had run from a wall outlet with a USB socket. Then its supply cable was moved to the power bank. Nobody noted whether the computer was shut down first; the kernel's messages say that it was not.
At this reading the maker's programs were still starting. The messages of a start after a proper shutdown were not read for comparison, and it is one start only.

For the copies, the maker's system was running from the memory card, and its programs for the robot had been stopped with the maker's stop script. The robot was switched off, so the
servos had no power; the computer ran alone on a power bank. Each memory was read in one pass.

In the partition tables the long path of the unpacked file is shortened to `.img`. The last column of the built-in memory's table is cut off at the end.
Listings of folders are left out.

A first try to repair the file systems inside the unpacked copies failed, because the checking program cannot do that in the middle of a file.
For the results shown, partition 1 was cut out into a file of its own. What was found on the card is what a running system leaves: 16 files that were open, and counts that lag behind.

What this does not show: no copy was written back, so nobody knows yet whether the robot starts from one. Only `/dev/mmcblk1` and `/dev/mmcblk0` were read. The two
start-up areas of the built-in memory, `/dev/mmcblk0boot0` and `/dev/mmcblk0boot1`, are devices of their own and are not in the copies. One robot.

Cleaned as CONTRIBUTING.md says.
