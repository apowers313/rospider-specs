# The camera left the USB bus twice under the maker's system, 2026-12-28

`driver-output.txt` holds what the maker's camera driver (version 0.2.11 with library 1.1.22) wrote from 19:06:24 to 19:06:33 by the
robot's clock, and a few lines of its start before. The camera vanished from USB at 19:06:24.0 and at 19:06:30.6 and was back within about a second each
time.

State of the robot: on its battery, with the maker's programs running and not walking. The camera driver had been started again two minutes before, with the
infrared picture switched on and a larger block of shared memory. Nobody pulled the plug on purpose; whether somebody touched the robot at that moment is not
recorded.

`[...]` stands for lines left out. The first loss is shown step by step. Of the second only the lines with its times, its errors and the camera's counters are kept,
because the library closed and opened the camera in the same order. At the end come `type:2` and `type:1` once more, 5 ms apart. The library wrote
no `StopDevice` between them, so this pair is not counted as a third loss.

What it shows: the first new picture is the line `recv first frame time`, 2.0 seconds after the first loss and 2.3 seconds after the second.
The library marks that line `ERR` at every start, although nothing is wrong. `Get frames error,139280` comes once for each loss; 139280 is hexadecimal 22010. All lines come from one process.
It was still running afterwards and delivered 1693 color pictures in a recording of 161 seconds.

What it does not show: why the camera left, and what the driver does when the camera stays away longer.

Cleaned as CONTRIBUTING.md says.
