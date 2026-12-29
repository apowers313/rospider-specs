<!--
title: "Example programs: hands, faces and bodies"
description: "How to write the five MediaPipe examples -- hand joints, finger drawing, hand signs that start motions, the arm that follows a face, the front legs that copy a person -- with rules, constants and tests."
part: rebuild
status: draft
order: 85
group: Examples, voice and large models
-->
# Example programs: hands, faces and bodies

Five demonstration programs let a person work the robot through its camera. Two only show what they see: the joints of a hand, or the name of a figure drawn in the air. Three move the robot: one plays a stored motion for a hand sign, one turns the arm after a face, and one lets the two front legs copy a person's arms. Google's library MediaPipe finds the points of hand, face and body in each picture. What you write is the rules that turn points into commands for the servos. Nothing else on the robot needs these programs. Remember one thing: the program that copies arms lifts the front legs off the floor while the robot stands on the other four, so try your copy on a stand first.

This page rests on the maker's code on the examined robot, read completely; none of these programs was run on the robot. The results under [Check your copy](#check-your-copy) were worked out on a PC. How well the rules work with real people is not known. Read first: [shared libraries](maker-libraries.md).

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing shows what each program looks for and where its result goes. Every program opens a window; it is drawn only where it is the whole result.

```mermaid
flowchart LR
  C["Camera"] -->|pictures| HD["hand_detect<br/>joints of a hand"]
  C --> FT["finger_trajectory<br/>path of a fingertip"]
  C --> HG["hand_gesture<br/>sign of a hand"]
  C --> PC["pose_control<br/>arms of a person"]
  C --> FA["face_track<br/>place of a face"]
  HD --> W["Window"]
  FT --> W
  HG -->|stored motions| S["Servo program"]
  PC -->|"servos 1 to 6"| S
  FA -->|"servos 19 to 24"| S
  FA <-->|"place, positions"| K["Arm calculation"]
```

## How a raised arm lifts a leg

Follow one arm through `pose_control`. A person stands in front of the robot and lifts the right upper arm 45 degrees above the line of the shoulders.

The camera sends a picture on the topic `/depth_cam/rgb/image_raw` (a topic is a named stream of ROS 2 messages). The program mirrors it, so that people see themselves as in a mirror, and hands it to MediaPipe. MediaPipe returns 33 points in the picture, among them both shoulders, elbows and wrists. From three of them the program works out the angle between the line of the shoulders and the upper arm. It is -45 degrees; the minus sign means that the arm turns counterclockwise in the picture.

A servo takes its position as a count from 0 to 1000, and 1000 counts are 240 degrees. So the angle becomes -187.5 counts. They are added to the resting count 425 of servo 3, which moves the upper part of the left front leg. The program cuts the sum to a whole number, 237, and keeps it in a range fixed for this servo. It then publishes the count on the topic `/servo_controller`, to be reached in 0.02 s. The servo program (`/controller_manager`) passes it on toward the servo, and the leg that faces the person's arm rises with it.

The other programs take the same way: points, then angles or a middle, then a decision. This has three consequences:

- **The rules are flat.** They see angles in the picture, not in space, so a hand seen from the side gives other signs.
- **Time is counted in pictures.** A sign must be held for more than 20 of them, so how long that takes depends on how fast the computer is.
- **Without a person no new command goes out.** The joints then stay where the last command put them.

How this is known: Hiwonder's code, `pose_control.py` and `hand_gesture.py`; the numbers of the example worked out on a PC. What happens after the topic is told on [servos](../hardware/servos.md#how-an-angle-becomes-a-joint-position).

## What you need

MediaPipe and OpenCV do most of the work with the pictures. The rest comes from parts of the robot's software that other pages describe, so have these ready first:

