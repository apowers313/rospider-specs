<!--
title: Maker's shared libraries
description: "How to write the small Python modules that many of the robot's programs import -- every module and where it is described, and the shared helpers sdk and app.common function by function."
part: rebuild
status: draft
order: 68
group: The robot programs
-->
# Maker's shared libraries

The shared libraries give the robot's programs their common tools: they learn a color, turn an error into a command, keep it within
limits, and notice when a client falls silent. They are ordinary Python modules, `sdk` and `app.common`, which you write yourself on top of
ready-made OpenCV and NumPy. They stand between the sensor messages that a program receives and the commands that it sends. Thirty-six
files of the maker's workspace import them, so your copy needs the same names, the same order of arguments and the same units. What you must remember
is that several functions do something other than their names say, and that some programs rely on it.

This page rests on the maker's code, read completely, and on [tests](maker-libraries-tests.md) of the original files on a PC, with stand-ins for ROS and
OpenCV. Nothing was run on the robot. The description of these two libraries is complete, but how they behave on the running robot is not known. Read first: [ROS 2 basics](../api/ros2-basics.md#how-a-reading-reaches-your-program), if nodes and topics are new to you.

The drawing follows one camera picture through a program that uses four of the helpers. Three of them work on what the camera sees; `Heart` stands
apart and watches the client.

```mermaid
flowchart TB
  CAM["camera picture"] --> CP["app.common.ColorPicker<br/>learns the color"]
  CAM --> PR["line following program<br/>finds that color"]
  CP -->|"average color"| PR
  PR -->|"angle to the line"| PID["sdk.pid.PID<br/>turns the error into an answer"]
  PID -->|"answer"| SR["sdk.common.set_range<br/>cuts it to the limits"]
  SR -->|"turning rate"| W["walking program<br/>/controller"]
  C["phone app or<br/>other client"] -->|"signs of life"| H["app.common.Heart<br/>counts the silence"]
  H -->|"silent too long:<br/>leave the mode"| PR
```

## How it works

Follow one color from the camera to the legs. In the line following mode a client, such as the phone app, names a place in the picture where the
line is. The program makes a `ColorPicker` for that place and hands it each new picture. The picker averages the color over
several pictures and then returns it.

From the next picture on, the program looks for that color. It works out an angle, which says how far the line lies to the side. The angle goes into a `PID` object, a *controller*: it compares a measured value with
a wanted one and answers with a correction. The program makes a turning rate from the answer, and `set_range` cuts the rate to the limits that the program allows. The program then sends it to the walking program (`/controller`) as part of a velocity.

Meanwhile a `Heart` object watches the client. Once the client has given a first sign of life, `Heart` waits for the next. If none comes in time, it ends the mode.

Three things follow for your copy:

- **The helpers work in the thread of their caller.** They hold no threads of their own and publish nothing. So a slow helper holds up the program that called it.
- **An error in a helper is an error in the program.** Where the program does not catch it, [the program ends](app-programs-line-and-object.md#errors-while-a-picture-is-worked-on), and it sends no stop. So copy also which calls raise an error and which do not.
- **Units and signs pass through unchecked.** Hardly any helper tests its arguments, so degrees for radians, or red for blue, give a wrong motion or color and no message.

How this is known: Hiwonder's code, `line_following.py` for the example. No mode was run on the robot.

## What you need

Before you write anything, set up the same versions as in the container of the examined robot, the Docker container that holds ROS 2. The last column
says which module fails without the part.

| What | Version | Used by |
|---|---|---|
| Python | 3.10 | all |
| OpenCV (`cv2`) | loads as 4.12.0 | `sdk.common`, `sdk.fps`, `app.common` |
| NumPy | 1.24.4 | `sdk.common` |
| transforms3d | 0.4.1 | the matrix functions of `sdk.common` |
| PyYAML | 5.4.1 | the settings-file functions of `sdk.common` |
| `rclpy`, `geometry_msgs`, `std_srvs` | those of ROS 2 Humble | `sdk.common`, `app.common` |
| Jetson.GPIO | not in the container; on the computer itself, 2.0.17 | `sdk.led`, `sdk.button` |

Stay with a NumPy 1 version. NumPy 2 marks the function `row_stack` and the cross product of two-number vectors as outdated, and the original uses both (inferred).

How this is known: measured on 2026-12-29 (`evidence/2026-12-29-computer-and-container/container-python.txt` and `packages-other.txt`); the uses are Hiwonder's code. The remark on NumPy 2 comes from general knowledge of that library.

## Every importable module

With the versions in place, the next question is which modules to write. A program finds a module only by its name, so a rebuilt workspace must offer all
names of this table. Only the first two rows are specified here; the right column names the page for each of the others.

| Module | Holds | Specified on |
|---|---|---|
| `sdk.common`, `sdk.pid`, `sdk.fps`, `sdk.led`, `sdk.button` | shared helpers | this page |
| `app.common` | `ColorPicker`, `Heart` | this page |
| `app.model.utils`, `app.model.palm_detection`, `app.model.hand_landmark` | hand finder, unused | [picture helpers](maker-libraries-picture-helpers.md) |
| `example.rgbd_example.include.position_change_detect`, `example.mediapipe_example.include.mediapipe_visual`, `example.opencv_example.include.obj_loader` | helpers of single examples | [picture helpers](maker-libraries-picture-helpers.md) |
| `large_models_examples.track_anything`, `large_models_examples.tracker` | object followers | [picture helpers](maker-libraries-picture-helpers.md) |
| `speech.awake`, `xf_mic_asr_offline.voice_play`, `large_models.config` | wake word, spoken answers, settings of the voice programs | [voice helpers](maker-libraries-voice-helpers.md) |
| `speech.speech` | compiled access to speech and language models | [speech package](speech-package.md) |
| `ros_robot_controller.ros_robot_controller_sdk` | `Board`, `checksum_crc8` | [board driver library](board-driver-library.md); the checksum and the gamepad's bits on [serial protocol](../api/control-board-serial-protocol.md) and [reports](../api/control-board-reports.md) |
| `servo_controller.servo_controller`, `.joint_position_controller`, `.joint_trajectory_action_controller` | the three classes inside the servo program | [servo program](servo-program.md#package-and-files) |
| `servo_controller.bus_servo_control` | publishes servo positions | [servo program](servo-program.md#a-helper-for-other-programs) |
| `servo_controller.action_group_controller` | plays stored motions | [stored motion files](stored-motion-files.md#the-player) |
| `kinematics.kinematics` (compiled), `.kinematics_calculate`, `.config`, `.x_joint_control` | leg calculation | [leg geometry](walking-program-leg-geometry.md), and [gaits](walking-program-gaits.md) for four of the compiled functions |
| `controller.controller_client`, `.step_controller`, `.pose_transformer` | commands to the walking program, its working class, changes of posture | [commands](walking-program-commands.md), and [walking program](walking-program.md) for the working loop |
| `controller.move` | the two generators of foot paths | [gaits](walking-program-gaits.md) |
| `controller.build_in_pose` | the stances | [leg geometry](walking-program-leg-geometry.md#the-built-in-stances) |
| `arm_kinematics.forward_kinematics` and `.inverse_kinematics` (both compiled), `.transform`, `.kinematics_control` | arm calculation | [arm kinematics program](manipulator-kinematics-program.md) |

Three things look like further modules and are not:

- `kinematics/pose_transformer.py` is an unused copy of the file of the same name in `controller`, equal byte for byte.
- The desktop programs carry copies of the board and servo modules in their own folders. Those are part of the [desktop tools](desktop-tools.md).
- The other Python files of the workspace are programs. Each holds one ROS node, a running program with a name, and is started, not imported.

### Who uses the helpers of this page

If you rebuild only some of the programs, this table says which helpers you can leave for later.

| Module | Phone app modes | Examples | Language model examples | Other programs |
|---|---|---|---|---|
| `sdk.common` | yes | yes | yes | gamepad program, `voice_control_move` |
| `sdk.pid` | yes | yes | yes | `voice_control_move` |
| `sdk.fps` | no | yes | yes | none |
| `app.common` | `Heart` and `ColorPicker` | imported by three, but not used | `ColorPicker` | none |
| `sdk.led`, `sdk.button` | no | no | no | none |

So `sdk.common` comes first, and `sdk.led` and `sdk.button` can wait, because no ROS program needs them.

### Where the files lie

A module's file lies where its name says, below the folder of its *package*, the unit in which ROS 2 builds and installs programs. So `sdk.common` is
`sdk/sdk/common.py`, and `example.rgbd_example.include.position_change_detect` is `example/example/rgbd_example/include/position_change_detect.py`.
The folders of the packages are on [the maker's ROS 2 workspace](../software/ros2-workspace.md). Two packages do not fit the pattern at first sight:

- `large_models` stands in a folder of the same name, so its settings are `large_models/large_models/large_models/config.py`.
- `speech` lies [outside the workspace](maker-libraries-voice-helpers.md#what-you-need).

Give every folder of your packages an empty `__init__.py`, the file that marks a Python package, and let `setup.py` look for all packages. The original has one only in the top folder of each Python package. The folders below it, `app/model`,
`rgbd_example/include` and their like, have none. Python finds them all the same, as long as the workspace is built with [links to the source folder](ros-setup.md). A plain build would leave them out, because the maker's `setup.py` files install only
folders with an `__init__.py`, or the top folder alone (inferred).

### Make the package `sdk`

Make `sdk` a ROS 2 package of the build type `ament_python`, the type for pure Python. Its name is `sdk`, its version 0.0.0, and it holds one Python package `sdk`
with an empty `__init__.py`. It installs only its marker file, the empty `resource/sdk`, and its manifest `package.xml`, and it defines no program. Its `setup.cfg` names `lib/sdk` as the folder for programs, as in every package of this type. A folder `test` holds only the three style checks that ROS 2 puts into a new package; you can leave it out.
Description and license are left unfilled in the original, and nothing reads them, so write your own. The original's manifest names none of the libraries above as needed; yours should, so that a missing one is noticed when you install.

The module `app.common` needs no package of its own. It is the file `common.py` in the package `app`, which is specified on [package and launch files](app-programs-launch-files.md).

How this is known: every import line of the 298 Python files of the examined robot's workspace was listed and followed, and the places of the files are those on the robot. The package is Hiwonder's code, `setup.py` and `package.xml` of `sdk`.

## Shared helpers: `sdk.common`

The first module to write is the one that most programs import. It is a loose collection of functions, sorted here by what a program wants to do. Importing it needs OpenCV, NumPy,
PyYAML, transforms3d and the ROS message types, even for the simplest function, but no ROS program must run. Points are in pixels, x to the right and y down, unless a row says otherwise.

### Numbers

Programs use the first two to change a value from one range to another and to keep a command within limits. Neither checks its arguments.

| Call | Result |
|---|---|
| `val_map(x, in_min, in_max, out_min, out_max)` | `(x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min`, always a float. It does not cut to the range: 15 from 0..10 to 0..100 gives 150. Ranges may run backward. `in_min` equal to `in_max` raises ZeroDivisionError |
| `set_range(x, x_min, x_max)` | x cut to the range, compared first with `x_min`, then with `x_max`. The type of the value that wins is kept, and a limit wins a tie: `set_range(2, 0, 2.0)` gives 2.0. With `x_min` above `x_max` the result is `x_max`; not-a-number gives `x_min` |
| `empty_func(img=None)` | its argument, unchanged; a filler where a program wants a function that does nothing |

So a mapped value that starts outside its range stays outside. Where that matters, cut it with `set_range`.

### Points, boxes and angles

Programs that look for objects or hands use these to go from pixels to distances and angles.

| Call | Result |
|---|---|
| `distance(point_1, point_2)` | the straight distance between two (x, y), a float |
| `box_center(box)` | `((x1 + x2) / 2, (y1 + y2) / 2)` for `(x1, y1, x2, y2)`, not rounded |
| `point_remapped(point, now, new, data_type=float)` | `(x * new_w / now_w, y * new_h / now_h)`, each passed through `data_type`; `now` and `new` are (width, height). With `int` the fraction is cut off |
| `vector_2d_angle(v1, v2)` | the angle from `v1` to `v2` in degrees, see below |

For vectors (a, b) and (c, d) with lengths m and n, the angle is `atan2((a*d - b*c) / (m*n), (a*c + b*d) / (m*n))`, turned into
degrees. It lies from -180 to 180. It is positive when the turn goes from the x axis toward the y axis, which in a picture
is clockwise. The hand and body programs compare the result, often its absolute value, with fixed limits, so sign and unit matter.

The arguments must be NumPy arrays, because the function calls their method `dot`. A vector of length 0 gives not-a-number (`nan`) and a NumPy warning, no error.

### Settings files

The color ranges and the taught distances of the examples pass through the next two functions. Both programs and
desktop tools read what they write, so the form of the file matters.

- `get_yaml_data(yaml_file)` opens the path as UTF-8 text and returns what PyYAML's `FullLoader` makes of it: dictionaries, lists,
  numbers, texts, true or false. An empty file gives `None`. A missing file or a syntax error raises to the caller.
- `save_yaml_data(data, yaml_file)` opens the path for writing as UTF-8, which empties it at once. Then it writes with `yaml.dump` and
  its defaults: one entry per line, keys in alphabetical order, list entries with `- ` at the indent of
  their key, `null` for `None`, and characters outside ASCII as escapes. It returns nothing.

This has three consequences. A failure or a power cut during writing leaves an empty or half file, because no second copy is written
first; [the repair](#repairs-for-your-copy) is below. Comments in a settings file are lost when a program saves it. And NumPy numbers must be turned into Python numbers
before saving, because otherwise the file holds marks that only Python understands (inferred).

### Colors and drawing

The next group is for drawing into pictures. `range_rgb` is a dictionary that programs index by color name. In spite of its name each entry is in OpenCV's order: blue, green, red.

| Name | Blue, green, red |
|---|---|
| `red` | 0, 50, 255 |
| `blue` | 255, 50, 0 |
| `green` | 50, 255, 0 |
| `black` | 0, 0, 0 |
| `white` | 255, 255, 255 |

`colors` is a ready object of the class `Colors`, which gives each class number of an object finder its own color. `colors(i, bgr=False)` returns entry `int(i)` modulo 20 of a fixed palette as
(red, green, blue), or as (blue, green, red) with `bgr=True`. The class also offers `palette` (the list), `n` (20) and the static
method `hex2rgb('#RRGGBB')`. No program imports this object: the [object detection demonstration](example-programs-object-detection.md) colors its boxes with a copy of its own.
The palette is that of the Ultralytics project. In hexadecimal red-green-blue it is:

| Numbers | Colors |
|---|---|
| 0 to 4 | FF3838, FF9D97, FF701F, FFB21D, CFD231 |
| 5 to 9 | 48F90A, 92CC17, 3DDB86, 1A9334, 00D4BB |
| 10 to 14 | 2C99A8, 00C2FF, 344593, 6473FF, 0018EC |
| 15 to 19 | 8438FF, 520085, CB38FF, FF95C8, FF37C7 |

`plot_one_box(x, img, color=None, label=None, line_thickness=None)` draws a box and an optional label into the picture itself and
returns nothing. With H rows and W columns it does this:

1. The line thickness t is `line_thickness`, or, if that is missing or 0, `round(0.002 * (H + W) / 2) + 1`. That is 2 for 640 x 480.
2. If no color is given, the function fails with NameError; see [what not to copy](#what-a-rebuild-should-not-copy).
3. It draws a rectangle from (x1, y1) to (x2, y2), each cut to a whole number, with thickness t and smoothed lines (`LINE_AA`).
4. With a label, the letter thickness f is t - 1 but at least 1. The text size is asked of OpenCV for font 0
   (`FONT_HERSHEY_SIMPLEX`), scale t / 3, thickness f. Call it w x h.
5. It fills a rectangle from (x1, y1) to (x1 + w, y1 - h - 3) in the same color.
6. It writes the label at (x1, y1 - 2) in the color 225, 255, 255, with the font, scale and thickness of step 4. Steps 5 and 6 draw with smoothed lines too.

### Faces from MediaPipe

The example that follows a face finds it with MediaPipe, Google's library for faces, hands and bodies. This pair turns the result into pixels and draws it.

- `mp_face_location(results, img)` takes the result of MediaPipe's face detection (the older `solutions` interface) and the
  picture. For each entry of `results.detections` it reads the box in `location_data.relative_bounding_box`, with `xmin`, `ymin`, `width`, `height`, and the points in
  `location_data.relative_keypoints`, each with `x` and `y`. All are parts of the picture. With H rows and W columns the corners in pixels are `x1 = max(xmin * W, 0)`, `y1 = max(ymin * H, 0)`, `x2 = min(x1 + width * W, W)`,
  `y2 = min(y1 + height * H, H)`. It returns `(boxes, keypoints)`: a list of (x1, y1, x2, y2), and a list with one list of (x, y) in
  pixels per face. All are floats, except a corner that was cut: it is the whole number 0, W or H. Without a face both lists are empty.
- `show_faces(detect_img, result_img, boxes, landmarks, bbox_color=(0, 255, 0), ll_color=(0, 0, 255))` moves every box and point
  from the size of the first picture to that of the second, cuts to whole numbers, and draws into the second. A box is a
  rectangle of thickness 2 in `bbox_color`, a point a circle of radius 2 and thickness 2 in `ll_color`, both in OpenCV's default kind of line. It returns the second picture.

The corner x2 is counted from the cut x1, and y2 from the cut y1. So a face that hangs over the left or upper edge gets a box that is a little too
large on the other side. The program that follows a face uses the middle of this box.

### Outlines and pictures

OpenCV describes each patch of a color by its outline, a list of points. Programs that search for a color often find several patches and want the largest, which is what the first of these functions gives them.

- `get_area_max_contour(contours, threshold=50)` goes through a list of OpenCV outlines and returns `(outline, area)`. The area is the largest absolute `cv2.contourArea` in square pixels.
  The outline is the one with that area if the area is greater than the threshold, otherwise `None`. The area is returned either way, and is 0 for an empty list. Of two equal areas the first counts. Callers test the outline for `None`, not the area.
- `bgr8_to_jpeg(value, quality=75)` packs a picture in OpenCV's order as a JPEG file and returns it as bytes. The original does not use `quality`, so the file always has OpenCV's own default, 95. Write `quality=95` in yours, and [use it](#repairs-for-your-copy).
- `warp_affine(image, points, scale=1.0)` turns a picture so that the line through two points becomes level. The angle is that of the line from the first to the second point
  (`cv2.fastAtan2`, 0 to 360 degrees). With H rows and W columns, the center of the turn is (H / 2, W / 2), cut to whole numbers, given as (x, y). `scale` stretches the picture about the same point. `cv2.warpAffine` does the rest in its default way, with linear interpolation and black where nothing was. The result has the size of the input.
- `loginfo(msg)` was meant to write a green line to the ROS log, and raises TypeError. No program calls it.

The pick-up programs use `sdk.common.get_area_max_contour`, but line following and object tracking do not. They search with [rules of their own](app-programs-line-and-object.md).

### Rotations and matrices

The arm examples join the place of the camera, the arm and an object with the last group. Roll r, pitch p and yaw y are turns about the fixed axes
x, y and z, done in this order, so the matrix is `R = Rz(y) * Ry(p) * Rx(r)`. A *quaternion* describes the same turn with four numbers.

The group has two traps. `qua2rpy` and `rpy2qua` work in radians, but the matrix functions in degrees by default. And a quaternion is (x, y, z, w) in the first two, as in ROS, but (w, x, y, z) in `xyz_quat_to_mat`, as in transforms3d.

`qua2rpy(qua)` takes a `geometry_msgs/msg/Quaternion` or anything with four places. It returns the tuple (roll, pitch, yaw) in radians:

- `roll = atan2(2 (w x + y z), 1 - 2 (x x + y y))`
- `pitch = asin(2 (w y - x z))`
- `yaw = atan2(2 (w z + x y), 1 - 2 (z z + y y))`

It does not check that the quaternion has length 1. If rounding brings the argument of `asin` above 1 or below -1 it raises ValueError; a rebuild may cut it to that range.

`rpy2qua(roll, pitch, yaw)` takes radians and returns a `geometry_msgs/msg/Quaternion`. With cr and sr for cosine and sine
of half the roll, and cp, sp, cy, sy likewise for pitch and yaw:

- `w = cy cp cr + sy sp sr`
- `x = cy cp sr - sy sp cr`
- `y = sy cp sr + cy sp cr`
- `z = sy cp cr - cy sp sr`

The other four make and take apart 4 x 4 matrices, each of which holds a turn and a shift together. The 3 x 3 turn stands at the upper left, the shift in the last column, and 0 0 0 1 below.

| Call | Takes | Gives |
|---|---|---|
| `xyz_quat_to_mat(xyz, quat)` | a shift; a quaternion as **(w, x, y, z)**, which transforms3d brings to length 1 | the matrix |
| `xyz_rot_to_mat(xyz, rot)` | a shift; a 3 x 3 turn | the matrix; nothing is checked |
| `xyz_euler_to_mat(xyz, euler, degrees=True)` | a shift; (roll, pitch, yaw), in **degrees** unless `degrees=False` | the matrix |
| `mat_to_xyz_euler(mat, degrees=True)` | a matrix | `(shift, angles)`: an array of three, and (roll, pitch, yaw), an array in degrees, or with `degrees=False` a tuple in radians |

The shift is three numbers in a row or in a column. Its unit is up to the caller; the examples use meters. `mat_to_xyz_euler` takes stretching and shearing out of the matrix before it reads the angles (`transforms3d.affines.decompose`).

How this is known: Hiwonder's code, `src/driver/sdk/sdk/common.py`; the same file on the examined robot is equal byte for byte. That `R` has this order is the default axis order `sxyz` of transforms3d, which the code leaves in place.

## Controller: `sdk.pid`

What a program has measured, this class turns into a command. Programs that keep something in the middle of a picture, or at a distance, hand it the measured value
and read an answer. The answer is the sum of three parts: one follows the present error (P), one its sum over time (I), and one its change (D).

You need not write it yourself, because the class is the public
[ivPID](../overview/references.md#ivmech-ivpid-source) section "PID.py" in its edition of 2016-04-30 (commit `d1e77ea`). The maker only left out the opening
comment and added a small test. You can take that edition, whose license is GPL-3.0, or write your own from what follows. Do not take a later
edition: the newest one, of 2026-12-27, keeps `SetPoint` in `clear()` and leaves the pause out of the sum, so it answers differently.

`PID(P=0.2, I=0.0, D=0.0)` has these attributes. Programs set `SetPoint` and read `output` directly, so these two names matter most.

| Attribute | At the start | Meaning |
|---|---|---|
| `Kp`, `Ki`, `Kd` | the three arguments | gains |
| `SetPoint` | 0.0 | the wanted value |
| `output` | 0.0 | the last result |
| `PTerm`, `ITerm`, `DTerm`, `last_error`, `int_error` | 0.0 | inner values; `int_error` is never used |
| `windup_guard` | 20.0 | limit of `ITerm` on both sides |
| `sample_time` | 0.0 | shortest time between two calculations, s |
| `current_time`, `last_time` | time of creation | s, from `time.time()` |

`update(feedback_value)` returns nothing and does this:

1. The error is `e = SetPoint - feedback_value`. The time since the last calculation is `dt = now - last_time`.
2. If dt is less than `sample_time`, nothing more happens and `output` stays.
3. `PTerm = Kp * e`.
4. `ITerm = ITerm + e * dt`, then cut to -`windup_guard` .. `windup_guard`. It holds the sum without the gain.
5. `DTerm = (e - last_error) / dt` if dt is above 0, otherwise 0.
6. `last_time` and `last_error` are set to now and e.
7. `output = PTerm + Ki * ITerm + Kd * DTerm`.

The sign is that of the error: a measured value below the wanted one gives a positive output. The output has no limit, so the callers cut it with `sdk.common.set_range`.

`SetPoint` is used in two ways. The kick, the pick-up programs and the programs that follow a face or a marked object set it before each `update`. The lidar, line following, object tracking and
balancing modes, and the example that follows a printed tag, never set it: they hand in the deviation itself and rely on the 0. So a copy must start with 0 and go back to it in `clear()`.

`clear()` sets `SetPoint`, the inner values and `output` to 0 and `windup_guard` back to 20. It leaves the gains, `sample_time` and
`last_time` alone. After a pause the first `update` therefore counts the whole pause as dt.

The setters are `setKp(proportional_gain)`, `setKi(integral_gain)`, `setKd(derivative_gain)`, `setWindup(windup)` and `setSampleTime(sample_time)`. Each only sets its attribute. No program of the maker calls them.

How this is known: Hiwonder's code, `pid.py` and the programs that import it. The file was compared on 2026-12-29 with the public one in its editions of 2016, 2019 and 2026.

## Picture rate: `sdk.fps`

The third module only measures: it counts how many pictures a second a program works through, smooths the rate and writes it into the picture.

`FPS()` takes no argument. Call `update()` once for each picture; it returns the smoothed rate as a float, which also stands in the attribute `fps`.
The first call returns 0.0. The second returns 1 / dt, with dt the seconds since the first. Every later call returns `0.1 / dt + 0.9 * old rate`, with dt since the call before.
The 0.1 is the attribute `confidence`.

The times of the last two calls stand in `current_time` and `last_time`, from `time.time()`, both 0 at first. Two calls within one tick of the clock raise ZeroDivisionError.

`show_fps(img)` writes `FPS: ` and the rate with two decimals into the picture and returns the same picture. It writes twice, in
`FONT_HERSHEY_PLAIN`, scale 1.0, smoothed: first at (11, 20) in 32, 32, 32 with thickness 4, then at (10, 20) in 240, 240, 240
with thickness 1. That gives light letters with a dark edge. Some callers use the returned picture and some do not, so draw in place and return it.

How this is known: Hiwonder's code, `fps.py`.

## Light and buttons of the computer: `sdk.led` and `sdk.button`

The last two modules of `sdk` have nothing to do with pictures. They drive the light and read the two buttons of the [expansion board](../hardware/expansion-board.md), the board that
sits on the computer's pin header, through the library Jetson.GPIO. They work on the computer, not in the container, which lacks that library. No ROS program uses them.

The maker's own services hold the light and the buttons while the robot runs. So before you try your copy, stop them as described under
[use them from your own program](../hardware/expansion-board.md#use-them-from-your-own-program), which also says what that can cost you.

Both modules do their set-up when they are imported, in this order:

1. Ask the library for the pin numbering in use, and choose BCM numbering if none is set. BCM is one of the library's ways to number the pins.
2. Switch the warnings of the library off.
3. Claim the pins: `led` BCM 24 as an output, `button` BCM 25 and 4 as inputs, without asking for a pull-up or pull-down.

So the light goes on when `led` is imported, and stays on until a call puts it out (inferred). The module asks for no first level, and an output for which none is asked starts at 0, which lights it. In yours ask for the first level 1,
so that the light stays dark until `on()` is called. If the importing program has already chosen another numbering, it is kept, and the numbers then mean other pins. Neither module gives its pins back.

| Call | Does |
|---|---|
| `led.on()` | puts BCM 24 to 0, which lights the light |
| `led.off()` | puts it to 1, dark |
| `led.set(new_state)` | puts it to the level given: 0 lights, 1 darkens |
| `button.get_button_status(key)` | level of the button `'key1'` (BCM 25) or `'key2'` (BCM 4): 0 while pressed, 1 otherwise; `None` for any other name |

The constants are `led.LED_PIN` (24), `button.KEY1_PIN` (25), `button.KEY2_PIN` (4) and `button.key_dict` (name to pin). Started as
programs, `led.py` blinks with 1 s on and 1 s off, and `button.py` prints the level of `key2` every 0.01 s, both without end.

How this is known: Hiwonder's code, `led.py` and `button.py`; which level lights and which means pressed from [expansion board](../hardware/expansion-board.md). The first level is inferred from
[Jetson.GPIO](../overview/references.md#nvidia-jetson-gpio-source) section "lib/python/Jetson/GPIO/gpio.py" at version 2.0.17, which writes only `out` to the pin's file, and from the kernel's rule that this
[starts the pin at 0](../overview/references.md#linux-kernel-gpio-sysfs). Nothing was tried on the robot.

## Heartbeat of a mode: `app.common.Heart`

With `sdk` done, two classes remain, both in `app.common`. The first is there for safety. A phone app mode can make the robot walk, and `Heart` makes such a mode end itself when its client falls silent.

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->

The hazard remains even with a correct copy, because `Heart` watches nothing until the client has sent its first sign of life.

Six app modes have a heartbeat. Each makes one with `Heart(node, srv_name, timeout, callback)`. They give the service name `<node name>/heartbeat`, a timeout of
5 s, and a callback that does the same as the mode's service `exit`. A *service* is a request with a reply, and a *callback* is a function that is called when something happens.

At creation the object does this:

1. It remembers `node`, `timeout` and `callback` under these names.
2. It sets its deadline, the attribute `heartbeat_stamp`, to 0, which means off.
3. It creates a ROS timer of 1 s on the node.
4. It creates a service of the type `std_srvs/srv/SetBool` under the name given.

The caller need not keep the object. The node must be *spinning*, that is, waiting for messages and calling its callbacks, because timer and service both work through them. After that two things happen:

- **On a request:** the node logs a line in green with a heart sign. If `data` is true, the deadline becomes now plus `timeout`; if it is false, the deadline becomes 0. The reply is always `success` true and `message` `start`, also for false.
- **On each timer tick:** if the deadline is not 0 and has passed, the node logs `heartbeat timeout` in green, sets the deadline to 0, and calls `callback(heart)` once, with the `Heart` object as its only argument.

So the callback comes between `timeout` and `timeout` plus about 1 s after the last true. No program reads the attributes or the two lines that go to the log, so those names and wordings are free. What happens in a mode around the heartbeat is on
[heartbeat, leaving and ending](app-programs-lidar-line-tracking.md#heartbeat-leaving-and-ending).

The clock is `time.time()`, the clock of the day. If it is set forward while a mode runs, the mode ends early. The examined robot's clock [did jump ahead](../software/startup.md#the-clock-is-wrong-for-a-while-after-the-start)
when the network came up. A rebuild does better with a clock that cannot jump.

How this is known: Hiwonder's code, `src/app/app/common.py` and the modes that use it; not tried on the robot. The file on the examined robot is equal to the public one byte for byte.

## Color picker: `app.common.ColorPicker`

The second class learns a color from a place in the picture. One picture is noisy, so the picker averages over several.

Make it with `ColorPicker(point, repeat)`. The point is an object with `x` and `y` from 0 to 1, parts of the picture's width and height; the programs pass on
the request field of type `geometry_msgs/msg/Point` as it is. `repeat` is the number of pictures: 10 in the kick, tracking and pick-up programs and 5 in line following.

Call the object with `(image, result_image)`. The first is the picture to read, taken as red, green, blue. The second is drawn on. With W and H the width and height of the first, each call does this:

1. The place is `x = min(int(point.x * W), W - 1)` and `y = min(int(point.y * H), H - 1)`. In either of them a 0 becomes 1.
2. The sample is the block of 2 x 2 pixels with the columns x - 1 and x and the rows y - 1 and y.
3. The sample is turned into CIELAB, a color space of lightness L and two color axes a and b, with OpenCV's `COLOR_RGB2LAB` (8 bit: L from 0 to 255, a and b shifted by 128). Both forms are added to the stored samples, and the counter goes up by 1.
4. Each channel is averaged over all stored pixels and cut to a whole number.
5. Two circles are drawn on the second picture around (x, y), with the counter c as radius: first one in the average color as (r, g, b) with thickness 2c, then over it one in 255, 255, 0 with thickness 5, both without smoothing. They grow while the picker works.
6. If more than `repeat` samples are stored, the oldest is dropped. The counter is cut to `repeat`.
7. The call returns `(result, result_image)`. The result is `None` while the counter is below `repeat`, otherwise `((l, a, b), (r, g, b))`.

So the first result comes with call number `repeat` and rests on `repeat` pictures. Later calls go on giving results, averaged over `repeat` + 1 pictures.

Two methods act on a picker at work: `set_point(point)` moves the place and keeps what was collected, and `reset()` throws the samples and the
counter away. The attributes are `point`, `count`, `repeat`, `color` (the stored samples in CIELAB) and `rgb` (the same as they came).

Two inputs give a wrong color without an error:

- **A picture in blue-green-red order.** Red and blue change places in the result, and l, a, b are wrong for it.
- **A point below 0.** Python counts a negative place from the other edge, so the sample comes from the right or the lower side of the picture, and no circle is drawn. Only a point that lies exactly
  one pixel below 0, or a whole picture or more, raises an error. Cut both numbers to 0..1 in your copy. The modes themselves take the pair -1, -1 as "stop picking" and never hand it to the picker.

How this is known: Hiwonder's code, `src/app/app/common.py` and the programs that use it.

## Check your copy

Before a program uses your copy, compare it with the original call by call. The page [tests of the shared libraries](maker-libraries-tests.md) gives the
exact result of each call: for `sdk.common`, the controller, the picture rate, the color picker and the heartbeat. None of the tests moves anything or needs the robot.

## What a rebuild should not copy

A good copy differs from the original in a few places. [Where a good copy differs](maker-libraries-tests.md#where-a-good-copy-differs) lists them for all libraries, also for those on other pages. Here, five functions of `sdk.common` go wrong, and no program of the maker depends on these faults, so repair them:

<!-- BEGIN GENERATED problems page=rebuild/maker-libraries.md -->
### Some shared helper functions do not do what they promise

- **Affects:** `loginfo`, `plot_one_box`, `bgr8_to_jpeg`, `show_faces` and `warp_affine` of `sdk.common`
- **What you see:** `loginfo` raises TypeError. `plot_one_box` raises NameError if no color is given. `bgr8_to_jpeg` ignores its argument `quality`. `show_faces` misplaces boxes if the two pictures differ in proportions, and `warp_affine` turns a picture that is not square about a point beside its middle.
- **Why:** A method called without its object, a module that is not imported, an argument that is not passed on, and width and height taken for each other.
- **What to do:** Always give `plot_one_box` a color, call `show_faces` only with two pictures of the same proportions, and do without the others. None of the maker's programs calls `loginfo`, `plot_one_box`, `bgr8_to_jpeg` or `warp_affine`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/common.py functions loginfo, plot_one_box, bgr8_to_jpeg, show_faces and warp_affine
<!-- END GENERATED -->

### Repairs for your copy

Each of the five faults has a plain repair, and four weak places that are not in the list above deserve one too:

- **`loginfo`:** give it a logger of its own, `rclpy.logging.get_logger` with a name of your choice. No program calls it, so nothing depends on the name.
- **`plot_one_box`:** let it choose a random color, as was meant.
- **`bgr8_to_jpeg`:** pass `quality` to OpenCV, and make 95 its default instead of 75, so that a call without it gives the same file as before.
- **`show_faces` and `warp_affine`:** read the height first and the width second.
- **`qua2rpy`** and **`ColorPicker`:** cut the argument of `asin` to -1..1, and the point to 0..1.
- **`Heart`:** use a clock that cannot be set.
- **`save_yaml_data`:** write to a second file in the same folder first, and then rename it, so that a failure leaves the old file whole.

Two details matter in the last repair. In the installed workspace a settings file can be a link to the source folder, and a plain rename would put a
file in the place of the link. So find the file behind the link and replace that one. And give the new file the access rights of the old one.

## What it must copy to stay compatible

Other oddities look like faults too, but original programs rely on them, so leave them as they are:

- `range_rgb` is in the order blue, green, red.
- The matrix functions take degrees by default and quaternions with w first, while `rpy2qua` and `qua2rpy` use radians and w last.
- `val_map` does not cut to the range.
- `get_area_max_contour` returns the area also when it returns no outline.
- `PID.clear()` keeps `last_time` and resets `SetPoint`; the limit of the integral is 20 before the gain.
- `Heart` calls its callback with one argument, watches nothing before the first true, and answers `start`.
- `ColorPicker` returns a pair whose first part is `None` until it is done, and Lab values in OpenCV's 8-bit scale, because the color ranges that the programs build around them are in that scale.

How this is known: Hiwonder's code of the helpers and of the programs that call them.

**Next:** the [tests](maker-libraries-tests.md) for your copy, then the [phone app and PC program](phone-app-and-pc-program.md), the clients of the modes that use these modules.

## Open questions

Nothing is missing for writing the two libraries. What is open is how two of them behave on the running robot: whether the light follows its calls, and how late the heartbeat really acts.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Light and buttons of the computer:** run `led.on()` and `led.off()` on the computer with the robot supported and the maker's service that holds the light stopped, as the page on the expansion board describes, and enter whether the light follows. Nothing moves.
- TODO(robot-on): **Heartbeat of a mode:** enter how long after the last true the callback comes, measured with a small node of your own that only prints.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/app/app/common.py, class Heart
  - src/driver/sdk/sdk/common.py functions loginfo, plot_one_box, bgr8_to_jpeg, show_faces and warp_affine
- [kernel notes on pins in sysfs](https://www.kernel.org/doc/Documentation/gpio/sysfs.txt) ([details](../overview/references.md#linux-kernel-gpio-sysfs))
- [Jetson.GPIO](https://github.com/NVIDIA/jetson-gpio) ([details](../overview/references.md#nvidia-jetson-gpio-source)): section "lib/python/Jetson/GPIO/gpio.py"
- [ivPID](https://github.com/ivmech/ivPID) ([details](../overview/references.md#ivmech-ivpid-source)): section "PID.py"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
