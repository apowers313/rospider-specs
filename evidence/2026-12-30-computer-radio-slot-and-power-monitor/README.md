# The computer's radio, a second card in its slot and the bus of its power monitor, 2026-12-30

Readings of the computer alone. It ran from a wall supply of its own, the robot's power switch was off, so the servos had no supply, and the robot did not move. Whether it lay or stood on a stand was not noted. One robot.
Except where a file says otherwise, the computer ran another system than the maker's, started from a second memory card in its own slot: Linux 7.2.11 at 00:56, Linux 7.3.11 from 02:40 on. None of the maker's programs ran.

- `wifi-link-and-delay.txt`: the radio's link, and how long a message to the robot and back took with power saving on and off, 60 messages each.
- `second-card-in-the-slot.txt`: the computer running from another card than the maker's in its own slot.
- `power-monitor-bus.txt`: a reading of the power monitor, and the names of the computer's I2C controllers.

**Link.** The link report named two streams in both directions, so the radio received and sent two streams at the same time, which needs two working antenna paths. It does not show the leads themselves.

**Delay.** The driver was `rtw88_8822ce`, which belongs to Linux, and power saving was on without anybody having switched it on. The maker's system has the driver `rtl88x2ce`. Its delay was not measured under the same conditions, so these numbers say nothing about it.

**Card.** That the owner took the maker's card out and put another one in is his report. The reading shows the result: a card of 119.4 GiB in the slot where a card of 58.2 GiB was before. Not recorded: whether a tool was needed, whether a part of the robot
had to come off, and where the slot is.

**Power monitor.** The device tree of the other system has one power monitor, at address 0x40 of the controller `i2c@546c0000`, and the chip answered there: `2-0040` is address 0x40 on the third bus as that system counts. The maker's system calls the same chip `6-0040`.
The names of the three channels come from that device tree. The voltages and currents were not compared with a meter.

Cleaned as CONTRIBUTING.md says.