| Part | Used for | Where it comes from |
|---|---|---|
| the package `example` | holds the five programs | [its installation rules](example-programs-body-and-vision.md#the-package) |
| MediaPipe 0.10.9, in the container | finds hands, faces and bodies; brings its own models for four of the programs | no longer offered for this processor in this version; [take 0.10.18](#which-mediapipe-to-take) |
| the file `hand_landmarker.task`, 7819105 bytes | the model that `hand_detect` opens, in the folder `model` beside its program | [published by Google](../overview/references.md#google-hand-landmarker-model) |
| OpenCV 4.12.0, NumPy 1.24.4, in the container | drawing, outlines, angles | [Python packages](commissioning-container.md#3-python-packages) |
| the stored motions `attack`, `twist_l`, `wave`, `forward_flutter` and `body_1`, and their player | files of servo positions that are played one after another | [stored motions](stored-motion-files.md) |
| the walking program's class `StepController` | stances, that is ways to stand | [walking program](walking-program-commands.md#methods-of-stepcontroller) |
| the arm calculation `/arm_kinematics` | servo counts for a place of the gripper, for `face_track` | [manipulator kinematics](manipulator-kinematics-program.md) |
| a desktop session | every one of these programs opens a window | [container](../software/container.md) |

### Which MediaPipe to take

The robot's version 0.10.9 cannot be installed any more, but 0.10.15 and 0.10.18 are offered for Python 3.10 on this processor. Everything that the five programs call is still in both: the modules for hands, bodies, faces and drawing styles and the `HandLandmarker` are the same files as in 0.10.9, and `drawing_utils` differs only in its type marks and layout. So the programs should run unchanged with 0.10.18 (inferred; not tried). Mind two of its needs. It asks for `protobuf` 4.25.3 or later, below 5, while the robot has 3.20.3, and for a `numpy` below 2. Its installation can also bring a second OpenCV into the account, so check the [OpenCV version](commissioning-container.md#3-python-packages) afterwards.

How this is known: Hiwonder's code; versions from `evidence/2026-12-29-computer-and-container/container-python.txt`; the [package index](../overview/references.md#mediapipe-package-record), and the source files of [MediaPipe](../overview/references.md#google-mediapipe-source) 0.10.9, 0.10.15 and 0.10.18, compared on 2026-12-29.

## Programs and launch files

With the parts in place, each program becomes a console command of the package. Three things carry the same name: the command, its launch file `<command>.launch.py` (a launch file starts several programs at once), and its module below `example.mediapipe_example.include.`. The node, the running program as ROS 2 sees it, is named differently in two cases:

| Command | Node name | What it does | Its launch file starts besides the camera |
|---|---|---|---|
| `hand_detect` | `/hand_detect` | marks the joints of hands | nothing |
| `finger_trajectory` | `/finger_trajectory` | names a figure drawn in the air | nothing |
| `hand_gesture` | `/hand_gesture` | plays a stored motion for a hand sign | `controller.launch.py` |
| `face_track` | `/face_tracking` | turns the arm after a face | `controller.launch.py` |
| `pose_control` | `/pose_control_node` | moves the front legs like a person's arms | `controller.launch.py` |

The launch files take no arguments and pass no parameters. Those of the last three include `controller.launch.py` first, then `depth_camera.launch.py`, and start the program last; the first two start the camera, then the program. They need the variable `need_compile`, as [the other examples do](example-programs-body-and-vision.md#launch-files).

Stop the robot's own programs before you start one of these ([how](../software/operations.md#stop-the-robots-programs)). Otherwise the launch file starts the camera driver a second time, and `controller.launch.py` does the same with the board driver and the servo, arm and walking programs. For `hand_gesture` there is one more reason: the phone app has [another program of this name](app-programs-kick-gestures-actions.md#the-hand-mode-hand_gesture) with other signs, and the two must not run at the same time.

How this is known: Hiwonder's code (the programs and their launch files); not tried.

## Services and topics they offer

A running program tells others that it is ready by a service, a request that gets an answer. The three programs that move something offer the service `~/init_finish` when their start is over; `~` stands for the node name. Its answer is always success, with an empty message.

The table shows the services of `face_track` and `pose_control`; the third is `/hand_gesture/init_finish`. All have the type `std_srvs/srv/Trigger`, and none moves the robot.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,effect,reply where=page:rebuild/example-programs-hands-and-bodies.md notes=no -->
| Service | Effect | Reply |
|---|---|---|
| /face_tracking/start | Nothing: the program follows faces from its start on and never looks at this switch. | Always success, at once. The message is start. |
| /face_tracking/stop | Nothing useful: the program goes on following, and the call fails. | none |
| /face_tracking/init_finish | Does nothing; that it exists tells that the node has finished starting. | Always success. |
| /pose_control_node/init_finish | Does nothing; that it exists tells that the node has finished starting. | Always success. |
<!-- END GENERATED -->

So neither switch of `face_track` works. `/face_tracking/start` changes nothing. The function behind `/face_tracking/stop` uses a name that the file does not define, so it raises an error before it answers. What then becomes of the program was not tried ([known problem](../api/maker-applications.md#the-face-tracking-example-cannot-be-stopped-by-its-service)). In yours, let the two switch the following on and off.

Only `face_track` also publishes its picture, for a viewer on another computer:

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning where=page:rebuild/example-programs-hands-and-bodies.md notes=no -->
| Topic | Type | Meaning |
|---|---|---|
| /face_tracking/image_result | sensor_msgs/msg/Image | The camera picture, bgr8, with the boxes and key points of the faces drawn in. |
<!-- END GENERATED -->

Its header is empty, so it lacks the time of the camera picture.

How this is known: Hiwonder's code; no service was called on the robot.

## What all programs share

Behind these interfaces the programs are built alike, so the common parts are described once, in the order in which they run.

### Start, stances and beeps

Programs that move something wait without a limit for the service `/controller_manager/init_finish`, because its existence tells that the servo program is ready. The sections below then use three short forms:

- **Servo positions** are written as servo: count, for example 19: 500. Servos 19 to 24 are the arm, from its foot to the gripper.
- **"Stance DEFAULT_POSE"** is the standard way to stand. The program makes a [walking object](walking-program.md) of its own, an object of `StepController`, and lets it move the legs.
- **A beep** is one message on `/ros_robot_controller/set_buzzer` with `freq` 1900, `on_time` 0.2, `off_time` 0.01, `repeat` 1.

Stored motions are played by a [player of their own](stored-motion-files.md#the-player). Its argument `lock_servos` holds chosen servos at fixed counts during the motion; its keys must be text, such as `'19'`.

### Pictures and their colors

The programs listen to `/depth_cam/rgb/image_raw` with queue 1 and turn each picture into `bgr8` with `cv_bridge`; `hand_detect` takes `rgb8`. They hold at most two pictures, the newest, so a slow program drops pictures instead of falling behind. `pose_control` has no such queue and works inside the callback, the function that receives the picture. All but `face_track` mirror the picture left to right before anything else.

MediaPipe expects the colors in the order red, green, blue. Only `hand_detect` does this right; the other four hand over blue, green, red. MediaPipe then sees blue faces and hands, which should make it find them less surely (inferred). Convert the picture in yours. `hand_detect` turns its picture back to blue, green, red before it shows it, so all windows have true colors. The programs with the older interface draw joints and body with `drawing_utils.draw_landmarks`, the points and the connections (`HAND_CONNECTIONS` or `POSE_CONNECTIONS`), and no style: that gives MediaPipe's plain one. Colors in the text below are blue, green, red.

### End

Ctrl+C ends each program. `hand_detect` also ends with `q` or Esc; the windows of the others know no key for the end. `hand_gesture` and `face_track` hold steps for a last pose, but nothing in the original leads there: `rclpy` shuts ROS down on Ctrl+C before the program could send anything. So the arm stays where it is. How a program keeps ROS running until its last message is out is told under [end a program with a stop](app-programs-launch-files.md#end-a-program-with-a-stop). For `face_track` keep the executor running too until the answer of the arm calculation has come. These are the steps, for a copy that does reach them. ROS is shut down after the last one:

| Program | Steps for the end |
|---|---|
| `hand_gesture` | the stance in 1 s, wait 1 s; the arm pose of its start in 1 s, wait 1 s |
| `face_track` | the stance in 1 s; at once the request for the place (0.18, 0.0, 0.28) m; its answer in 1.5 s, wait 1.8 s |

How this is known: Hiwonder's code, all five programs; the use of text keys from the [player](stored-motion-files.md#the-player).

## Joints of a hand: `hand_detect`

The simplest of the five comes first, because it shows what MediaPipe finds and decides nothing. It uses MediaPipe's newer interface ("tasks"), the others the older one ("solutions").

1. At the start, make a `HandLandmarker` from the model file, with `num_hands` 2 and all other settings at their defaults. The defaults treat each picture as a single one.
2. For each picture: mirror it, and find the hands.
3. Draw the result with [`draw_hand_landmarks_on_image`](maker-libraries-picture-helpers.md#drawing-mediapipe-results-mediapipe_visual).
4. Show it in the window `hand_detect`.

How this is known: Hiwonder's code, `hand_detect.py`.

## Bends of the fingers

The next two programs must know what the hand means, not only where it is. Both read a sign from five numbers, the bend of each finger. MediaPipe's older `solutions.hands.Hands` finds one hand and returns 21 points as fractions of the picture; multiply them by its width and height.

The drawing shows how the points are numbered, and what a bend is: the angle between two arrows on the same finger.

![The 21 numbered points of a hand, and the two vectors of a stretched and of a bent index finger](../images/example-programs-hands-and-bodies/hand-points-and-bends.svg)

Point 0 is the wrist. Points 1 to 4 are the thumb, 5 to 8 the index finger, 9 to 12 the middle finger, 13 to 16 the ring finger and 17 to 20 the little finger, each from the palm to the tip.

Each bend is the size, without its sign, of [`vector_2d_angle`](maker-libraries.md#points-boxes-and-angles) between two vectors, in degrees. In the table pA - pB is the vector from point B to point A:

| Finger | First vector | Second vector |
|---|---|---|
| thumb | p3 - p4 | p0 - p2 |
| index | p0 - p6 | p7 - p8 |
| middle | p0 - p10 | p11 - p12 |
| ring | p0 - p14 | p15 - p16 |
| little | p0 - p18 | p19 - p20 |

A stretched finger gives nearly 0, a bent one up to 180. A finger counts as **straight** below 49 and as **bent** above 65; for the thumb, bent begins above 53. Between the limits, and exactly on one of them, it is neither, and then no row of the next table that asks for one of the two fits.

### From bends to a sign

With the five bends, try the rows of this table from the top; the first that fits names the sign:

| Sign | Thumb | Index | Middle | Ring | Little |
|---|---|---|---|---|---|
| `fist` | bent | bent | bent | bent | bent |
| `gun` | straight | straight | bent | bent | bent |
| `hand_heart` | straight | bent | bent | bent | bent |
| `one` | above 5 | straight | bent | bent | bent |
| `yes` | bent | straight | straight | bent | bent |
| `three` | bent | straight | straight | straight | bent |
| `OK` | bent | bent | straight | straight | straight |
| `four` | bent | straight | straight | straight | straight |
| `five` | straight | straight | straight | straight | straight |
| `six` | straight | bent | bent | bent | straight |
| `none` | anything else | | | | |

`hand_gesture` uses the whole table. `finger_trajectory` knows only `five`, tried first, and `one`. So there a straight index finger with a straight thumb counts as `one` too, as long as the thumb's bend is above 5.

The original has another row, `thumbs_up`, with the same conditions as `hand_heart`; it can never be reached. Hiwonder's public code calls `yes` `two` and lacks that row.

The two programs also give MediaPipe different limits for how sure it must be:

| Setting of `Hands` | `finger_trajectory` | `hand_gesture` |
|---|---|---|
| `static_image_mode`, `max_num_hands` | false, 1 | false, 1 |
| `min_detection_confidence` | 0.6 | 0.4 |
| `min_tracking_confidence` | 0.05 | 0.4 |

How this is known: Hiwonder's code, functions `hand_angle` and `h_gesture` of both files.

## Drawing in the air: `finger_trajectory`

This program uses two signs as a pen. The user raises the index finger to begin, draws a figure and opens the hand; the program names the figure. It moves nothing. (The original offers to send on `/servo_controller` and never does; leave that out.)

### Waiting and drawing

The program is either waiting or drawing. For each picture with a hand it draws the hand's joints, finds the sign, and takes the fingertip p8 with its fractions. Then the row for its state applies:

| State | What the picture shows | What the program does |
|---|---|---|
| waiting | `one` | adds 1 to a counter; when it passes 20, forgets the old points and begins to draw, with the first point from the next picture |
| waiting | any other sign | sets the counter to 0 |
| waiting | no hand | leaves the counter |
| drawing | any sign but `five` | adds the tip to the points if it is the first or more than 5 pixels from the last one; shows the points as a blue line, thickness 4, as soon as there are three |
| drawing | `five` | ends the drawing and names the figure |
| drawing | no hand for more than 2 s | ends the drawing and forgets the points |

The mirrored picture is shown in the window `image`, also without a hand; then it shows neither joints nor the blue line. The space bar in it forgets the points at any time.

The original never sets the counter back when drawing begins or ends. After an open hand this does no harm, because the next picture with `five` does it. After a lost hand the counter still stands at 21, so the first `one` begins a new figure at once. Set it to 0 when drawing begins in yours.

### Naming the figure

A figure gets its name from the number of its corners, so the steps clean the line first and count afterwards. An outline here is what OpenCV finds around a white area.

1. Cut the points to whole pixels and join them, in order and without closing the figure, by a white line of thickness 1 on a black picture. The picture is 100 pixels wider than the largest x less the smallest x, and 100 pixels higher than the same difference in y; the figure is moved so that its smallest x and its smallest y both become 50. Fewer than three points draw nothing.
2. Take the largest outer outline with an area above 300 and fill it.
3. Erode, then dilate, with a 5 x 5 square: first take a layer off the white area, then put one on. This removes the thin ends of the line. The original does this pair three times, which gives the same as once. Three erosions followed by three dilations would be something else.
4. Take the largest outer outline with an area above 300 again, and simplify it with `approxPolyDP`, closed, tolerance 0.026 times its length.
5. Count the corners: 3 `Triangle`; 4 or 5 `Square`; 6 to 9 `Circle`; 10 `Star`; anything else has no name.
6. Show the result in the window `track`, on black: the outline in green and the simplified one in red, both of thickness 2. Write the name at (10, 40) in `FONT_HERSHEY_SIMPLEX`, scale 1.2, thickness 2, color (255, 255, 0). Print the number of corners.

A figure without an area above 300, such as a straight line, raises an error. The program logs it and goes on waiting.

How this is known: Hiwonder's code, `finger_trajectory.py`.

## Hand signs that start motions: `hand_gesture`

With the same bends this program makes the robot act: a sign held long enough plays a stored motion. Four signs have one; the others are shown and do nothing.

| Sign | Stored motion | What the motion does |
|---|---|---|
| `gun` | `attack` | strikes with both front legs, standing on the middle and rear legs (inferred) |
| `hand_heart` | `twist_l` | twists the body left and right over standing feet |
| `OK` | `wave` | waves with the left front leg |
| `fist` | `forward_flutter` | lunges forward |

All four move the legs, so give the robot free floor ahead before you show it a hand.

### Start of the hand sign program

1. Make a walking object and wait for the servo program.
2. Take the stance DEFAULT_POSE in 1 s and wait 1 s.
3. Send the arm pose 19: 500, 20: 750, 21: 200, 22: 150, 23: 500, 24: 700 in 1 s and wait 1 s.
4. Start one thread for pictures and one for motions.

### From a held sign to a motion

For each picture with a hand, unless a motion is running:

1. Draw the joints, and the sign's name in capitals at (10, 100).
2. If the sign is one of the four and the same as in the last picture with a hand, count one up. If it is one of the four but new, set the count to 0.
3. Remember the sign, whatever it is, also `none`.
4. When the count passes 20, so in the 22nd picture with the same sign, start the motion.

Pictures without a hand do not break the row; one picture with any other sign does.

The motion thread then beeps and plays the motion to its end, with the six arm servos held by `lock_servos` at the counts of the start pose. After that it forgets sign and count, and the program looks again.

The window `result_image` shows the mirrored picture, during a motion too, but then without joints and name. The name is written in `FONT_HERSHEY_SIMPLEX`, scale 1.2: (255, 255, 0) of thickness 2 on black of thickness 5.

How this is known: Hiwonder's code, `hand_gesture.py`; what the motions do from [stored motions](../api/stored-motions.md), read from the files and not played.

## The arm follows a face: `face_track`

This program needs no sign, because the place of a face is enough. The arm keeps the gripper level at a fixed distance ahead. It raises and lowers it, and turns servo 19, the foot of the arm, until the face is in the middle of the picture.

### Start of the face program

1. Wait for the servo program, for `/arm_kinematics/init_finish` and for `/arm_kinematics/set_pose_target`. The last is the [service](../api/manipulator.md#from-a-gripper-position-to-joint-values) that turns a place of the gripper into servo counts.
2. Take the stance DEFAULT_POSE in 1 s.
3. Without waiting, ask for the point (0.18, 0.0, 0.28) m with pitch 0, range -90 to 90, step 1.0. Pitch 0 means a level gripper.
4. Send the answer for servos 19 to 22 with 23: 500, 24: 500 in 1.5 s, and wait 1.8 s. Without a solution send nothing and do not wait.
5. Begin to follow at once.

### From a face to an arm position

For each picture, which is not mirrored here, run `solutions.face_detection.FaceDetection` with `min_detection_confidence` 0.3 and turn the result into pixel boxes with [`mp_face_location`](maker-libraries.md#faces-from-mediapipe). A counter c, from 0 to 20, tells how steadily a face has been seen.

**With a face,** c goes up by 1. From c = 5 on, take the face whose middle (x, y) is nearest to the middle of the picture. W and H are the picture's width and height. Then:

1. `s = s + 0.055 (W / 2 - x)`, cut to 200 to 800. It starts at 500 and is the count of servo 19.
2. `z = z + 0.00006 (H / 2 - y)`, cut to 0.23 to 0.30 m. It starts at 0.28 and is the height of the gripper.
3. Ask for (0.18, 0.0, z) with pitch 0, range -180 to 180, step 1.0. If steps 1 to 3 took less than 0.02 s, wait for the rest. The time begins with step 1, so the search for faces before it does not count.
4. Send with 0.02 s: 19: s cut to a whole number; 20 to 22 of the answer; 23: 500; 24: 500. Without a solution send only 19.

**Without a face,** c goes down by 1. At 0 the controllers of steps 1 and 2 are cleared. They are [`PID`](maker-libraries.md#controller-sdkpid) controllers with I and D of 0, so each step only answers the error of the present picture.

At the end of each picture, draw boxes and points of all faces. Publish the picture on `/face_tracking/image_result` as `bgr8`, and show it, with the picture rate added, in the window `result`.

How this is known: Hiwonder's code, `face_track.py`.

## The front legs copy a person: `pose_control`

This is the only program here that moves single legs from a picture. The robot takes a stance on its middle and rear legs, and the front legs move freely.

The drawing shows which part of an arm drives which servo. Left and right match as in a mirror: when the two face each other, the person's right arm moves the robot's left front leg.

![The points 11 to 16 on a person's arms, and the servos 1 to 6 of the front legs that follow them](../images/example-programs-hands-and-bodies/arms-and-front-legs.svg)

Do not take the sides from the original's own names: it calls servos 1, 3 and 5 the right ones.

### Start of the copying program

1. Wait for the servo program.
2. Play the stored motion `body_1`, which takes a middle stance, with 19: 500, 20: 750, 21: 100, 22: 240, 23: 500, 24: 700 held by `lock_servos`.
3. Send the resting counts of the [table below](#from-arm-angles-to-servo-counts) in 1 s and wait 1.2 s.

### Points of a body

For each picture:

1. Mirror it.
2. Run `solutions.pose.Pose` with `static_image_mode` false, `model_complexity` 1, `min_detection_confidence` 0.6 and `min_tracking_confidence` 0.7.
3. Draw the body, and turn the 33 points into whole pixels (x times the width, y times the height, cut). Draw each as a filled circle of radius 5 in (255, 0, 0). Points 11, 12 and 14 get other colors: (255, 255, 0), (0, 255, 255) and (0, 255, 0).
4. Show the picture in the window `image` at 1280 x 800.

Without a body nothing is sent, so the legs stay where they are.

Used are the points 0 to 6 (nose and eyes), 11 and 12 (shoulders), 13 and 14 (elbows), 15 and 16 (wrists). In the mirrored picture the odd ones are at the right; they belong to the person's right arm.

`angle(A, B, C)` is `vector_2d_angle(B - A, C - B)`. It is 0 when the three points lie in one line, and positive when the way from A over B to C turns clockwise in the picture. An arm folded exactly back gives +180. Work with whole numbers here, because a -0.0 among fractions can turn it into -180. If two of the three points fall on the same pixel there is no angle. The original then takes the test of a pose for passed. While copying it logs an error and sends no count for this picture.

### Poses that begin and end the copying

Finding a body is not enough to start the copying. The person first shows two poses, one after the other, and ends with a third. Three rules recognize them:

- *Hands over the head:* the distance of the wrists is at most that of the shoulders; both wrists are at least as high in the picture as every one of the points 0 to 6; `angle(11, 12, 14)` and `angle(13, 11, 12)` are both at least 40.
- *Arms spread:* the sizes of `angle(15, 13, 11)`, `angle(13, 11, 12)` and `angle(11, 12, 14)` are at most 30, and so is the size of the angle between a level line to the right and the line from 12 to 11. The elbow 14 is not tested.
- *Hands crossed over the head:* hands over the head, and wrist 16 lies to the right of wrist 15.

With these rules the program goes from idle to ready to copying, and back to idle:

| State | What ends it | What happens then |
|---|---|---|
| idle | hands over the head, and more than 5 s since the last copying picture | beep; ready |
| ready | arms spread in more than 2 pictures, which need not follow each other | remember the lengths La = distance (11, 13) and Lb = distance (12, 14); beep; copying |
| copying | hands crossed over the head | idle; resting counts in 1 s, wait 1.2 s, beep |

The time of the last copying picture is 0 at the start of the program, so in the first round nobody has to wait: the first picture with the hands over the head counts. The state "ready" has no time limit. La and Lb are the lengths of the upper arms in the picture while the arms are spread; the hips are later steered by comparing with them. The count of pictures in "ready" is never set back, so from the second round on one picture is enough. Set it back in yours.

### From arm angles to servo counts

While copying, each picture gives six new counts. Here k = 1000 / 240 counts per degree, and a = distance (11, 13) and b = distance (12, 14) are the lengths of the upper arms now:

| Servo | Joint | Resting count | Count | Cut to |
|---|---|---|---|---|
| 5 | left front, hip | 340 | 340 + k t(a / La) | 300 to 600 |
| 3 | left front, upper leg | 425 | 425 + k angle(12, 11, 13) | 100 to 600 |
| 1 | left front, lower leg | 235 | 235 + k angle(11, 13, 15) | 100 to 500 |
| 6 | right front, hip | 660 | 660 - k t(b / Lb) | 400 to 700 |
| 4 | right front, upper leg | 575 | 575 + k angle(11, 12, 14) | 400 to 900 |
| 2 | right front, lower leg | 775 | 775 + k angle(12, 14, 16) | 500 to 900 |

The function t(q) = 90 - 90 q, cut to 0 to 120 degrees, turns a length into an angle. An upper arm that points toward the camera looks shorter, so q falls and the hip swings forward.

Cut the counts to whole numbers first, then to the range. Send all six in one message on `/servo_controller` with 0.02 s, and wait 0.02 s.

How this is known: Hiwonder's code, `pose_control.py`; which servo turns which joint from [servos](../hardware/servos.md).

## Check your copy

These tests need no robot and no camera: feed points or angles instead of pictures, and compare with the results given here. They follow the order of the sections above.

### Check the signs

Bends of thumb, index, middle, ring and little finger in degrees, and the sign that each program must name:

| Bends | `hand_gesture` | `finger_trajectory` |
|---|---|---|
| 60, 70, 70, 70, 70 | `fist` | `none` |
| 10, 10, 70, 70, 70 | `gun` | `one` |
| 10, 70, 70, 70, 70 | `hand_heart` | `none` |
| 50, 10, 70, 70, 70 | `one` | `one` |
| 4, 10, 70, 70, 70 | `gun` | `none` |
| 60, 70, 10, 10, 10 | `OK` | `none` |
| 10, 10, 10, 10, 10 | `five` | `five` |
| 53, 70, 70, 70, 70 | `none` | `none` |
| 51, 60, 60, 60, 60 | `none` | `none` |
| 10, 49, 70, 70, 70 | `none` | `none` |
| 10, 10, 65, 70, 70 | `none` | `none` |

The bends themselves are tested with 21 points. They must give 0.0, 10.3, 177.4, 174.8, 167.2 and so `gun`:

| Points | Places |
|---|---|
| 0; 1 to 4 | (100, 200); (80, 185), (65, 165), (50, 150), (35, 135) |
| 5 to 8 | (80, 120), (80, 90), (80, 70), (80, 50) |
| 9 to 12 | (95, 120), (95, 90), (95, 110), (95, 130) |
| 13 to 16 | (110, 120), (110, 90), (110, 110), (110, 130) |
| 17 to 20 | (125, 120), (125, 90), (125, 110), (125, 130) |

### Check the figures

Feed lines with points every few pixels; all but the fifth, a straight line, are closed:

| Line | Result |
|---|---|
| triangle (100, 100), (300, 100), (200, 270) | 3 corners |
| square of side 200 | 4 corners |
| circle of radius 100 | 8 corners |
| five-pointed star with the radii 120 and 50 | 10 corners |
| the line from (100, 100) to (300, 100) | an error in the log and no figure |
| flat rectangle (100, 100), (300, 100), (300, 110), (100, 110) | 2 corners and no name |
| square of side 100 from (100, 100) whose lower left corner goes on as a tail: (100, 100), (200, 100), (200, 200), (109, 200), (109, 300), (100, 300) | 5 corners |

The last two show whether step 3 of the naming is right. With three erosions before three dilations the flat rectangle gives an error and the square with the tail 4 corners. The picture in the window `track` is 300 x 270 pixels for the triangle.

### Check the counting of pictures

These cases show whether the counters begin, hold and end as in the original:

| Program | Pictures | Result |
|---|---|---|
| `finger_trajectory` | `one` in 21 pictures | drawing begins with the 21st |
| `finger_trajectory` | then no hand for 3 s | drawing ends, and nothing is shown |
| `finger_trajectory` | then `one` again | the original begins a new figure with the first picture; with the counter set back it takes 21 again |
| `hand_gesture` | `fist` in 21 pictures, then a 22nd | nothing for 21; in the 22nd a beep and `forward_flutter` |
| `hand_gesture` | twenty with `fist`, five without a hand, two with `fist` | the motion starts too |
| `hand_gesture` | twenty with `fist`, one with `none`, then `fist` again | the motion starts only with the 22nd picture after the `none` |
| `pose_control` | hands over the head in the first picture after the start | a beep at once, without 5 s of waiting |

### Check the face steps

The picture is 640 x 400, and each row is one step from the start values s = 500 and z = 0.28:

| Middle of the face | s | z |
|---|---|---|
| (420, 100) | 494.5, sent as 494 | 0.286 |
| (320, 200) | no change | no change |
| (100, 390) | 512.1 | 0.2686 |

Four pictures with a face send nothing, the fifth does.

### Check the poses and leg counts

Shoulders 11 at (360, 200) and 12 at (280, 200), La = Lb = 80, points 0 to 6 at (320, 100). The last column is what is sent while copying:

| Elbows 13, 14 | Wrists 15, 16 | Rules that hold | Servos 1, 2, 3, 4, 5, 6 |
|---|---|---|---|
| (440, 200), (200, 200) | (520, 200), (120, 200) | spread | 235, 775, 425, 575, 340, 660 |
| (440, 200), (200, 200) | (440, 120), (200, 120) | none | 100, 900, 425, 575, 340, 660 |
| (417, 143), (223, 143) | (474, 86), (166, 86) | none | 235, 775, 237, 762, 340, 660 |
| (417, 257), (223, 257) | (474, 314), (166, 314) | none | 235, 775, 600, 400, 340, 660 |
| (400, 200), (240, 200) | (440, 200), (200, 200) | spread | 235, 775, 425, 575, 527, 472 |
| (410, 130), (230, 130) | (340, 60), (300, 60) | over the head | 100, 900, 198, 801, 340, 660 |
| (410, 130), (230, 130) | (300, 60), (340, 60) | over the head and crossed | nothing; copying ends |
| (440, 200), (200, 200) | (520, 200), (200, 280) | spread, although one forearm hangs | 235, 500, 425, 575, 340, 660 |

The third row is the raised arm of the [example above](#how-a-raised-arm-lifts-a-leg), here with both arms. One more row tests a folded arm: elbows (440, 200), (200, 200) and wrists (400, 200), (240, 200) must give 500, 900, 425, 575, 340, 660.

How this is known: worked out on 2026-12-29 by running the original's calculating functions on a PC; the row of pictures and the fifth face follow from the code.

## What a rebuild should not copy

The sections above describe the original with its faults. Leave these out of yours:

- **Colors:** the four programs that hand blue, green, red pictures to MediaPipe.
- **Dead and stuck parts:** the unreachable sign `thumbs_up`, the counts in `pose_control` and `finger_trajectory` that are never set back, and the stop service of `face_track`.
- **Ending without a last pose.** In yours, let Ctrl+C lead to the [steps for the end](#end), for `face_track` while ROS and the arm calculation still run. `pose_control` has none in the original; give it these: the front legs back to the resting counts, then the stance DEFAULT_POSE.
- **Holding the last counts when the person leaves the picture.** After a few seconds without a body it is better that `pose_control` goes back to the resting counts.

## What it must copy to stay compatible

People and one other program rely on some names, signs and places, so keep them as they are:

- The names of commands and launch files, which the manual prints, and the topic `/face_tracking/image_result`.
- The four signs with their motions, and the poses that begin and end the copying, because the manual teaches them.
- The place of `hand_landmarker.task` in the folder `model`, because the phone app's [hand reader](app-programs-kick-gestures-actions.md#what-you-need) opens the same file there.

**Next:** [the examples that carry objects](example-programs-transport.md), the last and largest of the package, or [ball kicking and hand signs](app-programs-kick-gestures-actions.md) for the hand signs of the phone app.

## Open questions

The rules are complete; what is not known is how well they work with people in front of the robot.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Hand signs that start motions:** with the robot's programs stopped, start `hand_detect.launch.py`, hold up a hand, and enter how many pictures a second the window shows and how long 22 of them take. Nothing moves.
- TODO(robot-on): **The front legs copy a person:** with the body on a stand and the feet in the air, start `pose_control.launch.py`, take the poses of the table in front of the camera, and enter whether the legs move as described and whether the six counts stay clear of the body.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source))
- [MediaPipe package record](https://pypi.org/project/mediapipe/) ([details](../overview/references.md#mediapipe-package-record))
- [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) ([details](../overview/references.md#google-hand-landmarker-model))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
