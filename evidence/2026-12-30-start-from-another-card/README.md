# The computer started from another card with another system, 2026-12-29 and 2026-12-30

- `start-from-another-card.txt`: how the other card is laid out, every file on its first partition, and the computer running from it in its own card slot.
- `devices-under-a-current-kernel.txt`: which devices of the computer and the robot worked under that card's system, Ubuntu 26.04 with the kernels 7.2.11 and 7.3.11.

The computer had a supply of its own and the main power switch was off, so the servos had no power and nothing moved. The maker's card was taken out of the slot and laid aside. The built-in memory was not
changed for this. The control board was alive over its USB cable only.

**What starts first.** The first partition of the other card holds six files: a small start program in the place of `/sbin/init`, the program `kexec` and what these two need. No kernel, device tree or `extlinux.conf` is among them.
The kernel that ran this program can therefore only have come from the built-in memory. The start program then loads the other system's own kernel from the second partition and hands the
computer over to it, so the readings show that second kernel. The first kernel's messages during this start were not saved.

**Names.** Under the newer kernels the card in the slot is called `mmcblk0`. The maker's system calls it `mmcblk1`. Lines and columns with names and unique numbers of the partitions are left out, and so are the lines that `lsblk` draws between the names.
In the list of files, `<first partition>` stands for the folder under which that partition was reached.

**Times.** The headings give UTC. The dates of files in `start-from-another-card.txt` are in the local time of the maker's system, 8 hours ahead. In the first minute after a start from the other card the computer's
clock was not set yet: the time 14:55 in both files, in one of them with the date September 16, comes from that.

What this does not show: a start with no card in the slot, a start from a copy of the maker's card, a return to the maker's card, and a card that holds a kernel and settings of its own on its first
partition. Sound, the sockets for cameras with flat cables and the wired network were not tried under the newer kernels. One robot.

Cleaned as CONTRIBUTING.md says.
