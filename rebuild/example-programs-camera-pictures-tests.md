<!--
title: "Example programs: camera pictures, tests"
description: "How to check a copy of the nine camera examples -- colored shapes, lines, printed tags, and the velocities and servo counts that must follow from them."
part: rebuild
status: draft
order: 81
group: Examples, voice and large models
-->
# Example programs: camera pictures, tests

These tests tell a wrong copy of the camera examples from the original. The color finder and the tag finder turn a camera picture into numbers, and the other programs turn those numbers into a velocity or an arm movement. So a small mistake in a finder becomes a wrong movement in every program behind it. Each test gives a picture or a message and the result that must follow. None of them needs a robot that stands; what to remember is that the followers send real velocities, so test them against a listener that only records.

The results were worked out on a PC, partly with the maker's own code, and nothing was compared with the robot. Read first: [camera pictures](example-programs-camera-pictures.md), which holds the rules that are tested here and explains the names.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## How to run the tests

Feed a finder with a picture that you publish on `/depth_cam/rgb/image_raw`, and a follower with messages that you publish in place of the finder. Then compare what your program publishes with the tables. Begin with the two finders, because the followers rest on them.

## Colored shapes

The first tests show whether the color finder finds the right area. Use a picture of 640 x 400 pixels, the size of the robot's camera, all 128 gray, with one filled shape. Choose red, green and blue of the kind `circle`, and use the limits of the examined robot. The two lists of limits differ in one row, pure blue:

| Shape | List `Stereo` | List `Mono` |
|---|---|---|
| circle at (400, 150), radius 40, pure red | red, x 400, y 150, radius 40, angle 0, width 640, height 400 | the same |
| the same in pure green | green, the same place and radius | the same |
| the same in pure blue | blue, the same place and radius | nothing |
| the same in black or white | nothing | nothing |
| the red one, and a green one at (150, 300) with radius 60 | one entry: green, x 150, y 300, radius 60 | the same |
| a red circle of radius 10 | radius 10, which the other programs ignore | the same |
| red box from (100, 100) to (200, 160), kind `rect` | x 150, y 130, radius 0, angle 90 | the same |

A circle holds all pixels whose distance from the middle is at most the radius; a filled `cv2.circle` gives the same numbers. With OpenCV the radii come out exactly as given. Before the cut they are about 40.3 for red and 40.9 for green and blue. So a stand-in for OpenCV can easily report one more for green and blue; that is the fault of the stand-in.

## Lines, turned boxes and odd calls

The next cases use the list `Stereo` and pure red, and show whether your copy treats the kinds as the original does. For the kind `line` first call `/color_detect/set_line_roi` with `roi_up` rows 330 to 360, `roi_center` 390 to 400 and `roi_down` 300 to 320, all columns 0 to 640, with the weights 0.1, 0.2 and 0.7. The x values hold for a call through ROS. If you test the function alone with Python's 64-bit numbers, you get 320, 640 and 320 in place of 319, 639 and 319, because [the message shortens the weights](example-programs-camera-pictures.md#the-kind-line).

