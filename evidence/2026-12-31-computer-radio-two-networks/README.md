# The computer's radio in two networks at once, 2026-12-31

Readings of the computer alone. It ran from a wall supply of its own, the robot's power switch was off, so the servos had no supply, and the robot did not move. Whether it lay or stood on a stand was not noted. One robot.
The computer ran another system than the maker's from a second memory card: Linux 7.3.11 with Linux's own driver for the radio, `rtw88_8822ce`. None of the maker's programs ran.

- `two-networks-at-once.txt`: which uses of the radio the driver allows together, and a trial of about 16 seconds.
- `own-network-alone.txt`: the radio first as a client, then for about a minute as an access point only, then as a client again.
**What the driver allows.** One client (`managed`) and one access point (`AP`), two in all, and both on one channel (`#channels <= 1`).

**The trial.** The robot was a client of an existing network. The program made a second interface, `ap0`, of the type access point and tried to switch it on with the hardware address that `wlan0` has: the system refused.
Then it made `ap0` again, gave it an address of its own (first byte 02, the others random), set the access point to the frequency that `iw dev wlan0 link` printed for the other network, and started `wpa_supplicant` 2.11 on it for 20 seconds.
`AP-ENABLED` and `AP-DISABLED` are 15.8 seconds apart; the time limit of the trial ended it (`ended with 124`). The lone `1` is the count of the line "Connected" that `iw dev wlan0 link` gave about 10 seconds after
the start: the robot was still in the other network. The channel was the same for both.

What they do not show: no device joined the robot's network in the trial, so neither its range nor the speed of either network is known. The link to the other network was looked at once during the trial, not without a break.
The maker's system has another driver, `rtl88x2ce`; what that one allows was not read.

Cleaned as CONTRIBUTING.md says.
