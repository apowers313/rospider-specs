<!--
title: Picture helpers of the examples
description: "How to write the modules that single examples import -- keeping object names, drawing MediaPipe results, reading 3-D models, two object followers, and the unused hand finder -- with tests."
part: rebuild
status: draft
order: 77
group: The robot programs
-->
# Picture helpers of the examples

The picture helpers do work that some of the maker's examples leave to a module of their own. They give the objects in a picture steady names,
draw hands and faces, read a three-dimensional model, and follow a marked object. The robot walks without them, but an example does not
start if its helper is missing. A helper stands between the camera picture and the decision of the example: it calculates and answers, and moves nothing itself.
Much of the code comes from public projects, which a rebuild can use directly. What to remember is that the examples rely on some odd
answers of these helpers. Copy those, and leave out the two modules that no working program needs.

This page rests on the maker's code, read completely, on the examined robot and in [Hiwonder's code](../overview/references.md#maker-code), and on a comparison
with the public projects on 2026-12-29. The numbers under [Check your copy](#check-your-copy) were worked out on a PC. No example was run on the robot, so how fast the
object follower works there is not known. Read first: [the shared libraries](maker-libraries.md), whose controller and list of all modules this page uses.

The drawing shows which example calls which helper, and what it hands over. Dashed arrows stand where no working program makes the call.

```mermaid
flowchart LR
  OC["object_classification,<br/>object_volume_measurement"] -->|lists of objects| PR["position_change_detect:<br/>steady names"]
  HD["hand_detect"] -->|picture, found hands| MV["mediapipe_visual:<br/>draws them"]
  AR["ar"] -->|model file| OL["obj_loader:<br/>reads it"]
  VT["vllm_track"] -->|picture, box| TA["track_anything:<br/>follows the object"]
  TA -->|places in the picture| PID["sdk.pid:<br/>controller"]
  LC["llm_control<br/>(cannot start)"] -.-> TA
  LC -.-> TR["tracker:<br/>follower for TensorRT"]
  NO["no program"] -.-> HM["app.model:<br/>hand finder"]
```

## How it works

Follow one marked object through `vllm_track`, the example in which the robot walks after a thing you describe. A language model that can see
returns a box around the object. The program hands the box and the picture to the object follower, `track_anything`. The follower gives both to NanoTrack, a small
neural network that OpenCV runs. For every later picture the network returns the new box.

The follower then turns the box into two speeds. It compares the middle of the box with the place where the object should be: the
middle of the picture from left to right, and row 300 from top to bottom. An object above row 300 counts as too far away, one below it as too near.
Two controllers, which answer an error with a correction, turn the two differences into a speed ahead and a turning rate.

The follower only returns these numbers. The program publishes them on `/controller/cmd_vel`, the topic (a named channel for ROS messages) that takes
velocities for the walking program (`/controller`). This matters when the object is lost: the follower returns two zeros, and the program publishes zeros. By the walking
program a velocity of zero does not stop a walk; see [walking](../api/walking.md#controllercmd_vel-topic).

The other helpers work in the same way, only shorter: the example calls a function with a list, a picture or a file name, and gets the answer back. None of
them drives a servo or uses a topic. This has two consequences for a rebuild. You can write and test each helper alone, on a PC. And the helper's
names, the order of its arguments and the form of its answer are all that the examples can see of it.

How this is known: the examined robot's `vllm_track.py` and `track_anything.py`; for the others, the same files as in their sections below.

## What you need

The helpers lean on ready-made libraries, and the last column says which helper needs which. The versions are those in the container of the examined robot.

| What | Version | Used by |
|---|---|---|
| OpenCV with its extra modules | loads as 4.12.0 | all but the model reader and `position_change_detect` |
| NumPy | 1.24.4 | all but the model reader |
| MediaPipe, which finds faces, hands and bodies | 0.10.9 | `mediapipe_visual` |
| `nanotrack_backbone_sim.onnx`, `nanotrack_head_sim.onnx`, the two parts of the network | from [NanoTrack](../overview/references.md#siamtrackers-nanotrack-source) section "NanoTrack/models/nanotrackv2" | `track_anything` |
| ONNX Runtime, which runs networks in the file format ONNX | 1.17.1 | the unused hand finder |
| PyTorch | 2.2.1 | `tracker` |
| TensorRT and PyCUDA, for NVIDIA's graphics processor | not in the container | `tracker`, which therefore cannot start |

Put the two NanoTrack files into the folder `resources/models` beside `track_anything.py`, because the module looks for them from its own place.

How this is known: `evidence/2026-12-29-computer-and-container/container-python.txt`; the two model files were compared by checksum.

## Steady names: `position_change_detect`

The first helper solves a problem of the two programs that look at shapes. An example that sees three balls calls them `sphere_1`, `sphere_2` and `sphere_3`. OpenCV
lists them in another order in each picture, so the numbers would jump. The module `example.rgbd_example.include.position_change_detect` keeps them in place.

An object is a list. Its first entry is the name, its second the place (x, y) in pixels, and further entries are carried along. It must be a list and not a tuple, because its name is changed in place.
The name is a kind and **one** digit: everything before the last character counts as the kind, so a kind may have at most nine objects.

The module has three functions, each built on the one before:

- `calculate_e_distance(point1, point2)` returns the straight distance rounded to a whole number, as Python's `round` does it (a half goes to the even number).
- `position_change_or_not(last_point, current_points, distance)` looks for the first current object of the same kind whose
  rounded distance to the last place is **less than** `distance`. If there is one, it is taken out of `current_points` and gets the old name; the result is
  `(False, object, current_points)`. Otherwise the result is `(True, None, current_points)`.
- `position_reorder(current_points, last_points, distance=10)` does the whole work and is the one that the programs call:
  1. For each last object, in order, it calls the function above. Objects that are found go to the result in this order.
  2. If at least one was found and some current objects are left over, each of these gets a new name: its kind with the lowest number from 1
     up that no object of the result has. It is added at the end.
  3. It returns the result. The list handed in is changed: found objects are gone from it, and the names of the others are changed too.

If no object kept its place, or the last list was empty, the function returns an **empty list**, not the new objects. A rebuild must keep this empty answer, because the programs then begin with fresh names.

The two programs call it only when they have a last list, with a distance of 20. They hand it places in meters, not pixels, so for them every object of the same kind counts as unmoved.

How this is known: Hiwonder's code, `position_change_detect.py`, `object_classification.py` and `object_volume_measurement.py`.

## Drawing MediaPipe results: `mediapipe_visual`

The next helper shows a person what MediaPipe found. The module `example.mediapipe_example.include.mediapipe_visual` draws what MediaPipe's newer
interface ("tasks") returns. It follows the drawing code that Google publishes with its samples ([MediaPipe](../overview/references.md#google-mediapipe-source)) (inferred from its form).

Each of its four functions copies the picture, draws into the copy and returns it. Only `draw_hand_landmarks_on_image` is used, by `hand_detect`, so write that one first. The color numbers are given in the order of the picture handed in.

| Call | Draws |
|---|---|
| `draw_hand_landmarks_on_image(rgb_image, detection_result)` | for each entry of `hand_landmarks`: the 21 points and `HAND_CONNECTIONS` in MediaPipe's default hand styles, and the side of the hand |
| `draw_face_landmarks_on_image(rgb_image, detection_result)` | for each entry of `face_landmarks`: the net, the outlines and the irises of MediaPipe's face net, in its default styles, without points |
| `draw_pose_landmarks_on_image(rgb_image, detection_result)` | for each entry of `pose_landmarks`: the points in the default body style, and `POSE_CONNECTIONS` in the plain style that MediaPipe's drawing function takes when it is given none |
| `visualize(image, detection_result)` | for each entry of `detections`: the box, thickness 3, in 255, 255, 0; each key point as a circle of radius 2 and thickness 2 in 0, 255, 255; and a text with name and score |

### Points and lines

The three functions for hands, faces and bodies leave the drawing to MediaPipe's older interface, `mediapipe.solutions`. That one wants another form of the points, so each list is first copied (x, y, z) into a message `NormalizedLandmarkList` of
`mediapipe.framework.formats.landmark_pb2`. Then call `drawing_utils.draw_landmarks` with the connections of `face_mesh`, `hands` or `pose` and
the styles from the functions of `drawing_styles` whose names begin with `get_default_`. The net of the face is drawn first, then its outlines, then the irises.

### Left or right

Beside each hand stands `Left` or `Right`. The word is the field `category_name` of the first entry of `handedness` for this hand. **The two words are exchanged first**, because MediaPipe reckons with a mirrored picture (inferred); any other word stays.

The text is written in `FONT_HERSHEY_DUPLEX`, scale 1, thickness 1, smoothed, color 255, 255, 0. Its place is the
smallest x of the hand's points, and the smallest y less 10 pixels, both cut to whole pixels.

The original writes the exchange into the result object itself, so drawing the same result twice shows the wrong word the second time. Its one user, `hand_detect`, draws each result once and then drops it. So a rebuild may exchange the word in a copy.

### Boxes with a name

The text that `visualize` writes at each box is `name (score)`, from the first entry of `categories`. It stands 10 pixels right of and 20 below the upper left corner of the box, in `FONT_HERSHEY_PLAIN`, scale 1, thickness 1, smoothed, in 255, 255, 0. A missing name becomes an empty text.
The score is rounded to two decimals, and zeros at its end fall away: 0.9, not 0.90.

Key points come as parts of the picture and must become pixels. In a picture of W x H pixels the point (x, y) lies at x W and y H without the fraction, at most W - 1 and H - 1. A key point outside 0..1 has no pixel place, and `visualize` then fails in OpenCV; leave such a point out in yours. A detection may have an empty list of key points, but `None` in place of the list raises a TypeError. Take `None` as an empty list.

Some of these numbers stand in the module as constants: `MARGIN` 10, `ROW_SIZE` 10, `FONT_SIZE` 1, `FONT_THICKNESS` 1, and `FACE_TEXT_COLOR` and `HANDEDNESS_TEXT_COLOR`, both (255, 255, 0).

How this is known: Hiwonder's code, `mediapipe_visual.py`. Why the maker exchanges the words is inferred.

## Reading a 3-D model: `obj_loader`

Another example draws into the picture too, but a whole model instead of points: `ar` sets it on a printed tag. It reads the model with `OBJ(filename, swapyz=False)` from `example.opencv_example.include.obj_loader`.
The class reads a text file in the Wavefront OBJ format, which lists the points of a body and then the faces between them.

It goes through the file line by line and skips empty lines and those that begin with `#`. The first word of a line says what to do with it; words that are not in the table are ignored.

| Line begins with | What it does |
|---|---|
| `v` | adds all numbers of the line to `vertices`, as a list |
| `vn` | adds three numbers to `normals` |
| `vt` | adds two numbers to `texcoords` |
| `usemtl`, `usemat` | the name is read and not kept |
| `f` | adds `(points, normals, textures)` to `faces`: three lists of whole numbers of equal length |

A corner of a face is written `point/texture/normal`. The numbers are kept as in the file, which counts from 1; a missing texture or normal becomes 0. A missing file raises to the caller.

With `swapyz=True`, which `ar` uses, the second and third number of every point and normal are exchanged, and the entries are tuples. A point with
colors has six numbers, and the last three stay as they are. In this mode the original reads three or six numbers only: four or five raise IndexError, and a seventh is dropped. None of the maker's models has such a point.

In the original each entry of `texcoords` is a one-time iterator instead of a list. No program reads it, so use a list.

How this is known: Hiwonder's code, `obj_loader.py` and `ar.py`.

## Following a marked object: `track_anything`

This is the largest helper in use, and the one from [How it works](#how-it-works) whose answer becomes walking. The class `ObjectTracker` in `large_models_examples.track_anything` keeps a box on an object and
answers each picture with two speeds. `vllm_track` uses it. The robot's copy differs from [the public one](#the-public-code), and this section describes the robot's.

Make it with `ObjectTracker(use_mouse=False, automatic=False, log=None)`. In spite of its default, `log` must be a ROS logger, because the class logs the folder of the module at once and fails without one. It
builds OpenCV's tracker with `cv2.TrackerNano_create` and `cv2.TrackerNano_Params`: `backbone` is the path of `nanotrack_backbone_sim.onnx` and
`neckhead` that of `nanotrack_head_sim.onnx`. With `use_mouse` it also opens a window named `image` that takes the size of the picture (OpenCV's flag `WINDOW_AUTOSIZE`), and takes its mouse events.

A program makes the object, sets the gains with `update_pid`, hands over a box with `set_track_target` and then calls `track` for each picture. The gains say how strongly the controllers react. Both controllers start with gains of 0, so until gains are set `track` returns 0 for both speeds.

| Call | Does |
|---|---|
| `update_pid(p1, p2)` | makes new controllers from two lists [P, I, D]: the first for the speed ahead, the second for turning |
| `set_init_param(linear_pid, angular_pid)` | takes two ready controllers instead |
| `set_track_target(target, image)` | begins to follow the box `target`, (x, y, width, height) in pixels, in this picture |
| `track(image)` | one step; returns `(speed ahead, turning rate, picture)` |
| `get_target(image)` | the first half of `track`, steps 1 and 2 below: returns `(picture, box or None)`. The box is (x, y, width, height) in whole pixels, as OpenCV's tracker gives it, not two corners |
| `stop()` | stops following and makes a fresh tracker; `track` then returns zeros |
| `onmouse(event, x, y, flags, param)` | the mouse events of the window |

The maker's programs reach the class only through these calls, so its attributes may have any names. Those that a program of yours could have used are `linear_pid` and `angular_pid` (the controllers), `y_stop` (the row 300), `linear_base_speed` (0.007) and `angular_base_speed` (0.03).

### One step

A step turns the place of the box into the two speeds. The drawing shows the outcome for `vllm_track`, which hands over pictures of 960 x 600 pixels: the robot turns toward the object and walks until the middle of the box stands in the green field (not tried on the robot).

![The picture of the camera, divided by row 300 and the middle column into fields, with the speed ahead and the turn that the follower answers in each](../images/maker-libraries-picture-helpers/where-the-box-stands.svg)

`track(image)` does this for each picture. W is the width of the picture.

1. Ask the tracker for the new box, unless nothing is being followed. The box counts only if the tracker says so **and** all four of its numbers are greater than 0.
2. Without a box, write `Tracking failure detected !` at (10, 460), `FONT_HERSHEY_SIMPLEX`, scale 0.6, thickness 1, 255, 255, 0, and return `0.0, 0.0, image`. If
   nothing is being followed, return the same without the text.
3. Cut x and y of the box to whole pixels, and then the opposite corner, x plus width and y plus height, too. Draw this box in 0, 255, 0 with thickness 2.
4. Take the middle (cx, cy), half the sum of the two corners. It **may end in .5**, and the next steps take it with the half. Only for the drawing, a filled circle of radius 5 in 0, 255, 255, it is cut to whole pixels.
5. If cy is less than 20 pixels from 300, count it as 300. Set the first controller's `SetPoint` (the wanted value) to 300 and update it with cy. Then
   `a = 0.007 - output`.
6. If cx is less than 25 pixels from W / 2, count it as W / 2. Set the second controller's `SetPoint` to W / 2 and update it with cx. Then
   `b = 0.03 + output`.
7. Turn a into the speed ahead and b into the turning rate with the table, and return both with the picture.

| Value | Result |
|---|---|
| a above 0.1 | -0.03 m/s (backward) |
| a below -0.1 | 0.03 m/s (ahead) |
| size of a at most 0.0075 | 0 |
| any other a | a / 5 |
| b above 1.0 | 0.3 rad/s (to the left) |
| b below -1.0 | -0.3 rad/s |
| size of b at most 0.038 | 0 |
| any other b | b / 5 |

When the object stands right, both controllers answer 0. Only the small numbers 0.007 and 0.03 are then left, and the rules for small a and b turn them into 0.

What the robot does depends on the gains. `vllm_track` uses P of 0.1 and 0.002, and 0 for the others. This has two effects:

- The speed ahead is always 0.03, 0 or -0.03, because one of the first two rules decides whenever cy is 20 pixels or more off.
- The quiet place for turning is not even. The 0.03 is added on both sides, so a turn to the left begins 25 pixels from the middle and one to the right only at about 34.

With smaller gains an oddity would show: a / 5 has the opposite sign to the fixed speeds. A small positive a gives a small step ahead, a large one a step back.

### With the mouse

Instead of a program, a user can mark the object with the mouse. No program of the maker does so on the robot, but the class offers it. It needs `use_mouse=True` and `automatic=False`, and then goes like this:

1. Until a box is drawn, `track` returns zeros.
2. Pressing the left button begins a box, and moving stretches it in any direction. Each `track` draws it in 0, 255, 255 with thickness 2, directly after the press as a box of size 0.
3. Releasing the button ends it; the place of the release is its last corner. The next `track` first draws it once more, in 0, 0, 255, then logs `start tracking` and hands box and picture to the tracker. So the tracker sees the red frame in its
   first picture. This answer is still zeros, and the following begins with the next picture.
4. Pressing the right button forgets everything and makes a fresh tracker, so that a new box can be drawn. While an object is followed, a new drag with the left button changes nothing.

**The class shows no picture itself.** The caller must show each returned picture with `cv2.imshow('image', picture)` and then call `cv2.waitKey(1)`, because OpenCV delivers mouse events only during that call.

Two inputs go wrong in the original. A click without a movement hands the tracker a box of size 0; leave such a box out in yours. And the class notices a press only when `track` runs while the button is down. A box that is
drawn between two calls stays red in every picture and is never followed; in yours, begin with every finished box.

All that the steps above draw and hand over happens in the first half of `track`, so a program that calls `get_target` instead gets the same frames.

After `stop()` the mouse has no effect any more. The right button lets you draw again, and the finished box is still shown once in red and handed to the tracker, but `track` goes on returning zeros and draws nothing until `set_track_target` is called.
That call follows its own box at once and drops one that was being drawn. From then on the mouse works as before: the right button ends the following, and the next box drawn is followed.

Started as a program, the original is meant to try this with a camera. It ends at once with an error, because it makes the object without a logger.

With `automatic=True` the window is still opened, but a box drawn in it is never used, and the program must call `set_track_target`. The right button still ends the following.

### The public code

Whoever compares with the maker's repository finds another class there under the same name. In the public copy the class makes no tracker of its own: `set_track_target`, `track` and `get_target` take the tracker of the [next section](#the-follower-for-tensorrt-tracker) as their
first argument. Its `track` also takes a depth picture and keeps a distance of 40 cm, and a second call `track_usb` follows by the place in the picture.

The robot's `llm_control` calls the class in a form like the public one. So with the robot's copy it would fail even if its other missing parts were there.

How this is known: the examined robot's `track_anything.py`, `vllm_track.py` and `llm_control.py`, compared with Hiwonder's code. Units from
[walking](../api/walking.md#controllercmd_vel-topic). Where the turns begin was worked out from the table and the gains.

## The follower for TensorRT: `tracker`

The last two modules are not needed by anything that works, and a rebuild can leave both out. This one, `large_models_examples.tracker`, follows an object with the same network on the graphics processor, through NVIDIA's TensorRT. It cannot be imported in the container, which has neither `tensorrt` nor `pycuda`. Only `llm_control`
imports it.

The rest of this section is for those who want to build it all the same. The method is that of [NanoTrack](../overview/references.md#siamtrackers-nanotrack-source) section "NanoTrack/nanotrack/tracker", joined with a class that runs three converted networks.
It cuts a small square around the marked object once, the *template*. From each new picture it cuts a larger square around the last place, the *search picture*. Two networks turn these squares into numbers, and a third compares them: for each of 15 x 15 places it returns a score and a box.

### The three engine files

`Tracker(back_exam_engine_path, temp_exam_engine_path, head_engine_path)` loads one TensorRT engine file for each network. A missing file raises FileNotFoundError. Pictures go in as 32-bit floats in blue, green, red from 0 to 255.

| Engine | Takes | Gives |
|---|---|---|
| first, `back_exam_engine_path` | the search picture, 1 x 3 x 255 x 255 | its numbers |
| second, `temp_exam_engine_path` | the template, 1 x 3 x 127 x 127 | its numbers, which are kept |
| third, `head_engine_path` | first the kept numbers of the template, then those of the search picture | first the scores, 1 x 2 x 15 x 15, then the boxes, 1 x 4 x 15 x 15 |

The outputs of the third come in the order in which the engine file lists them. The robot's copy speaks to TensorRT in the older way: it asks for numbered bindings (`get_binding_shape`) and starts a run with `execute_async_v2`. The public
copy names the tensors (`set_tensor_address`) and uses `execute_async_v3`, so take that way with a TensorRT of today. With which version the maker made the engine files is not recorded. They fit only the version and the kind of processor that they
were made on, so make your own from the [NanoTrack](../overview/references.md#siamtrackers-nanotrack-source) models.

### Cutting the two squares

Both squares grow with the object, by the same rule. For a box of width w and height h let `S(w, h) = sqrt((w + 0.5 (w + h)) * (h + 0.5 (w + h)))`, and let `s = round(S(w, h))`, both in pixels.

- `init(img, bbox)` takes (x, y, w, h). It remembers the middle (x + (w - 1) / 2, y + (h - 1) / 2) and the size (w, h). The template is a square of side s around the middle, scaled to 127. The second engine turns it into the numbers that are kept.
- `track(img)` works s out again from the remembered size. It cuts a square of side `round(s * 255 / 127)` around the last middle, scales it to 255 and hands it to the first engine. After the steps below it returns `(score, [x, y, w, h])`, the box cut to whole numbers.

A square of side L around (cx, cy) begins at the whole number `floor(cx - (L + 1) / 2 + 0.5)`, likewise for y. Where it reaches outside the picture it is filled with the average color of the first picture, each of its three numbers without the fraction. The square is scaled with `cv2.resize` in its default way, linear interpolation.

### From the scores to the new box

The highest score alone does not win. The method lowers the score of a box whose size or shape differs from the last one, and gives more weight to places near the last one. One pixel of the original picture is `q = 127 / s` pixels of the search picture; w and h are the remembered size.

1. The 15 x 15 places have the coordinates -56, -48, ... 56 in x (along a row) and in y, in pixels of the search picture from its middle.
2. The score p of a place is the second of its two numbers after a softmax over the two (which turns them into shares that add up to 1).
3. The four numbers l, t, r, b of a place at (px, py) mean a box from (px - l, py - t) to (px + r, py + b). Call its middle (bx, by) and its size (bw, bh).
4. With `big(v) = max(v, 1 / v)`, the change of size is `c = big( S(bw, bh) / S(q w, q h) )` and the change of shape `a = big( (w / h) / (bw / bh) )`. The penalty is `k = exp(-(a c - 1) * 0.16)`.
5. The place with the largest `k p (1 - 0.46) + 0.46 W` wins. Here W is the window, a weight that is largest in the middle: the product of two Hann windows of 15 points (`numpy.hanning`), one for x and one for y.
6. With `g = k p * 0.34` of this place, the new middle is the old one plus (bx / q, by / q), and the new size `(1 - g)` times the old one plus g times (bw / q, bh / q).
7. The middle is cut to the picture, the size to at least 10 and at most the picture. Both are remembered. The returned box begins at middle less half the size, and the returned score is p, without penalty and window.

These are the settings behind the numbers in the steps:

| Setting | Value | Stands in |
|---|---|---|
| context amount | 0.5 | S, how much around the object is cut out with it |
| size of template, search picture, result | 127, 255, 15 | the squares, and the places |
| step between points | 8 pixels | step 1 |
| penalty | 0.16 | step 4 |
| influence of the window | 0.46 | step 5 |
| learning rate | 0.34 | step 6 |

One detail differs from the public file: the maker's copy rounds s also in `track`.

`llm_control` imports only `Tracker`. The module's other names are the parts of it, such as `TRTEngine(engine_file_path)` for one engine file and `Config` with the settings above, and two unused aids for measuring times, `timer` and `StopWatch`. Yours may shape these as it likes.

How this is known: the examined robot's `tracker.py`, compared with the public project; `container-python.txt` for what is missing. The public
copy of the maker's file differs only in how it calls TensorRT, for a later version of it.

## The unused hand finder: `app.model`

This is the second module to leave out. Three files in `app/model` find hands with two ONNX networks. No program imports them; the app's hand programs use MediaPipe instead. They come
from [the project of PINTO0309](../overview/references.md#pinto0309-hand-gesture-source), under the license Apache-2.0. If you want them, take them from there.

The maker's copies differ from the public ones in little:

- `utils.py` is the public `utils/utils.py`, byte for byte, and the two model files are the public ones.
- `palm_detection.py` and `hand_landmark.py` have other import lines (`app.model.utils`), and take the model file from their own folder instead of a relative path.
- Both classes run their network once on a black picture of 224 x 224 when they are made, so that the first real picture is not slow.
- `HandLandmark` [mixes up two hands](#the-hand-point-finder-mixes-up-two-hands), a fault that the public file does not have.

The work is done in two calls. The first finds the palms in a picture; your program cuts them out and hands them to the second, which finds the points.

| Call | Takes | Gives |
|---|---|---|
| `PalmDetection(model_path, score_threshold=0.60, providers)` then `(image)` | a picture in blue, green, red | one row per palm: size of the square around the hand as part of the picture's longer side, turn in radians, and its middle as parts of width and height |
| `HandLandmark(model_path, class_score_th=0.50, providers)` then `(images, rects)` | a list of cut-out palms, and rows (cx, cy, width, height, degrees) in pixels of the whole picture | 21 points (x, y) per hand in pixels, and rows (width, height, mark), mark near 0 for a left and near 1 for a right hand |

Both use the graphics processor if ONNX Runtime can: the default of `providers` is `CUDAExecutionProvider`, then `CPUExecutionProvider`. The default of `model_path` is the model file beside the module, `palm_detection_full_inf_post_192x192.onnx` or
`hand_landmark_sparse_Nx3x224x224.onnx`.

### The tools in `app.model.utils`

The third file holds nine functions. The two classes use only the first two. The others are for the program that cuts the palms out, which the maker never wrote. A `rect` is a row (cx, cy, width, height, angle in degrees) in pixels, and sizes and corners are cut to whole pixels.

| Call | Gives |
|---|---|
| `normalize_radians(angle)` | the angle brought into -pi to pi |
| `keep_aspect_resize_and_pad(image, resize_width, resize_height)` | the picture scaled to fit and centered on black; and the scaled picture alone |
| `pad_image(image, resize_width, resize_height)` | the picture centered on a black one of at least this size, not scaled |
| `is_inside_rect(rects, width_of_outer_rect, height_of_outer_rect)` | true or false for each `rect`: whether all of the turned rectangle lies in the picture |
| `bounding_box_from_rotated_rect(rects)` | for each `rect` the upright one around it, with angle 0 |
| `image_rotation_without_crop(images, angles)` | each picture turned by the whole degrees, on a picture large enough to hold it |
| `crop_rectangle(image, rects)` | a list of cut-outs for upright `rects`; those that reach outside the picture are left out |
| `rotate_and_crop_rectangle(image, rects_tmp, operation_when_cropping_out_of_range)` | a list of cut-outs for turned `rects`, each turned upright. The last argument is `padding` (add black around the picture first) or `ignore` (leave out those that reach outside) |
| `rotated_rect_to_points(cx, cy, width, height, rotation)` | the four corners, for drawing; here the angle is in radians |

The angle of a `rect`, and that of `rotated_rect_to_points`, turns **clockwise** in the picture. `image_rotation_without_crop` hands its angle to `cv2.getRotationMatrix2D`, so there a positive angle turns the picture **counterclockwise**. That is why a cut-out turned by the angle of its `rect` stands upright. Six more details fix the pixels:

- Scaling uses `cv2.resize` with linear interpolation, and turning `cv2.warpAffine` with linear interpolation and black outside. The new width and height, `w |cos| + h |sin|` and `h |cos| + w |sin|`, are cut to whole numbers, and the point (w // 2, h // 2) comes to the middle.
- A `rect` whose middle lies outside the picture is not inside. Otherwise its corners from `cv2.boxPoints` are cut to whole numbers and may lie from 0 up to and including the width and the height. The answer is an array of true and false.
- The upright `rect` comes from the same cut corners. Its middle is half their sum, cut to a whole number. The rows are an array of 32-bit floats.
- `rotated_rect_to_points` gives a list of four lists of two whole numbers, in the order lower left, upper left, upper right, lower right for the angle 0.
- `padding` adds black until the picture is a square of side `2 (int(sqrt(W W + H H)) + 2)`, and moves the `rects` along.
- Any word but `padding` and `ignore` does neither of the two and raises no error. The cut-outs outside the picture are then missing, and the rest are cut with the sizes of the wrong `rects`. Raise a ValueError in yours.

### If you write it yourself

This is what lies around the two networks. Both prepare a picture alike:

1. Scale it so that it fits the network's square, 192 or 224 pixels, and put it in the middle of a black one.
2. Exchange blue and red, and divide by 255.
3. Hand it over as 1 (or N) x 3 x side x side in 32-bit floats.

The **palm network** returns one row of eight numbers per palm: score, middle x, y and size of the palm, then x and y of two points of the hand, k0 and k2, all as parts of the square. From a row to the answer:

1. Drop rows with a score not above the threshold, or without size.
2. The turn is `rotation = pi/2 - atan2(-(k2y - k0y), k2x - k0x)`, brought into -pi to pi.
3. The square around the hand is 2.9 times the size of the palm. Its middle lies half a palm further along the turn: `x + 0.5 size sin(rotation)`, `y - 0.5 size cos(rotation)`.
4. Turn y from a part of the square into a part of the picture's height H, `(y * longer side - |H - W| // 2) / H`, with W the width. x is not turned back, so the class is right only for pictures at least as wide as high.

The **point network** has three outputs in this order: 63 numbers per hand (21 times x, y, z in pixels of the 224 square), a score, and the mark for left or right. The points then go back into the whole picture:

1. Drop hands with a score not above the threshold.
2. Take off the black border, divide by the scale, and cut to whole pixels. The points now lie in the cut-out palm.
3. Turn them clockwise in the picture by the whole degrees of `rects` about the middle of the cut-out. That undoes the turn that made the cut-out upright.
4. Shift them so that the middle of the turned cut-out lies at (cx, cy) of `rects`.
5. Width and height of the turned cut-out are the first two numbers of the second result.

The points are an array N x 21 x 2 of 32-bit whole numbers. If nothing is found, both classes return empty arrays of one dimension, of the shape (0,), so test the length before you take a column. Hand `HandLandmark` at least one cut-out, because the network cannot run on none (inferred).

How this is known: the files were compared line by line, and by checksum, with the public project on 2026-12-29.

## Check your copy

These tests tell a wrong copy from a right one. They need no robot and no camera, and nothing moves.

### Names, models and drawings

The first five rows test `position_change_detect`, the next two `obj_loader`, the next two `mediapipe_visual`, and the last three the unused `app.model.utils`.

| Test | Expected |
|---|---|
| `calculate_e_distance((0, 0), (0, 8.5))`; with 9.5 | 8; 10 |
| `position_reorder` of `[['red1', (100,100)], ['red2', (200,100)], ['blue1', (50,50)]]` after `[['red2', (103,104)], ['blue1', (300,300)]]` | `[['red2', (100,100)], ['red1', (200,100)], ['blue1', (50,50)]]` |
| the same of `[['red1', (0,0)]]` after `[['red1', (10,0)]]` | an empty list, since 10 is not less than 10 |
| the same after `[['red1', (9,0)]]` | `[['red1', (0,0)]]` |
| `position_reorder` with a last object `red1` at (0, 0) and the distance 10, for a present `red1` at (0, 9.4); at (0, 9.6) | kept; an empty list, because 9.6 is rounded to 10 |
| `OBJ` of a file with `v 1 2 3`, `vn 0 1 2`, `f 1/1/1 2//1 1` | `faces` is `[([1, 2, 1], [1, 1, 0], [1, 0, 0])]` |
| the same with `swapyz=True` | `vertices` `[(1.0, 3.0, 2.0)]`, `normals` `[(0.0, 2.0, 1.0)]` |
| `draw_hand_landmarks_on_image` with a hand marked `Left` | the picture says `Right`. In the original the result object says so too afterwards; yours may leave it as it was |
| `visualize` with the score 0.9 and no name | the text ` (0.9)`, with a blank in front |
| `rotated_rect_to_points(100, 50, 40, 20, 0)`; with the angle 0.5 | `[[80, 60], [80, 40], [120, 40], [120, 60]]`; `[[77, 49], [87, 31], [122, 50], [112, 68]]` |
| `bounding_box_from_rotated_rect` of (100, 50, 40, 20, 30) | (99, 49, 45, 37, 0) |
| `keep_aspect_resize_and_pad` of a picture 640 x 480 to 192 x 192 | the scaled picture is 192 x 144 and lies in rows 24 to 167 |

### The two followers

For `track_anything` use the gains (0.1, 0, 0) and (0.002, 0, 0), a picture 640 wide, and a stand-in for the tracker that returns the box given, as x, y, width, height:

| Box | Its middle | Speed ahead, m/s | Turning rate, rad/s |
|---|---|---|---|
| 310, 290, 20, 20 | (320, 300) | 0 | 0 |
| 10, 271, 20, 20 | (20, 281) | 0 | 0.126 |
| 190, 270, 20, 20 | (200, 280) | 0.03 | 0.054 |
| 285, 320, 20, 20 | (295, 330) | -0.03 | 0.016 |
| 630, 290, 20, 20 | (640, 300) | 0 | -0.122 |
| 100, 290, 51, 20 | (125.5, 300) | 0 | 0.0838; with 0.084 you cut the middle to whole pixels |
| 0, 271, 40, 20 | does not count, because x is 0 | 0 | 0, and the text of step 2 stands in the picture |
| none | -- | 0 | 0 |

With the second box, `get_target` must return (10, 271, 20, 20) beside the picture, not (10, 271, 30, 291).

To test the mouse, make the object with `use_mouse=True`, let the stand-in return the second box, and call `onmouse` yourself. Call `track` after each line:

| Mouse event | What `track` draws | Its answer |
|---|---|---|
| none yet | nothing | 0, 0 |
| left button down at (50, 60) | a frame from (50, 60) to (50, 60) in 0, 255, 255 | 0, 0 |
| moved to (30, 90) | a frame from (30, 60) to (50, 90) in 0, 255, 255 | 0, 0 |
| left button up at (20, 100) | a frame from (20, 60) to (50, 100) in 0, 0, 255; the tracker is given 20, 60, 30, 40 | 0, 0 |
| none | the frame of step 3 of [one step](#one-step), and the filled circle | 0, 0.126 |
| left button down and up elsewhere | the same | 0, 0.126 |
| right button down | nothing | 0, 0 |

Then call `stop()` and go on. The rows show that a box is lost after `stop()`, and that `set_track_target` brings the mouse back:

| Step | What `track` draws | Its answer |
|---|---|---|
| right button down, then left button down at (50, 60) | a frame of size 0 in 0, 255, 255 | 0, 0 |
| left button up at (90, 90) | a frame from (50, 60) to (90, 90) in 0, 0, 255 | 0, 0 |
| none | nothing | 0, 0 |
| `set_track_target((1, 1, 5, 5), picture)` | the frame of step 3, and the filled circle | 0, 0.126 |
| right button down | nothing | 0, 0 |
| left button down at (50, 60), `track`, up at (90, 90) | the frame in 0, 0, 255 | 0, 0 |
| none | the frame of step 3, and the filled circle | 0, 0.126 |

For the TensorRT follower a box of 100 x 50 gives a template square of 148 and a search square of 297 pixels.

How this is known: the name keeper, the model reader and `track_anything` were run on a PC on 2026-12-29, the last with a stand-in for OpenCV's tracker. The hand tools were run too, with OpenCV's corners worked out by formula. The two texts of `mediapipe_visual` follow from the code.

## What it must copy to stay compatible

The original examples rely on these answers, odd as some of them are:

- `position_reorder` changes the list it is given, reads one digit at the end of a name, and returns an empty list if nothing kept its place.
- `ObjectTracker` returns three values, the picture last, and needs a logger.
- The points of a face in `OBJ` count from 1, because `ar` subtracts it.

## What a rebuild should not copy

No example depends on these faults, so repair them:

- The iterators in `texcoords` become lists.
- `draw_hand_landmarks_on_image` exchanges the words in a copy, not in the result object. No program notices the difference.
- The opposite signs of the small and the fixed speeds in `ObjectTracker` are most likely a slip (inferred). They show only with other gains than those of `vllm_track`.

The worst fault stands in the hand finder, and it shows as soon as more than one hand is seen:

<!-- BEGIN GENERATED problems page=rebuild/maker-libraries-picture-helpers.md -->
### The hand point finder mixes up two hands

- **Affects:** the class HandLandmark of `app.model.hand_landmark`
- **What you see:** If one of several palms is judged not to be a hand, the points of the others are placed with the wrong box and scale. Every hand also gets the left or right mark of the first.
- **Why:** The maker's copy sorts out the rejected hands in some of its lists only, and reads the mark of the first hand for all. The public project it comes from does neither.
- **What to do:** Take the file from the public project, or hand over one palm at a time. None of the maker's programs uses the class.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/app/app/model/hand_landmark.py; [pinto0309-hand-gesture-source](../overview/references.md#pinto0309-hand-gesture-source) section "model/hand_landmark/hand_landmark.py"
<!-- END GENERATED -->

**Next:** [voice helpers](maker-libraries-voice-helpers.md) for the modules behind the spoken commands, or
[example programs: shape sorting and volume](example-programs-shapes-and-volume.md) for the programs that use the steady names.

## Open questions

What is open here concerns only the object follower: whether it runs on the examined robot, and how fast. Everything else on this page can be built and tested without the answer.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Following a marked object:** with the robot's programs stopped, run `ObjectTracker` on a recorded picture sequence in the container and enter whether OpenCV loads the two model files and how many pictures a second it follows. Nothing moves.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code)): src/app/app/model/hand_landmark.py
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source))
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([details](../overview/references.md#pinto0309-hand-gesture-source)): section "model/hand_landmark/hand_landmark.py"
- [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([details](../overview/references.md#siamtrackers-nanotrack-source))
  - section "NanoTrack/models/nanotrackv2"
  - section "NanoTrack/nanotrack/tracker"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
