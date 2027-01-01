# The public camera library in a program of its own, 2026-12-30

Readings from programs that were built on the library 1.1.19 and read the examined camera without the maker's driver and without ROS.

- `kernel-7.3.11.txt`: the small program of [the day before](../2026-12-29-camera-public-library/README.md), run for 5 seconds after the computer had been started with a newer kernel. It asked for no rate. The one
  wait that failed was not looked into.
- `starts.txt`: five starts of another program. In four the library's clock stood at 1.16 to 1.32 seconds when the first picture came. The one at 08:12:22 wrote no line `recv first frame time`, although it delivered a picture:
  the third of the four answers in a row under `AF_NETLINK` in `allowed-sockets.txt`. It was ended 2 seconds after its start. Nothing was left out between its two lines.
- `allowed-sockets.txt`: the same program, started by systemd, which limits what kinds of sockets it may open. With `AF_UNIX` alone the library gave an empty list of cameras, although the camera was on USB and the program
  was allowed to open it. With `AF_NETLINK` allowed too, eight of nine requests got a picture. The other was the first after the change; it ended with the code 22010, and by then the camera had been found.
- `still-view.txt`: two depth pictures while robot and scene stood still.

State of the robot: not moving, only the computer powered, from its own supply, no power at the control board and the servos. The computer ran another system than the maker's, Ubuntu 26.04 with the kernel 7.3.11.

What it does not show: the same with the maker's driver, and how the share of pixels without a distance depends on a single surface. `AF_UNIX` alone was tried once.

Cleaned as CONTRIBUTING.md says.
