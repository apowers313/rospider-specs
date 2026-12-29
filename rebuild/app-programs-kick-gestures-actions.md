<!--
title: "App programs: ball kicking and hand signs"
description: "How to write the app programs for ball kicking, hand signs and hand paths -- every request and reply, the picture steps, rules, motions and times."
part: rebuild
status: draft
order: 74
group: The robot programs
-->
# App programs: ball kicking and hand signs

Three programs of the package `app` turn camera pictures into motion. `intelligent_kick` looks for a colored ball, walks to it and kicks it. `hand_trajectory` reads hand signs and hand movements from the picture, and `hand_gesture` turns them into stored motions and short walks. You write all three; the finder of hand points and the picture library are ready-made. The phone app uses the programs, so a copy must keep the names of their requests and the texts of their replies. They move the robot through the walking program (`/controller`) and the servo program (`/controller_manager`). Remember one thing: a walk begun by a velocity goes on until something sends a stance, the command to stand.

This page rests on the programs as they are on the examined robot, read completely. None of the motions was tried on the robot. What the description cannot tell is how well the kick meets a real ball, and which of a person's hands the hand programs follow. Read first: [the frame of the app's modes](app-programs-lidar-line-tracking.md#the-frame-all-modes-share).

<!-- BEGIN GENERATED hazards id=app-mode-keeps-walking form=short -->
- HAZARD: A running app mode (line following and others) keeps the robot walking if the program or phone that started it disappears. ([full text](../api/maker-applications.md#start-and-leave-a-mode))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

The drawing shows who sends what to whom. Ball kicking is one program; a hand passes two, the hand reader and the hand mode. The kick also moves a leg itself, past the walking program.

```mermaid
flowchart TB
  APP["phone app"] -->|"requests"| K["ball kicking<br/>intelligent_kick"]
  CAM["camera"] -->|"pictures"| K
  CAM -->|"pictures"| T["hand reader<br/>hand_trajectory"]
  APP -->|"requests"| G["hand mode<br/>hand_gesture"]
  T -->|"signs, paths"| G
  K -->|"velocity,<br/>stance"| W["walking program<br/>/controller"]
  G -->|"velocity,<br/>stance"| W
  K -->|"kicking leg,<br/>arm"| S["servo program<br/>/controller_manager"]
  G -->|"stored motion,<br/>arm"| S
```

The requests are `enter`, `set_running` and `exit`. The hand mode passes them on to the hand reader as `enter`, `start`, `stop` and `exit`; the drawing leaves these out.

## How a picture becomes a kick or a walk

Take a ball first. The client, which is the phone app or a program of yours, calls `/intelligent_kick/enter`. The robot takes its standard stance and puts the arm in a pose. The client then chooses the color of the ball and calls `/intelligent_kick/set_running` with true. Now every picture goes the same way. The program looks for an area of that color, and turns and tilts the camera so that the ball stays at one aim point in the picture.

From the position of the camera it works out the walk. A camera turned to the side means that the body must turn, and a camera that looks up means that the ball is still far. The result goes out as a velocity. When the ball lies straight ahead and the camera has come down to its lowest place, the program ends the walk with a stance. Then it swings leg 1, the left front leg, through three places, and looks for the ball again.

A hand takes another way, through two programs. The client calls `/hand_gesture/enter`. The hand mode lifts the camera, takes the standard stance, and tells the hand reader to listen to the camera. After `/hand_gesture/set_running` with true, the hand reader looks for a hand in every picture. You show an open hand: the robot beeps, and from then on the hand reader notes the middle of the hand in every picture. You move the hand to the side and close it to a fist: a second beep, and the list of points goes out on `/hand_trajectory/points`.

The hand mode lays a straight line through the points, picks one of four directions and sends one velocity. It waits one second for every three points and then sends the stance, which ends the walk. A held sign such as `rock` takes a shorter way: it starts a stored motion.

This has four consequences:

- **Each program must end its own walks.** The hand mode does so by a timer. A second path during the walk stops that timer, and [the robot walks on](#a-second-hand-path-during-a-walk-leaves-the-robot-walking-and-later-paths-without-effect).
- **The kick runs beside the pictures,** in a thread of its own. Ending the mode does not end [a kick that has begun](#a-kick-that-has-begun-cannot-be-stopped).
- **Requests run beside the pictures too.** So the picture in work can send [one more velocity after the last stance](#the-kick-mode-can-walk-on-after-it-was-ended).
- **The two hand programs share only words and points.** They must use the same words, so take both from the robot's copy. In the maker's public code the hand reader says `yes` where the robot's says `two`, and the public `hand_gesture` waits for that word.

How this is known: Hiwonder's code, both the robot's copy and the public one; not tried.

## Words and messages used below

The sections below use a few short forms, because the same messages and parts return in all three programs.

| Short form | Meaning |
|---|---|
| the stance | The message on `/controller/traveling` that [every mode uses](app-programs-lidar-line-tracking.md#two-commands-that-every-mode-uses): gait -2, time 1, steps 0. It drops any walk and takes the standard stance, `DEFAULT_POSE`, in 1 s |
| a velocity | One message on `/controller/cmd_vel`: `linear.x` ahead and `linear.y` to the left in m/s, `angular.z` as turning rate in rad/s. It holds until the next command |
| own walking object | A `StepController` that the kick program makes for itself. It computes leg positions like the walking program and sends them directly to the servo program |
| position of a servo | A number in counts: 1000 counts are 240 degrees, 500 is the middle. In the [arm](../api/manipulator.md#moving-the-arm-joint-by-joint), servo 19 turns the arm with the camera, servos 20, 21 and 22 tilt it, servo 23 rolls the wrist, and servo 24 moves the gripper |
| the beep | One message on `/ros_robot_controller/set_buzzer`: `freq` 1900, `on_time` 0.2, `off_time` 0.01, `repeat` 1 |
| Lab color | A color as brightness L and two color values a and b, in OpenCV's 8-bit scale |

How this is known: Hiwonder's code, not tried. What stances and velocities do is told with its evidence on [walking](../api/walking.md).

## What you need

These programs are thin. Most of the work is done by parts that other pages specify, so have these ready first:

| Part | Used for | Where |
|---|---|---|
| `rclpy`, `cv_bridge`, OpenCV, NumPy | nodes and pictures | [ROS set-up](ros-setup.md) and [container image](../software/container.md) |
| `mediapipe` 0.10.9 and the model file `hand_landmarker.task` | 21 points of each hand | [Hand landmarker model](../overview/references.md#google-hand-landmarker-model); the file lies in `/home/ubuntu/ros2_ws/src/example/example/mediapipe_example/include/model` |
| `Heart`, `ColorPicker`, `sdk.pid.PID`, `vector_2d_angle`, `distance`, `range_rgb` | time limit, color, control, angles | [shared libraries](maker-libraries.md) |
| `StepController`, `ControllerClient`, built-in stances | legs | their calls and argument orders: [`StepController`](walking-program-commands.md#methods-of-stepcontroller), [`ControllerClient`](walking-program-commands.md#the-class-controllerclient) |
| `ActionGroupController` and the files `attack`, `twist_l`, `wave`, `yes` | motions of the signs | [stored motions](stored-motion-files.md); for the exact `attack` you need [a file of the maker's public code](stored-motion-files-public-and-described.md#motions-taken-from-openly-licensed-files), because the rows given in words are rounded |
| `set_servo_position` | servo messages | [servo program](servo-program.md#a-helper-for-other-programs) |
| `lab_config.yaml` | colors by name | [camera calibrations](camera-calibrations.md#color-limits) |

You can leave out the folder `app/model` with its two ONNX files, because no program uses it ([the unused hand finder](maker-libraries-picture-helpers.md#the-unused-hand-finder-appmodel)).

How this is known: the import lines of the programs on the robot; the version of MediaPipe is measured.

## Package, start and stop

With the parts in place, the three programs go into the package `app` (build type `ament_python`). All are Python programs, each with a start function `main`. Each node, that is each running ROS 2 program, has the name of its executable: `intelligent_kick`, `hand_trajectory`, `hand_gesture`. The package files `setup.py`, `setup.cfg` and `package.xml`, and how a launch file finds other packages, are on [package and launch files](app-programs-launch-files.md).

Two launch files, which start programs with their settings, belong to this page. `intelligent_kick_node.launch.py` starts the kick, and `hand_gesture.launch.py` starts the hand reader and then the hand mode. At power-on `start_app.launch.py` includes both. The table of all modes, with the argument `debug` and the danger that lies in it, is under [one launch file for each mode](app-programs-launch-files.md#one-launch-file-for-each-mode).

### What the programs wait for at the start

Two programs wait at the start for services of others, without a time limit and without a message. So if one of them never answers, look first for a missing service:

- `/intelligent_kick` waits for `/controller/set_pose_1`, `/controller_manager/init_finish`, `/arm_kinematics/init_finish` and `/arm_kinematics/set_pose_target`, and calls none of them.
- `/hand_gesture` waits for `/controller/set_pose_1` and for the services `start`, `stop`, `enter` and `exit` of `/hand_trajectory`.

The table gives the order in which each program makes its parts. With it you can tell from the graph of a half-started robot which wait holds a program up:

| Step | `intelligent_kick` | `hand_gesture` | `hand_trajectory` |
|---|---|---|---|
| 1 | read color file, `debug` and `DEPTH_CAMERA_TYPE` | -- | load the hand model |
| 2 | make `StepController`, then `ControllerClient`, which waits for `/controller/set_pose_1` | make `ControllerClient`, which waits for the same | -- |
| 3 | publishers, then the subscription to the camera | publishers and the player of the stored motions | publishers |
| 4 | services `set_color`, `set_threshold`, `get_target_color`, `set_target_color` | services `enter`, `exit`, `set_running`, `heartbeat` | services `enter`, `exit`, `start`, `stop` |
| 5 | wait for the two `init_finish` | wait for the four of `/hand_trajectory` | -- |
| 6 | services `enter`, `exit`, `set_running`; wait for `/arm_kinematics/set_pose_target`; service `heartbeat` | -- | -- |
| 7 | thread for pictures | thread for motions, service `init_finish`, `start` in the log | thread for pictures, then the same |

No program answers a request or takes a picture until its waits are over, because only then does it begin to work through its messages ("spin" its node). A request sent early gets a late answer.

### Threads, and the end of a program

A callback is the function that a node runs when a message or a request arrives. `hand_trajectory` runs its callbacks in one thread; the other two use rclpy's multi-threaded executor. Heavy work, such as the search in a picture, has a thread of its own, so requests are answered while a picture is processed. The callbacks of a node run one at a time, except those marked "reentrant" in the tables below, several of which may run at once. `/intelligent_kick` does not spin its own `/step_controller`; which helpers are spun is on [processes](ros-setup-processes.md#how-a-program-serves-its-nodes).

**None of the three sends anything when it ends.** So a robot that walks on a velocity walks on. `/intelligent_kick` catches Ctrl+C (SIGINT), finishes its picture loop within a second and then shuts ROS down. The others end at once. Two threads hold their program open a little longer: that of a walk by hand path until its time is over, and that of a kick until its last wait. But neither the stance of the first nor the leg places of the second leave any more, because ROS is down by then (inferred). How yours can still send a stop is under [end a program with a stop](app-programs-launch-files.md#end-a-program-with-a-stop).

How this is known: Hiwonder's code (the three programs, `setup.py`, the launch files) on the robot; the services waited for also from the graph of 2026-12-29.

## The kick program: `intelligent_kick`

The first of the three programs works alone. The sections follow its work in order: requests say what to look for, the search finds the ball, the control step follows it, and the kick ends the approach.

### Interfaces of the kick

The table lists every connection of the node itself. The third column gives each name as the program writes it, which decides what it becomes under a name space. Every publisher and subscriber of this page has a queue of 1. The helper nodes `/controller_client`, `/step_controller` and `/joint_control` in the same process are on [ROS set-up](ros-setup.md#the-complete-graph-at-power-on).

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=role,name,name_in_code,type,callback_group where=node:/intelligent_kick notes=no -->
| Role | Topic or service | Name as the program writes it | Type | Callback group |
|---|---|---|---|---|
| publishes | /controller/cmd_vel | /controller/cmd_vel | geometry_msgs/msg/Twist | does not apply |
| publishes | /intelligent_kick/image_result | ~/image_result | sensor_msgs/msg/Image | does not apply |
| publishes | /servo_controller | /servo_controller | servo_controller_msgs/msg/ServosPosition | does not apply |
| subscribes | /depth_cam/rgb/image_raw | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | default |
| serves | /intelligent_kick/enter | ~/enter | std_srvs/srv/Trigger | default |
| serves | /intelligent_kick/exit | ~/exit | std_srvs/srv/Trigger | default |
| serves | /intelligent_kick/get_target_color | ~/get_target_color | std_srvs/srv/Trigger | default |
| serves | /intelligent_kick/heartbeat | intelligent_kick/heartbeat | std_srvs/srv/SetBool | default |
| serves | /intelligent_kick/set_color | ~/set_color | interfaces/srv/SetString | reentrant |
| serves | /intelligent_kick/set_running | ~/set_running | std_srvs/srv/SetBool | default |
| serves | /intelligent_kick/set_target_color | ~/set_target_color | interfaces/srv/SetPoint | reentrant |
| serves | /intelligent_kick/set_threshold | ~/set_threshold | interfaces/srv/SetFloat64 | default |
| calls | /arm_kinematics/init_finish | /arm_kinematics/init_finish | std_srvs/srv/Trigger | default |
| calls | /arm_kinematics/set_pose_target | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | default |
| calls | /controller_manager/init_finish | /controller_manager/init_finish | std_srvs/srv/Trigger | default |
<!-- END GENERATED -->

The program listens to the camera and publishes the marked picture from its start on, also when nobody has entered the mode. It needs two things from outside, both read once at the start: the environment variable `DEPTH_CAMERA_TYPE` and the file `/home/ubuntu/software/lab_tool/lab_config.yaml`. Without either it ends with an error.

### What the kick remembers

Between two pictures the program keeps the values below. Watch which of them survive `exit`, because they still act at the next `enter`.

| Value | At the start | Changed by |
|---|---|---|
| running | false | `set_running`; false at `enter` and `exit` |
| target color, one Lab color (l, a, b) for both sources | none | a finished pick; `set_color`: the middle between `min` and `max` of the file, halves kept; none at `enter` and `exit` |
| limits by name, `min` and `max` | none | `set_color` only; used while the source is "by name" and a target color is set |
| color to report, three numbers | none | a finished pick, `set_color`; **not** cleared by `enter` or `exit` |
| source of the limits | picked | `set_target_color` with a point: picked; `set_color`: by name |
| threshold | 0.5 | `set_threshold` only |
| turn position p (servo 19) and tilt position q (servo 22) | 500 and 150 | tracking and search; back to 500 and 150 at `set_running` false only |
| search directions of p and q | up, up | the search |
| ball: center and radius in picture pixels | none | each picture; none at `enter` and `exit` |
| last circle, in pixels of the half-size picture | none | each picture; none after a new color |
| pictures without a ball | 0 | each picture while a color is set; no request clears it |
| kicking | false | the kick; no request clears it |
| sums and last errors of the four controllers | 0 | each control step; no request clears them |

Two things follow. First, `set_target_color` does not take away a color that is in use. Until the ten pictures of the pick are over, the robot goes on with it. If that color was chosen by name, the limits are for this time those of a picked color around its middle. Second, `enter` moves servos 19 and 22 to 500 and 150 but leaves p and q as they were. If `set_running` false was not sent before, the camera jumps back to the old place at the first control step.

The aim point, where the program tries to keep the ball, is x 305 and y 230 in the picture. If `DEPTH_CAMERA_TYPE` is `usb_cam`, the first `enter` changes y to 320.

### Requests to the kick

Each row gives what the original does for one request. The departures that a rebuild may make are collected under [What a rebuild should not copy](#what-a-rebuild-should-not-copy). "Arm pose" means one message with the duration 1 s and the positions servo 24: 500, 23: 500, 22: 150, 21: 100, 20: 665, 19: 500.

| Service | Steps, in this order | Reply (`success`, `message`) |
|---|---|---|
| `enter` | Forget ball, color, picker and running. Own walking object: stance `DEFAULT_POSE` in 1 s. Wait 1.0 s. Send the arm pose | true, `enter`; after about 1 s |
| `set_target_color` | Both numbers -1: drop the picker, keep any color. Else use the source "picked" and make `ColorPicker(point, 10)` | true, `picking` |
| `set_color` | If the name is in the file under `lab`, `Stereo`: take its limits `min` and `max`, use the source "by name", drop picker and last circle. The color to report is `range_rgb` of that name, or 255, 255, 255 | true, `set_color success`; or false, `color not found` |
| `get_target_color` | none | true, `r,g,b` as whole numbers without spaces; or false, `get_target_color` if no color was ever chosen |
| `set_threshold` | Store the number unchecked | true, `set_threshold` |
| `set_running` true | Set running | true, `set_running` |
| `set_running` false | Clear running. Send the stance. Send the arm pose. p = 500, q = 150 | true, `set_running` |
| `exit` | Clear running, color, picker and ball. Publish a zero velocity. Own walking object: `DEFAULT_POSE` in 1 s. Send the stance. The arm stays | true, `exit` |
| `heartbeat` | see [heartbeat](maker-libraries.md#heartbeat-of-a-mode-appcommonheart); its time limit of 5 s does the same as `exit` | true, `start` |

Five details are easy to miss:

- No request checks that `enter` came first. A color and `set_running` true are enough to make the robot walk.
- `enter` does not end a walk. Its stance goes past the walking program, so a walk that `/controller` is doing goes on and both move the legs. Send `set_running` false first.
- `set_color` keeps the ball of the old color, which stays valid until it is found anew or lost.
- `range_rgb` is in the order blue, green, red, so after `set_color` with `red` the reply of `get_target_color` is `0,50,255`. After a pick the order is red, green, blue. After `enter` or `exit` it still reports the old color, although none is in use.
- `enter` keeps the callbacks of the node busy for a second, so no picture comes in during that time.

### Finding the ball in a picture

Once a color is set, the program searches every picture for it, running or not. It takes the pictures from the topic as `rgb8` and puts them into a queue of two. If the queue is full, the oldest is thrown away. One thread takes them out and does these steps, with W and H for the width and height of the picture:

1. If the source is "picked" and a picker is at work, hand it the picture as both arguments. It draws its circles into this picture, and the marked picture is the one that the next steps search and publish. When it returns a result, take Lab color and reported color from it, drop the picker and the last circle.
2. If no color is set, there is no ball and no last circle; go to step 10.
3. Shrink the picture to W/2 x H/2 (whole numbers) with `cv2.resize` and its default, bilinear. Turn it into Lab with `COLOR_RGB2LAB`. Blur it with a Gaussian of 5 x 5 and sigma 5.
4. The limits are, for a picked color (l, a, b) and the threshold h: l - 100h to l + 100h, a - 50h to a + 50h, b - 50h to b + 50h, each cut to a whole number. For a color by name they are `min` and `max` of the file, and the threshold does nothing.
5. Keep the pixels within the limits (`inRange`). Erode once, then dilate once, each with a 3 x 3 rectangle.
6. Take the outer outlines (`RETR_EXTERNAL`, `CHAIN_APPROX_NONE`). Keep those with an area above 40 pixels of the small picture.
7. Without a last circle, take the largest outline and its smallest enclosing circle. With one, work out that circle for every outline and take the one whose center is nearest to the last center. If it is more than 100 small pixels away, there is no ball in this picture.
8. If there is a circle: set the count of pictures without a ball to 0 and store the circle as the last one. The ball is x W/(W/2), y H/(H/2), r W/(W/2), cut to whole numbers. Draw a circle of that radius, line 2, and a filled dot of radius 5, both in 255, 255, 0. All marks of the kick have OpenCV's default line type, not smoothed.
9. If there is none: add 1 to the count. Above 10, forget the ball and the last circle. Up to then **the old ball stays valid**.
10. Do the control step of the next section.
11. Draw a filled dot of radius 10 in 255, 255, 0 at the aim point.
12. With `debug` false, publish the picture on `/intelligent_kick/image_result` as `rgb8`, in its full size, with an empty header. With `debug` true, publish nothing. After the first `enter` show it in a window named `image` instead, in the picture's own size and with red and blue exchanged for OpenCV. A left click there at (x, y) does the same as `set_target_color` with (x/W, y/H); keys do nothing. The first `imshow` makes the window in OpenCV's default way; nothing moves it or keeps it in front. The mouse is connected once, after that first `imshow`. `waitKey(1)`, a wait of 1 ms, ends the work on every picture, with or without a window.

### Following the ball and walking to it

The control step turns the place of the ball into a camera movement and a velocity. It runs once for each picture, and only if the mode is running and a color is set. If not, it only waits 0.02 s.

Four controllers of the [class `PID`](maker-libraries.md#controller-sdkpid) do the work. Each compares a wanted value with a measured one. Its output grows with the difference (P), with the sum of past differences (I) and with their change (D):

| Controller | Wanted value | Measured value | P | I | D |
|---|---|---|---|---|---|
| turn of the camera | aim x (305) | ball x | 0.065 | 0.0001 | 0.000001 |
| tilt of the camera | aim y (230 or 320) | ball y | 0.02 | 0 | 0.000001 |
| turn of the body | 500 | p | 0.015 | 0.0001 | 0.000001 |
| distance | 200 | q | 0.02 | 0 | 0.000001 |

With a ball, the program does these steps:

1. Add the output of the turn controller to p.
2. Cut p to 350 to 650, and cut q to 150 to 250.
3. Then add the output of the tilt controller to q. The order matters: q may leave its limits by one step, and the kick depends on it.
4. If steps 1 to 3 took less than 0.02 s, wait for the rest.
5. Publish one servo message with the duration 0.02 s: servo 19 to p, servo 22 to q cut to a whole number.
6. Update the body controller with p, and the distance controller with q (not cut to a whole number). Call the output of the distance controller d.
7. The turning rate is -(body output)/20 rad/s. At the limits of p that is about 0.11 rad/s.
8. Choose the speed ahead from the first row that fits:

   | Row | Depth camera | `usb_cam` | Result |
   |---|---|---|---|
   | 1 | d < 1 or y < 180 | d < 1 or y < 305 | 0.02 m/s ahead |
   | 2 | d > 1.2 or y > 260 | d > 1.2 or y > 335 | 0.02 m/s back |
   | 3 | 290 < x < 320 and 205 < y < 260 and 490 < p < 510 | 290 < x < 320 and 305 < y < 335 and the same | if not kicking: note "kicking" and start the kick in a thread with this ball |
   | 4 | anything else | the same | speed 0; the robot only turns |

9. If not kicking, publish the velocity on `/controller/cmd_vel`. The original does not ask here whether the mode is still running; [ask again in yours](#the-kick-mode-can-walk-on-after-it-was-ended).

These rules decide when the kick starts. While the ball is far, the camera looks up (q above 150), so d is below 1 and the robot walks. When the ball is near, the camera reaches its lowest place. Only a ball below the aim row then makes q smaller than 150 and d larger than 1. So the kick starts with the ball in rows 231 to 259 (321 to 334 with `usb_cam`), although row 3 of the table names a wider window.

On the aim row itself, 230 or 320, the kick starts in one case only: q is exactly 150 and the ball has been on that row since it was first seen, so that d is exactly 1.0. If the ball moved to that row, the D part has left q a trace above 150, and the robot walks on.

**Without a ball** the robot searches. Its camera sweeps both ways at once on a zigzag line, at most five steps a second:

1. Publish a zero velocity. The legs then [step on the spot](#while-it-searches-for-the-ball-the-robot-steps-on-the-spot).
2. Add 10 to p and 10 to q, each in its own direction.
3. If q is above 300 it becomes 300 and turns down; if below 100 it becomes 100 and turns up. For p the ends are 750 and 250.
4. Send servo 19 and 22 to p and q in 0.2 s, here both cut to whole numbers in the message but not in p and q, and wait 0.2 s.

### The kick

The kick is a fixed sequence for leg 1, the left front leg, aimed once at its start. It runs in its own thread, and pictures and camera go on meanwhile. (bx, by) is the center of the ball that started it. Places are x ahead, y left and z up in mm from the center of the body. If the ball has been forgotten by now, only the last step is done.

1. Send the stance. This ends the walk.
2. Remember where the ball is now.
3. Work out where the foot goes. Reach R = 250 + (by - H/2), minus 40 with `usb_cam`. Side S = 40 + (bx - W/2). Halves are cut to whole numbers, and one pixel counts as one millimeter.
4. Move leg 1 by `set_leg_position` of the own walking object, each time in 0.3 s and then waiting 0.5 s: to (130, 160, -50), to (R, S, -50), to (160, 140, -70).
5. If the ball is still known and its center is less than 20 pixels from where it was in step 2, in a straight line, it was missed. Then publish `traveling` with gait 2, stride 30, height 15, direction pi (back), time 1, steps 2, and wait 2.0 s.
6. Clear "kicking".

**Nothing ends a kick that has begun.** Its steps never look at the running flag, so after `set_running` false, `exit` or a missed heartbeat the leg still goes through all three places. `exit` forgets the ball, so step 5 is left out then. After `set_running` false the ball is still followed in the pictures, so the two steps back can come although the mode is off.

After the kick the program goes on: it follows or searches the ball and kicks again, until `set_running` false or `exit`. Within a kick, leg 1 gets its first command directly after the stance of step 1, without a pause, and whichever message reaches the servo program last wins. That is most often the stance (inferred): it goes through the walking program, whose loop takes it up only in its next round, up to 0.02 s later, while the leg command goes straight to the servo program. The stance then moves all six legs for 1 s, so leg 1 leaves out its first place and goes on from the second, 0.5 s later. Copy the order without a pause if your kick shall look like the original's.

With a picture of 640 x 400 the leg can reach every place. R then goes from 281 (280 on the aim row) to 309 and S from 11 to 39. All three places lie at most 182 mm from the upper leg axis, with 200 mm possible. The last place is 3.6 mm behind and 0.8 mm beside the place of that foot in `DEFAULT_POSE`.

The maker's manual describes an older kick program, which leaves the finding of the ball to `color_detect`, and says that the robot kicks once ([chapter 8](../overview/references.md#maker-manual-chapter-8) section 8.3). The program on the robot does neither.

How this is known: for the whole kick program, the maker's code, `intelligent_kick.py` on the robot; the public copy is the same but for one character in its first line. The rows in which a kick can start are worked out from the steps, and the reach from the leg lengths. How well the foot meets a ball was never tried.

## The hand reader: `hand_trajectory`

The other two programs work as a pair, and this is the one that looks. It moves nothing. From each picture it makes a sign, and from the places of the hand in many pictures a path. The hand mode, in the section after this one, acts on both.

### Interfaces of the hand reader

Only the first and the third topic carry results for the hand mode. The rest is the marked picture, the beep, the camera and five requests.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=role,name,name_in_code,type,callback_group where=node:/hand_trajectory notes=no -->
| Role | Topic or service | Name as the program writes it | Type | Callback group |
|---|---|---|---|---|
| publishes | /hand_trajectory/gesture | ~/gesture | std_msgs/msg/String | does not apply |
| publishes | /hand_trajectory/image_result | ~/image_result | sensor_msgs/msg/Image | does not apply |
| publishes | /hand_trajectory/points | ~/points | interfaces/msg/Points | does not apply |
| publishes | /ros_robot_controller/set_buzzer | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | does not apply |
| subscribes | /depth_cam/rgb/image_raw | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | default |
| serves | /hand_trajectory/enter | ~/enter | std_srvs/srv/Trigger | default |
| serves | /hand_trajectory/exit | ~/exit | std_srvs/srv/Trigger | default |
| serves | /hand_trajectory/init_finish | ~/init_finish | std_srvs/srv/Trigger | default |
| serves | /hand_trajectory/start | ~/start | std_srvs/srv/Trigger | default |
| serves | /hand_trajectory/stop | ~/stop | std_srvs/srv/Trigger | default |
<!-- END GENERATED -->

All five services have the type Trigger and always answer `success` true. In the table, "recognition" is the flag that lets the program look for hands:

| Service | Steps | `message` |
|---|---|---|
| `enter` | Listen to the camera, if it does not yet | `enter` |
| `exit` | Recognition off; stop listening | `enter` (the maker's slip; keep it) |
| `start` | State idle, drawn path empty, path counter c and the count of pictures without a hand 0, last place (0, 0), recognition on. The sign shown last, the sign counter and the path to be published are kept | `start` |
| `stop` | Recognition off; the path is kept | `stop` |
| `init_finish` | none | empty |

At the start the program builds MediaPipe's `HandLandmarker` with the model file, at most 2 hands and a least detection confidence of 0.2. The other settings stay at the defaults of 0.10.9: image mode, presence and tracking 0.5. The working thread starts after that, and the service `init_finish` comes last. The camera topic is fixed in the program: no parameter, argument or variable changes it.

### Signs from hand points

The program gets a sign from a picture by three questions: which hand counts, how far each finger is bent, and which row of a table fits. Pictures come through a queue of two like those of the kick. Each picture is mirrored left to right first, and all places below are places in the mirrored picture. With recognition off, the mirrored picture is published as it is. With recognition on, MediaPipe looks for hands in it, and its usual points and lines are drawn into the picture.

For each hand the label "Left" or "Right" of MediaPipe is exchanged. **Only a hand that is "Right" after the exchange counts**, so one that MediaPipe calls "Left". For the counted hand, take the 21 points as x and y from 0 to 1, parts of width and height. Do not scale them to pixels first, because the angles would differ. Pj is point j in MediaPipe's numbering. The five angles are absolute values of [`vector_2d_angle`](maker-libraries.md#points-boxes-and-angles) in degrees:

| Angle | First vector | Second vector |
|---|---|---|
| A0 thumb | P4 - P0 | P2 - P0 |
| A1 index finger | P0 - P6 | P7 - P8 |
| A2 middle finger | P0 - P10 | P11 - P12 |
| A3 ring finger | P0 - P14 | P15 - P16 |
| A4 little finger | P0 - P18 | P19 - P20 |

A straight finger gives an angle near 0. A finger is **bent** above 65 and **straight** below 49; in between it is neither. The first row that fits is the sign:

| Row | Sign | A0 | A1 | A2 | A3 | A4 |
|---|---|---|---|---|---|---|
| 1 | `fist` | > 10 | bent | bent | bent | bent |
| 2 | `hand_heart` | < 49 | straight | bent | bent | bent |
| 3 | `rock` | < 49 | straight | bent | bent | straight |
| 4 | `thumbs_up` | < 49 | bent | bent | bent | bent |
| 5 | `one` | > 5 | straight | bent | bent | bent |
| 6 | `two` | > 10 | straight | straight | bent | bent |
| 7 | `three` | > 10 | straight | straight | straight | bent |
| 8 | `OK` | > 10 | bent | straight | straight | straight |
| 9 | `four` | > 10 | straight | straight | straight | straight |
| 10 | `five` | < 49 | straight | straight | straight | straight |
| 11 | `six` | < 49 | bent | bent | bent | straight |
| 12 | `None` | anything else | | | | |

Because the first row wins, `thumbs_up` and `five` need a thumb angle of 10 or less, and `one` needs 49 or more.

### When a sign is published

A sign must be held before it goes out. If it is the same as in the last picture with a counted hand, a counter goes up by 1; otherwise it goes to 0. From a count of 5, that is from the sixth picture on, the sign becomes the **shown sign** and is published on `/hand_trajectory/gesture` with **every** picture.

This holds only for `None`, `fist`, `five`, `two`, `rock`, `OK` and `thumbs_up`. The other signs are never published and leave the shown sign as it is. Nothing is published while no hand counts. At the start of the program the shown sign and the last sign are both `None`. Only a change of sign clears the counter. A picture without a hand does not, and neither does `start`. So a sign that is held from before `stop` until after the next `start` is published again with the first picture. If two hands of one picture count, each goes through the counter, one after the other.

### Paths

A path is the list of places through which the hand moves between an open hand and a fist. The place of the hand is its middle: the mean of the points 0, 2, 9 and 17, times width and height, cut to whole pixels. With hands in the picture but no counted one, it is (0, 0); with two counted ones, that of the second.

The program is either idle or tracking. It also keeps a counter c, the last place, and two lists of the same points: one to be **published** and one to be **drawn**. "The lists" below means both. After all hands of a picture, counted or not, it does these steps once:

1. **Idle:** if the shown sign is `five`, add 1 to c, else c = 0. When c gets above 5: c = 0, beep, go to tracking, empty the lists. The picture in which `five` becomes the shown sign counts already, so tracking begins with the eleventh picture of a held open hand. That picture does not take step 2; the next one is the first to do so.
2. **Tracking,** if it was tracking before this picture and the shown sign is not `fist`: add 1 to c. The first time that is all. Later c stays 1, and if the middle of the hand is more than 2 and less than 100 pixels from the last place, add it to the lists. In any case it becomes the last place.
3. **If the shown sign is `fist`,** in both states: beep if tracking, and go to idle. If the list to be published is not empty, publish it on `/hand_trajectory/points`, oldest point first. Then c = 0, last place (0, 0), empty lists.
4. **No hand in the picture:** after more than 5 such pictures in a row go to idle, c = 0, last place (0, 0), and empty the drawn list only.

Three things follow. After the open hand you may move the hand in any shape but a fist, because only the shown sign matters here. The first counted place is usually more than 100 pixels from (0, 0), so it is not added but becomes the last place. And a fist becomes the shown sign only with its sixth picture, so the closing hand still adds points. There is also one oddity: neither step 4 nor `start` empties the list to be published. A fist shown later sends that old path, without a beep if the state is idle. That is [a fault to repair](#smaller-faults-to-repair-as-well), because the hand mode then walks.

### The picture of the hand reader

Besides its results, the program sends back what it saw. The mirrored picture goes out on `/hand_trajectory/image_result` as `rgb8` in full size with an empty header, for every picture from `enter` to `exit`. For every hand it carries MediaPipe's own drawing: `drawing_utils.draw_landmarks` of `mediapipe.solutions` with `HAND_CONNECTIONS` and the two default hand styles, `get_default_hand_landmarks_style` and `get_default_hand_connections_style`. That function wants [another form of the points](maker-libraries-picture-helpers.md#points-and-lines). These marks come on top, in this order:

| Mark | Place | Look |
|---|---|---|
| hand label after the exchange | (least x, least y - 10) of the hand | font `HERSHEY_DUPLEX`, scale 1, thickness 1, 255, 255, 0, smoothed (`LINE_AA`) |
| middle of the counted hand | its place | filled dot, radius 10, 255, 255, 0 |
| shown sign, once after each counted hand | (10, 70) | font `HERSHEY_SIMPLEX`, scale 1.2; first black with thickness 5, then 255, 255, 0 with thickness 2 |
| drawn path while tracking, from 3 points, only in a picture with a hand | point to point | line 4 wide, 200, 200, 0 |

A picture without a hand goes out unmarked. Where the table names no line type, it is OpenCV's default, not smoothed. With `debug` true the picture is published all the same, and before that shown in a window named `annotated_image`, in its own size and with red and blue exchanged for OpenCV. It is a default window, neither moved nor kept in front, and `waitKey(1)` follows each `imshow`. Keys do nothing. If an error comes up while the program works on a picture, it prints the error, publishes the picture with the marks drawn so far, and goes on.

How this is known: for the whole hand reader, the maker's code, `hand_trajectory.py` on the robot, and the [MediaPipe source](../overview/references.md#google-mediapipe-source) section "HandLandmarkerOptions" for its defaults.

## The hand mode: `hand_gesture`

This program acts on what the hand reader sends: a sign starts a stored motion, a path starts a walk. It is also the one of the pair that the client talks to.

### Interfaces of the hand mode

The two subscriptions exist only after `enter`. On `/servo_controller` the node has two publishers, one for the arm pose of `enter` and one for the player of the stored motions.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=role,name,name_in_code,type,callback_group where=node:/hand_gesture notes=no -->
| Role | Topic or service | Name as the program writes it | Type | Callback group |
|---|---|---|---|---|
| publishes | /controller/cmd_vel | /controller/cmd_vel | geometry_msgs/msg/Twist | does not apply |
| publishes | /ros_robot_controller/set_buzzer | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | does not apply |
| publishes | /servo_controller | servo_controller | servo_controller_msgs/msg/ServosPosition | does not apply |
| subscribes | /hand_trajectory/gesture | /hand_trajectory/gesture | std_msgs/msg/String | default |
| subscribes | /hand_trajectory/points | /hand_trajectory/points | interfaces/msg/Points | default |
| serves | /hand_gesture/enter | ~/enter | std_srvs/srv/Trigger | reentrant |
| serves | /hand_gesture/exit | ~/exit | std_srvs/srv/Trigger | reentrant |
| serves | /hand_gesture/heartbeat | hand_gesture/heartbeat | std_srvs/srv/SetBool | default |
| serves | /hand_gesture/init_finish | ~/init_finish | std_srvs/srv/Trigger | default |
| serves | /hand_gesture/set_running | ~/set_running | std_srvs/srv/SetBool | default |
| calls | /hand_trajectory/enter | /hand_trajectory/enter | std_srvs/srv/Trigger | reentrant |
| calls | /hand_trajectory/exit | /hand_trajectory/exit | std_srvs/srv/Trigger | reentrant |
| calls | /hand_trajectory/start | /hand_trajectory/start | std_srvs/srv/Trigger | reentrant |
| calls | /hand_trajectory/stop | /hand_trajectory/stop | std_srvs/srv/Trigger | reentrant |
<!-- END GENERATED -->

The program keeps a flag, "walking allowed", which is true at the start of the program. Only paths ask for it; signs do not. The requests set it and pass the state of the mode on to the hand reader:

| Service | Steps, in this order | Reply (`success`, `message`) |
|---|---|---|
| `enter` | Send the arm to servo 24: 500, 23: 500, 22: 150, 21: 180, 20: 810, 19: 500 in 1.5 s. Stance. Subscribe to the signs. Call `/hand_trajectory/enter`. Subscribe to the points, if not yet. Walking not allowed | true, `enter` |
| `set_running` true | Walking allowed. Call `/hand_trajectory/start`. Stance | true, `set_running` |
| `set_running` false | Walking not allowed. Call `/hand_trajectory/stop`. Stance | true, `set_running` |
| `exit` | Stance. Walking not allowed. Call `/hand_trajectory/exit`. Drop the subscription to the points | true, `exit` |
| `heartbeat` | as in the kick; the limit of 5 s does the same as `exit` | true, `start` |
| `init_finish` | none; offered last | true, empty |

The program waits for the answer to each call of `/hand_trajectory` without a time limit. If that program is gone, the request never gets its reply.

### A sign starts a motion

Four signs have a motion; all other words do nothing.

| Sign | Stored motion |
|---|---|
| `rock` | `attack` |
| `thumbs_up` | `twist_l` |
| `OK` | `wave` |
| `two` | `yes` |

The hand mode counts the messages once more before it acts:

1. On each sign message: if the word differs from the last one, or a motion is playing, the count becomes 0 and the word is remembered. Otherwise the count goes up by 1. Nothing else clears the count or the word: not a pause without messages, and not `enter`, `set_running` or `exit`.
2. At a count of 10 or more the word becomes the chosen sign. After a change of sign that is the eleventh message, so about the sixteenth picture of a held sign.
3. A thread looks at the chosen sign every 0.02 s. If it is in the table, the thread notes "playing" and beeps. It plays the motion with a player of its own, `ActionGroupController`, with these fixed positions for the arm: servo 19: 500, 20: 810, 21: 180, 22: 150, 23: 500, 24: 700. Hand them to `run_action` as `lock_servos` with the servo numbers as text, such as `'24'`, because the player [ignores other keys](stored-motion-files.md#the-steps-of-run_action) without a message. Then it sends the stance, forgets the chosen sign and notes "not playing".

**The walking program does not know of these motions.** The player is made without a status topic, so `/action_complete` says nothing about them, and a motion plays also while the robot walks. The player looks for the files in `/home/ubuntu/software/actionset_editor/ActionGroups`. If one is missing, you still get the beep and the stance, and a printed line. The running flag is not asked either: signs act whenever `/hand_trajectory` sends them. That does no harm, and yours may do the same, because `/hand_trajectory` sends signs only between its `start` and `stop`, which `set_running` calls.

If the sign is still held after the motion, it starts again with the tenth message after it. It takes ten and not eleven, because the messages during the motion have set the count to 0 and remembered the word, so none is lost for noticing a change.

### A path starts a walk

A path gives one velocity and a time. The direction comes from the line through the points, the time from their number. Gait, step height and step time are those the [walking program](../api/walking.md#gait-height-and-time-of-a-velocity-walk) uses for velocities.

1. Ignore a message with fewer than 5 points.
2. For each point in order: compare x and y with those of the point before. A larger x counts +1 to a sum X, anything else -1; the same for y in a sum Y. The first point is compared with the last point of the path before (at the start with 0, 0).
3. Fit a straight line through the points (`fitLine` with `DIST_L2`, 0, 0.01, 0.01). Its angle to the horizontal, from 0 to 90 degrees, is cut to a whole number.
4. Choose the velocity. A hand moved up means forward for the robot:

   | Angle | X or Y | Velocity in m/s |
   |---|---|---|
   | 0 to 29 | X > 0 (hand to the right of the mirrored picture) | `linear.y` 0.06 |
   | 0 to 29 | else | `linear.y` -0.06 |
   | 61 to 90 | Y > 0 (hand moved down) | `linear.x` -0.06 |
   | 61 to 90 | else | `linear.x` 0.06 |
   | 30 to 60 | | all zero |

5. If no walk is going on, start one in a thread: publish the velocity once on `/controller/cmd_vel`, wait n/3 seconds for n points, then send the stance. The formula in the code is n / 50 / 0.06 s. The thread looks before the velocity and then every 0.01 s whether walking is allowed. If not, it ends at once and sends nothing more; when walking was not allowed from the start, nothing is sent at all.
6. If a walk is going on, set "walking not allowed" and wait 0.1 s. The new path is dropped, and the first walk loses its end. Walking stays forbidden until `set_running` true.

How this is known: for the whole hand mode, the maker's code, `hand_gesture.py` on the robot; not tried.

## Constants

These are the numbers a maintainer may want to change, collected from the sections above. They are fixed in the programs; only the threshold can be changed by a request.

| What | Value | Where |
|---|---|---|
| Aim point of the kick | 305, 230 pixels (y 320 with `usb_cam`) | kick |
| Threshold at the start | 0.5: L within 50, a and b within 25 | kick |
| Smallest ball, its largest jump, and pictures until it is lost | area above 40 pixels and 100 pixels, both at half size; 11 | kick |
| Walking speed to the ball | 0.02 m/s | kick |
| Camera while following, and while searching | servo 19: 350 to 650, servo 22: 150 to 250; 250 to 750 and 100 to 300, 10 counts in 0.2 s | kick |
| Pictures until a sign counts | 6 | hand reader |
| Pictures of `five` before tracking | 11 in all: 6 until it is shown, of which the last counts as the first of 6 | hand reader |
| Distance between path points | more than 2, less than 100 pixels | hand reader |
| Messages until a sign acts | 11; 10 after the end of its own motion | hand mode |
| Path: fewest points, walking speed and time | 5; 0.06 m/s; 1/3 s for each point | hand mode |

Waits that count pictures or messages have no fixed time: they get longer when fewer pictures come. For the threshold the phone app offers 0.05 to 1.00.

How this is known: Hiwonder's code of the three programs; the range in the app from [chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.3.4.

## Check your copy

The tests with their expected results are on a page of their own, [tests for ball kicking and hand signs](app-programs-kick-gestures-tests.md). They cover the angles, the signs, a whole sequence of pictures, the walks of a path, the signs that act, the control step and the leg of the kick. Nothing moves in them, because listeners stand in for the walking and servo programs.

## What a rebuild should not copy

The worst faults leave the robot walking, stepping or kicking after you wanted it to stop. None of the repairs changes a name, a type or a reply. So a copy with them still works with the original parts; it only sends other messages at these places.

<!-- BEGIN GENERATED problems page=rebuild/app-programs-kick-gestures-actions.md -->
### Each entry of the hand mode makes hand signs act sooner

- **Affects:** `/hand_gesture`, topic `/hand_trajectory/gesture`
- **What you see:** By the code a sign must arrive 11 times after the first `enter`, 6 times after the second and 4 times after the third. Leaving the mode does not help.
- **Why:** Every call of `enter` subscribes to the signs again and nothing removes the old subscription, so each message is counted several times.
- **What to do:** Start the program again to get back to 11. In a rebuild subscribe once, or remove the subscription at `exit`.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/hand_gesture.py functions enter_srv_callback, exit_srv_callback and gesture_callback (inside the container)

### A second hand path during a walk leaves the robot walking and later paths without effect

- **Affects:** `/hand_gesture`, topic `/hand_trajectory/points`
- **What you see:** By the code the robot goes on walking in the first direction. Further paths change nothing. A slanting path, between 30 and 60 degrees, sends a velocity of zero, so the robot steps on the spot for the time of the path.
- **Why:** The second path clears the flag that both ends the first walk and allows new ones, and the ended walk sends no stance. For slanting paths the program has no direction and sends its velocity all the same.
- **What to do:** Call `/hand_gesture/set_running` with false: it sends the standard stance. With true afterwards paths work again. In a rebuild end the first walk with the stance, drop the new path as the original does, and leave walking allowed, so that the next path works. Ignore slanting paths.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/hand_gesture.py functions get_hand_points_callback and move_action (inside the container)

### While it searches for the ball the robot steps on the spot

- **Affects:** `/intelligent_kick`
- **What you see:** By the code the legs step in place as long as no ball is found, also during a kick if the ball has gone out of sight. After a kick the search begins again, so the mode does not end by itself.
- **Why:** Without a ball the program sends a velocity of zero with every picture, and by the walking code a zero velocity is a walk like any other.
- **What to do:** Call `/intelligent_kick/set_running` with false when the ball has been kicked. In a rebuild send no velocity in a search but one standard stance at its beginning, also in the first search. During a kick, hold it back until the kick is over; it would pull the leg back.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions main and kick_ball (inside the container); [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/move.py, function CmdVelGenerator

### The kick mode can walk on after it was ended

- **Affects:** `/intelligent_kick`
- **What you see:** By the code the robot can walk on after `set_running` with false, `exit` or a missed heartbeat, although the reply says success. In a trial on a PC a velocity followed the stance in 344 of 600 tries, up to 22 ms later.
- **Why:** The thread that works on the pictures asks whether the mode is running, then waits up to 0.02 s, and then sends its velocity without asking again. If the mode is ended in between, the velocity goes out after the stance, and by the walking code it starts a walk again. A velocity that comes before the walking program has taken up the stance, within 0.02 s, is dropped.
- **What to do:** Call `/intelligent_kick/set_running` with false and, at least 0.1 s later, `/intelligent_kick/exit`: the thread is idle by then, so the second stance is the last word. In a rebuild ask again directly before sending, and let one lock cover this question with the sending, and the ending of the mode with its stance.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions main, set_running_srv_callback and exit_srv_callback (inside the container); [maker-code](../overview/references.md#maker-code) src/driver/controller/controller/step_controller.py, functions loop and cmd_vel

### A kick that has begun cannot be stopped

- **Affects:** `/intelligent_kick`
- **What you see:** By the code leg 1 goes through all three places of the kick, about 1.5 seconds, also after `set_running` with false, `exit` or a missed heartbeat. After `set_running` with false the robot can then still walk two steps back.
- **Why:** The kick runs in a thread of its own that never looks whether the mode is still running.
- **What to do:** Keep hands away from the left front leg for two seconds after ending the mode. Use `/intelligent_kick/exit`: it forgets the ball, so the steps back are left out. In a rebuild look at the running flag before each of the kick's steps. If the mode has ended, leave out the rest and send the stance.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions kick_ball, set_running_srv_callback and exit_srv_callback (inside the container)
<!-- END GENERATED -->

### Smaller faults to repair as well

Each row gives a fault of the original and what your copy should do. After the first three the robot can walk on by itself; after the fourth it can step on the spot. The last two rows concern the hand programs working together.

| In the original | In yours |
|---|---|
| None of the programs sends anything when it ends | If your last command was a velocity, or a kick is under way, end the kick and send the stop, `gait` 0 with `time` 1.0, [before ROS shuts down](app-programs-launch-files.md#end-a-program-with-a-stop). It is the stop of all your programs; the stance is for the requests, as in the original |
| `enter` of the kick takes its stance only through its own walking object, so a walk of `/controller` goes on | Send the stance message at `enter` too, if a velocity was sent |
| An error in the picture loop of the kick ends the loop without a message, while the last velocity goes on | Catch it, send the stance and report the error |
| The zero velocity at `exit` of the kick travels on another topic than the stance after it. If it is handled last, the robot steps on the spot. The original sends all three commands of the table | Send only the stance message on `/controller/traveling`. Leave out the zero velocity, and also the `DEFAULT_POSE` of the own walking object, which asks for the same stance a second time |
| An error in the kick's leg calculation ends the kick's thread with "kicking" still set, and the robot never walks to the ball again | Clear "kicking" in every case |
| If the first counted hand after the start gives `None`, the counter of `/hand_trajectory` does not exist yet. The error is caught, and pictures are left half processed until another sign is seen | Begin with 0 |
| The count of `/hand_gesture` is not cleared by a pause. If the hand leaves the picture as the motion begins, a single later message with the same sign starts it again | Clear the count after a motion, but keep the word. A pause before the motion need not clear anything |
| If a stored motion raises an error, the thread of `/hand_gesture` ends and no sign works any more | Catch the error and go on |
| The loop of `/hand_gesture` that waits for `/hand_trajectory` runs without a pause and without a time limit | Wait at most 5 s. Then do the other steps of the request all the same, above all the stance, and answer `success` false with the usual text |
| A path that was never published outlives `start` and a lost hand, and any later fist sends it, so the robot can walk without a new hand movement | Empty both lists in `/hand_trajectory` at `start` and when the hand is lost |
| A sign starts its motion during a walk by path, and a path starts its walk during a motion. Then both move the legs | In `/hand_gesture` drop the sign or the path that comes while the other is going on |

How this is known: Hiwonder's code; not tried. The repairs and their time limit are advice of this page.

## What it must copy to stay compatible

The phone app and the other half of the hand pair rely on these points:

- All names, types and reply texts of the tables, also `enter` as the answer of `/hand_trajectory/exit`.
- The reply of `/intelligent_kick/get_target_color`: three whole numbers joined by commas, without spaces.
- The word `two`, and signs sent with every picture, because `/hand_gesture` counts them.
- Paths in pixels of the mirrored picture.
- Marked pictures as `rgb8` in the size of the camera picture. The kick sends them also before `enter`; the phone app shows these topics.
- No `init_finish` service at `/intelligent_kick`; `/hand_gesture` and `/hand_trajectory` have one.

**Next:** the [tests](app-programs-kick-gestures-tests.md) for your copy, then the [dances](app-programs-dances.md), the program `perform_actions` that moves legs and arm for the phone app.

## Open questions

What is open here cannot be read from the programs. It needs the robot, a ball and a hand. Until then you cannot know for how many seconds a sign must be held, or whether the kick hits.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Signs from hand points:** stand before the camera, call `/hand_trajectory/enter` and `/hand_trajectory/start` without entering `/hand_gesture`, and enter which hand of the person, left or right, gives messages on `/hand_trajectory/gesture`. Nothing moves.
- TODO(robot-on): **Signs from hand points:** enter how many pictures a second `/hand_trajectory/image_result` carries while recognition is on; all hold times follow from it.
- TODO(robot-on): **The kick:** after the test on a stand below, on a free floor with a soft ball and somebody ready to catch the body, hands away from the left front leg, enter whether the foot meets it, the size of the ball, and where it lay before the robot when the kick began.
- TODO(robot-on): **The kick:** with the robot on a stand, record `/servo_controller` during a kick and enter whether the stance message comes before or after the first message for leg 1.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>6 places cited</summary>

  - src/app/app/common.py, class Heart
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/move.py, function CmdVelGenerator
  - src/driver/controller/controller/step_controller.py, functions loop and cmd_vel

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.3.4
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8)): section 8.3
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source)): section "HandLandmarkerOptions"
- [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) ([details](../overview/references.md#google-hand-landmarker-model))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
