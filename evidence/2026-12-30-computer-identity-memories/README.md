# Two small memories on the computer's identity bus, 2026-12-30

`identity-memories.txt` holds two lines from the kernel's messages of one start of the computer. The robot was on a box, on its battery, and did not move. The computer ran another system
than the maker's (Linux 7.3.11), started from a second card in its slot. One robot.

What it shows: the kernel's driver for small memories, `at24`, prints such a line only after it has read one byte from the chip. So something answered at
address 0x50 and something at 0x57. The bus is the one with the controller 0x7000C500; that system's device tree, which
follows NVIDIA's public one for the developer kit, names both addresses there and nowhere else.

What it does not show: the type `24c02` and the size of 256 bytes are the words of that device tree, not read from a chip. The content was not read, and it may hold a serial number, so do not publish
it from your own robot. Whether the chip at 0x57 sits on the module or on the carrier board was not seen. Some small memories answer at more than one address, so a single chip is not ruled out until
the two contents are compared.

Cleaned as CONTRIBUTING.md says.
