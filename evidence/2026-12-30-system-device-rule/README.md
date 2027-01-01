# A device rule put into force without a restart, 2026-12-30

`rule-for-the-depth-camera.txt` shows a program that could not open the depth camera, a new udev rule with the two commands that put it into force, and the same program directly afterwards.

The computer ran another system than the maker's, Ubuntu 26.04 from a second card. It had a supply of its own and the main power switch was off, so the servos had no power and nothing moved. The camera was not unplugged and the computer was not restarted between the two readings, which
lie about a minute apart. The program ran under the ordinary account, which is a member of the group `video`.

What this does not show: a rule that gives a device a name, such as the maker's rule for `/dev/rrc`, the same commands on the maker's Ubuntu 18.04, and the rights of the camera's device file after the change, which were not printed. One robot.

Cleaned as CONTRIBUTING.md says.
