# The search for a start-up flash chip on the computer's QSPI controller, 2026-12-29 to 2026-12-31

NVIDIA's developer kit has a module that keeps its start-up code in a flash chip on the processor's QSPI controller, at the base address 0x70410000. These readings tell what happened when a
kernel looked for such a chip on the examined robot. In all of them the computer ran from a wall supply of its own, the robot's power switch was off, so the servos had no supply, and the robot did not move.
Whether it lay or stood on a stand was not noted. One robot.

- `kernel-messages.txt`: the messages of a newer Linux than the maker's at four starts, and a start at which the driver was kept from loading. None of the maker's programs ran.
- `maker-system-flash-device.txt`: under the maker's system there is no device file `/dev/mtd*`, by which Linux offers a flash chip to programs.

What they show: the search failed the same way at each of the four starts, under two versions of the kernel. The kernel looked because its description of the hardware, the device tree,
was the one for the developer kit, which declares the chip. With the driver kept from loading, the messages and the kernel's warning were gone.

What they do not show:

- **That the chip is missing.** The transfer ended with a timeout. A fault of the driver or a wrong setting of the controller could give the same message. Nobody has looked at the module for the chip.
- **That the maker's system looked for it.** Its list of devices of the same day (`2026-12-29-computer-and-container/platform-devices.txt`) has no controller at 0x70410000. So without `/dev/mtd*` it
  has no way to such a chip, whether there is one or not.
- **Why `nv-l4t-bootloader-config.service` fails under the maker's system.** Its messages were not read.

Cleaned as CONTRIBUTING.md says.
