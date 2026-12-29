<!--
title: "Example programs that carry objects: picking a block"
description: "How the carrying examples see, approach, grip and put down a block -- the state of automatic_pick and intelligent_pick, picture search, walking law, place formulas, arm poses, constants, tests."
part: rebuild
status: draft
order: 87
group: Examples, voice and large models
-->
# Example programs that carry objects: picking a block

The two picking programs, `automatic_pick` and `intelligent_pick`, walk the robot up to a colored block, take it with the gripper and later put it down.
The [transport programs](example-programs-transport.md) depend on them: they bring the robot to a place on the map and then call a picking program. The
picking program itself only decides. It reads the camera, and has the maker's walking, arm and servo programs do the moving. What you make here is software only. Remember one thing: the robot walks until the block appears at a stored pixel, and the arm then grips at that pixel, not at the block.

This page rests on the maker's code, read completely, as it is on the examined robot; nothing was seen running. The expected numbers were
worked out on a PC. How well the original grips is therefore not known. The two programs are nearly the same, so the page describes one and names each difference. The maker's public `automatic_pick` [differs in a few points](#how-the-public-automatic_pick-differs) from the robot's.

Read first: [the programs, their files and interfaces](example-programs-transport.md), which holds every topic, service and launch argument used here.

Do not take this page for the description of the spoken programs' [pick-up program](large-model-programs-the-pick-up-program.md). That one is also called `automatic_pick` and goes through the same phases, but it learns its color from a mark in the picture, walks by other numbers and lies in the package `large_models_examples`.

