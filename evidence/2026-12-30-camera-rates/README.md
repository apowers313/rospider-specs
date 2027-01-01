# How many pictures the camera gives without the maker's programs, 2026-12-30

Another program than the maker's read the camera through the library 1.1.19 and asked it for 15 pictures a second at 640 x 400, with depth lined up with color and specks removed. It handed the
pictures to other programs on the same computer without ROS. Those counted what arrived.

- `undisturbed.txt`: three counts of about 6 seconds with little else running. "gray" is the brightness of the color picture.
- `one-hour.txt`: seven of the sixty lines of an hour of steady reading. No set was left out.
- `four-busy-programs-first.txt` and `four-busy-programs-second.txt`: two counts of 60 seconds beside four programs that did nothing but compute, one for each core.
- `no-set-in-time.txt`: the code 22010 (hexadecimal) that the library gave when no set came within a wait of 0.2 seconds, once in nine starts and once beside four busy programs, where three readers were told of it. At that time the
  program took every code but 42005 for a fault and started the camera again. Then it was changed to ask again after 22010, and the same count beside four busy programs ran to its end: that is `four-busy-programs-first.txt`.

State of the robot: not moving, only the computer powered, from its own supply, no power at the control board and the servos. The computer ran another system than the maker's, with another kernel.

What it shows: the camera and its USB link can give close to 15 pictures a second. In the second busy run one reader got 10.0 raw sets while another got 14.2 color pictures, so the 10.0 is what
that reader received and not the rate of the camera.

What it does not show: what slows the maker's driver, because library, kernel and programs all differ.

Cleaned as CONTRIBUTING.md says.
