# Another kernel started from the maker's, 2026-12-29

The Linux tool `kexec` loads a second kernel and hands the computer over to it without a new start from the beginning. These readings show that the maker's kernel can do this, and in which state it leaves the computer's parts.

- `what-the-makers-kernel-offers.txt`: its options, the missing tool, and the working memory as the start-up code describes it to the kernel.
- `messages-of-the-other-kernel.txt`: the last messages of a 7.2.11 kernel where it stopped, and the state of the parts before and after the repairs.

The other kernel was Linux 7.2.11, built for this trial with a device tree of its own, a description of the hardware. Its system lay on a second card in a USB card reader. `kexec` came from Ubuntu 18.04's package kexec-tools, version 2.0.16. The computer had a supply of its own and the main
power switch was off, so the servos had no power and nothing moved. The maker's programs were stopped before each handover.

**How the causes were found.** One thing was changed in the other kernel at a time. Three of the four faults are seen here with a message or a register. For the USB controller no message was kept: the two parts show only that the card in the USB reader
was waited for in vain before the repair and was there after it. That the controller could not load its program because of the old address translation is what the notes of that work say.
At 19:51 a line in which the repair itself reported the move of the processor's clock is left out, because it is no message of Linux.

That the same way of starting works from the computer's own card slot is shown in [the reading of 2026-12-30](../2026-12-30-start-from-another-card/README.md).

What this does not show: a start of NVIDIA's own kernels in this way, which was not completed; whether kernels between 4.9 and 7.2 stop at the same places; and parts that were not used, such as sound and the sockets for cameras with flat cables. One robot.

Cleaned as CONTRIBUTING.md says.