<!-- BEGIN GENERATED hazards page=rebuild/example-programs-transport-picking.md -->
- HAZARD: **The picking examples can grip into the robot itself or walk on blindly.** Do not start `automatic_pick.launch.py`, `intelligent_pick.launch.py` or the transport launch files of the package example unattended, near an edge, or with fingers near the arm. If no distance is measured at the wanted pixel, the arm is sent to the last place, which before the first grip is its own foot. If the depth pictures stop for a second, the part that steers the robot ends and the legs go on at the last velocity. They also go on when the color pictures stop. Stay beside the robot on a clear floor, and check first that the depth picture shows values at the block. To recover: Press Ctrl+C in the terminal of the launch file, which ends the walking and servo programs too, and support the robot. If the arm presses against the body, hold the robot and switch it off. Read from the code; not tried. (Known by: Hiwonder's code.)
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows what a picking program does between two requests. One branch is a pick with its three phases of walking, `approach`, `align` and `adjust`; the other is the shorter way of putting down.

```mermaid
flowchart TB
  W(["waiting for a request"]) -->|pick is called| A["approach:<br/>walk to the wanted pixel"]
  A -->|patch at the pixel| L["align:<br/>turn square to the block"]
  L -->|sides square| J["adjust:<br/>check the place again"]
  J -->|patch outside 30 pixels| R["walk again"]
  R -->|patch at the pixel| J
  J -->|block still in place| G["grip"]
  W -->|place is called| C["walk to a colored patch<br/>(unless place_without_color)"]
  C --> P["put down"]
  G -->|next goal sent| E(["waiting again"])
  P -->|block released| E
```

How this program is joined to the camera, the navigation and the other programs is drawn on [the page of the four programs](example-programs-transport.md).

## How it works

Follow one red block. The transport program calls `/automatic_pick/pick`, a service, which is a request with a reply. Both picking programs answer it, because both are
nodes (running ROS programs) with the name `/automatic_pick`. The program puts the legs into the stance for the approach, and from then on searches each color picture for the largest red patch.

The next drawing shows such a picture. The block lies ahead and to the left, so its patch appears above the wanted pixel and to the left of it.

![The camera picture with a red patch at 200, 150 and the wanted pixel at 332, 318, and what each difference makes the robot do](../images/example-programs-transport-picking/patch-and-wanted-pixel.svg)

The program turns the height difference, here 168 pixels, into a speed ahead, and the sideways difference, here 132 pixels, into a turning speed. It sends both to the walking
program (`/controller`), picture after picture. Once both differences are inside the tolerance the speeds become 0. Now the
program looks at the angle of the patch and turns the robot while it steps sideways, until the block's sides stand square in the picture.

After a row of quiet pictures the program reads the distance at the wanted pixel and works out one point in the arm's coordinates. It ends the walk with a stance. Then it asks the arm
calculation (`/arm_kinematics`) for the servo positions that reach the point, and sends them to the servo program (`/controller_manager`). The arm swings to the side, goes down, closes and lifts. At the end the picking program sends the transport program the next goal.

This has three consequences. The camera and the arm take turns, so nothing corrects the grip once the arm moves. A wrong distance goes
straight into the arm, because no step checks whether the point makes sense. And nothing on the way ends the walk except the stance before the grip: if the pictures stop first, the legs go on.

How this is known: Hiwonder's code. The speeds of the drawing are worked out with the [formulas below](#walking-to-the-block).

## What you need

You need the software versions, the settings file with the wanted pixels, the color limits and the block that are listed on
[the page of the four programs](example-programs-transport.md#what-you-need). For a pick the arm calculation must be running. For its end you also need a transport program, or a stand-in for
its service `/navigation_transport/place`, because the picking program [waits for it without a time limit](example-programs-transport.md#interfaces-of-the-picking-programs).

## What the program remembers

Walking needs a decision for every picture, while the waits of a grip add up to several seconds. So the program does three things side by side:

- The **callbacks**, functions that ROS calls when a message or a request arrives, only store pictures and set marks.
- The **picture thread** takes one color picture at a time and steers the legs.
- The **action thread** watches the marks, looks every 10 ms, and runs the slow arm sequences. If several marks are set, it takes *find* first, then *grip*, then *put down*.

Five marks, each true or false, pass the work from one to the other. The names are this page's own:

| Mark | Set by | Acted on by | Cleared |
|---|---|---|---|
| *find* (`intelligent_pick` only) | the service `find` | action thread | at the end of the find sequence; by `pick` and `place` |
| *seeking the block* | the service `pick` | picture thread | when the grip begins |
| *grip* | the picture thread, when the block is in place | action thread | at the end of the grip; by every service |
| *seeking the put-down place* | the service `place` | picture thread | when the putting down begins |
| *put down* | the picture thread | action thread | at the end of the putting down; by every service |

Color pictures, depth pictures and camera data each wait in a queue of two; when one is full the oldest entry is thrown away. The program also keeps the wanted pixel, the tolerance, the phase, two counters
and the last place that it worked out. Until the first `pick` the wanted pixel is 320, 308. It has no use but the two yellow lines in the picture.

How this is known: Hiwonder's code.

## The four orders to the legs

Besides velocities, the program sends the legs only stances: named places for the six feet with a [height of the body](walking-program-leg-geometry.md#the-built-in-stances). Four orders occur, and the rest of the page uses these names for them:

| Name on this page | Message | What it does |
|---|---|---|
| standard stance | `Traveling` with `gait` -2, `time` 2.0, `steps` 0 | takes `DEFAULT_POSE` in 2 s; this is what ends a walk |
| approach stance | `CmdParam` with `pose` `DEFAULT_POSE`, `gait` 2, `height` 10, `period` 1.0 | the same height of the body; later velocity commands lift the feet by 10 mm |
| middle stance | `CmdParam` with `pose` `DEFAULT_POSE_M`, `gait` 2, `height` 20, `period` 1.0 | body 25 mm higher; feet lifted by 20 mm; `intelligent_pick` only |
| high stance | `Traveling` with `gait` -1, `time` 2.0, `steps` 0 | takes `SLAM_POSE`, body 30 mm higher; `automatic_pick` only |

`Traveling` goes out through the class `ControllerClient` with the client's defaults for the other fields: stride 30, height 15, `interrupt` true. `CmdParam` goes to `/step_controller/cmd_param`.

How this is known: Hiwonder's code. What the walking program does with each message is on [walking program: commands](walking-program-commands.md#take-a-stance).

## Start, requests, pictures and stop

These are the steps in the order in which they can be seen from outside.

### At the start

The arm and the legs can already move here, before anything is asked of the program.

1. Create the interfaces, wait for `/controller/set_pose_1` (inside `ControllerClient`) and for the servo program.
2. `automatic_pick` only: send the arm to pose B of the [table of arm poses](#arm-poses), servo 24 at 700, in 1 s, and at once the standard stance; then wait 2 s. `intelligent_pick` leaves the arm as the launch file puts it, in the stored pose `slam`, [which fits the wanted pixel no better](example-programs-transport-repairs.md#one-looking-pose).
3. If the launch argument `debug` is the word `pick` or `place`, run the steps under [storing the pixel](#storing-the-pixel-with-debug) up to and with the order to pick or place.
4. Start the two threads, then offer the service `init_finish`. Only now do the callbacks run, so pictures and service calls are handled from here on.

### When `find` is called

Only `intelligent_pick` has this service. Its transport program calls it first, to look for the printed tag that decides where the block goes.

1. Set the parameter `status`, by which the transport program follows the work, to `get_target`.
2. Clear *grip*, *put down*, the counters and both walking controllers. Set *find* and reply.

The two *seeking* marks are not touched. So a `find` during an approach does not end the approach: the legs are steered while the arm looks for the tag. The transport program never calls it then. In a rebuild clear these marks too.

### When `pick` is called

The service only prepares the approach; the walking begins with the next picture.

1. Set `status` to `start_pick`. Send the approach stance. Wait 2 s; every callback of the node waits with it, also the pictures.
2. Read the parameter `pick_stop_pixel_coordinate` as the wanted pixel (X, Y). Set the tolerance to 20 pixels.
3. Clear *find*, *grip*, *put down*, both counters and both walking controllers. Set the phase to `approach` and the color to red.
4. Set *seeking the block* and reply with success. The reply comes 2 s after the call and before the robot has walked a step.

### When `place` is called

The steps are those of `pick` with other values: `status` `start_place`, the parameter `place_stop_pixel_coordinate`, a tolerance of 30 and the mark *seeking the put-down place*. The color
is red in `automatic_pick` and blue in `intelligent_pick`. The phase and counters are not used and not reset. Neither `pick` nor `place` clears the *seeking* mark of the other, and with both set the block comes first. What the robot then does, and what a copy should do,
is on [what to repair](example-programs-transport-repairs.md#requests-at-the-wrong-moment).

### On each picture

The picture thread repeats these steps for as long as the program runs; the marks decide whether the picture is also used for walking.

1. Wait up to 1 s for a color picture; without one, wait again. Nothing is sent to the legs meanwhile, so a walk goes on.
2. If *seeking the block* is set, run [the approach](#walking-to-the-block). Otherwise, if *seeking the put-down place* is set, look at the launch argument `place_without_color`. If it is true, set *put down* at once.
   If not, run [the approach to the put-down place](#walking-to-the-put-down-place).
3. Draw a yellow vertical line at X and a horizontal one at Y of the wanted **pick** pixel, 2 pixels thick, also while placing.
4. Show the picture in a window with the title `automatic_pick` (in both programs) if `enable_display` is true, and publish it. No key has an effect.

### At stop

Nothing is sent. The code holds a farewell pose and a stop command, but no path leads there. The legs stop all the same if you press Ctrl+C in the launch file's terminal, because that ends the walking program too (inferred).

How this is known: Hiwonder's code.

## Finding the colored patch

Both approaches begin with the same search. It returns a center (x, y) in whole pixels of the 640 x 400 picture and an angle in degrees, or -1, -1, -1 if it finds nothing.
It compares colors in Lab, a form with one number for lightness and two for color.

1. Shrink the picture to 320 x 200 with nearest-neighbor sampling. Blur with a Gaussian of 3 x 3 and sigma 3. Turn it into Lab (`COLOR_BGR2LAB`).
2. Mark the pixels within the [limits of the color](example-programs-transport.md#files-and-commands). Erode once and dilate once with a full 3 x 3 square.
3. Find the outer outlines, with every point kept, and take the one with the largest area (`get_area_max_contour`, threshold 10). An area of 10 square
   pixels or less in the small picture counts as nothing.
4. Lay the smallest turned rectangle around it (`minAreaRect`). The angle is the third value that OpenCV returns, above 0 and up to 90.
5. Cut its four corners to whole pixels, scale them by 2 in both directions, draw them in yellow (0, 255, 255), 2 pixels thick.
6. The center is the mean of the first and third corner, cut to whole pixels, drawn as a filled yellow circle of radius 5.

The search knows only color and area. So a larger red thing in view is taken for the block, whatever its shape.

How this is known: Hiwonder's code. The angle range is that of OpenCV since version 4.5.1; the examined robot loads 4.12.0.

## Walking to the block

The place of the patch now has to become a movement. This walking law is the heart of the picking programs and runs once for each picture while *seeking the block* is set. It has three phases. In `approach` the robot walks and turns
until the block lies at the wanted pixel. In `align` it turns in place. In `adjust` the walking is checked once more with a wider tolerance.

### The pictures it takes

Before the search the program takes one entry from the camera data queue and then one from the depth queue. It waits up to 1 s for each, also when *grip* is already set. `automatic_pick` does so only if the
variable `DEPTH_CAMERA_TYPE` is `aurora`, the word for the robot's own depth camera.

It takes the oldest entry and compares no times, so the depth picture can be a picture or two away from the color picture. By then the robot stands still, though, when the distance counts.

### The steps for one picture

Let (x, y) be the center found, (X, Y) the wanted pixel, D the tolerance, and `n_still` and `n_square` two counters that start at 0. All
speeds of one picture go out together in one `Twist`, the velocity message on `/controller/cmd_vel`, whose other fields are 0.

1. If no patch was found (x is not above 0), send a `Twist` of zeros. By the walking code the robot then steps on the spot; it does not search.
2. If |y - Y| <= D take y = Y. If |x - X| <= D take x = X.
3. In any phase except `align`, work out the forward speed v and the turning speed w from the [table below](#from-pixels-to-speeds). In `align` the last v and w stay, and both are 0.
4. If v or w is not 0: cut `n_square` to at most 10, set `n_still` to 0, send v as `linear.x` and w as `angular.z`. Done.
5. If both are 0, add 1 to `n_still`. Up to a value of 5, send zeros. Done.
6. Above 5, set `n_still` back to 5 and the phase to `align`. Then, with N the number of square pictures wanted:
   - **`n_square` < N:** with the angle a, add 90 if a < 40; if |a - 90| <= 1 take 90. Work out `o = 0.015 * (90 - a)`. If a is 90, add 1 to `n_square` and send zeros.
     Otherwise add 1 to `n_square` if |o| <= 0.038 and set it to 0 if not, and send
     `linear.y = -0.6 * sin(o / 10)` in m/s (o / 10 taken in radians) and `angular.z = o / F` in rad/s.
   - **N <= `n_square` <= 20:** set D to 30, add 1 to `n_square`, set the phase to `adjust`, send zeros.
   - **Above 20:** set `n_square` to 0, work out [the place of the block](#from-a-pixel-to-a-place-for-the-gripper), set *grip*, send zeros.

Only two numbers of the walk differ between the programs:

| Constant | `automatic_pick` | `intelligent_pick` |
|---|---|---|
| N, square pictures before `adjust` | 10 | 5 |
| F, divisor of the turning speed in `align` | 3 | 2 |

### From pixels to speeds

Each speed is a small fixed amount plus a gain times the difference in pixels. The gains are pure factors, because the controllers (class `PID` of [`sdk.pid`](maker-libraries.md#controller-sdkpid)) have no I or D part.

| | Forward speed v (m/s) | Turning speed w (rad/s) |
|---|---|---|
| Work out first | `s = 0.007 + 0.0028 * (Y - y)` | `q = 0.03 + 0.003 * (X - x)` |
| Usual speed | `v = s / 7` | `w = q / 3` |
| Far from the pixel | 0.02 if s > 0.1; -0.02 if s < -0.1 | 0.2 if q > 1; -0.2 if q < -1 |
| Close to the pixel | 0 if \|s\| <= 0.0075 | 0 if \|q\| <= 0.038 |

### What follows from these numbers

- **The robot favors ahead and left.** The added 0.007 and 0.03 make it a little faster ahead than back and to the left than to the right. To the right the tolerance is really 22 pixels at
  the first approach, because -0.036 still counts as 0.
- **A block at 45 degrees does not confuse it.** The angle limit is 40 instead of 45, which keeps such a block from making the robot turn to and fro.
- **A pick takes at least 27 pictures.** A block already in place is gripped at the 27th picture, about 2 s after the reply, if the program keeps up with 13.5 pictures a second.
- **The block is squared only once.** If the robot has to walk again in `adjust`, `n_square` stays at N or above by the steps 4 and 6, so the angle is not looked at again.

### When `grip` is set, and when the last zeros go out

The action thread sees the mark *grip* within 10 ms and takes the standard stance that ends the walk. But in both programs the `Twist` of zeros of that picture goes out after the mark. If it reaches the walking
program after the stance, the robot steps on the spot during the whole grip (inferred). In a rebuild work out the place, send the zeros, and set *grip* last. The same holds for *put down*.

`intelligent_pick` is more exposed to this. It sets *grip* before it reads the distance and asks the arm calculation, `automatic_pick` only when the place is known.

While *grip* is already set but the action thread has not yet cleared *seeking the block*, the picture is not searched. `intelligent_pick` then still sends a `Twist` of zeros, `automatic_pick` sends nothing. The same difference shows with *put down* on the way to the put-down place.

### The spoken message

`automatic_pick` with the launch argument `broadcast` plays the recording `find_target` once, at the first patch it sees after a `pick`. While it [counts pictures to store the pixel](#storing-the-pixel-with-debug) it plays nothing, so then the message comes with the first picture of the approach. It is played after the search and before the speeds, and the picture thread waits for its end. So the velocity of that picture goes out only after the sound. The robot does not walk blindly
meanwhile, because until the first patch only zeros were sent. This and the message after putting down are
`voice_play.play(<name>, language=<value of ASR_LANGUAGE>)`, so the volume is the [helper's](maker-libraries-voice-helpers.md) 80 percent.

How this is known: Hiwonder's code; the 27 pictures were counted with a program written from these steps. That the block is squared only once follows from the steps and was not seen.

## From a pixel to a place for the gripper

When the block lies still and square, the program turns the wanted pixel into a point in the arm's coordinates: x ahead, y to the left, z up, in meters.
Step 2 of the approach has replaced x and y by X and Y. Therefore **the grip aims at the stored pixel, not at the center of the block**, and an error of up to 30
pixels in the walk becomes an error of the grip. A rebuild that must grip like the original keeps this.

The way goes from the picture to the camera, from the camera to the gripper, and from the gripper to the foot of the arm. It is the way of the [depth camera examples](example-programs-depth-and-detection.md#from-a-pixel-to-the-arm), with offsets of its own:

1. Take the depth values in rows y - 5 to y + 4 and columns x - 5 to x + 4, with the borders cut to 0 to 400 and 0 to 640. Leave out values of 0 and of
   10000 or more.
2. If none is left, keep the last place; see [what not to copy](#what-a-rebuild-should-not-copy). Otherwise let d be their mean divided by 1000, rounded to three places, plus 0.015 (m).
3. Read the lens values in pixels from `/depth_cam/depth/camera_info`: `fx = k[0]`, `fy = k[4]`, `cx = k[2]`, `cy = k[5]`. The point seen by the camera (x right, y down, z ahead) is
   `Cx = (x - cx) * d / fx - 0.01`, `Cy = (y - cy) * d / fy`, `Cz = d`.
4. In the frame of the gripper (x along the gripper, y left, z up) it is `Gx = Cz - 0.101`, `Gy = -Cx + e`, `Gz = -Cy + 0.045`, with e = 0.011 in `automatic_pick` and
   0.018 in `intelligent_pick`.
5. Ask `/arm_kinematics/get_current_pose` where the gripper is. With the turn R of its quaternion and its position P, the place is `R * G + P`. The quaternion goes into
   `xyz_quat_to_mat` as (w, x, y, z). The original does not look at the field `solution` of the answer. If that is false, the answer holds P = 0 without a turn, and the place is wrong by the whole reach of the arm. In pose A
   every joint is within its range, so this does not happen there (inferred). A copy [does not grip then](example-programs-transport-repairs.md#time-limits).
6. Log the word `stop` and right after it the place, x, y and z in meters. In `automatic_pick` this is the place before its [corrections](#grip).

The constants 0.015, 0.01, 0.101, e and 0.045 are the maker's measured or tuned offsets in meters. Which error each one corrects is told only for the 0.01, the distance
between the color lens and the depth lens.

The lens values in step 3 are a trap, because the camera publishes [the values of another lens](../hardware/depth-camera.md#known-limits) with the depth picture. A rebuild for compatibility uses them all the same, because the offsets were tuned with them (inferred).

How this is known: Hiwonder's code. The axes of the gripper are those of the [arm calculation](manipulator-kinematics-program.md).

## The arm sequences

Now the action thread takes over. It runs each sequence below from top to bottom and sends each pose as one message with a move time; "wait" is the pause after sending. No step asks whether
the arm has arrived, so the waits are part of the specification.

### Arm poses

The sequences are built from seven fixed poses. The numbers are servo positions in [counts](manipulator-kinematics-program.md#counts-and-angles), about 4.17 to a degree, for servos 19, 20, 21, 22, 23 from the foot of the arm to the wrist. Servo 24, the gripper, is given
where the pose is used; a higher number [opens it further](../hardware/mechanical.md#opening-of-the-gripper). The right columns say where the gripper then is by the arm calculation.

| Pose | Servos 19 to 23 | Purpose | x, z of the gripper (m) | Tilt down |
|---|---|---|---|---|
| A | 500, 700, 155, 70, 500 | looking pose; also the pose for carrying | 0.098, 0.190 | 48.0 |
| B | 500, 700, 85, 150, 500 | looking pose of `automatic_pick` at its start | 0.120, 0.179 | 45.6 |
| C | 500, 150, 350, 280, 500 | storing the pick pixel: gripper at the floor | 0.170, -0.002 | 82.8 |
| D | 500, 110, 430, 390, 500 | putting down | 0.269, 0.040 | 46.8 |
| E | 500, 220, 290, 280, 500 | grip at a fixed place | 0.172, 0.024 | 80.4 |
| F | 500, 700, 15, 215, 500 | folded after the fixed grip | 0.129, 0.156 | 46.8 |
| G | 500, 750, 240, 160, 520 | looking level for a tag | 0.100, 0.332 | -6.0 |

The place of pose D comes from the [formulas](manipulator-kinematics-program.md#from-angles-to-a-place) alone. The service `/arm_kinematics/set_joint_value_target` answers `solution` false for it, because the calculation accepts servo 20 only from 125 to 875. The servo itself takes 110, and the programs send the pose without asking.

x and z are in the arm's coordinates, y is 0 (within 0.01 m for G, whose servo 23 only turns the gripper), and the tilt is in degrees below level. Pose A matters most: the wanted pixel is stored in it and valid only for it.

### Grip

This sequence starts when *grip* is set. It ends with the next goal, whether or not the block was taken.

1. Clear *seeking the block*. Take the standard stance, which ends the walk; wait 2 s.
2. `automatic_pick` only: subtract 0.01, 0.02 and 0.03 m from x, y and z of the place.
3. Choose the tilt by the height z: 80 degrees if z < 0.2 m, otherwise 30. (`automatic_pick` tests before its subtraction.)
4. Call `/arm_kinematics/set_pose_target` with the place, that tilt as the pitch, `pitch_range` -180 to 180, `resolution` 1.0 and `duration` 1.0. The reply gives the positions p19 to p23, or an empty list if the arm cannot reach the place.
   Send p23 as it comes: it is 504 and not 500, because the arm calculation takes [`resolution` as a turn of the wrist](manipulator-kinematics-program.md#the-field-resolution-turns-the-wrist).
5. With a solution: servo 19 alone to p19 in 1 s, wait 1; servos 19 to 23 to p19 to p23 in 1.5 s, wait 1.5; servo 24 to 450 in 0.5 s, wait 1; pose A with 24 at 450 in 2 s, wait 2.
6. Without a solution `intelligent_pick` moves nothing. `automatic_pick` logs an error and runs the fixed grip below.
7. Clear *grip* and set `status` to `pick_finish`, whatever happened.
8. `automatic_pick`: take the high stance; wait 2 s. `intelligent_pick`: choose the [put-down place by the tag](#places-on-the-map-and-the-tag).
9. Wait for `/navigation_transport/place`, [without a time limit](example-programs-transport.md#interfaces-of-the-picking-programs), and call it with the put-down place. The reply is only logged.

**The fixed grip** takes whatever lies at one place in front of the robot. `automatic_pick` also uses it in place of steps 2 to 6 when `DEPTH_CAMERA_TYPE` is not `aurora`. The gripper is open at 700 before.

| Pose | Servo 24 | Move time (s) | Wait (s) |
|---|---|---|---|
| E | 700 | 1.5 | 2.0 |
| E | 700 | 0.5 | 0.5 |
| E | 450 | 0.5 | 0.5 |
| E | 450 | 0.5 | 0.3 |
| F | 450 | 1.5 | 1.5 |
| F | 450 | 0.3 | 0.3 |

### Put down

This sequence starts when *put down* is set. It needs no distance, because the arm always lowers to the same pose D.

1. Clear *seeking the put-down place*. Take the standard stance; wait 2 s.
2. Send the poses of the table. H is 460 in `automatic_pick` and 500 in `intelligent_pick`.
3. `intelligent_pick` only: send the middle stance.
4. Set `status` to `place_finish`. `automatic_pick` with `broadcast` plays `mission_completed`. Clear *put down*.

| Pose | Servo 24 | Move time and wait (s) |
|---|---|---|
| D | H | 1.5 |
| D | H | 0.3 |
| D | 700 | 0.5 |
| D | 700 | 0.3 |
| A | 700 | 1.5 |
| A | 700 | 0.3 |

### Find, only in `intelligent_pick`

This sequence starts when *find* is set. It lifts the camera to look for a tag and then sends the robot to the block.

1. Take the standard stance; wait 2 s.
2. Pose G with servo 24 at 700 in 2 s; wait 5 s. The camera looks level, so that a tag comes into the picture.
3. Pose A with 700 in 2 s; wait 3 s. Send the middle stance; wait 2 s.
4. Wait for `/navigation_transport/place` and call it with the place of the block. Clear *find*.

### Places on the map and the tag

The two programs get the places for these calls in different ways. `automatic_pick` uses its launch argument `place_position`. `intelligent_pick` has its places in the program. They fit only the maker's map `map_03`, so
replace them by places of your own map.

| Use | x (m) | y (m) | Roll, pitch, yaw (degrees) |
|---|---|---|---|
| place of the block | 1.95 | -1.5 | 0, 0, -90 |
| put down, tag number 1 | 0.28 | -1.67 | 0, 0, -180 |
| put down, any other number or no tag | 0.95 | -1.35 | 0, 0, 160 |

The tag number is that of the first entry of the last message on `/apriltag_detect/apriltag_info`. A message without tags erases it. The program reads the number when the grip has ended, so
the tag must be in the picture **then**, with the arm in pose A. A tag seen only while the arm looked level (pose G) has no effect, because later pictures erase it.

How this is known: Hiwonder's code. Gripper places and tilts worked out with the arm calculation.

## Walking to the put-down place

Before the arm puts the block down, the robot can walk to a colored patch as it walked to the block. It does so only with `place_without_color` false, once per picture while *seeking the put-down place* is set. The depth picture is not used.

1. Search the patch, red in `automatic_pick` and blue in `intelligent_pick`. Without one send zeros.
2. Apply the tolerance of 30 pixels and the [formulas for s and q](#from-pixels-to-speeds) of the block. The rest differs in these values:

   | Value | Block | Put-down place |
   |---|---|---|
   | Forward speed | s / 7 | s / 5 |
   | Turning speed if q is above 1 or below -1 (with the sign of q) | 0.2 rad/s | 0.33 rad/s |
   | No turning if q lies between plus and minus | 0.038 | 0.035 |

3. If v and w are both 0, set *put down* at once. There is no alignment and no second look. Otherwise send v and w.

A red patch to look for makes little sense in `automatic_pick`, because the red block in the gripper may be in the picture itself. That is a likely reason why its default is to put
down without looking (both inferred).

How this is known: Hiwonder's code.

## Storing the pixel with `debug`

Both approaches aim at a stored pixel. It depends on how the camera sits on your robot, so each robot stores its own. The programs do this themselves when the launch argument `debug` is `pick` or `place`. By the
[maker's manual, chapter 8](../overview/references.md#maker-manual-chapter-8) page 18, you start `automatic_pick.launch.py` with `debug:=pick` and put the block between the jaws when the arm has come down the first time (not tried on the robot).

The robot moves its legs and arm at once, and goes on to a real pick, so the hazard at the top of this page applies. What to prepare as a user is on [camera calibrations](camera-calibrations.md#start-the-program-that-measures-them). This is what the program does:

1. Take the standard stance (`automatic_pick`) or the approach stance (`intelligent_pick`). Wait 2 s.
2. For `pick`: pose C with servo 24 at 700. For `place`: pose D with servo 24 at 500. Both in 1.5 s, then wait 5 s. In this time you put the block between the jaws, with a stick or tongs and not with your fingers, because after the 5 s the arm moves again without a warning.
3. Pose A with 700 in 2 s, wait 2 s, then do what the service `pick` or `place` does.
4. For each picture count one, log the center of the patch, and send a `Twist` of zeros instead of the approach. So the robot steps on the spot while it counts.
5. Once the count passes the limit, take the last center as the wanted pixel and write it into the settings file. There is no averaging. `debug` ends; zeros go out for this picture too.
6. Begin the approach with the next picture. With `pick` the program then aligns and grips the block: the second descent of the manual.

The limit, and what can be stored at all, depends on the program:

| Program | `debug:=pick` | `debug:=place` |
|---|---|---|
| `automatic_pick` | stores at the 11th picture | stores nothing; see [what not to copy](#what-a-rebuild-should-not-copy) |
| `intelligent_pick` | stores at the 21st picture | stores at the 11th picture, only while `place_without_color` is `false`, as its launch file has it; needs a blue patch |

`automatic_pick` does not ask which value `debug` has once it sees a picture for `pick`: any value but false makes it store the pick pixel. `intelligent_pick` compares with the two words. So with any other word the start is a normal one in both programs, but the first `pick` of `automatic_pick` then stores a new pixel at its 11th picture.

The legs of a robot that steps on the spot stay about where they are, but
the camera sways with them, so the stored center can be some pixels off (inferred). A rebuild may stand still while it counts; no other program depends on these zeros.

The file is `/home/ubuntu/ros2_ws/src/example/config/automatic_pick_roi.yaml`, whatever `need_compile` says. It is written with `save_yaml_data`, so the lists come out one number per line.
The new value holds until the next `pick`, which reads the parameter from the start again. So start the program anew after storing.

How this is known: Hiwonder's code and Hiwonder's document.

## How the public `automatic_pick` differs

This page describes the robot's copy. If you compare your program with the maker's public one, `intelligent_pick` is the same, but expect these differences in `automatic_pick`:

| Point | Robot | Public code |
|---|---|---|
| Sideways offset e of the camera | 0.011 m | 0.018 m |
| Correction of x, y, z before the grip | -0.01, -0.02, -0.03 m | 0, +0.01, 0 m |
| `Traveling` at the start, after pose B | `gait` -2 | `gait` -1 |
| No valid distance at the wanted pixel | grips at the last place | does not grip; counts the quiet pictures again |
| `debug:=pick` | stores at the 11th picture | stores at the 21st picture |

In the public code the higher stance and its 2 s also come before `status` changes to `pick_finish`, not after it. The fourth row is the one to take over, because it avoids the grip at an old place. After the missing distance the public program is in the phase `align` with the tolerance 30, `n_still` 5 and `n_square` 0. So it squares the block once more and tries again 22 pictures later.

How this is known: both files compared line by line. The 22 pictures were counted by running the walking function of the public code alone on a PC, with stand-ins for ROS.

## Check your copy

The tests with their expected results are on a page of their own, [tests for picking a block](example-programs-transport-picking-tests.md). They follow one picture through the search, the speeds, the turning, the counting and the place of the block, and then check the order of the messages. Do them without the robot first, because with the real programs the same messages move the legs and the arm.

## What a rebuild should not copy

The worst two faults can end in a robot that walks on or an arm that pushes against the body. All were read in the code, not seen.

<!-- BEGIN GENERATED problems page=rebuild/example-programs-transport-picking.md -->
### The picking examples stop looking after one second without depth

- **Affects:** examples `automatic_pick` and `intelligent_pick` of the package example
- **What you see:** While the robot walks to the block, no new picture appears on `/automatic_pick/image_result`, and the robot goes on at its last velocity.
- **Why:** For each color picture the program waits up to 1 second for the camera data and then for a depth picture. If one does not come, an error ends the thread that steers the robot; the node itself stays. If the color pictures stop instead, the thread lives on and only waits, but it sends nothing either, so the legs go on just the same until pictures come back.
- **What to do:** End the launch file with Ctrl+C, which also ends the walking program. In a rebuild treat a missing picture of any kind the same way: catch the error, send a stop, and go on waiting.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/navigation_transport/automatic_pick.py, function pick_handle; robot:/home/ubuntu/ros2_ws/src/example/example/intelligent_transport/intelligent_pick.py, function pick_handle

### Without a valid distance the picking examples grip at an old place or inside the robot

- **Affects:** examples `automatic_pick` and `intelligent_pick` of the package example
- **What you see:** The arm folds back toward the body, or grips where the last block was.
- **Why:** If the depth picture has no value at the wanted pixel, the program keeps the last place. Before the first grip that is 0, 0, 0, the foot of the arm, for which the arm calculation does find servo positions: about 500, 758, 999, 591 and 504 for servos 19 to 23. `automatic_pick` first subtracts its corrections, and from a kept place once more each time, so its first such grip goes to -0.01, -0.02, -0.03: about 764, 830, 993, 471 and 504, with the arm turned aside by 63 degrees. At the second there is no solution, and it runs its fixed grip.
- **What to do:** At a first try put a soft support under the arm, keep both hands off the arm and the jaws, and one near the power switch. In a rebuild do not grip without a distance; look again instead.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/navigation_transport/automatic_pick.py, functions pick_handle and action_thread; robot:/home/ubuntu/ros2_ws/src/example/example/intelligent_transport/intelligent_pick.py, functions pick_handle and action_thread

### The example automatic_pick cannot store the put-down pixel

- **Affects:** `automatic_pick.launch.py` of the package example with `debug:=place`
- **What you see:** The settings file does not change. With `place_without_color:=false` the program also stops looking at pictures, with a TypeError in the terminal. With the default, the next call of `/automatic_pick/pick` stores a new pick pixel, which nobody asked for.
- **Why:** By default the program puts down at once without looking. When it does look, the line that prints the center joins two numbers in a way that Python refuses, and the error ends the thread. No code for saving follows, so `debug` also stays set, and the pick part takes any value of `debug` as the order to store the pick pixel.
- **What to do:** Write `place_stop_pixel_coordinate` into the settings file by hand, or store it with `intelligent_pick.launch.py debug:=place` and a blue patch. Do not call `/automatic_pick/pick` in a program that was started with `debug:=place`.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/navigation_transport/automatic_pick.py, functions place_handle and pick_handle
<!-- END GENERATED -->

### Smaller faults to repair

These were found in the same reading. What your program does instead, with the numbers, stands on [what to repair](example-programs-transport-repairs.md):

- **[No search and no time limit](example-programs-transport-repairs.md#time-limits).** If the block is not in view after `pick`, the robot steps on the spot until somebody ends it. The arm services are called without a look whether they exist, and `/navigation_transport/place` is waited for without end.
- **[A failed grip counts as a grip](example-programs-transport-repairs.md#what-counts-as-a-grip).** The robot then walks to the put-down place with an empty gripper.
- **[Requests are accepted at any time](example-programs-transport-repairs.md#requests-at-the-wrong-moment).** During an arm sequence a `pick` or `place` steers the legs while the arm still moves, and a second request does not end the approach of the first.
- **[Two looking poses](example-programs-transport-repairs.md#one-looking-pose).** `automatic_pick` looks with pose B after its start, and `intelligent_pick` with whatever pose the arm is in, but the pixel is stored in pose A.
- **[A missing patch is stored](example-programs-transport-repairs.md#storing-the-pixel).** `debug` saves -1, -1 as the wanted pixel if no patch is in the last picture.
- **[Nothing stops the robot at the end](example-programs-transport-repairs.md#the-stop-at-the-end).** The legs go on if only this program ends.

How this is known: Hiwonder's code.

## What it must copy to stay compatible

Four things look open to change but are not, because the offsets, the walking program, the transport programs or the settings file rely on them:

- The grip on the stored pixel together with all offsets. If you aim at the measured center instead, you must find new offsets.
- `gait` -2 before every arm sequence, because velocities of zero do not end the walk.
- The reply to `pick` and `place` before the work is done, and the change of `status` after it.
- The lists of the settings file in the order x, y, and its two keys.

How this is known: Hiwonder's code, as the sections above describe it.

**Next:** [what to repair](example-programs-transport-repairs.md) and [tests for picking a block](example-programs-transport-picking-tests.md), to check your copy before it meets a robot, then [voice programs](voice-programs.md), which begin the spoken half of this group.

## Open questions

The programs can be written from this page. What is missing is how well the original performs, which only the running robot can tell.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Walking to the block:** on a stand with the feet clear, with the stop tested before and the arm free to move, start `automatic_pick.launch.py`, call `/automatic_pick/pick` with no red in view, and enter whether the legs step on the spot. End it with Ctrl+C and enter whether the legs stop.
- TODO(robot-on): **From a pixel to a place for the gripper:** with the robot on a stand, the feet clear, hands away from the arm and one near the power switch, because the program goes on to grip, put a red block on a light support in view of the arm in pose A, enter its true place measured from the arm's foot and the place that the program logs after the word stop.
- TODO(robot-on): **Arm poses:** measure how wide the jaws stand at 450, 460, 500 and 700 counts of servo 24, and enter the block width that is held at 450.
- TODO(robot-on): **At the start:** with the robot on a stand, because legs and arm move, `automatic_pick.launch.py` started and nothing called, read `/controller_manager/servo_states` and enter whether the arm ends in pose B or in the stored pose slam; both are sent at nearly the same time.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): page 18

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