| Picture and call | Expected |
|---|---|
| no color named yet | a message with an empty list for every picture |
| red box of 120 x 50 turned by 30 degrees about (300, 200), kind `rect` | x 299, y 199, angle 29; one more in each is no fault |
| red bar in columns 300 to 340 over the full height, `red` as `line` | x 319, y 350, radius 0, angle 0 |
| the same bar, the weights 0.25, 0.25 and 0.5 | x 320, y 350 |
| the same bar, `red` twice as `line` | x 639, because both entries add to the sum |
| the same bar, `red` and then `green` as `line` | x 319, y 350, but the color is `green` |
| the same bar, `red` as `line` and then as `rect` | one entry, the rect: x 320, y 199, radius 0, angle 90 |
| slanted red bar with the corners (150, 0), (190, 0), (490, 399), (450, 399), the weights 0.25, 0.25 and 0.5, `red` as `line` | x 424, y 350. A copy that gives 425 takes the middle of the box before its corners are [cut to whole numbers](example-programs-camera-pictures.md#the-kind-line) |
| the same bar, a strip in rows 450 to 480 | your copy goes on; the original's picture thread ends here |

## Printed tags

The tag finder has its own tests. Take a picture of 640 x 480 with a tag number 1 that faces the camera with its center at (320, 240), and the built-in lens values. The place must stay the same while the distance d falls with the size:

| Width of the tag in the picture | x, y | w | d |
|---|---|---|---|
| 40 pixels | 305, 279 | about 40 | 30 |
| 60 | 305, 279 | about 60 | 20 |
| 82 | 305, 279 | about 82 | 15 |
| 100 | 305, 279 | about 100 | 12 |

Then show two tags at once, each 61 pixels wide: number 1 at (200, 240) and number 2 at (440, 240). A right copy gives 185, 279 and 425, 279, both with d 20. The original gives x 432 for the second.

## Models on a tag

`ar` uses the same corners, so it needs only two checks: that a body stands out of the tag toward the camera, and that each model is turned the right way. For the first take a picture of 640 x 480 with one tag of 100 pixels, its center at (320, 240) and the built-in lens values, and start with `model:=rectangle`. The upright edges then join these points, all cut to whole numbers:

| Corner of the tag | Foot of the edge | Its top |
|---|---|---|
| lower left | 269, 289 | 264, 299 |
| upper left | 269, 190 | 264, 180 |
| upper right | 370, 190 | 384, 180 |
| lower right | 370, 289 | 384, 299 |

If the tops lie inside the square of the feet, the box goes into the tag. The second check needs the [model files](example-programs-camera-pictures.md#the-model-files). It gives the first corner of the face that is drawn first, which is the last face in the file, after all steps and in half edges:

| Model | x, y, z | Color of this face |
|---|---|---|
| `bicycle` | 0.209, 0.217, 1.212 | 0, 137, 237 |
| `fox` | 2.665, 0.062, 2.202 | 255, 250, 242 |
| `chair` | -1.063, 0.803, 0.009 | 232, 216, 191 |
| `cow` | 2.286, 0.376, 3.038 | 0, 255, 255 |
| `wolf` | 3.142, 0.075, 2.509 | 255, 255, 0 |

A fox at x -2.665 is turned the wrong way round.

## From a place to a movement

Last come the rules that turn a place into a movement. Publish the input in place of the finder and read what the program sends. `kcf` has no finder, so test its rule by itself:

| Program and input | Expected |
|---|---|
| `apriltag_track`, d 20, x 320 | `linear.x` 0.03, `angular.z` 0 |
| the same, d 17 | 0.012 |
| d 16; d 12; d 5 | 0; -0.018; -0.03 |
| d 15, x 420; x 100 | `angular.z` about -0.1; 0.2 |
| no tag, or another number | a message with zeros |
| `kcf`, picture 640 wide, middle of the box at 220; at 320; at 640 | `angular.z` 0.15; 0; -0.3 |
| `kcf` with a stand-in for the tracker that answers true and the score 0.45 | in a rebuild one `Traveling` with `gait` -2 and then no velocity, because [0.45 is the score of an empty picture](example-programs-camera-pictures.md#turning-after-a-chosen-object-kcf); the original turns |
| `color_recognition`, 31 pictures while the first area is `red` with radius 40 | one beep, then servo 22 to 200, 100, 150, 0.5 s apart; nothing before the 31st picture |
| the same with radius 10, or with the color `black` | nothing |
| `color_recognition`, first area `red` for 20 pictures, none for 15, `green` for 9, `black` for 5, `blue` for 5 | the movement for `blue`, begun at picture 51, the 31st that counts |
| `apriltag_track` and `kcf`, Ctrl+C while they send velocities, with real ROS | in a rebuild the last message is the stop on `/controller/traveling`; the original of `apriltag_track` sends none |
| `color_track`, area at (420, 200) with `width` 640 and `height` 400, servo 19 at 500 | servo 19 at 496, 493, 490, 487 after rounds 1 to 4, height unchanged. Y itself is 497 less some thousandths, and is cut |
| the same, area at (320, 0), once the first round is over | height 0.0040 m more for each round, up to 0.37 |
| `color_track`, first message to the servos, in 1.5 s | servo 24 500, 23 500, 22 329, 21 91, 20 704, 19 500 |
| `color_track`, servos 20, 21, 22 at the heights 0.32; 0.34; 0.355 m | 660, 178, 285; 604, 291, 229; 500, 500, 125 |
| the same at 0.37 m | 436, 623, 94 or 559, 376, 217. Both hold the gripper in the same place, with the elbow to one side or the other; the calculation takes the one nearer to the last pose, and that depends on the way there |

How this is known: worked out on a PC on 2026-12-29 from the rules of [camera pictures](example-programs-camera-pictures.md) with OpenCV 4.11.0; the arm's counts with a program written from the page on the [arm calculation](manipulator-kinematics-program.md). On the same day the picture and control parts of the maker's `color_detect`, `apriltag_recognition`, `apriltag_track`, `kcf`, `color_track` and `ar` were run on the PC with these inputs, with stand-ins for ROS, for the tag detector, for the tracker and for the arm calculation, and gave the values of the tables. For the lines the weights were given as 32-bit floats, as ROS delivers them. The counter and the movements of `color_recognition` were run in the same way. The rows on Ctrl+C, and that on the score of `kcf`, were read from the code and not run. A rebuild written from the spec was then compared with the maker's code, on 300 random pictures each for the kinds `rect` and `circle` and for the tags, and on one picture for each model. The results were the same. Nothing was compared with the robot.

**Next:** [what a rebuild should not copy](example-programs-camera-pictures.md#what-a-rebuild-should-not-copy), because the repairs matter as much as the numbers.

## Open questions

No result here needs the robot. What only the running robot can show is listed on [camera pictures](example-programs-camera-pictures.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
