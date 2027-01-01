# The computer's clock limits, a failed packing job and its memory ranges, 2026-12-29

Readings of the computer alone, all from one day. The computer ran from a wall supply of its own, the robot's power switch was off, so the servos had no supply, and the robot did not move. Whether it lay or stood on a stand was not noted. One robot.

Two systems were used. "The maker's system" is the one on the maker's memory card. "Another system than the maker's" is Ubuntu 26.04 with Linux 7.2.11 on a memory card in a USB reader. It was started by the
maker's kernel, which loaded the other kernel and handed the computer over to it. None of the maker's programs ran under it.

| File | System | What it holds |
|---|---|---|
| `clock-limits.txt` | both | the clock steps that each kernel offers the processor, or its highest one |
| `packing-job.txt` | another | one packing job that stopped with an error, and the checks and repeats after it |
| `reserved-memory.txt` | the maker's | the ranges of the working memory that are set aside, and the memory in all |
| `memory-under-another-kernel.txt` | another | the memory in all and the map of the memory |

What they do not show:

- **Why the job failed.** It happened once, in the evening after a 10-minute load test, and never again. The clock above NVIDIA's limit is one possible cause. The supply is another: the same evening the power monitor counted thousands of over-current alarms under load.
  The clock at the moment of the failure was not read; the kernel had run the processor at 1555 MHz minutes before.
- **The address of the range `vpr-carveout`** stands in the kernel's message (`heap=vpr`), not in the device tree's list, because that entry has no `reg` property.
- **Where all of the missing memory went.** The maker's system has 3963 MiB and the other had 3472, which is 491 less. The range of 0x19000000 bytes is 400 MiB of it. The other 91 MiB were not traced.
- **Whether the range for protected video can be used** by another kernel. It was left alone as a precaution and not tried.

Cleaned as CONTRIBUTING.md says.
