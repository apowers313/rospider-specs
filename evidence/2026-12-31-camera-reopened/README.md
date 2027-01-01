# One program opens the camera 14 times in half an hour, 2026-12-30 and 2026-12-31

- `openings.csv`: from 23:52:30 to 00:22:46 UTC every opening of the camera by one and the same program, with the time of the first picture and the stop or loss before it.
- `looks.csv`: every time the kernel knew the camera again in that time, and how many looks of the library for it were empty.
- `library-output.txt`: a sample of the lines from which the two tables were worked out. The rest of the library's output is left out.
- `kernel-messages.txt`: when the kernel lost the camera in that time and when it knew it again.

The program was built on the library 1.1.19 and had not called `RegisterDeviceConnectedCallback`, the call that also switches on the library's own recovery. It stops the camera when nobody asks for pictures. When
no picture comes for about 5 seconds it stops and closes the camera, waits a second and opens it again.

State of the robot: on its battery, in use, partly walking and for some seconds picked up by a person (reported by its owner). The computer ran another system than the maker's, Ubuntu 26.04 with the kernel 7.3.11.
Another program than the maker's held the control board's serial port.

What it shows:

- 14 openings: the first, eight after an ordinary stop and five after a loss on USB. Each brought the line `recv first frame time`, which marks the first picture. None of the eight ordinary stops left an error line.
- From the first `StopStream failed!` to the first picture after the five losses: 2.5, 2.4, 2.4, 6.6 and 2.6 seconds, the program's own second of waiting included. At the one that took 6.6 the camera was still leaving and returning.
- 18 times the kernel knew the camera again. Each time the library wrote `GetDeviceList 1 size: 0`, so its first look found nothing. Twelve times no second line followed. Six times five looks, 0.1 seconds apart, were
  all empty and the library gave up; each time the kernel lost the camera again within about a second.

What it does not show: that the second look found the camera in the twelve cases, because the program had the library write errors only. The looks are the library's own, not calls by the program. One robot.

Cleaned as CONTRIBUTING.md says.
