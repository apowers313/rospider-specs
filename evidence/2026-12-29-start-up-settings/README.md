# Reading of the start-up settings, 2026-12-29

Which options the kernel was started with, and what the settings file `extlinux.conf` and the
kernel files hold in each of the computer's two memories. The reading answers which of the two
settings files counts: the kernel's options are those of the file in the built-in memory.

Made by hand on the computer on 2026-12-29 between 17:49 and 17:55 UTC; the reading itself
changed nothing. The commands were typed during other work and were not kept word for word;
each file says in its first lines what was asked. Cleaned as CONTRIBUTING.md says.

State of the robot: the computer ran from its own supply. The control board reported 3.45 V on
its supply, so the battery was not feeding it or the servos. A card reader with an empty memory
card that is not part of the robot was plugged in. The robot did not move.

- `kernel-command-line.txt`: the options of the running kernel, in full.
- `start-up-files-on-the-card.txt`: version of the running kernel, checksums and sizes of the
  kernel file and the start-up file system on the memory card, and the card's settings file.
- `start-up-files-in-the-built-in-memory.txt`: the settings file in the system partition of the
  built-in memory, and checksum and sizes of the kernel files there.

Of both settings files only the lines that are neither comment nor empty are given; the comments
are NVIDIA's. The checksum of the start-up file system in the built-in memory was not read.
