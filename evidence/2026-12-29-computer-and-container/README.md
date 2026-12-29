# Reading of the computer and the container, 2026-12-29

What the robot's computer and its ROS 2 container reported when asked, without sudo and without
changing anything. Made with `tools/read-robot/read_robot.sh`; each file names its own command in
its first lines. Cleaned with `tools/read-robot/clean_reading.py` as CONTRIBUTING.md says.

State of the robot: the computer ran from its own wall supply. The control board answered over
USB and reported 3.41 V on its supply, so the battery was not feeding it or the servos (3.41 V
is what reached that supply line through the data cable; [power](../../hardware/power.md)
explains it). The maker's programs were running as started at power-on. The robot did not move.
A USB memory stick that is not part of the robot was plugged in; it shows in the storage and
USB readings.

Because the control board had no battery power, readings that depend on it (servo states, the
motion sensor's stream, the battery voltage) are not what a robot on its battery reports.

`ros-graph.json` was made by `tools/read-robot/read_ros_graph.py`: every node with what it
publishes, subscribes to, serves and calls; every topic with its type, the delivery settings of
each end, the rate and size measured over 8 seconds, and its first message with long arrays cut
short.

A second pass the same day, in the same state, added what was installed on top of the container's
base system and the third-party workspaces (`container-size.txt`, `container-manual-packages.txt`,
`container-python-added.txt`, `container-folder-sizes.txt` and the three `third-party-` files).

Not every reading is published, and single lines are left out of some. The text of the robot
model that one node holds as a parameter is left out because it is the maker's file, and the
cameras' calibration is rounded because it belongs to one unit. Facts taken from what is not here
point at the file on the robot instead (`robot:<path>`).
