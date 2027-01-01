# What the pictures of two walks say about the camera, 2026-12-28

Small tables worked out from the recorded color, depth and infrared pictures of two walks, called walk 2 and walk 3. The pictures
are not published, because they show a home.

State of the robot: on an indoor floor by daylight, on its battery, with the maker's programs running. It stood, walked 49 steps
ahead, turned round, walked back and stood again. The camera was in the maker's settings, with two exceptions: the infrared
picture was switched on (`ir_enable`), and the driver had the larger block of shared memory. The arm held the camera level, by the
pictures about 0.36 m (walk 2) and 0.34 m (walk 3) above the floor.

- `summary.csv`: every depth picture of each walk. A pixel with the value 0 counts as one without a distance. In walk 2 only 129 pixels in
  6 pictures were below 489 mm.
- `share-by-lidar-distance.csv`: each lidar reading in the camera's view, not while turning, was placed in the depth picture. It
  counts as having a distance if at least 13 of the 25 pixels around that place have one. The distance is the lidar's, along the
  view. The lidar sees one level only, 0.15 m above the floor, so these are feet of furniture, legs and walls.
- `floor.csv`: in every fourth picture a plane was fitted to the near floor. It says how far away the floor is at each pixel.
  Counted are pixels that show that floor and pixels without a distance; those on a nearer thing are left out.
- `difference-from-lidar.csv`: only where the depth picture shows an upright surface through the lidar's level. "Straight ahead" means
  within 3 degrees of the view. Beyond 2 m the rows with all directions hold one thing of which lidar and camera see
  different parts, 0.15 m apart, so take the rows "straight ahead" there. The lidar's own error was not checked.
- `spread-while-standing.csv`: the pictures before the first step; only pixels that had a distance in every one of them.
- `strip-at-outlines.csv`: along the rows of every second picture, not while turning, places where two pixels with a distance have only
  pixels without one between them and differ by more than a fifth, with an even surface on both sides. `color_edge_beyond_last_distance`
  is how far the strongest edge of the color picture lies beyond the last pixel with a distance on the nearer thing.
- `color-against-depth.csv`: every fifteenth pair of pictures with the same time stamp. Outlines of the depth picture are its pixels with a distance
  beside one without. The table gives the shift at which the brightness edges of the color picture fit them best, x to the right and
  y down. In the last four rows the depth picture was moved on purpose, by 5 columns and -13 rows, to test the method: it found the
  shift again to within 4 pixels.
- `infrared-brightness.csv`: every tenth infrared picture; the percentiles leave out the pixels that are exactly 0, which are the empty border.

The same infrared pictures, enlarged, show a faint fine grain on lit surfaces. It was measured in 20 pictures in a row at the start and at the end of each
walk, while the robot stood, on pixels that had a distance in all 20. The fine texture is what remains after the picture is smoothed over 3 pixels (Gaussian) and that is taken away:

| Walk | Robot stands | Correlation of the texture with that of the next picture | Spread of the texture, gray levels of 255 | Spread of the part that repeats in all 20 |
|---|---|---|---|---|
| 2 | at the start | 0.47 | 0.55 | 0.32 |
| 2 | at the end | 0.59 | 1.05 | 0.67 |
| 3 | at the start | 0.46 | 0.53 | 0.33 |
| 3 | at the end | 0.65 | 1.21 | 0.82 |

So part of the grain stays in place and is about as strong as the noise of the picture. It may be the dots of the projector (inferred); nobody covered the projector to
test that. These figures were worked out once.

The numbers of the first four tables, of the strip and of the brightness were worked out a second time by other programs, with the same result.

What they do not show: how good the distances are against a tape measure, and what a single material does, because nothing was set up
as a test. In the pictures, looked at by eye, places without a distance were on dark wood, glass doors and windows, sunlit glossy tiles,
and thin frames and legs. One robot, one home, one kind of floor.

Cleaned as CONTRIBUTING.md says.
