<!--
title: "Large-model programs: the pick-up program"
description: "How to write automatic_pick -- finding a color, the walking rule, geometry, arm poses, learning the pixels, the basket version automatic_transport, and tests."
part: rebuild
status: draft
order: 94
group: Examples, voice and large models
-->
# Large-model programs: the pick-up program

The pick-up program `automatic_pick` takes an object that somebody has marked in the camera picture, and later puts it down again. It learns the color at the mark, walks until the colored spot stands at a stored
place in the picture, measures the distance, and grips. The spoken carrying program depends on it, but it uses no language model itself, so any program can call it, or you with the mouse. It commands the
walking and servo programs and asks the arm calculation for positions. Remember one thing: it reports that a movement is over, not that the gripper holds something.

This page rests on the examined robot's files, read completely. The program was not run and the grip was not tried, so how well it meets is not known. The numbers under
[Check your copy](#check-your-copy) were worked out on a PC. Read first: [places and carrying](large-model-programs-places-and-carrying.md), which shows who calls this program and when.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip form=short -->
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](example-programs-transport-picking.md))
<!-- END GENERATED -->

The last hazard was written for the program of the same name in the package `example`, [described on its own page](example-programs-transport-picking.md). The two go through the same phases, so if you have written that one, expect other numbers here rather than another plan. By the code this one has the same two faults; they are told under [Where the object is](#where-the-object-is).

The drawing shows the program among its neighbors: orders and pictures come in from above, commands to legs and arm go out below. "Down" and "up" at an arrow say which way each thing goes.

```mermaid
flowchart TB
  P["Caller, for instance<br/>vllm_navigation_transport"]
  C["Depth camera<br/>/depth_cam"]
  K["automatic_pick"]
  M["Arm calculation<br/>/arm_kinematics"]
  W["Walking program<br/>/controller"]
  S["Servo program<br/>/controller_manager"]
  P <-->|"pick or place, and box down,<br/>action_finish up"| K
  C -->|"color, depth,<br/>lens values"| K
  K <-->|"position of the object down,<br/>servo positions up"| M
  K -->|"velocity, stance"| W
  K -->|"arm positions"| S
```

## How it works

Follow one red cube. The caller asks for a pick-up through the service `pick` (a service is a request with a reply) and then sends a box around the cube with `set_box`. The robot takes its stance, and for ten pictures the program only
averages the color in the middle of the box.

From then on it searches every picture for the largest spot of that color. The spot is too high in the picture, so the cube is too far away, and the program sends a velocity ahead to the walking program (`/controller`). The spot is too far left,
so it adds a turn. When the spot has stood at the stored pixel for some pictures, the robot turns until the cube's sides stand square in the picture.

After a last check of the place the program reads the distance at that pixel from the depth picture and works out one point in space. It ends the walk with the stance and asks the arm calculation (`/arm_kinematics`) which servo positions
reach the point. Those go to the servo program (`/controller_manager`). The arm goes down, closes and lifts, and the program publishes true on `action_finish`.

This has three consequences:

- **It follows a color, not an object.** A larger spot of the same color in view is taken for the object.
- **Nothing corrects the arm once it moves.** So the place in the picture and the distance must be right before.
- **Only the stance ends the walk.** If the pictures stop before the grip, the legs go on.

How this is known: the examined robot's `automatic_pick.py`.

## What you need

The program belongs to the ROS package `large_models_examples`. These parts must be there beside it; the versions stand on the linked pages.

| Part | For |
|---|---|
| `sdk.common`, `sdk.pid`, `app.common.ColorPicker` ([libraries](maker-libraries.md)) | finding the color, working out the speeds |
| `/arm_kinematics` ([arm calculation](manipulator-kinematics-program.md)) | the servo positions for a point in space |
| `controller.controller_client` ([walking program](walking-program-commands.md)) | the stance |
| `servo_controller.bus_servo_control` ([servo program](servo-program.md#a-helper-for-other-programs)) | moving the arm |
| the color and depth camera, and the environment variable `DEPTH_CAMERA_TYPE` set to `aurora`, the word for the robot's own depth camera | the pictures and the distance |

Without `aurora` the program measures no distance and always uses [the fixed grip](#the-grip).

The original also stops at its start without the environment variables `ASR_LANGUAGE` and `DEPTH_CAMERA_TYPE` and without the color file `/home/ubuntu/software/lab_tool/lab_config.yaml`. It uses neither the language nor the colors, so do without these two, and take a missing camera type as "no depth".

How this is known: the import lines and calls of the examined robot's `automatic_pick.py`.

## Orders, answers and pictures

The table answers what to call, what comes back, and what the program listens to. A caller needs only the first five rows, and of `set_box` and `set_target_color` only one:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/automatic_pick -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /automatic_pick/pick | serves | std_srvs/srv/Trigger | Begin a pick-up: from now on the marked color is walked to and gripped. The reply comes at once: success true, message start_pick. |
| /automatic_pick/place | serves | std_srvs/srv/Trigger | The same for putting down; message start_place. |
| /automatic_pick/set_box | serves | interfaces/srv/SetBox | The object as a box in pixels of the picture on /automatic_pick/image_result. Takes the stance, and learns the color in the middle of the box. Message set_box. |
| /automatic_pick/set_target_color | serves | interfaces/srv/SetPoint | The object as a point, x and y from 0 to 1 of the picture; -1 and -1 forget the color. Takes the stance. Message set_target_color. |
| /automatic_pick/action_finish | publishes | std_msgs/msg/Bool | true when a pick-up or a putting down has ended, also if nothing was gripped. |
| /automatic_pick/image_result | publishes | sensor_msgs/msg/Image | bgr8, 640 x 400: every picture, with marks in it only while a color is learned or known. |
| /depth_cam/rgb/image_raw | subscribes | sensor_msgs/msg/Image | Color pictures. |
| /depth_cam/depth/image_raw | subscribes | sensor_msgs/msg/Image | Depth in mm; only if DEPTH_CAMERA_TYPE is aurora. |
| /depth_cam/depth/camera_info | subscribes | sensor_msgs/msg/CameraInfo | Lens values of the depth picture; only if DEPTH_CAMERA_TYPE is aurora. |
| /step_controller/cmd_param | publishes | interfaces/msg/CmdParam | Once at the start: DEFAULT_POSE, gait 1, height 10, period 1.0. |
| /automatic_pick/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after the node has finished its start, so a program waits for it and then knows that the node is ready. |
<!-- END GENERATED -->

The row to remember is `action_finish`. It is true after a failed grip as well, so a caller that must know whether the object is in the gripper has to find out in another way.

How this is known: the examined robot's `automatic_pick.py`.

## Settings and start

The two pixels that decide the grip stand in the settings file `config/automatic_pick_roi.yaml`, in the usual ROS form (`/**`, then `ros__parameters`). The other two parameters choose how the program is used:

| Parameter | On the robot | Meaning |
|---|---|---|
| `pick_stop_pixel_coordinate` | [329, 313] | where the object's middle must stand before the grip, column and row of a picture of 640 x 400 |
| `place_stop_pixel_coordinate` | [356, 204] | the same for the target before putting down |
| `debug` | false | `pick` or `place`: [learn the pixel](#learning-the-pixels-and-the-mouse). From the launch file |
| `enable_display` | true | show the picture and take the mouse; `navigation_transport.launch.py` sets it to false |

The program takes parameters without declaring them. It moves the arm as soon as it starts. In the steps, `~/` before a name stands for the program's own name:

1. Create the topics, clients and services. Wait for `/controller/set_pose_1` (through the walking client) and `/controller_manager/init_finish`. It does not wait for `/arm_kinematics`: without that program the first grip stands still, so check for it in yours.
2. Publish the walking settings once on `/step_controller/cmd_param`: `DEFAULT_POSE`, gait 1, height 10, period 1.0.
3. Move the arm to the pose "look" in 2 s and wait 2 s. The [named poses](#the-grip) stand with the grip.
4. With `debug` `pick`: pose "grip trial" in 1.5 s, wait 5 s (hold the object between the fingers' place), "look" in 2 s, wait 2 s, then act as if `~/pick` had been called. With `place`: the same with "put-down trial" and `~/place`.
5. Start two threads, one for the arm and one for the pictures. Create `~/init_finish`.

The [launch files](large-model-programs-places-and-carrying.md#launch-files) that start it stand with the carrying program.

How this is known: the examined robot's `automatic_pick.py`, `automatic_pick.launch.py` and settings file.

## Each picture

From now on the camera sets the pace. Color pictures are turned to blue, green, red, scaled to 640 x 400 and kept in a queue of two, the oldest thrown out. The picture thread takes them one by one:

1. If a box has come: its middle, as a share of width and height, becomes the point of a new `ColorPicker(point, 10)`, the maker's helper that averages the color at a point over several pictures. Forget the box.
2. If a picker is at work: give it this picture. When it is done, after ten pictures, it gives a color (l, a, b) in OpenCV's 8-bit CIELAB, a form with one number for lightness and two for color. The color range becomes l - 50 to l + 50, a - 25 to a + 25, b - 25 to b + 25. Nothing else happens with these pictures.
3. Otherwise, if there is a color range: if a pick or a place was ordered, do one step of the approach (below). In any case draw a cross at the pick pixel, also while something is put down. Until the first `~/pick` the original draws it at (320, 388), because it reads the parameter only with that order.
4. Show the picture if asked, in the window `image`, and publish it with everything drawn in it on `~/image_result`.

### Finding the spot of color

Each step of the approach first asks where the learned color is. The answer is a middle point and an angle, or -1, -1, -1 if nothing was found:

1. Scale to 320 x 200 with the nearest pixel, and blur 3 x 3, sigma 3.
2. Turn to CIELAB with OpenCV's `COLOR_RGB2LAB` and keep the pixels in the range. Erode and dilate once with a 3 x 3 square.
3. Look for the outlines with OpenCV's `findContours`, only the outer ones (`RETR_EXTERNAL`) and with every point (`CHAIN_APPROX_NONE`). Take the largest if its area is over 10. Its smallest turned rectangle gives the angle (OpenCV's third number) and four corners.
4. Cut the corners to whole pixels in the small picture first, then scale them back to the size of the picture that was searched and cut again. The middle is half way between corners 0 and 2, cut to whole numbers.

For putting down, the searched picture is the upper part, 640 x 280. It is squeezed into the same 320 x 200, so its rows are scaled by 1.4 and not by 2.

Both the picker and this search read a blue-first picture as if red came first. The two errors cancel, so use the same order in both.

### The marks in the published picture

What the program found is drawn into the picture on `~/image_result`, so look there first when an approach goes wrong. The marks are drawn with OpenCV, with colors in the order blue, green, red:

| Mark | Color, thickness | When |
|---|---|---|
| outline of the turned rectangle around the spot | 0, 255, 255 (yellow), 2 | in each step of the approach that finds the color |
| filled circle of radius 5 in its middle | the same, filled | the same |
| cross, 10 pixels to each side of the pick pixel | the same, 2 | while a color range is known |
| the box of the mouse | the same, 2, while it is drawn; then 0, 0, 255 (red) for one picture | without a color range |
| the growing rings of the `ColorPicker` | [its own](maker-libraries.md#color-picker-appcommoncolorpicker) | while it learns |

The picture model of the carrying program normally sees none of this. `vllm_navigation_transport` takes its picture directly after `pick` or `place`, and at that time the last grip has already erased the color.

How this is known: the examined robot's `automatic_pick.py`.

## The approach before a grip

The approach is the control loop that brings the found spot to the pick pixel. It has three states, which the program changes picture by picture. In "approach" the robot walks and turns until the spot is there.
In "align" it turns square to the object. In "adjust" it checks the place again with a wider tolerance:

```mermaid
flowchart TB
  O(["pick is called"]) --> A["approach:<br/>walk and turn toward the pixel"]
  A -->|"both speeds 0<br/>in six pictures"| L["align:<br/>turn square to the object"]
  L -->|"square in five pictures"| J["adjust:<br/>check the place, band 30"]
  J -->|"object outside the band"| R["walk and turn again"]
  R -->|"both speeds 0<br/>in six pictures"| J
  J -->|"stop counter above 20"| G["measure the position,<br/>order the grip"]
```

`~/pick` reads the pick pixel from the parameter again. It sets both speeds to 0, the band (the tolerance in pixels, the same in both directions) to 10, the state to "approach" and both counters to 0. It also ends a grip that was ordered but not begun.
It does **not** forget the color, the box or the picker, and `~/place` does not either. So a program may order a grip in either order: `set_target_color` or `set_box` first and then `pick`, or the other way round.

The steps use these letters: (u, v) is the column and row where the object was found, g its angle in degrees, and (U, V) the target pixel. The turn counter counts pictures in which both speeds are 0. The stop counter n says how far the program is on the way to the grip. For each picture:

1. If |v - V| is at most the band, take v = V. If |u - U| is at most the band, take u = U.
2. Unless the state is "align", work out both speeds:

   ```
   o1 = 0.0028 (V - v)     t1 = o1 + 0.007 sign(o1)     ahead = t1 / 10
   o2 = 0.003  (U - u)     t2 = o2 + 0.03  sign(o2)     turn  = t2 / 5
   ```

   The sign of 0 counts as +. `ahead` is in m/s, cut to -0.01 .. 0.01, and 0 if |t1| is at most 0.0075. `turn` is in rad/s, 0.2 if t2 is above 1 and -0.2 if below -1, and 0 if |t2| is at most 0.038.
3. If one of them is not 0: send them as `linear.x` and `angular.z`, unless the state is "align". Set the turn counter to 0. If the stop counter is above 10, set it to 10; a smaller one stays as it is.
4. If both are 0: add 1 to the turn counter. While it is at most 5, send zeros. From the sixth picture on, keep it at 5, set the state "align" and look at the stop counter n:
   - n below 5, **turn square to the object:** if g is below 40, add 90. If |g - 90| is at most 1, take 90. `y = 0.015 (90 - g)`. If g is not 90: send `linear.y = -0.6 sin(y / 20)` and `angular.z = y / 10`; add 1 to n if |y| is at most 0.038, else set n to 0. If g is 90: add 1 to n, send zeros.
   - n from 5 to 20: set the band to 30, add 1 to n, send zeros, set the state "adjust", so that the next picture works out the speeds again.
   - n above 20: set n to 0, [measure the position](#where-the-object-is), order the grip, send zeros a last time.
5. If the object is not found, send zeros.

So a grip needs about 5 + 6 + 16 pictures with the object in place. If the robot has to walk again in "adjust", n stays at 5 or above, so the robot does not turn square a second time.

The velocities go to `/controller/cmd_vel` with every picture until the grip is ordered. A zero velocity makes the robot step on the spot rather than stand (not tried on the robot). The stance, the pose in which the robot stands, comes only with `set_box`, with `set_target_color` and with the grip.

How this is known: the examined robot's `automatic_pick.py`; the stepping on the spot from the walking program's code.

## Where the object is

The approach ends with the object at a known pixel. The arm needs a point in space, so the program adds the depth and converts twice, from the camera to the gripper and from there to the foot of the arm. This happens only with `DEPTH_CAMERA_TYPE` `aurora`.

Every step of the approach takes one depth picture and one message with lens values, the older of the two kept of each, and waits for each at most 1 s. Then:

1. Take the square of 10 x 10 pixels with the columns u - 5 to u + 4 and the rows v - 5 to v + 4, cut to the picture. The point (u, v) is the one after step 1 of the approach, so inside the band it is the target pixel and not the measured one. Average all depths above 0 and below 10000 mm. The result in m, rounded to three places, plus 0.015, is d.
2. Work out the point p in the camera's frame, in m. The lens values are fx, fy (focal lengths) and cx, cy (middle of the picture), all in pixels, from fields 0, 4, 2 and 5 of `k`:

   ```
   p = ( (u - cx) d / fx - 0.01,  (v - cy) d / fy,  d )
   ```
3. Ask `/arm_kinematics/get_current_pose` for the gripper's pose and make the 4 x 4 matrix E of it. The camera sits in the gripper's frame as

   ```
       |  0   0   1  -0.101 |
   H = | -1   0   0   0.018 |
       |  0  -1   0   0.045 |
       |  0   0   0   1     |
   ```
4. The position in the arm's frame is `P = E H (p, 1)`, in m.

The original handles missing depth badly in two ways. Do not copy either:

- **Without one good pixel** it keeps the last position (at first 0, 0, 0), with the corrections of the last grip in it, and grips there. In yours do not move the arm: send the stance, write an error into the log, and publish true on `~/action_finish` as after an empty grip. The type has no value for "failed", and the maker's callers take false for "not yet" and would wait on. If you also write the callers, you may agree on false for "failed" with them.
- **If no depth picture comes for 1 s,** its picture thread ends, and the last velocity goes on. Catch this and send the stance.

The lens values published for the depth picture belong to another lens; see [depth camera](../hardware/depth-camera.md). The 0.015 and the corrections in the next section were most likely tuned to that (inferred).

How this is known: the examined robot's `automatic_pick.py`.

## The grip

The grip is a fixed sequence that follows the one measured point. The arm thread looks every 10 ms, and when a grip is ordered it does this:

1. Forget the color, end the approach. Send the stance (`gait` -2, `time` 1, `steps` 0), wait 1 s.
2. The pitch, the tilt at which the gripper comes, is 80 degrees if P's height is below 0.2 m, else 30. Take 0.02 off x and 0.01 off y. Ask `/arm_kinematics/set_pose_target` with that position, that pitch, the pitch range -180 to 180, resolution 1.0 and duration 1.0. It gives five servo positions s1 to s5, or an empty list.
3. With a solution, make the measured grip. Without a solution, or without the depth camera, make the fixed grip.
4. Publish true on `~/action_finish`. Whether something was gripped is not checked.

The tables give servo positions in counts (1000 counts are 240 degrees), sent on `/servo_controller`. [Servo 19](../hardware/servos.md) turns the arm left and right, 20 to 22 tilt it, 23 rolls the wrist and 24 is the gripper, which is open at 700 and closed at 450. Three poses have names in these steps:

| Pose | 19 | 20 | 21 | 22 | 23 | 24 |
|---|---|---|---|---|---|---|
| look | 500 | 700 | 155 | 70 | 500 | 700 |
| grip trial | 500 | 150 | 350 | 280 | 500 | 700 |
| put-down trial | 500 | 110 | 430 | 390 | 500 | 460 |

**The measured grip** turns the arm toward the object first, then goes there, closes and lifts:

| Servos | Move time, s | Then wait, s |
|---|---|---|
| 19 to s1 | 1 | 1 |
| 19 to 23 to s1 .. s5 | 1.5 | 1.5 |
| 24 to 450 (close) | 0.5 | 1 |
| "look", but 24 at 450 | 2 | 2 |

**The fixed grip** goes to one stored place, whatever stands there. So it meets only if the approach has brought the object to that place:

| Pose: servos 19, 20, 21, 22, 23, 24 | Move time, s | Then wait, s |
|---|---|---|
| 500, 220, 290, 280, 500, 700 | 1.5 | 2 |
| the same again | 0.5 | 0.5 |
| the same with 24 at 450 (close) | 0.5 | 0.5 |
| the same again | 0.5 | 0.3 |
| 500, 700, 15, 215, 500, 450 (lift) | 1.5 | 1.5 |
| the same again | 0.3 | 0.3 |

How this is known: the examined robot's `automatic_pick.py`; the scale of the counts from the [servo program](servo-program.md).

## Putting down

Putting down is the shorter job: the program does not turn square and measures no distance. `~/place` sets the band to 20 and does not touch the state or the counters. The spot is looked for in the upper `int(0.7 * height)` rows only.

Speeds are worked out as in the first two steps of [the approach](#the-approach-before-a-grip), always, with one difference: `turn` is 0 if |t2| is at most 0.035. On the first picture on which both are 0 the putting down is ordered. Then:

1. Forget the color. Send the stance, wait 1 s.
2. Move the arm through the poses of this table, then publish true on `~/action_finish`:

| Pose: servos 19, 20, 21, 22, 23, 24 | Move time, s | Then wait, s |
|---|---|---|
| 500, 110, 430, 390, 500, 460 | 1.5 | 1.5 |
| the same again | 0.3 | 0.3 |
| the same with 24 at 700 (open) | 0.5 | 0.5 |
| the same again | 0.3 | 0.3 |
| look | 1.5 | 1.5 |
| the same again | 0.3 | 0.3 |

How this is known: the examined robot's `automatic_pick.py`.

## Taking an order back

A caller must be able to give up, for instance when no box comes. The program has no service for that. The nearest is `~/set_target_color` with -1 and -1: it forgets the color, so no more velocities go out, and takes the stance.

The original keeps the order itself. The next color that is learned therefore begins it again. And because the picture thread looks for a pick first, a `~/place` after a pick that was given up walks to the target and grips there instead of putting down (inferred). Only the right mouse button forgets a pick.

In yours let -1 and -1 also drop the order, and let each new `~/pick` or `~/place` replace the older one. Publish nothing on `~/action_finish` then, because the caller has already given up.

The program also takes no stance when it is ended with Ctrl+C. If it is ended alone during an approach, the robot walks on. Send the stance as the last message, as [described for the other picking programs](example-programs-transport-repairs.md#the-stop-at-the-end).

How this is known: the examined robot's `automatic_pick.py`.

## Learning the pixels, and the mouse

Both jobs depend on the two stored pixels, and the program can learn them. With `debug` `pick`, box the object with the mouse. After the color is learned, the eleventh picture on which it is looked for gives its middle as the new pixel. The program writes it into
`config/automatic_pick_roi.yaml` in the source folder under `src`, switches `debug` off, and goes on to a normal grip. `place` does the same for the other pixel.

The original does not ask whether the object was found on that eleventh picture. If it was not, it writes -1, -1 into the file and from then on tries to bring the object to the upper left corner of the picture. In yours take the first picture from the eleventh on that shows the object.

The launch file reads the installed copy of the settings. In a workspace built with `--symlink-install` that is a link to the same file (inferred), so the next start uses the new pixel; otherwise build the package again.

While it learns, the original sends a velocity of zero with every picture, so by the walking program's code the robot steps on the spot instead of holding still. Send nothing in yours.

The mouse also works without `debug`. Dragging a box with the left button orders a pick. After the pick has ended the next box orders a place, after that a pick, and so on. A box drawn before the end of either job always orders a pick, so do not correct a putting down with the mouse. The right button forgets the box, the color and the pick.

A box from the mouse sends no stance, unlike `set_box`. If the robot is walking at that moment, it walks on with its last velocity while the color is learned. In yours send the stance here as well.

How this is known: the examined robot's `automatic_pick.py`, `automatic_pick.launch.py` and settings file.

## How the public copy differs

The maker's public `automatic_pick` does the same job with other means, so do not mix the two. It finds the object's outline inside the box with the public model FastSAM (`FastSAM-x.pt`) before it learns the color. It walks up to twice as fast, uses other bands (20 and 30), waits longer for the
turn and corrects y by +0.01 instead. Its pick pixel is (352, 363).

How this is known: Hiwonder's code, compared with the examined robot's files.

## The basket version: `automatic_transport`

The same package holds a relative of this program that carries a basket. It knows its two targets by stored colors, so nobody has to mark anything. The spoken program [`vllm_transport_dietitianl`](large-model-programs-places-and-carrying.md#the-basket-programs-for-another-robot) calls it.

<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs form=short -->
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](../api/maker-applications.md#examples))
<!-- END GENERATED -->

**On the examined robot this program is unfit,** because it was written for the maker's robot JetRover. It sends that robot's arm positions to servos 1 to 5 and 10, which are leg servos here. Do not rebuild that. The public copy is adapted, and the rest of this section says what it does.

Its topics and services are those of `automatic_pick` under its own name, but `set_box` and `set_target_color` choose nothing. The public copy has them too:

<!-- BEGIN GENERATED table file=data/api/large-model-interfaces.yaml columns=name,role,type,meaning where=node:/automatic_transport -->
| Topic or service | Role | Type | What it says or does |
|---|---|---|---|
| /automatic_transport/pick | serves | std_srvs/srv/Trigger | Begin a pick-up of a basket by its stored color; message start_pick. |
| /automatic_transport/place | serves | std_srvs/srv/Trigger | Begin putting down at a desk by its stored color; message start_place. |
| /automatic_transport/set_box | serves | interfaces/srv/SetBox | Takes the stance; the box is stored and not used further. Message set_box. |
| /automatic_transport/set_target_color | serves | interfaces/srv/SetPoint | Forgets the stored color, so that an order under way comes to a halt, and takes the stance; the point is not used further. Message set_target_color. |
| /automatic_transport/action_finish | publishes | std_msgs/msg/Bool | true when a pick-up or a putting down has ended. |
| /automatic_transport/image_result | publishes | sensor_msgs/msg/Image | bgr8, 640 x 480: every picture, with the marks drawn in. |
| /automatic_transport/init_finish | serves | std_srvs/srv/Empty | Empty reply. The service exists only after the node has finished its start, so a program waits for it and then knows that the node is ready. |
<!-- END GENERATED -->

### The numbers that differ

The program is `automatic_pick` without box, depth, mouse and walking settings. Its approach is that of [the grip above](#the-approach-before-a-grip), for both jobs, with these numbers:

| Quantity | `automatic_pick`, pick | `automatic_transport`, pick | `automatic_transport`, place |
|---|---|---|---|
| picture; size it is searched in | 640 x 400; 320 x 200 | 640 x 480; 320 x 240 | the same, the whole picture |
| gains: ahead, turn, square | 0.0028, 0.003, 0.015 | 0.003, 0.003, 0.025 | the same |
| band, pixels; band in "adjust" | 10; 30 | 20; 30 | 30; 30 |
| dead zone for t1; for t2 | 0.0075; 0.038 | 0.0075; 0.038 | 0.0075; 0.035 |
| `ahead` | t1 / 10, cut to 0.01 m/s | t1 itself, cut to 0.4 m/s | t1 / 10, as in `automatic_pick` |
| `turn` | t2 / 5; 0.2 rad/s if t2 is beyond 1 | t2 itself, cut to 1.5 rad/s | t2 / 5, as in `automatic_pick` |
| picture with both speeds 0 that begins "align"; turn counter kept at | sixth; 5 | **third**; 3 | **third**; 3 |
| turning square while n is | below 5 | below 3 | below 3 |
| speeds while turning square, y = gain x (90 - g) | `linear.y` = -0.6 sin(y / 20), `angular.z` = y / 10 | the same, so these two **are** divided | the same |
| angle taken as 90 if its distance from 90 is at most | 1 | 3 | 3 |
| "adjust" while n is, then the action | 5 to 20 | 3 to 6 | 3 to 6 |
| n while the object is not yet square | set to 0 | never set back to 0 | never set back to 0 |
| n when the robot has to walk again | cut to 10 | cut to 3 | cut to 3 |

An object at rest on its pixel therefore starts the action with picture 10. The undivided speeds of a pick are left over from the wheeled robot; the walking program cuts them to 0.12 m/s and 0.6 rad/s.

### What else it does differently

- **The start** is that of [`automatic_pick`](#settings-and-start) without step 2: wait for `/controller_manager/init_finish` and `/controller/set_pose_1`, pose "look" in 2 s, wait 2 s.
- **The colors are stored.** `~/pick` takes the color range `basket`, `~/place` the range `desk` of the list `Stereo` in `/home/ubuntu/software/lab_tool/lab_config.yaml`. If the file or the name is missing, (87, 108, 142) to (255, 142, 199) and (166, 127, 139) to (255, 255, 255) hold. The
  examined robot's file [has neither name](camera-calibrations.md), so these numbers count. The order of colors in the pictures is right here.
- **Two services do little.** `set_box` and `set_target_color` still take the stance and answer with their own names.
- **`~/place` first moves the arm** (servos 19 to 24 in this order) to 500, 620, 109, 432, 125, 650 in 0.8 s, waits 1.5 s, then to 500, 515, 20, 450, 125, 650 in 1 s, waits 1.5 s, and only then answers. **Do not copy these two poses.** The robot's copy sends the same numbers to servos 1 to 5 and 10, so they belong to the arm of the other robot.
  Here 125 for servo 23 rolls the wrist by 90 degrees, and 650 for servo 24 opens the gripper almost fully, so what it holds should fall before it is put down (inferred). Leave the two movements out, or keep 23 at 500 and 24 at 450 in poses that you have tried on a supported robot.
- **`~/place` leaves the state and the counters as they are.** After a pick the state is still "align", so a place begins with turning square and works out the speeds only after three good pictures. Without a pick before, it begins with the approach.
- **The arm** uses the fixed grip and the putting down of this page with three small differences: 0.5 s more between the stance and the grip; before putting down a velocity of zero instead of the stance (send the stance); and 1.5 s instead of 0.3 s after the last pose. The end of both is a true on `~/action_finish`.
- **`debug`** works [as above](#learning-the-pixels-and-the-mouse), with the same trial poses, but the color is the stored one, so nobody has to draw a box.

The settings file is `config/automatic_transport_roi.yaml` with (320, 129) for the pick and (300, 300) for the place, the same on both copies.

How this is known: the examined robot's files in `transport_dietitianl` and Hiwonder's public copies of them.

## Check your copy

The walking rule is arithmetic, so you can check it without a robot. Leave the walking and servo programs off, so that nothing moves, and put a stand-in in the place of the arm calculation. Feed pictures with one clean colored rectangle, and record the velocities.

For the approach before a grip, target (329, 313), band 10:

| Middle of the object (u, v) | `linear.x`, m/s | `angular.z`, rad/s |
|---|---|---|
| (329, 313), (339, 303) | 0 | 0 |
| (329, 302) | 0.00378 | 0 |
| (329, 280) | 0.00994 | 0 |
| (329, 360) | -0.01 | 0 |
| (340, 313) | 0 | -0.0126 |
| (100, 313) | 0 | 0.1434 |
| (600, 200) | 0.01 | -0.1686 |

For putting down, target (356, 204), band 20: (376, 224) gives 0 and 0; (356, 180) gives 0.00742 and 0; (300, 204) gives 0 and 0.0396.

For turning square, turn the rectangle and compare the sideways and the turning speed:

| Angle g | y | `linear.y`, m/s | `angular.z`, rad/s |
|---|---|---|---|
| 30 (taken as 120) | -0.45 | 0.0135 | -0.045 |
| 50 | 0.6 | -0.018 | 0.06 |
| 85 | 0.075 | -0.00225 | 0.0075 |
| 88 | 0.03 | -0.0009 | 0.003, and n goes up |
| 89 | 0 | 0 | 0, and n goes up |

These tests cover the geometry and the order of events:

| Other tests | Expected |
|---|---|
| the position for u 329, v 313, a mean depth of 250 mm, fx = fy = 450, cx 320, cy 200, and E the identity | p = (-0.0047, 0.06654, 0.265); P = (0.164, 0.0227, -0.0215); after the corrections (0.144, 0.0127, -0.0215), pitch 80 |
| an object that stands still at the target pixel, square, from the first picture | pictures 1 to 5 zeros; 6 to 10 count n up to 5; then 16 pictures; the grip is ordered with picture 27 |
| the same, but the object stands at (335, 305), inside the band | the position is worked out for (329, 313), not for (335, 305) |
| `set_target_color` with a point on the object, wait until the color is learned, then `pick` | the approach begins; `pick` has not forgotten the color |
| `pick`, then `set_target_color` with -1, -1, then `place` and a color on the target | your copy: the poses of putting down. The original grips |
| the depth picture is 0 everywhere when the grip is due | your copy: the stance, no arm message, true on `~/action_finish`. The original grips at the last position |
| a look at `~/image_result` while the approach finds the object | yellow outline, filled circle in its middle, yellow cross at the pick pixel |
| `debug` `pick`, and no object of the learned color from the tenth to the twelfth picture | the settings file keeps its old pixel (the original writes -1, -1) |

If you also build `automatic_transport`, look at the first picture after its order:

| Order, target, middle of the object | `linear.x`, m/s | `angular.z`, rad/s |
|---|---|---|
| pick, (320, 129), object at (320, 100) | 0.094 | 0 |
| pick, (320, 129), object at (320, 400) | -0.4 | 0 |
| pick, (320, 129), object at (100, 129) | 0 | 0.69 |
| pick, (320, 129), object at (340, 149) | 0 | 0 |
| place, (300, 300), object at (300, 200) | 0.01 | 0 |
| place, (300, 300), object at (335, 300) | 0 | -0.027 |
| pick, object at rest on its pixel and square | the action is ordered with picture 10 | |

For its turning square put the object on its pixel, turn it, and look at the third picture. The values are the same for pick and place:

| Angle g | y | `linear.y`, m/s | `angular.z`, rad/s |
|---|---|---|---|
| 30 (taken as 120) | -0.75 | 0.0225 | -0.075 |
| 50 | 1.0 | -0.03 | 0.1 |
| 86 | 0.1 | -0.003 | 0.01 |
| 88 | 0 | 0 | 0, and n goes up |

How this is known: the approach of both programs by running the rules of the original on 2026-12-29 with made-up positions, without a robot and without pictures; the other rows worked out from the code. A copy written from this page alone gave the same velocities and ordered the action at the same picture in 900 made-up walks, and the same answers for 3000 positions of putting down.

## What a rebuild should not copy

A copy that passes these tests can still have the faults of the original. The first two are the worst, because with them the robot can walk on by itself, or the arm can go to a wrong place. Leave these out:

- Zero velocities as a stop, and a picture thread that can end while the robot walks.
- A grip at the last position when [no distance was measured](#where-the-object-is).
- Arm positions for servos 1 to 5 and 10 in `automatic_transport`, and the two poses with an open gripper [before its putting down](#what-else-it-does-differently).
- An order that stays after it was [taken back](#taking-an-order-back).
- A learned pixel of -1, -1, and a mouse box that lets the robot walk on; see [learning the pixels](#learning-the-pixels-and-the-mouse).
- Reporting a finished grip without a look at the gripper. Its servo position after closing would tell.

## What it must copy to stay compatible

The callers rely on names, on units and on the order of events, so these must stay:

- The replies that come before the work is done, and `action_finish` that comes after it.
- Boxes in pixels of the picture on `~/image_result`, 640 x 400.
- The form and place of the settings file, since the program rewrites it.

**Next:** [function calling](large-model-programs-functions-and-demonstrations.md), where a language model grips by calling a function of its own.

## Open questions

The program was never run, so nobody knows how well the grip meets. The two measurements below would show how far the grip is off and whether the camera's place in the matrix H is right for this arm.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The grip:** with the robot on a stand, its feet clear, a 3 cm cube on a light block in front, hands away from the arm and one near the power switch, start `automatic_pick.launch.py`, box the cube, and enter the position logged after `stop` and how far the closed gripper is off.
- TODO(robot-on): **Where the object is:** measure the camera's place in the gripper's frame with a ruler, and compare it with the matrix H.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>8 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints

  </details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
