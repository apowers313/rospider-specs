# Walking on tiles and on carpet, 2026-12-31

`pieces.csv` holds 26 pieces of walking, each in one steady direction: how far the robot was ordered to go and how far it came.
The examined robot ran on its battery. On the first walks it stood on polished stone tiles, on the later ones on a carpet. Three control pieces were
walked with the body held up and the feet in the air. What floor it was, the person at the robot said; the height of the pile is not known.

**Not the maker's walk.** The computer ran another system than the maker's, started from a second card, and another program than the
maker's held the control board's serial port. Its gait is its own: three feet swing at a time, and it picks the lift of the feet by itself.
The walks on carpet were made with a later version of that program than the walks on tiles.
So no line of this table says what a setting of the maker's walking program does.

How the columns were worked out:

- `ordered_...` is the way that the program worked out from the foot places it sent, in meters ahead and to the left and in degrees to the left, seen from the start of the piece.
- `real_...` is the way by the lidar: every scan was laid over an earlier one, and the shifts were added up. Two ways of matching agreed to
  10 to 20 mm and 1 degree, and the turns agreed with the motion sensor (69.3 against 69.2 degrees), except in one long
  mixed walk on tiles (5 degrees apart after 190 by this matching; [turns.csv](../2026-12-31-motion-sensor-tilts-and-turns/turns.csv), matched in another way, gives 2.7). The scale of the lidar's ranges was not checked.
- `share` is the real way along the ordered one, divided by it. A piece of 0.05 to 0.15 m has an uncertain share, because the error of 10 to 20 mm is a large part of it.
- `heading_change_deg_per_ordered_m` is positive to the left. Nothing corrected the heading.
- `ordered_lift_mm` is the highest lift of a foot above the plane of the standing feet, from the joint angles sent; the middle value over half seconds. `hip_height_mm`
  is how far the hips were above that plane.
- `tilt_side_...` (positive: the right side is lower) and `tilt_nose_...` (positive: the nose is lower) are the lowest and highest tilt in the piece, by the motion sensor and
  smoothed by that program. They are not corrected for the way the sensor sits: held still in the air the robot read 2.0 to 2.2 and -0.2 to -0.1 degrees.
- `battery_lowest_v` is the lowest battery voltage that the control board reported.

What it does not show: why the floor matters (feet that slide, pile that gives way, or swinging feet that brush it), how the maker's gait does on these floors, and the robot's
highest speed. 0.15 m/s was the limit set in that program. Lift was never changed alone: on carpet the pieces with 18 mm were walked with the body at
another height, and those with 12 mm were walked sideways. One robot, one carpet, one tiled floor.

Cleaned as CONTRIBUTING.md says.
