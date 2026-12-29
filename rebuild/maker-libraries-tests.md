<!--
title: "Maker's shared libraries: tests"
description: "How to check a copy of the shared Python modules without a robot -- calls with the exact results that must follow, and a table of the inputs for which a good copy differs from the original on purpose."
part: rebuild
status: draft
order: 69
group: The robot programs
-->
# Maker's shared libraries: tests

These tests tell a wrong copy of the [shared libraries](maker-libraries.md), `sdk` and `app.common`, from the original. Thirty-six files of the maker's
workspace import those modules, and a wrong unit, sign or order in one of them gives a wrong motion or color and no message. So run the tests before any
program uses your copy. You need a computer with Python, but no robot: nothing here moves anything. Remember that the original has faults,
which a good copy repairs. The tests leave those out, and [a table of its own](#where-a-good-copy-differs) lists them.

The expected values come from running the original files on a PC, with stand-ins for ROS and the drawing functions. Three were worked out
in another way or not run at all, and the last line of their section says so. Nothing was run on the robot. Read first:
[the shared libraries](maker-libraries.md), which specifies every function that is tested here.

## How a test works

Most of the functions only turn arguments into a result. Follow one of them: you call `val_map(100, 0, 320, 0, 640)`, which asks where the place 100 of a
range from 0 to 320 lies in a range from 0 to 640, and compare the answer with 200.0.

The rest depend on something else, which you must put in place first. The controller and the picture rate read the time, so your test sets the clock. The
color picker needs pictures, so your test makes small ones in a single color. The heartbeat needs a running ROS node, so it is the only test that needs ROS 2 at work.

The matrix lines also need transforms3d, and the color lines OpenCV, in the [versions of the container](maker-libraries.md#what-you-need).

## Results of `sdk.common`

Start with the plain functions, which need no preparation. Call each with the arguments on the left. A result in another order, unit or sign than the one on
the right is a fault.

| Call | Expected |
|---|---|
| `val_map(100, 0, 320, 0, 640)` | 200.0 |
| `val_map(3, 0, 360, 360, 0)` | 357.0 |
| `set_range(5, -1, 1)`, `set_range(0, 2, 1)` | 1, 1 |
| `set_range(2, 0, 2.0)`, `set_range(0.0, 0, 5)`, `set_range(float('nan'), 2, 3)` | 2.0 (a float), 0 (a whole number), 2 |
| `point_remapped((10, 10), (320, 240), (640, 360), int)` | (20, 15) |
| `vector_2d_angle` from (1, 0) to (0, 1); from (0, 1) to (1, 0); from (1, 0) to (-1, 0) | 90.0; -90.0; 180.0 |
| `rpy2qua(0.1, 0.2, 0.3)` | x 0.034271, y 0.106021, z 0.143572, w 0.983347 |
| `qua2rpy` of that result | 0.1, 0.2, 0.3 |
| `xyz_euler_to_mat((1, 2, 3), (10, 20, 30))` | first row 0.813798, -0.440970, 0.378522, 1; second 0.469846, 0.882564, 0.018028, 2; third -0.342020, 0.163176, 0.925417, 3 |
| `mat_to_xyz_euler` of that matrix; the same with `degrees=False` | (1, 2, 3) and (10, 20, 30); (1, 2, 3) and (0.174533, 0.349066, 0.523599) |
| `xyz_quat_to_mat((1, 2, 3), (0.983347, 0.034271, 0.106021, 0.143572))` | first row 0.93629, -0.27510, 0.21835, 1: w stands first |
| `get_area_max_contour` of one square of side 5 | (None, 25.0) |
| the same of a box 10 x 5 | (None, 50.0): the threshold must be exceeded |
| the same of squares of side 5, 8 and 10 | the third, 100.0 |
| `colors(21)`, `colors(1, True)` | (255, 157, 151), (151, 157, 255) |
| `mp_face_location` with a box of xmin -0.1, ymin 0.9, width and height 0.3, in a picture 640 x 480 | (0, 432.0, 192.0, 480) |
| `mp_face_location` of a result whose `detections` is `None` | two empty lists |
| `show_faces` with both pictures 640 x 480, one box (10, 20, 30, 40) and its points [(5, 6)] | rectangle (10, 20) to (30, 40) in 0, 255, 0, thickness 2; circle at (5, 6), radius 2, in 0, 0, 255, thickness 2 |
| `plot_one_box([10.7, 40.2, 100, 200], img, (0, 255, 0), 'x')` on 640 x 480, if OpenCV gives the text 50 x 10 | rectangle (10, 40) to (100, 200), thickness 2; filled (10, 40) to (60, 27); text at (10, 38), scale 0.667, thickness 1 |

The settings files have a test of their own, because other programs read them. `save_yaml_data({'b': [1, 2.5], 'a': {'x': True, 'n': None}}, path)` must write exactly this:

```yaml
a:
  n: null
  x: true
b:
- 1
- 2.5
```

How this is known: the original file was run on a PC on 2026-12-29. The matrix was worked out from the formula under
[rotations and matrices](maker-libraries.md#rotations-and-matrices).

## Controller and picture rate

The next two classes measure the time between calls, so replace the clock by one that you set. Make `PID(1.2, 1.0, 0.001)` at 100.0 s, set `SetPoint` to 10, and call `update`
at these times:

| Time | `update` with | `PTerm` | `ITerm` | `DTerm` | `output` |
|---|---|---|---|---|---|
| 100.5 | 4 | 7.2 | 3.0 | 12.0 | 10.212 |
| 101.0 | 8 | 2.4 | 4.0 | -8.0 | 6.392 |
| 101.0 | 9 | 1.2 | 4.0 | 0.0 | 5.2 |
| 111.0 | 0 | 12.0 | 20.0 (cut) | 0.9 | 32.0009 |

The third row calls twice at the same time, so the change must count as 0. The fourth reaches the limit of the sum.

The rate counter, updated at 1000.0, 1000.1, 1000.15 and 1000.25 s, gives 0.0, 10.0, 11.0 and 10.9.

How this is known: the original files were run on a PC on 2026-12-29 with a clock that was set by hand.

## Color picker

The picker needs pictures instead of a clock. Take pictures of 4 x 4 pixels in one color, a point of (0.5, 0.5) and `repeat` 3. Let picture number i, from 0 on, have
the color (10 i, 100, 200 - i). This must follow:

- The first two calls give `None`.
- The next four give the averages (10, 100, 199), (15, 100, 198), (25, 100, 197) and (35, 100, 196).
- The circles stand at (2, 2) with radius 1, 2, 3, 4, 4, 4.

Then test the change into the color space CIELAB, each value within 1. A picture of pure red gives l, a, b of 136, 208, 195, pure green 224, 42, 211, and pure blue 82, 207, 20.

How this is known: the original file was run on a PC on 2026-12-29. The three pure colors were worked out from OpenCV's published formula.

## Light and buttons

The two modules for the pins can be tested without a pin. Put a stand-in for `Jetson.GPIO` in place that notes each call and reports that no numbering is set. This must follow:

| Step | Calls that the stand-in notes |
|---|---|
| import `led` | numbering BCM, warnings off, pin 24 as output, in this order |
| `led.on()`, `led.off()`, `led.set(1)` | pin 24 to 0, to 1, to 1 |
| import `button` | numbering BCM, warnings off, pins 25 and 4 as inputs |
| `button.get_button_status('key1')`, then `'key3'` | pin 25 is read; nothing is read, and the result is `None` |

If the stand-in reports the numbering BOARD, the first call must be missing in both imports. If you gave the light a [first level](maker-libraries.md#light-and-buttons-of-the-computer-sdkled-and-sdkbutton), it appears with pin 24.

How this is known: the original files were run on a PC on 2026-12-29 with such a stand-in.

## Heartbeat

The last test needs ROS 2. Make a node that spins, that is, one that waits for requests, and a `Heart` with a timeout of 5 and a callback that prints. Then:

1. Send one true. The callback must come once, 5 to 6 s later.
2. Send a true and then a false. The callback must not come.
3. Look at the replies. Every one must be `success: true`, `message: start`.

Without ROS you can call the two functions yourself that your class hands to the node. Set the clock to 1001 s, send a true, and call the timer's function at 1005, 1006, 1007 and 1008 s. The callback must come at 1007 s and only there, because at 1006 s the
deadline is reached but not yet passed.

How this is known: the original file was run on a PC on 2026-12-29 with a stand-in for the node and a clock set by hand. With a running node nothing was tried.

## Where a good copy differs

The tests above hold for the original and for a good copy alike. For some other inputs a good copy answers differently on purpose, because the pages advise a repair. This table collects these inputs for the libraries that
are written on [the shared libraries](maker-libraries.md), [picture helpers](maker-libraries-picture-helpers.md) and [voice helpers](maker-libraries-voice-helpers.md). The rule for all of them is the same: make every repair, because no
program of the maker depends on the fault. Any other difference between your copy and the original is an error of the copy.

| Input | The original | A good copy |
|---|---|---|
| `common.loginfo('x')` | raises TypeError | writes the line |
| `common.plot_one_box(box, img)` without a color | raises NameError | draws in a random color |
| `common.bgr8_to_jpeg(img, 30)` | quality 95 | quality 30 |
| `common.show_faces` from a picture 640 x 480 to one 640 x 360, box (10, 20, 30, 40) | draws (7, 20) to (22, 40) | draws (10, 15) to (30, 30) |
| `common.warp_affine` with a picture 640 x 480 | turns about (240, 320) | turns about (320, 240) |
| `common.qua2rpy` when rounding leaves a sine above 1 | raises ValueError | gives the pitch at the limit |
| `ColorPicker` with a point of x -0.1 | takes the color from the right side and draws no circle; at -3 it raises IndexError | takes it from the left edge and draws there |
| `Heart` when the clock is set forward | calls back too early | calls back on time |
| `save_yaml_data` when writing fails | leaves an empty or half file | leaves the old file |
| `import led` | lights the light (inferred) | leaves it dark |
| `texcoords` of `OBJ` | one-time iterators | lists |
| `OBJ(file, True)` with a point of four or five numbers; of seven | raises IndexError; drops the seventh | keeps all numbers after the third |
| `visualize` with a key point outside 0..1; with `keypoints` that is `None` | raises an error of OpenCV; raises TypeError | leaves the point out; draws no point |
| `draw_hand_landmarks_on_image` | exchanges the word in the result object too | leaves the result object as it was |
| `ObjectTracker`: a click without a movement | hands over a box of size 0 | no box |
| `ObjectTracker`: a box drawn between two calls of `track` | stays red and is never followed | is followed |
| `CircleMic.wakeup` with a damaged report | raises an error | gives `False` |
| `CircleMic.switch_mic` when the reply holds a character outside ASCII | returns it as `\xe4` and the like | returns the character |
| `CircleMic.send` without a unit | never returns | raises `TimeoutError` |
| `WonderEchoPro.wakeup` when a read began inside a packet | loses one or more packets | finds the next beginning |
| `voice_play.play` when the user interrupts | goes on | ends |
| `from speech import awake` | loads the compiled `speech.speech` too | loads pySerial only |

The libraries on other pages have their own lists, because there a repair can change what the robot is sent:

- [the board driver library](board-driver-library.md#what-to-copy-and-what-to-repair),
- [the stored motion player](stored-motion-files.md#what-a-rebuild-should-not-copy) and [the classes of the servo program](servo-program.md#what-a-rebuild-should-not-copy),
- [the walking classes](walking-program.md#which-corrections-change-the-messages), with a table for all four of their pages,
- [the arm calculation](manipulator-kinematics-program.md#what-a-rebuild-should-not-copy), whose two corrections belong behind a switch,
- [the speech package](speech-package.md#what-a-rebuild-should-not-copy).

How this is known: the original files and a copy made from these pages were given the same inputs on a PC on 2026-12-29. The rows on the clock, on failed writing, on the light, on `WonderEchoPro` and on the interrupt follow from the code.

**Next:** [what it must copy to stay compatible](maker-libraries.md#what-it-must-copy-to-stay-compatible), for the oddities to keep, then the
[phone app and PC program](phone-app-and-pc-program.md), with which the pages on the app's modes begin.

## Open questions

Nothing is open about the expected values. The time of the heartbeat still has to be measured with a running node; it is asked for on
[the shared libraries](maker-libraries.md#open-questions).

## References

<!-- BEGIN GENERATED references -->
_Nothing cited yet._

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
