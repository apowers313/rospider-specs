# How body and camera move in the maker's walk, 2026-12-28

Two tables worked out from the same three recordings as [2026-12-28, walks](../2026-12-28-walks/README.md). The examined robot walked on a level indoor floor, on its battery, with
the maker's programs running: 49 steps ahead ("out"), a half turn, 49 steps ahead again ("back"). Every walk had gait 2, stride 40, height 15 and time 1.0.
`ros2 bag record` ran on the robot's computer at the same time. The recordings themselves are not published.

`body-motion.csv` comes from the topics `/imu_corrected` (acceleration, turning rate) and `/imu` (tilt), 35 to 39 messages a second. The first and the last 3 seconds of each walk are left out.

- The values in m/s2, rad/s and degrees are peak to peak: the 99th minus the 1st percentile of all readings.
- `..._hz` is the strongest frequency between 0.5 and 12 Hz. `step_s` is the time of one step, so 0.84 Hz is once in each step and 3.3 to 3.4 Hz four times.
- "Ahead and back" is the sensor's y axis, "nose" the turning about its x axis and "side" the turning about its y axis.
- `still_...` is the same measure over the few seconds of standing before the walks of that recording.

`picture-shift.csv` comes from the color pictures of the second and third recording, 640 x 400 pixels. For each two pictures in a row, phase correlation gives how
far the whole picture moved. The table gives the middle value (median) and the one that 95 of 100 pairs stay below. Degrees are pixels times 0.111 (across) and 0.115 (up and down). In both recordings the
camera looked level ahead; only the place of the arm differed. The first recording has no pictures.

What they do not show: the tilt in `/imu` takes "down" from the acceleration, so some of the surge ahead and back can be in it, and some gravity in the surge. Whether the body rises and falls was not
measured. Each place of the arm was walked once, out and back, and the battery was lower in the last walk. One robot, one floor.

Cleaned as CONTRIBUTING.md says.
