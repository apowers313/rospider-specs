# Servos after switching on, taking hold and letting go, 2026-12-30

State of the robot in all files: the body on a box, on its battery. Until 20:36 UTC the feet hung in the air and the battery gave 11.5 to 11.7 V. The computer ran
another system than the maker's, started from a second card. Another program than the maker's held the control board's serial port and sent the packets itself. So these files show
what the control board and the servos do, and nothing about the maker's programs.

- `after-power-on.txt`: what all 24 servos answered about a minute after the robot had been switched on, before any order, and again about five minutes after they had been
  ordered to stay where they were. Also the short summaries of two other switch-ons, one of them on 2026-12-31.
- `take-hold.csv`: 125 orders in which a servo was sent to the very position that it had just reported. In the first 24 the servo had been limp since switching on; in
  the others it was mostly holding already, or was not asked. A row takes the first position read 1 second or more after the order.
- `release-and-hold.txt`: subcommands 0x0B and 0x0C, tried twice each on servos 2 and 13, with the packets; then 0x0B to all 18 leg servos.
- `limp-legs.txt`: the angles of the limp legs later that day, with the left front upper leg below count 0. Here the robot lay on the box. Whether somebody had laid the leg there by hand is not
  recorded.

How counts and angles belong together: one count is 0.24 degrees, and 500 is angle zero. At servo 3 the angle rises when the count falls, so 2.1321 radians, 122.2 degrees, is count -9, and 121.9 degrees is count -8.
The packets with these positions were not kept.

What the files do not show:

- the first half minute after switching on, and a twitch that ends within a second of an order;
- whether a servo that was turned away from its last target goes back to it on 0x0C: none had moved by more than 2 counts;
- whether the holding state is kept without power: nobody switched the robot off with servos that were known to hold;
- a leg that bears weight: each leg carried only itself, and the hips turn about an upright axis.

One robot. Cleaned as CONTRIBUTING.md says.
