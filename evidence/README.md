# Evidence

Cleaned captures from the examined robot that the facts in `data/` point at: command output, measurement notes
and summaries of recordings. One folder per capture:

- [2026-12-30, button K2](2026-12-30-button-k2/README.md): the angles of the leg joints before and after button `K2` of the control board was
  held for about 2 seconds, with the robot on a box.
- [2026-12-29, computer and container](2026-12-29-computer-and-container/README.md): what the computer and its
  ROS 2 container reported, with the computer on wall power, the control board alive over USB only, and nothing
  driving the servos. Readings that depend on battery power (servo states, the motion sensor, the battery voltage) are
  not what a robot on its battery reports.
- [2026-12-29, start-up settings](2026-12-29-start-up-settings/README.md): the options the kernel was started with, and the
  settings file and kernel files in each of the computer's two memories.
- [2026-12-28, walks](2026-12-28-walks/README.md): what the walking program sent to the leg servos while the robot walked on
  the floor on its battery.

Evidence written as `pending:` in a data file is not here yet, and `robot:` names a file on the robot that is not published;
[conventions](../overview/conventions.md#evidence-pointers) explains every kind of pointer.

The first lines of each file name the command that made it, the date and the state of the robot. A capture is never
edited afterwards. How to add one is in [CONTRIBUTING](../CONTRIBUTING.md#adding-evidence).
