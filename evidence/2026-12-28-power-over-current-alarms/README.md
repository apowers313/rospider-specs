# Over-current alarms of the computer on two outside supplies, 2026-12-28

`alarm-counts.txt` counts the lines `soctherm: OC ALARM 0x00000001` in the computer's kernel log on two supplies, one after the other.

State of the robot: the computer alone on an outside 5 V supply, the battery feeding neither the control board nor the servos, the data cable between computer and
control board left in, the maker's system running. Its programs ran as started at power-on until they were stopped with the maker's stop script; the capture says when.

How the computer was fed is the report of the robot's owner. The cable was the robot's own supply cable: its round plug stayed in the computer, and its USB-C end was moved
from the control board to the outside supply. A USB-C source that was tried first gave nothing; which source that was is not recorded. Then the same cable was used through an adapter from USB-A to USB-C: first
in the USB-A socket of a wall outlet marked 20 W, then in the USB-A socket of a power bank.

What it does not show: neither the voltage nor the current was read on these two supplies. That the voltage sagged is inferred from the comparison of the supplies. The computer kept running each time. One robot.

Cleaned as CONTRIBUTING.md says.
