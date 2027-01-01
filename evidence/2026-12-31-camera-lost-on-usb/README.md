# The camera left the USB bus while another program than the maker's read it, 2026-12-31

- `library-output.txt`: what the camera library 1.1.19 and the program around it wrote from the first loss to the next picture.
- `kernel-messages.txt`: what the kernel wrote about the camera in the same second.
- `kernel-all-losses.txt`: all 23 losses of that day, 18 from 00:01:55 to 00:18:48 and 5 from 16:41:10 to 16:52:09, with the starts and errors in between. Times are UTC.
- `losses.csv`: the times of the four other losses at which the program was receiving pictures, one row each. The library's output at them is left out: it repeats the messages of `library-output.txt`.
  `first_error` is the library's first line about the loss. `first_stopstream_failed` and `stopstream_error` are the first try to stop the lost camera and the end of the third. `camera_started` is the program's own line,
  known to the second, and `first_picture` the line `recv first frame time`. `looks` counts the lines `GetDeviceList <n> size: 0`, and a round begins with look 1. A round is given up after five empty looks.
  The row of 00:16:50 covers all ten losses up to 00:16:58, because no picture came between them.
- `robot-at-the-losses.csv`: what the robot did around the losses from 00:10 to 00:18:48, one row a second. Tilt is the lean of the body by the motion sensor, x to the side and y to the front or back.
  `arm_joint2_deg` is the angle that the servo of the arm's second joint reported. `turn_asked_rad_s` is the turning rate that was asked of the walking, and the last column is how far the body had turned by
  that program's own count of its steps. Each row is the first record of its second.

The program had not called `RegisterDeviceConnectedCallback`, the call that also switches on the library's own recovery. It closes and reopens the camera after about 5 seconds without a picture.

State of the robot: on its battery all the time. At the first loss its servos had been switched off for two minutes, and in these minutes a person moved it from a box to the floor. From 00:10 to 00:19 it was on the
floor. At 16:41 and 16:52 it was being made ready for walks. The computer ran another system than the maker's, with another kernel, and no program of the maker. Another program than the maker's held the control board's
serial port.

What it shows:

- At the first loss the kernel found the camera again within the same second. In the next 5 seconds no picture came. Then the program closed the camera, which gave errors, waited a second and opened it again. The first
  picture came 2.5 seconds after the close; the line `recv first frame time` marks it, and the library calls it an error although it is none.
- Ten of the losses lie between 00:16:50 and 00:16:58. In the same seconds the body leaned by up to 33 degrees: a person had picked the robot up (reported by its owner).
- At three losses nobody is known to have touched it: at 00:10:06 the arm's second joint was turning, and at 00:10:36 and 00:18:48 the robot was turning on the spot.
- The camera came back by itself each time, mostly within a second or two, twice after 4 to 5 seconds. The control board, on the same hub as `usb 1-2.3`, was not lost in the log from 16:15:37 on. In the log before, from which
  only the camera's lines are shown here, it was not lost either.
- Error -71 is the kernel's number for a fault in the exchange on the cable.

What it does not show: why the camera left. Nobody had looked at its plugs and its cable. It also does not show whether the old stream would have come back later than 5 seconds, and what the library 1.1.19 does when the
call is made. The robot also walked that day without a loss, so walking alone does not cause one. One robot.

Cleaned as CONTRIBUTING.md says.
