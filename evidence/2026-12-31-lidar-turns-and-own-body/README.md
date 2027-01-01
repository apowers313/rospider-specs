# How evenly the lidar turns, and where it sees the robot itself, 2026-12-30 and 2026-12-31

Another system than the maker's ran on the computer. Its own program read the lidar's port, cut the stream into turns behind the robot, and a recorder stored them. The robot ran on its battery.
All tables were worked out from these recordings. The recordings are not published, because they show a home.

- `turns.csv`: one row for each of 61 recordings of at most one minute, 32354 turns in all. The robot lay, stood or walked, partly on a box with its feet in the air.
  The times in ms run from the first to the last reading of a turn and come from the lidar's own time stamps (stretched by 0.1 percent, an allowance of that program for the two clocks).
  The last column is independent of them: the number of turns in the recording divided by the time on the computer's clock.
- `own-body-by-direction.csv`: 7590 turns of 2026-12-31 with the robot on the floor, on tiles and on carpet. For each 10 degrees, **counterclockwise** from ahead (left is above 0, right below),
  it gives the readings, those without a distance, and those nearer than 200 mm, with the distance that 10, 50 and 90 percent of these stay below.
  "Lying" means folded on the floor with the servos off; "standing" that the robot stood and nothing moved it for 0.3 s before and after the turn; "walking" that it walked all that time.
  Turns in which the folded arm was away from its usual place by more than 0.15 rad in a joint were left out. That program blanks 120 to 240 degrees too, so those rows hold no distance.
- `walks-by-lidar-and-motion-sensor.csv`: 16 walks and turns on the floor. Each turn of the lidar was laid on an earlier one, by a program that reads the lidar's own angles as **clockwise from ahead** and corrects each reading for the
  robot's movement during the turn. What that gave as way and turn stands beside what the robot was ordered and beside the sum of the motion sensor's turning rate about the vertical axis, less its offset at rest. In the last column the turn was taken
  out (half of it), so it says how far the measured direction of a straight walk lies to the left of the ordered one. Walks of less than 0.1 m, walks to and fro and one walk with turns in it were left out.
- `own-legs-distance-from-middle-line.csv`: every turn in which the robot stood or walked, in six sittings. Straight lines were drawn from joint to joint and from the last joint to the tip of the foot, with the joint positions of the maker's robot model and the joint
  angles reported nearest in time (at most 0.15 s away). For each reading nearer than 250 mm the distance to the nearest of these lines was worked out. Readings above the body's outline and readings nearer to the lidar than the limit itself were not counted.
  In sitting 2 the two turns with a hit beyond 85 mm had it 241 mm ahead, 10 degrees to the left, where no leg was. In sitting 6 the 103 such turns were not explained; the arm moved in it, and its log shows the body leaning by up to 33 degrees for some seconds.

What it does not show: how thick a leg is, because the 84 mm also hold the errors of the model, of the lidar's place and of the age of the joint angles. The walks do not fix angle 0 exactly, because a robot may walk a little askew. Also, the stance and the gait are those of the other system and not the maker's; in the maker's stance the legs may hide slightly different directions. That a reading nearer than 200 mm is the robot itself follows from its distance and from the same directions showing it in both places; no one looked along the beam. One robot.

Cleaned as CONTRIBUTING.md says.
