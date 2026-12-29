<!--
title: "Example programs: shape sorting and volume"
description: "How to write the examples that tell balls, boxes and cylinders apart in depth -- finding shapes in the depth picture, sorting them with the arm, working out their volume, with every constant and tests."
part: rebuild
status: draft
order: 83
group: Examples, voice and large models
-->
# Example programs: shape sorting and volume

Two demonstration programs tell balls, boxes and cylinders on the ground apart by looking down at them with the depth camera. `object_classification` carries each to the place for its kind.
`object_volume_measurement` moves nothing after its start and shows how large the things are. Nothing else on the robot needs them. They stand on the depth camera, the servo program and the arm calculation, which turns a place into positions of the arm's servos.
Remember one consequence: both see only what is nearer than a stored distance to the ground. That number holds for one robot and one pose of the arm, so measure it before you judge your copy.

This page rests on the maker's code on the examined robot, read completely. Neither program was run on the robot, so the page tells what they do but not how well they see or grip. The results under [Check your copy](#check-your-copy) were worked out on a PC.

Read first: [example programs: depth camera](example-programs-depth-and-detection.md). It holds what these two share with the other depth examples: the [commands and what you need](example-programs-depth-and-detection.md#what-you-need), the [launch files](example-programs-depth-and-detection.md#launch-files),
the [topics and services](example-programs-depth-and-detection.md#interfaces), the handling of pictures, commands and the end, and the way [from a pixel to the arm](example-programs-depth-and-detection.md#from-a-pixel-to-the-arm).

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows that both programs find shapes in the same way and part only at the end.

```mermaid
flowchart TB
  D["depth picture"] --> CUT["take away the ground"]
  G["stored ground distance"] --> CUT
  CUT --> OUT["find outlines"]
  OUT --> KIND["name the kind:<br/>sphere, cylinder, cuboid"]
  KIND -->|"object_classification"| REST["wait until one object rests"]
  REST --> GRIP["grip it"]
  GRIP --> PUT["play the stored motion<br/>for its kind"]
  KIND -->|"object_volume_measurement"| CALC["work out the volume"]
  CALC --> WIN["show it in the window"]
```

## How a ball is recognized and sorted

Follow one ball through the sorting example. First the arm bends down, so that the camera looks at the ground. The program knows how far the ground is, because the number stands in a settings file.
In each depth picture it throws away everything that is not nearer than the ground by at least 10 mm. What is left are patches, and the picture library OpenCV finds their outlines. The ball's outline has more than four corners, and the distances inside it vary because a ball is round on top. So the program calls it a sphere.

Now it needs the place. From the middle of the outline, the distance there and the values of the lens it works out a point, first in front of the camera, then in the coordinates of the arm. When the point has stayed the same for several pictures, the program asks the arm calculation (`/arm_kinematics`) for servo positions
and sends them to the servo program (`/controller_manager`). The arm grips, and a stored motion puts the ball at the place for spheres.

The volume example stops after the kind. It turns the sides of the patch from pixels into millimeters, takes the ground distance less the object's distance as the height, and calculates.

This has two consequences. A wrong ground distance spoils both results: ground may be taken for an object, a flat object may vanish, and every height is off by the same amount. And no program checks whether the gripper holds anything.

How this is known: Hiwonder's code, `object_classification.py` and `object_volume_measurement.py`.

## Finding shapes in the depth picture

Both programs tell a shape by the corners of its outline and by how much the distances inside it vary. The steps below are the same in both; the table shows the numbers in which they differ. F is the ground distance from the settings, in millimeters.

| | `object_classification` | `object_volume_measurement` |
|---|---|---|
| region: rows; columns | 100 to 299; 170 to 469 | 50 to 349; 150 to 499 |
| reference distance m | the smallest value above 0 in the region, at most 1000; 1000 if there is none | the median of all values above 0 and below 1000 in the region; F if there is none |
| goes on only if | m is at most F - 10 | m is at most F |
| distance of an object | the value at the pixel (u, v) of step 6, cut to whole numbers, also when it is 0 | the median of its values above 0; without one, skip it |
| color bytes of an object | at the center of the turned rectangle, cut to whole pixels | at (u, v), cut to whole pixels |

For each picture:

1. Set everything outside the region to "no object".
2. Drop pixels with a distance above F - 10, and those above m + 40. In the sorting program the second rule leaves only things about as high as the highest one.
3. Make a black and white picture of what is left. (The original scales the distances from 0..F - 10 to 0..255, cuts them to whole numbers and keeps those above 1, which drops only readings below 2 mm.) Find the outer outlines, with all their points.
4. Skip outlines with an area below 300 pixels.
5. Simplify the outline with `approxPolyDP`, closed, tolerance 0.035 times its length, and count the corners n.
6. Of the full outline, not the simplified one, take the middle (u, v) of the smallest enclosing circle, and the smallest turned rectangle (`minAreaRect`) with center, width, height and angle. Keep the fractions, because the place P is worked out from them.
7. Correct the angle: below -45 add 90 (89 in the sorting program); then, if the width is more than 1.5 times the height, add 90. Newer editions of OpenCV give angles above 0 up to 90, so the first rule never acts (inferred).
8. Fill the full outline of step 3, not the simplified one. Take the standard deviation s of all values above 0 inside it, from the depth picture **as it came**. So pixels that step 2 dropped count here if they lie inside the outline: a few pixels of ground seen through a cylinder make it a sphere. The volume program takes its median from the same values.
9. Decide: n above 4 and s above 2.0 mm is a `sphere`; n above 4 otherwise a `cylinder`; n equal to 4 a `cuboid`; n below 4 nothing. In the sorting program sphere and cylinder get the angle 0.
10. Name it kind, underscore, number, counting each kind from 1 in this picture. The record is: name, place P, distance, [x, y, w, h of the upright box of the simplified outline, center, width, height], the three color bytes, angle.

Two mistakes follow from these rules. A cylinder lying on its side has four corners from above and is therefore taken for a cuboid. And a hole in the depth picture at the middle of an object leads the sorting program astray: it takes the distance 0, puts the object at the camera itself, and prefers it, because nothing is nearer. Skip such an object in yours, or take the median as the volume program does.

### Steady names

OpenCV lists the outlines in another order in each picture, so the numbers in the names would jump. If an earlier list exists, `position_reorder` with 20 [keeps them steady](maker-libraries-picture-helpers.md#steady-names-position_change_detect).
The programs hand it places in **meters**, so "less than 20" is always true, and an object keeps a name whenever its kind was there before.

In the sorting program the result takes the place of the picture's own list. The choice below works with it, and so with its order: objects that kept their name first, in the order of the earlier list, then the new ones.
If no kind of the earlier list is there any more, the result is empty, and this picture counts as one without objects. The result also becomes the earlier list of the next picture, even when it is empty; so names begin afresh after a picture without objects. This is done only while the sorting is switched on. The program keeps the list over a grip, and `stop` empties it.

How this is known: Hiwonder's code, functions `get_contours` and `shape_recognition` of both programs.

## Shape sorting: `object_classification`

This program takes the shapes found that way, one after the other, and carries each to the place for its kind.

### How sorting starts

1. Open `/home/ubuntu/software/lab_tool/lab_config.yaml`. It is not used, but a missing file ends the program.
2. Offer the services. Wait for the servo program and for `/arm_kinematics/set_joint_value_target` and `/arm_kinematics/set_pose_target`.
3. Play the stored motion `init` to its end.
4. Go to the **looking pose**: ask for its matrix E with the five counts, then send 19: 500, 20: 470, 21: 220, 22: 90, 23: 500, 24: 700 in 1 s.
5. If `start` is true: for the category `shape` do as `set_shape` with `sphere`, `cuboid`, `cylinder`. For any other the original [fails](../api/maker-applications.md#the-sorting-example-fails-when-asked-to-sort-by-color), where it means `set_color` with `red`, `green`, `blue`.

After step 4 the original does not wait for the arm, so its first pictures are taken while the arm still moves. Wait 1 s in yours.

Started with `debug:=true`, the program first measures the ground. For 51 pictures nothing moves, and there is no window until then. The smallest distance of the 51st is saved as `plane_distance`, a whole number, to `config/object_classification_plane_distance.yaml`, with a beep.
Without any reading in the region it saves 1000. The original goes on with the old number until its next start, and sorts at once if `start` is true.

### Choosing an object

What is wanted is either a list of shapes or a list of colors, never both. `set_shape` stores its list and forgets the colors, and `set_color` stores its list and forgets the shapes, so the last call counts.

The program does not grip the first thing it sees; it waits until one object rests. For each picture, unless the arm is moving, it finds the objects and [steadies their names](#steady-names). If sorting is on and the resulting list holds any:

1. If no target kind is set: among the objects whose kind is wanted (or whose color is wanted) take the one with the smallest distance, and remember its **kind** as the target, also when sorting by color. Nothing more happens in this picture.
2. Otherwise take the first object of the target kind, whatever its color. If there is none, forget the target; the counter stays as it is.
3. Its movement is `|x - x0| + |y - y0|`, in meters, rounded to five decimals. (x0, y0) is the place P worked with in this step the last time; it is (0, 0) at the start and after `stop`, and step 1 does not set it. Up to 0.005 the counter goes up by one, above it goes to 0.
4. When the counter passes 5, set it to 0, forget the target, and run the grip in a thread.

So a resting object is chosen in the first picture, sets the counter to 0 in the second, and is gripped with the eighth. This holds after a grip too, because the grip shifts the remembered place along with P.
A picture whose list is empty changes neither target nor counter. `set_shape` and `set_color` do not either; `stop` clears both.

The color of an object is `red` if the first color byte is greater than both others. If not, it is `blue` if the third byte is greater than the second, whatever the first is. Otherwise it has none. If neither shapes nor colors are set, which is so after `stop` and `start`, the original raises an error for each picture with an object: it logs the error and shows no new picture. In yours, take that for "nothing is wanted". The program needs the bytes as red, green, blue; on the examined robot they come [the other way round](example-programs-depth-and-detection.md#pictures).

### The grip of the sorting example

P is changed first, by the kind and place of the object:

| Coordinate | Change, m |
|---|---|
| x | +0.01 if it is above 0.21, otherwise -0.02 (public code: +0.01) |
| y | -0.01 if it is not above 0 |
| z | -0.015 for a sphere, +0.02 for a cylinder, +0.01 for a cuboid |

Both requests of the grip then go to `/arm_kinematics/set_pose_target` with pitch 85 degrees, which is almost straight down, the range -180 to 180, the step (`resolution`) 1.0 and the duration 1.0. In the table, 23: g means servo 23 to the count g; how servos and counts are written is under [commands](example-programs-depth-and-detection.md#commands).

| Step | What | Time, s | Wait, s |
|---|---|---|---|
| 1 | beep | | 1 |
| 2 | ask for P (first answer); if there is one, servos 19 to 23 | 1.5 | 1.5 |
| 3 | ask for the point 0.05 m below (second answer); work out the count g of servo 23 | | |
| 4 | with a second answer: 23: g | 0.5 | 0.5 |
| 5 | with a second answer: 19 to 22 of it, 23: g | 1 | 1 |
| 6 | with a second answer: 24: 470, close | 0.6 | 0.6 |
| 7 | with a first answer: 19 to 22 of it, 23: g | 1 | 1 |
| 8 | 19: 500, 20: 640, 21: 150, 22: 130, 23: 500, 24: 470 | 1 | 1 |
| 9 | play `target_1` for a sphere, `target_2` for a cylinder, `target_3` for a cuboid; by color `target_1` for red, `target_3` for blue, nothing for any other. By color means that colors are set at this moment, not when the grip began | | |
| 10 | go to the looking pose; wait; look again | 1 | 2 |

The count g turns the gripper to fit the angle of a box. It is 500 for spheres, for cylinders and for the angle 0. Otherwise bring the angle a into the range above -90 up to 90 by adding or taking off 180, and `g = 500 + int(1000 (a + r) / 240)`, where r is the last number of `rpy` in the second answer, in degrees.

Three weak points of the original lie here:

- It means to close to 600 for a sphere, but compares the numbered name with `sphere`, so it always closes to 470.
- Steps 8 to 10 run even if nothing could be reached, but only where g is 500 without a calculation. For a cuboid with another angle and no second answer the list `rpy` is empty: the thread ends there with an error and [sorts nothing more](../api/maker-applications.md#the-shape-sorting-example-stops-for-good-after-a-box-that-it-cannot-reach). Take 500 in yours and go on.
- `stop` during a grip lets the program look again while the arm still moves. Yours should wait for the thread.

### What the sorting window shows

The window is called `depth`. At the left stands the depth from 0 to 350 mm in OpenCV's colors `JET`, everything outside the region in the color of 350; at the right the color picture with a frame (255, 255, 0) of thickness 1 around the region.

All marks of objects stand on the depth picture only. Each object that is found in this picture, before the names are steadied, has a white upright box of thickness 2, also while the sorting is switched off, but not during a grip.
From the picture after the choice on, the target also has its turned rectangle, red, thickness 2, and its kind without number. The left end of the text's base line lies in the middle of the upright box from left to right, and 10 pixels above its middle from top to bottom: at (x + w // 2, y + h // 2 - 10). The text is in `FONT_HERSHEY_COMPLEX`, scale 1, white of thickness 1 on black of thickness 2.

Both programs draw the turned rectangle with the angle **after** the correction of step 7, but with width and height as they were. So where step 7 added 90 it stands across the object, and for spheres and cylinders of the sorting program it stands upright. Only the drawing is wrong; in yours, draw it with the angle from `minAreaRect`.

How this is known: Hiwonder's code, `object_classification.py`.

## Volume: `object_volume_measurement`

The second program finds shapes in the same way but grips nothing: it works out their volume and shows it. It is a cut-down copy of the sorting program, down to the node name.

### How the volume example starts

1. Offer the services, and wait as the sorting program does. It waits for both services of the arm calculation, although it uses only the one for E. It opens no `lab_config.yaml` and plays no motion `init`.
2. Send the looking pose 19: 500, 20: 500, 21: 130, 22: 130, 23: 500, 24: 700 in 1 s.
3. Without a wait, send one message on `/controller/traveling` through the maker's client object: `gait` -1, `time` 1, `steps` 0, `stride` 30, `height` 15, `interrupt` true, the rest 0. It takes the higher [stance](../api/stored-motions.md#built-in-stances) SLAM_POSE. Wait 1 s.

Started with `debug:=true`, it measures the ground first; there is no window until then. On the 51st picture the reference distance m, cut to a whole number, becomes F at once. It is saved to `config/object_volume_measurement_plane_distance.yaml`, with a beep, but no launch file reads that file.
In yours, let the launch file load it; on the examined robot it holds 245. The 227 that the original loads was measured from the pose of the sorting example.

### The calculation

For each picture find the shapes and work out the volume of each. w and h are the sides of the turned rectangle in pixels, and d is the object's median distance. The sides are `W = w d / fx` and `H = h d / fy`, the height is `T = max(0, F - d)`, all in millimeters; fx and fy are the [focal lengths](example-programs-depth-and-detection.md#from-a-pixel-to-the-arm). A distance of 0 gives 0.

| Kind | Volume in cubic millimeters; divide by 1000 for cubic centimeters |
|---|---|
| cuboid | W H T |
| cylinder | pi (W / 2)^2 T |
| sphere | 4/3 pi r^3 with r = (W + H) / 4 |

### Where the volume appears

The results only appear in the window `Object Classification (ROI Mode)`. At the left stands the depth from 0 to 350 mm in `JET`, its outside of the region darkened to 0.3; at the right the color picture, not darkened. Both have a frame of thickness 2 around the region, white and (255, 255, 0).

On the depth picture each object has its turned rectangle in red, thickness 2, [drawn with the corrected angle](#what-the-sorting-window-shows). Its numbered name stands 10 pixels above the left upper corner of its upright box, white, `FONT_HERSHEY_SIMPLEX`, scale 0.7, thickness 2.
At the lower left it has one line, for example `cuboid_1, Vol: 10.72cm3, H: 30.0mm`: the first at (20, 380), the second above it at (20, 355), and so on upward by 25 pixels each, white, `FONT_HERSHEY_SIMPLEX`, scale 0.5, thickness 1. H is F - d and may be below 0.

Names and numbers are those of the picture itself: the steady names are worked out afterwards and shown nowhere. Nothing is published. The services `start`, `stop` and `set_shape` exist and change nothing you can see.

How this is known: Hiwonder's code, `object_volume_measurement.py`; the client's defaults from `controller_client.py`.

## Check your copy

These tests tell whether your copy decides like the original. They need no robot: feed the functions with made-up pictures, and write down what they return. With another edition of OpenCV the last digit can differ.

### Tests of shapes and colors

For the shapes, take a depth picture of 640 x 400 at 227 mm, F = 227, a lens with fx = fy = 500, cx 320, cy 200, and E the unit matrix. Lay on it, at 197 mm:

- a rectangle in columns 200 to 259 and rows 160 to 199;
- a disc of all pixels at most 25 from (320, 180);
- a triangle (200, 260), (240, 260), (220, 225);
- a square of 12 pixels with its upper left corner at (300, 250).

Add a dome around (400, 180): at every distance q from its middle that is less than 25 (not 25 itself) the value is 212 - 0.5 sqrt(625 - q^2), cut to a whole number. In the results P is in meters, distances are in millimeters and volumes in cubic centimeters.

| | Sorting | Volume |
|---|---|---|
| reference distance | 197 | 227 |
| `cuboid_1` | P 0.096, 0.0567, 0.0531; distance 197; angle 90 | 10.72; the same P with y 0.0467 |
| `cylinder_1` | P 0.096, 0.021, 0.0529; distance 197 | 8.85 |
| `sphere_1` | P 0.098, -0.0108, 0.053; distance 199 | 3.88; distance 203 |
| triangle, small square | not reported | not reported |
| `cylinder_1`, if the disc has a hole of zeros in columns 318 to 322 and rows 178 to 182 | distance 0, P -0.101, 0.021, 0.045; yours should skip it or give 197 | unchanged |

If you cut the middle to whole pixels too early, `cuboid_1` gets 0.0569 and 0.0533.

To see from which pixel your copy takes the color bytes, paint only the five-sided figure (200, 200), (260, 200), (260, 220), (230, 260), (200, 220) at 197 mm, and give each color pixel the bytes column, row, 0. It is a `cylinder_1`; the sorting program takes the bytes (230, 230, 0), the volume program (230, 222, 0), and P of the sorting program is 0.096, 0.0565, 0.0361.

The names of the colors: the bytes (200, 10, 10), (10, 200, 10), (10, 10, 200), (100, 100, 50), (50, 100, 100), (100, 50, 100) give red, none, blue, none, none, blue.

To see from which picture your copy takes the spread, lay only the disc at 197 mm, but with the ground, 227 mm, in columns 330 to 334 and rows 178 to 182. Both originals call it `sphere_1`, distance 197. A copy that leaves the ground out calls it a cylinder.

### Tests of resting, gripping and volume

For the waiting, set `start` to true and show the rectangle alone in every picture: the grip begins with the eighth picture. Then show five pictures with it, two of bare floor, and more with it: the grip begins with the tenth picture in all.

To see whether your copy chooses from the steadied list, show the rectangle in one picture and only the disc in all that follow. The grip of the disc begins with the eleventh picture. A copy that chooses from the picture's own list grips with the tenth.

To see whether the two lists exclude each other, call `set_shape` with `cuboid` and at once `set_color` with `red`, before the first picture, and then show the rectangle in the color bytes (10, 200, 10). Nothing is gripped.

For the turn of the gripper, work out g from a and r: 30, 0 gives 625; 90, 0 gives 875; 120, 0 gives 250; 150, 5 gives 396; -30, 0 gives 375; 95, -3 gives 134.

For the volume function alone, take F = 227, fx = fy = 500, d = 200 and the sides in pixels: cuboid 60 x 40 gives 10.368; sphere 50 x 50 gives 4.189; cylinder 50 x 50 gives 8.482. The cuboid with d = 230 gives 0.

How this is known: worked out on 2026-12-29 by running the original's calculating functions on a PC with OpenCV 4.11.0 and stand-ins for ROS; that `set_color` ends the sorting by shape follows from the code.

## What a rebuild should not copy

A copy that passes these tests still has the original's faults, unless you followed the advice above. The first one stops the sorting for good:

- A box without a solution for the arm [ends the sorting](../api/maker-applications.md#the-shape-sorting-example-stops-for-good-after-a-box-that-it-cannot-reach).
- An object with a hole at its middle misleads the sorting program.
- Sorting by color [fails](../api/maker-applications.md#the-sorting-example-fails-when-asked-to-sort-by-color), and takes blue for red.
- The sorting program uses a new ground distance [only at the next start](../api/maker-applications.md#the-shape-sorting-example-uses-its-new-calibration-only-at-the-next-start), and the volume program [mislays](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save) its own.
- The gripper closes to the same count for a sphere as for everything else.
- `start` after `stop` gives only errors until a shape or a color is set again.
- The red rectangle of a long object can stand across it.
- Both programs share the node name `/object_classification`.

## What it must copy to stay compatible

Keep the keys in the settings files and their unit, which is millimeters for shapes. Keep the names of the arguments of the launch files too, because the maker's manual prints them.

**Next:** [object detection](example-programs-object-detection.md) for the programs that name things with a trained network and for waste sorting, or [hands, faces and bodies](example-programs-hands-and-bodies.md) for the examples with people.

## Open questions

The programs can be written without further measurements. How well the original performs is open; what to measure for that stands on [example programs: depth camera](example-programs-depth-and-detection.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
