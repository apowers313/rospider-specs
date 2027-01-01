# How long the maker's camera driver takes to its first picture, 2026-12-28

`driver-output.txt` holds lines of the maker's camera driver (version 0.2.11 with library 1.1.22) from three starts. Each time stands in the line itself,
and behind it, in round brackets, the seconds on the library's own clock.

State of the robot: on its battery, with the maker's programs running and not walking. At the second start all of the maker's programs started at the same
time, so the computer was busy.

How the times were worked out:

| Start | USB device opened (`bulk in endpoint`) to first picture (`recv first frame time`) | Stream started (`stream_mask_`) to first picture | First picture on the library's clock |
|---|---|---|---|
| 1 | not in the lines | 0.3 s | 7.6 s |
| 2 | 1.9 s | 0.3 s | 3.6 s |
| 3 | 2.2 s | 0.8 s | 5.1 s |

The line with `boot_total` holds counters that the camera reports when it is opened. They read the same at the second and the third start, and again after the two losses on USB at
19:06 ([the driver's output then](../2026-12-28-camera-lost-on-usb/driver-output.txt)). The lines do not say what each name means.

What it does not show: the time before the library starts its clock, and what the program did before it opened the camera. One robot, 640 x 400.

Cleaned as CONTRIBUTING.md says.
