# The battery's voltage after the servos let go, and during a session on a box, 2026-12-30 and 2026-12-31

All readings were taken under another system than the maker's, started from a second memory card, and another program than the maker's held the control board's serial port and moved the robot. All times are UTC. One robot.

- `battery-after-release.csv`: the battery's voltage before and after each of 25 moments at which the robot had lain down and that program took the holding force from all servos.
- `battery-on-the-box.csv`: the battery's voltage by what the robot did, from 20:42 to 20:58 on 2026-12-30.

**State of the robot.** On its battery. On 2026-12-30 the body lay on a box with the feet in the air. On 2026-12-31 the robot lay on a floor of polished stone tiles from 00:04 on, on a box again from 16:28 to 16:38, and then on a floor, in the
walks from 16:53 on a carpet. Before each release but one it had held itself up, moved or walked, and had then folded its legs in about 4 seconds. Before the release at 16:42:43 on 2026-12-31 it had only held itself lying, for about 3 seconds. Computer and lidar ran, the depth camera for part of the time.

**How the tables were worked out.** The recordings hold the last battery reading of the control board about 30 times a second, beside the state of the robot. They end at most a minute after the servos have let go.

- The release is the first entry in which no servo had holding force. `after_5_s` is the last reading known 5 seconds after it, and so on. An empty place means that the recording had ended or that the servos held again. All 25 releases in the recordings are in the table.
- In `battery-on-the-box.csv` entries in a row with the same state make one row; rows under 2 seconds are left out. "walking" means that a walking velocity other than zero was being carried out, "holding" that the servos held, which includes standing up and lying down,
  "limp" that no servo had holding force. Over all entries while walking, the short rows too, the median was 11.066 V and the lowest 10.979 V between 20:45 and 20:47 (18 s), and 10.996 V and 10.903 V between 20:50 and 20:52 (35 s).

The board sends a new value about once a second and smooths it, so a part of the delay after the release is the board's own. Just before the release at 20:56:51 button `K2` of the control board had been held and the legs had moved without an order
([that reading](../2026-12-30-button-k2/README.md)); this most likely explains the low value of 10.729 V.

The readings at the start of that session, 11.684 V at 20:17, and at its end, 11.213 V at 20:57, are in [the readings of the battery](../2026-12-30-power-on-battery/battery-readings.txt). What the robot did from 20:18 to 20:42 was not recorded in this form:
its servos were tried one after the other, and the robot lay or held still in between.

What it does not show: no value was compared with a meter, and the current was not measured. The charge at the start of the session is not known. Settled values lay between 11.2 and 12.2 V; a nearly empty pack was not tried.

Cleaned as CONTRIBUTING.md says.
