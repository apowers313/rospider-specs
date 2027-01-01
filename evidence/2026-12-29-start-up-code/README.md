# U-Boot in the built-in memory, 2026-12-29

`u-boot-in-the-built-in-memory.txt` holds the version text and some built-in settings of U-Boot, the last start-up program of the computer. They were searched for in all
partitions of the built-in memory and found in two: `/dev/mmcblk0p5` (`LNX`) and its spare copy `/dev/mmcblk0p9` (`LNX-1`).

The maker's system was running, the computer had a supply of its own and the main power switch was off. Nothing was written.

What it shows: both copies have the same version, and the same order in which U-Boot looks for something to start. That version was built at 16:04:16 on 2024-06-11, the running kernel at
16:07:05 on the same day and in the same time zone (-0700 is PDT), so 2 minutes and 49 seconds later.

What it does not show: the settings are those built into the program. Whether stored ones replace them was not looked for, and no start was watched on a console. Nor is it known
which memory U-Boot calls `mmc1`. The stages before U-Boot were not read. One robot.

The settings are short excerpts of U-Boot, which is under the GPL, version 2. Lines that no fact of the spec uses are cut, marked `[...]`; the settings of the second copy, line for line the same as
those of the first, are not printed again.

Cleaned as CONTRIBUTING.md says.
