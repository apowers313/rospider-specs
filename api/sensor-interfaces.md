<!--
title: Sensor interfaces
description: "How to read the robot's sensors from a program -- the topic, type, unit and rate of each sensor, one command that reads a value, frames, time stamps and settings."
part: api
status: draft
order: 7
group: Use the robot
-->
# Sensor interfaces

The robot's sensor topics bring what it senses into your program: distances, pictures, motion, battery voltage, buttons. A topic is a named stream of
ROS 2 messages that any program can listen to. Every program that avoids an obstacle, grips by sight or stops before the battery is empty depends on them.
They stand between your own program and the driver programs, which run on the computer and talk to the [sensors](../hardware/sensors.md). Remember one consequence: when a
sensor falls silent, your program gets no error. The messages just end, so it must notice by itself how old the last one is.

The rates and the contents of the messages were measured on the examined robot, most of them on 2026-12-28 while it stood on its battery. What the programs in between do
comes from their source code. The voice topics and the services of the position filter were not tried.

Read first: [ROS 2 basics](ros2-basics.md), for the shell in which the commands below work.

The drawing shows the way of every sensor to your program. Each sensor has a driver program, and the names on the arrows below the drivers are topics. You can listen at any of them.

```mermaid
flowchart TB
  lidar["Lidar"] -- "serial line" --> ld["Lidar driver<br/>/LD19"]
  camera["Depth camera"] -- "USB" --> cam["Camera driver<br/>/aurora/aurora"]
  board["Control board:<br/>motion sensor, battery,<br/>buttons, gamepad"] -- "USB" --> drv["Board driver<br/>/ros_robot_controller"]
  ld -- "/scan_raw" --> range["Range filter<br/>/scan_to_scan_filter_chain"]
  drv -- "/ros_robot_controller/imu_raw" --> calib["Correction<br/>/imu_calib"]
  calib -- "/imu_corrected" --> orient["Orientation filter<br/>/imu_filter"]
  orient -- "/imu" --> ekf["Position filter<br/>/ekf_filter_node"]
  you(["Your program"])
  range -- "/scan" --> you
  cam -- "topics under<br/>/depth_cam" --> you
  drv -- "battery, button, joy" --> you
  orient -- "/imu" --> you
  ekf -- "/odom" --> you
```

## How a reading becomes a message you can use

Follow one reading of the motion sensor, because it has the longest way. The sensor (also called IMU) sits on the control board and measures how fast the body turns and speeds up. The board sends the
reading over a USB cable to the computer. There the board driver (`/ros_robot_controller`) puts it into a message, writes the time into it and publishes it on `/ros_robot_controller/imu_raw`.
A program that takes part in ROS 2 like this is called a node. The board driver passes on about 44 of the 114 readings that arrive in a second, and drops the others.

The raw message still holds the error that the sensor shows at rest. So the node `/imu_calib` listens to it, corrects it and publishes the result on `/imu_corrected`. The node `/imu_filter`
listens there, works out how the body is turned, and publishes that together with the readings on `/imu`. Last, the position filter (`/ekf_filter_node`) takes the heading and the turning rate
from `/imu` and publishes its own estimate on `/odom`.

The other sensors have shorter ways. The lidar's scan passes one filter, from `/scan_raw` to `/scan`. The camera's driver publishes finished pictures, and the battery voltage, the buttons and the gamepad come
straight from the board driver.

This has three consequences:

- **Take the filtered topic,** `/imu` or `/scan`, unless you want to do the filtering yourself.
- **If the first topic is silent, all after it are.** On 2026-12-29 the control board ran from the USB cable alone, without battery power, and its
  [motion sensor sent nothing](../overview/known-problems.md#the-motion-sensor-sent-nothing-while-the-board-ran-from-the-usb-cable). So `/imu` and `/odom` were silent too, while the battery messages went on. Later that day, in the same state,
  the board [sent nothing at all](../hardware/power.md#with-the-power-switch-off-the-control-board-can-send-nothing-at-all).
- **Battery, motion sensor, buttons and gamepad can end together,** because one board driver receives them all. If the board sends nothing for five seconds, their messages
  [stop for good](../overview/known-problems.md#reports-from-the-control-board-can-end-for-good-after-five-quiet-seconds), until you start the robot's programs again.

How this is known: the topics, the nodes, the rates and the silence of 2026-12-29 measured; the end after five quiet seconds from Hiwonder's code. What each step calculates is on
[IMU](../hardware/imu.md#how-a-turn-reaches-your-program).

## Which topic to read

Most programs need only a few of these topics. Find your sensor in the first column; its link leads to the section with what you must know before you use the numbers. You need the topic and the type to
subscribe, and the rate tells you after what time a missing message means trouble.

| Sensor | Topic | Type | Unit | Messages per second |
|---|---|---|---|---|
| [Battery](#battery) | `/ros_robot_controller/battery` | `std_msgs/msg/UInt16` | mV | 1 |
| [Lidar](#lidar), filtered | `/scan` | `sensor_msgs/msg/LaserScan` | m, rad | 10 |
| [Lidar](#lidar), as read | `/scan_raw` | `sensor_msgs/msg/LaserScan` | m, rad | 10 |
| [Camera](#depth-camera), color | `/depth_cam/rgb/image_raw` | `sensor_msgs/msg/Image` | 8-bit blue, green, red | 6 to 12 |
| [Camera](#depth-camera), depth | `/depth_cam/depth/image_raw` | `sensor_msgs/msg/Image` | mm, 16-bit; 0 is no reading | 7 to 12 |
| [Camera](#depth-camera), points | `/depth_cam/points2` | `sensor_msgs/msg/PointCloud2` | m | 3 to 12 |
| [IMU](#imu), with orientation | `/imu` | `sensor_msgs/msg/Imu` | rad/s, m/s2 | 45 to 47; 35 to 39 while walking |
| [Position filter](#position-filter) | `/odom` | `nav_msgs/msg/Odometry` | m, rad | 31 |
| [Buttons](using-display-and-controls.md#buttons) | `/ros_robot_controller/button` | `ros_robot_controller_msgs/msg/ButtonState` | none | when pressed |
| [Gamepad](using-display-and-controls.md#gamepad) | `/ros_robot_controller/joy` | `sensor_msgs/msg/Joy` | none | 21 |

The camera rows need care. After a normal start a listener gets the lower rate, because pictures get lost on the way; the higher one was reached after the camera driver was
[started again with more shared memory](../software/operations.md#restart-the-camera-program-with-larger-shared-memory).

What the robot reports about its servos is on [servo control](servo-control.md), and every topic of the robot, also those that are not sensors, is on [ROS 2 topics](ros2-topics.md).

How this is known: the rates measured, with the robot standing on its battery on 2026-12-28 unless a cell says otherwise. That a button sends a message when pressed is from Hiwonder's code. The units of the lidar, IMU and position messages are those of the
[ROS convention](../overview/conventions.md#units-axes-and-number-formats).

## Read one value now

To see that a topic from the table works, read one message by hand. Take the battery voltage first, because it is a single number. The robot's programs must be running. Type this in
[a shell in the container](ros2-basics.md#get-a-shell); it only reads and moves nothing (not tried on the robot in this form):

```sh
ros2 topic echo --once /ros_robot_controller/battery
```

You should see `data: 11261` or a similar number: the voltage in millivolts, here 11.3 V. The command ends by itself after one message. If nothing comes, go through
[when nothing arrives](ros2-basics.md#when-nothing-arrives).

For another sensor, put its topic from the table in place of this one. Pictures and scans print many lines. To see only whether they arrive, use `ros2 topic hz <topic>` and stop it with Ctrl+C.

How this is known: the value 11261 was read on 2026-12-28 with another program.

## Battery

The number you have just read is the supply voltage at the control board in millivolts, not a charge in percent. Your program should watch it, because the robot does not stop by itself when the battery
runs low. The control board only beeps, and only after the voltage has been below 9.6 V for about 10 seconds. The maker's manual tells you to stop earlier, at 10 V, so stop when
`/ros_robot_controller/battery` falls below 10000.

Two things keep you from misreading the number:

- **A change shows only after about a second,** because the board smooths the value.
- **A value near 3400 is not a flat battery.** The topic gave 3410 to 3484 while the board had no battery power and ran from its USB cable.

A comment in the maker's code calls the unit mAh. That is wrong, as the values show. The pack, the supplies inside the robot and the other limits are on [power](../hardware/power.md#voltages-at-which-something-happens).

How this is known: the values measured, 11261 on the battery and 3410 to 3484 without it; the smoothing and the alarm from [Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware),
addresses `0x0800F098` and `0x0800F17A`. The alarm was most likely heard once on the examined robot, without a reading of the voltage (reported by its owner; [power](../hardware/power.md#voltages-at-which-something-happens)).

## Lidar

The lidar tells a program how far things are, all around the robot in one level plane. Use `/scan` if you want only useful distances, and `/scan_raw` for everything that the lidar sees. The range filter between them
takes out what is too near (0.2 m or nearer) or too far (15 m or farther). It does not shorten the list: it puts minus or plus infinity in the place of the distance.

The drawing shows the robot from above: angle 0 points straight ahead, the angle grows to the left, and the gray third behind the robot never holds a reading; the bars below it
compare the distances that the data sheets, the filter and the message give.

![The robot from above with the angles of the lidar, the blanked sector from 120 to 240 degrees behind it, and bars that compare the distance ranges](../images/lidar/lidar-angles-from-above.svg)

A program that reads the list `ranges` has to know this:

- **The robot is blind behind.** The readings from 120 to 240 degrees are always `NaN` ("not a number"), because the driver is set to leave them out.
- **Test every reading before you calculate with it.** Other directions hold `NaN` too when nothing was measured. A function such as `isfinite` sorts out `NaN` and both infinities.
  On `/scan_raw` also drop the few [readings of 0.0](../hardware/lidar.md#what-a-scan-holds).
- **Take the length of the list each time.** It changes from turn to turn; 501 to 506 were seen, among them 503 and 504.
- **The robot sees its own legs.** Readings nearer than 0.2 m at 50 to 90 and at 110 to 120 degrees to each side are mostly the robot itself ([list of directions](../hardware/lidar.md#which-directions-the-robot-hides-from-itself)).
- **An empty direction is not a free one.** Thin or dark things nearer than 5 m can be missing, because the driver takes out very small groups of weak readings.

A working lidar sends about 10 scans a second with numbers in them, so that is your test whether it is alive. Its driver ends if nothing valid comes within 3 seconds of its start. Later it only
writes an error to its log.

The device and its mounting are on [lidar](../hardware/lidar.md#mounting-and-scan-direction), and its bytes on the wire on [lidar serial protocol](lidar-serial-protocol.md).

How this is known: the blind sector, the `NaN` and the length of the list measured; the limits of the filter from the robot's file `lidar_filters_config.yaml`. What the driver drops and when it ends was read in the lidar maker's
[ROS 2 driver](../overview/references.md#ldrobot-ldlidar-ros2-source), file `src/demo.cpp`, not seen. The filter program comes from [laser_filters](../overview/references.md#ros-laser-filters-source).

## Depth camera

Where the lidar sees one plane, the camera sees a whole picture, in the direction in which the arm holds it. Its driver publishes a color picture and a depth picture, both of 640 x 400 pixels, and a list of points in space. A color and a depth picture that
belong together carry the same time stamp, so match them by it.

**Watch for silence.** After a normal start the pictures can stop arriving after some minutes. The small messages, such as the lens values, go on, and no message says that something is wrong. So note the time of the last picture in your own program. The
cause and the cure are on [known problems](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes).

To turn a pixel into a direction you need the values of the lens: focal length and center. They come on `/depth_cam/rgb/camera_info` for the color lens and on `/depth_cam/depth/camera_info` for the infrared lens. **Use the color lens's values
for the depth picture too,** because the camera lines the depth picture up with the color picture ([more on this](../overview/known-problems.md#the-lens-values-published-for-the-depth-picture-belong-to-another-lens)).
Leave the values for lens distortion out of that calculation.
The driver reads them from the camera at its start. They belong to this one camera, so do not copy them from another robot.

Two formats surprise programs that were written for other cameras:

- **Depth pictures are labeled `mono16`,** not `16UC1` as many programs expect. Take them without conversion; the [known problem](#depth-pictures-are-labeled-mono16) says how.
- **The list of points always has 256000 entries.** The valid ones stand first, and the rest are 0, 0, 0; leave the zeros out. The place in the list does not tell the pixel, so work it out from the point:
  the column is `x / z * fx + cx` and the row `y / z * fy + cy`. Here `fx` and `fy` are the focal lengths of the color lens and `cx` and `cy` its center.

What each stream holds, and the value that means no reading, is on [depth camera](../hardware/depth-camera.md#picture-streams).

### Switch a stream on or off

Do this when you need the infrared picture, or want to be without a stream that you do not use. It moves nothing, but all pictures stop while the camera's program starts again. The topic `/depth_cam/ir/image` is silent after a normal start, because the maker's settings have it off.

You will edit the file that holds the driver's settings. One setting there must stay as it is:

<!-- BEGIN GENERATED hazards id=camera-firmware-parameter form=short -->
- HAZARD: The depth camera's parameter `update_file_path` makes its driver write that file into the camera as firmware. ([full text](../hardware/depth-camera.md#settings))
<!-- END GENERATED -->

1. In the container, open the file `/home/ubuntu/ros2_ws/src/peripherals/launch/include/aurora930_launch.py`, a launch file: it starts the driver and holds its settings.
2. Set `rgb_enable`, `depth_enable`, `ir_enable` or `point_cloud_enable` to true or false.
3. [Start the camera's program again](../software/operations.md#restart-one-program), because the driver reads these settings only at its start. Changing the parameter of the running program does nothing.

You should then see the stream with `ros2 topic hz /depth_cam/ir/image`. To undo it, write the old value back and start the program once more. On the examined robot only `ir_enable` was switched.
The infrared picture was then [nearly blank](../hardware/depth-camera.md#settings), so change the exposure in the same file and at the same time.

How this is known: pictures, time stamps, labels and topics measured. That the color lens's values fit the depth picture follows from three stored messages and from the edges of both pictures in two walks. The formula for the pixel, and that a changed parameter does nothing, are inferred from the
[camera driver's public source](../overview/references.md#deptrum-aurora-930-ros2-driver-source). The driver is explained in [Hiwonder's guide to the camera driver](../overview/references.md#maker-aurora-930-ros-guide).

## IMU

Lidar and camera look outward; the motion sensor tells how the robot's own body turns and speeds up. Its readings come on three topics, one after each step of [the way told above](#how-a-reading-becomes-a-message-you-can-use).
The table shows what each step adds.

| Topic | What it holds | Made by |
|---|---|---|
| `/ros_robot_controller/imu_raw` | turning rate and acceleration as the board sends them; orientation is all zeros | node `/ros_robot_controller` |
| `/imu_corrected` | the same, with stored corrections applied; orientation is all zeros | node `/imu_calib` |
| `/imu` | the same, with an orientation | node `/imu_filter`, from [imu_tools](../overview/references.md#ccny-imu-tools-source) |

So take the orientation only from the last one. A level robot at rest shows about 9.8 m/s2 on z and turning rates near 0 there. In the raw topic the turning rates have an offset, which is this sensor's own.

Four things decide what you can do with the numbers:

- **Keep the robot still while its programs start.** `/imu_calib` averages the first 100 readings and takes that for zero, so a robot that moves then has a wrong sense of turning
  [until the next start](../hardware/imu.md#how-a-turn-reaches-your-program). Before the average is ready it publishes nothing.
- **The heading is not a compass direction, and it drifts,** because the robot has no compass and the filter is set to use none. Added up from the board's raw readings at rest, it drifted by
  [up to 1.2 degrees in a minute](../hardware/imu.md#how-far-to-trust-the-numbers).
- **Turns faster than 64 degrees a second (1.117 rad/s) are cut off.** The message then shows a slower turn than the real one.
- **The axes are those of the board,** with x to the robot's right and y ahead. The frame `imu_link` accounts for it, so a program that uses [frames](#coordinate-frames) gets the direction right.

The stored correction is the file `/home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml`. It belongs to this one robot, so do not take the file from the public code. You make a new one by holding the robot in six positions. That overwrites the file
in use, so keep a copy, and follow the steps on [calibrate the acceleration](../hardware/imu.md#calibrate-the-acceleration). The maker explains the procedure in its [motion control course](../overview/references.md#maker-manual-chapter-2) section 2.15. The format of the file and its
formula are on [small devices](../rebuild/small-devices-integration.md#the-correction-program-and-its-file), and the chip and its settings on [IMU](../hardware/imu.md).

How this is known: the table and the values at rest measured. That no compass is used from Hiwonder's code, `imu_filter.launch.py`; that the heading in `/imu` drifts is inferred. The limit of 64 degrees a second from Hiwonder's firmware file, and the
readings of 2026-12-28 have exactly its step.

## Position filter

From the turning rate and the heading in `/imu`, one more program makes an estimate of where the robot is. **After a normal start, only the heading and the turning rate in `/odom` mean anything. The position stays 0, however far the robot walks.**

The reason is a missing input. The program is the filter of [robot_localization](../overview/references.md#cra-robot-localization-source), which joins several sensors into one estimate. The maker set it up for two: the motion sensor, and a movement worked out from the
lidar on the topic `/odom_rf2o`. Nothing publishes the second one after a normal start. The maker's launch file for [mapping](maker-applications.md#mapping-and-navigation) starts the program that does,
`rf2o_laser_odometry`. So do not use `/odom` for the distance walked; count steps or use the lidar.

These settings decide what the filter does. None can be changed while it runs.

| Setting | As shipped | What follows |
|---|---|---|
| `imu0`, `imu0_config` | `/imu`; heading and turning rate | The acceleration is not used. |
| `odom0`, `odom0_config` | `/odom_rf2o`; forward speed and turning rate | Without this input there is no movement. |
| `two_d_mode` | true | `/odom` never shows height, roll or pitch. Take the tilt from `/imu`. |
| `use_control` | false | The filter does not guess the movement from the walking commands. |
| `publish_tf` | true | The filter also publishes how `base_footprint` lies in `odom`; see [coordinate frames](#coordinate-frames). |

The filter stays silent until its first input message, and then sends about 30 estimates a second. `/diagnostics` carries its health report, about one a second.

To set position and heading anew, call the service `/set_pose` or publish on the topic of the same name (not tried on the robot). All settings are folded in the [reference](#settings-of-the-position-filter), and the file that holds them is on
[launch tree](../rebuild/launch-tree.md#the-position-filter).

How this is known: topics and rates measured, and that nothing publishes `/odom_rf2o`; the settings from Hiwonder's code; what each one does from the document of robot_localization.

## Buttons and gamepad

The last two inputs report what a person does, not what the robot senses, but a program reads them in the same way. The two buttons of the control board come on `/ros_robot_controller/button`, one message for a press. The gamepad comes on
`/ros_robot_controller/joy`, all the time, with zeros while nobody uses it. The board sends about 20 reports a second.

Listening is harmless, but the gamepad already has a job, so know this before you touch it:

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

What the messages mean, which of the maker's programs react to them, and what gets lost on the way is on [display, buzzer, lights, buttons and gamepad](using-display-and-controls.md#buttons).

How this is known: the messages of the gamepad at rest measured; the rest from Hiwonder's code.

## Sound and wake word

A person can also speak to the robot, but only through an extra device. The robot has no microphone of its own, and after a normal start there is no topic for voice. A wake word (the word that makes a voice device listen) and spoken orders come only with a
[microphone unit](../hardware/sound.md). Before you plug one in, know what it does:

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

If the unit was plugged in when the robot started, the programs that publish its messages run already. If you plugged it in later, start them in
[a shell in the container](ros2-basics.md#get-a-shell) with the maker's launch file `mic_init.launch.py`. It does not start the program that walks (not tried on the robot, because no unit was connected):

```sh
ros2 launch xf_mic_asr_offline mic_init.launch.py
```

They use three topics. The last column says which of the two units feeds each one.

| Topic | Type | What it holds | With which unit |
|---|---|---|---|
| `/awake_node/awake_flag` | `std_msgs/msg/Bool` | the wake word was heard | six-microphone array |
| `/awake_node/angle` | `std_msgs/msg/Int32` | direction of the voice, 0 to 359 degrees. The maker's voice program takes 90 as straight ahead and larger numbers as to the right | six-microphone array |
| `/asr_node/voice_words` | `std_msgs/msg/String` | the recognized words | either |

So `/asr_node/voice_words` is the one to build on, because it works with both units. No topic carries the sound itself; record it with ordinary Linux tools such as `arecord`.

The exact texts, and every service and parameter of these programs, are on [voice programs](../rebuild/voice-programs.md#interfaces). The maker's own programs that use them are on
[maker applications](maker-applications.md#voice-and-ai-programs), and its instructions in the [voice control course](../overview/references.md#maker-manual-chapter-9).

How this is known: that no such topic exists after a normal start measured (`ros-topics.txt` of 2026-12-29); the rest from the robot's own files in `/home/ubuntu/ros2_ws/src/xf_mic_asr_offline`
(`awake_node.py`, `asr_node.py`, `wonder_echo_pro_node.py`, `voice_control_move.py`).

## Coordinate frames

A distance or a direction is useful only if you know from where it was measured. For this the messages of the lidar, the camera, the motion sensor and the position filter name a frame, a point with three axes, in `header.frame_id`:

| Frame | Named in |
|---|---|
| `lidar_frame` | `/scan`, `/scan_raw` |
| `rgb_camera_link` | the color picture |
| `depth_camera_link` | the depth picture and the points |
| `imu_link` | the three IMU topics |
| `odom`, with `base_footprint` as the frame that moves | `/odom` |

All these frames hang together in one tree, so a program can turn a point from any of them into any other. Frames that move come on the topic `/tf`, fixed ones on `/tf_static`. The second is sent only once, so ask for
["transient local" delivery](ros2-basics.md#delivery-settings) there, or you receive nothing.

This is the tree without the parts of the legs and the gripper. Read it from a frame to its parent, up to `base_link`, the body:

| Frame | Parent | Moves | Published by |
|---|---|---|---|
| `base_footprint` | `odom` | with the heading only | `/ekf_filter_node`, only while the motion sensor sends |
| `base_link` | `base_footprint` | no | `/robot_state_publisher` |
| `lidar_link`, and in it `lidar_frame` | `base_link` | no | `/robot_state_publisher` |
| `imu_link` | `base_link` | no | `/robot_state_publisher` |
| `link1` to `link5`, one in the other | `base_link` | with `joint1` to `joint5` | `/robot_state_publisher` |
| `depth_cam_link`, through `camera_connect_link` | `link4` | with the arm | `/robot_state_publisher` |
| `depth_camera_link` | `depth_cam_link` | with the arm | the camera's launch file |
| `rgb_camera_link` | `depth_cam_link` and `depth_camera_link` | with the arm | the camera's launch file and the camera's driver |

Two rows can mislead you:

- **`rgb_camera_link` has two parents,** which give places 10 mm apart, and a program keeps the one that arrives last. So [do not look this frame up](../overview/known-problems.md#the-color-camera-frame-is-published-with-two-different-places).
- **The arm's joints follow the commands, not a reading.** So they do not show an arm that is blocked or still on its way (inferred).

All frames with their places and turns are on [robot description](../rebuild/robot-description.md), and where each sensor is mounted on [mechanical](../hardware/mechanical.md).

How this is known: measured for the frames in messages and for the two places published for the camera; Hiwonder's code (the robot model in `src/simulations/rospider_description/urdf`, and `aurora930_launch.py`) for the parents.

## Time stamps

Beside the frame, the header of a message holds a time, `header.stamp`. You need it to join two sensors, or a reading and a frame. It does not always say when the reading was taken:

| Sensor | What the time in `header.stamp` is |
|---|---|
| Camera | the time of the picture, as the camera's library gives it |
| Lidar | the moment of publishing, after the whole turn was collected |
| Motion sensor (`imu_raw`), gamepad | the moment at which the computer handled the message |
| Battery, buttons | none: the message has no time |

The lidar matters most: its first reading is [0.1 to 0.2 seconds older](../rebuild/lidar-and-camera-lidar-driver.md#what-a-rebuild-should-not-copy) than the message says, which shifts things while the robot turns. The computer's clock is also
[wrong for a while after each start](../software/startup.md#the-clock-is-wrong-for-a-while-after-the-start) and then jumps, so begin a recording only after that.

How this is known: the public source of the [camera's driver](../overview/references.md#deptrum-aurora-930-ros2-driver-source) and of the [lidar's driver](../overview/references.md#ldrobot-ldlidar-ros2-source), and
Hiwonder's code (`ros_robot_controller_node.py`).

## Topics to leave alone

So far you have only listened. Sending is another matter, because the robot's own programs listen too. Three things in the list of topics look useful or harmless and are not:

- **`/ros_robot_controller/enable_reception` switches the control board's reports off.** After a message with false, battery, motion sensor, button and gamepad messages end until you send true. Servo commands still go out. Do not ask for a servo's state in that
  time: the request waits without end and blocks the whole board driver, servo commands and your message true included.
- **`/ros_robot_controller/sbus` stays silent.** It is meant for the receiver of a model aircraft remote control, and the control board has no socket for one.
- **Do not publish test data on a sensor topic.** The maker's applications take any message on `/scan`, `/depth_cam/rgb/image_raw` or `/ros_robot_controller/imu_raw` for sensor data while they run.
  A message on `/ros_robot_controller/joy` counts as the gamepad and can make the robot walk. Use topic names of your own.

How this is known: Hiwonder's code, not tried; the missing socket from the maker's schematic.

## Limits and known problems

The worst trap for a program is `/odom`, because it arrives regularly and looks right while its position never changes. The two problems below belong to the topics of this page. Those of the devices behind them, among them the camera pictures
that stop, are on [known problems](../overview/known-problems.md).

<!-- BEGIN GENERATED problems page=api/sensor-interfaces.md -->
### The odometry topic does not follow the walking

- **Affects:** `/odom`
- **What you see:** `/odom` is published about 30 times a second but does not track how far the robot walked.
- **Why:** The position filter expects a second input, odometry from the lidar on `/odom_rf2o`, which nothing publishes after a normal start; it then runs on the IMU alone. The maker's own walking odometry program is commented out in its launch file.
- **What to do:** Do not use `/odom` for distance walked; count steps or use the lidar.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](../overview/references.md#maker-code) src/driver/controller/config/ekf.yaml; [maker-code](../overview/references.md#maker-code) src/driver/controller/launch/odom_publisher.launch.py (the node is commented out in the list it returns); [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /odom_rf2o: one subscriber and no publisher; pending: topic snapshot of 2026-12-28, the rate of /odom

### Depth pictures are labeled mono16

- **Affects:** `/depth_cam/depth/image_raw`
- **What you see:** Programs that expect the usual label 16UC1 for depth refuse the pictures or treat them as gray pictures.
- **Why:** The camera driver writes this label. The values are distances in millimeters all the same.
- **What to do:** Take the picture without conversion (for example `passthrough` in `cv_bridge`) and treat the numbers as millimeters.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /depth_cam/depth/image_raw, encoding
<!-- END GENERATED -->

## Reference

The complete lists, for looking up an exact name or number. The topics and the three services stand open; the longer lists are folded.

### Every topic of the sensors and frames

Find the topic in the first column. You listen to all of them except `/ros_robot_controller/enable_reception`, `/odom_rf2o` and `/set_pose`, on which you publish. None of them moves the robot, and no hazard is recorded for any. The
rates are those of a normal start with the robot standing, except that of the infrared picture, which has to be [switched on](#switch-a-stream-on-or-off) first.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning,rate_hz,frame where=page:api/sensor-interfaces.md -->
| Topic | Type | Meaning | Rate (Hz) | Frame |
|---|---|---|---|---|
| /ros_robot_controller/battery | std_msgs/msg/UInt16 | Supply voltage at the control board, in millivolts. | 0.9 (measured) | does not apply |
| /ros_robot_controller/imu_raw | sensor_msgs/msg/Imu | Turning rate and acceleration as the control board reports them. | 43.3 (measured) | imu_link |
| /ros_robot_controller/sbus | ros_robot_controller_msgs/msg/Sbus | Channels of a model aircraft remote control receiver. | does not apply | none; the node does not fill the field |
| /ros_robot_controller/enable_reception | std_msgs/msg/Bool | Switch reading from the control board on (true) or off (false). | does not apply | does not apply |
| /scan_raw | sensor_msgs/msg/LaserScan | Every reading of one turn of the lidar: distances in meters, with signal strength. | 10.2 (measured) | lidar_frame |
| /scan | sensor_msgs/msg/LaserScan | The same turn, with readings nearer than 0.2 m or farther than 15 m replaced by minus or plus infinity. | 10.3 (measured) | lidar_frame |
| /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | Color picture, 640 x 400 pixels, 8 bits each of blue, green and red. | 6.3 (measured) | rgb_camera_link |
| /depth_cam/rgb/camera_info | sensor_msgs/msg/CameraInfo | Lens values that belong to the color picture. | 12.3 (measured) | rgb_camera_link |
| /depth_cam/depth/image_raw | sensor_msgs/msg/Image | Depth picture, 640 x 400 pixels of 16 bits; 0 where there is no reading. | 7.5 (measured) | depth_camera_link |
| /depth_cam/depth/camera_info | sensor_msgs/msg/CameraInfo | Lens values that belong to the depth picture. | 12.1 (measured) | depth_camera_link |
| /depth_cam/points2 | sensor_msgs/msg/PointCloud2 | The depth picture as 256000 points in space, each with its color. | 2.7 (measured) | depth_camera_link |
| /depth_cam/ir/image | sensor_msgs/msg/Image | Infrared picture, 640 x 400 pixels of 8 bits. | 11.9 | depth_camera_link |
| /imu_corrected | sensor_msgs/msg/Imu | The motion sensor's readings with the maker's stored correction applied. | 44.7 (measured) | imu_link |
| /imu | sensor_msgs/msg/Imu | Turning rate, acceleration and an orientation worked out from them. | 44.6 (measured) | imu_link |
| /odom | nav_msgs/msg/Odometry | Position and heading of the robot since the start, as the position filter estimates them; the position stays 0. | 30.6 (measured) | odom |
| /odom_rf2o | nav_msgs/msg/Odometry | Movement worked out from the lidar, as input of the position filter. | does not apply | does not apply |
| /set_pose | geometry_msgs/msg/PoseWithCovarianceStamped | Set the position filter to a given position and heading. | does not apply | does not apply |
| /diagnostics | diagnostic_msgs/msg/DiagnosticArray | Health report of the position filter. | 1.1 (measured) | none; the field is empty |
| /tf | tf2_msgs/msg/TFMessage | Coordinate frames that move: the parts of legs and arm, and with a working motion sensor odom to base_footprint. | 42.8 (measured) | named in each entry |
| /tf_static | tf2_msgs/msg/TFMessage | Coordinate frames that never move. | does not apply | named in each entry |
| /robot_description | std_msgs/msg/String | The robot model as text (URDF). | does not apply | does not apply |

- **/ros_robot_controller/battery:** The board reports it about every 1.05 s. It read 3410 to 3484 with the board on USB power alone (2026-12-29) and 11261 on the battery (2026-12-28). A comment in the maker's code calls the unit mAh; the values show that it is millivolts. The maker's manual says to stop and charge below 10 V; the board's own alarm comes later, below 9.6 V, and only beeps.
- **/ros_robot_controller/imu_raw:** The orientation is all zeros. The board reports about 114 readings a second; the node passes on about 44. The topic carried nothing on 2026-12-29, when the control board had only USB power; its battery and gamepad messages did come, and why the motion sensor was silent is not established. The maker's applications take any message published here for sensor data while they run.
- **/ros_robot_controller/sbus:** No message was seen. By the schematic the control board has no socket for such a receiver, though the published firmware would report one.
- **/ros_robot_controller/enable_reception:** After false, battery, motion sensor, button and gamepad messages end until true is sent, but servo commands still go out. Do not ask for a servo's state then: the request waits without end and blocks the whole node, servo commands and the message true included.
- **/scan_raw:** Directions without a reading hold NaN, and so does the whole sector from 120 to 240 degrees behind the robot, which the driver is set to blank. The time in the header is that of publishing, not of the first reading.
- **/scan:** The sector from 120 to 240 degrees behind the robot stays blank (NaN), as in /scan_raw. The maker's applications take any message published here for sensor data while they run.
- **/depth_cam/rgb/image_raw:** With the camera program's larger memory block all pictures arrived, at 11.9 a second; the lower rate is that of a normal start and counts what a listener received. The maker's applications take any message published here for sensor data while they run.
- **/depth_cam/rgb/camera_info, /depth_cam/depth/camera_info:** The camera's own calibration, read from it when the driver starts, not measured for each picture; the same in every reading.
- **/depth_cam/depth/image_raw:** With the camera program's larger memory block all pictures arrived, at 11.9 a second; the lower rate is that of a normal start and counts what a listener received.
- **/depth_cam/points2:** One message is 8.2 MB. With the camera program's larger memory block all pictures arrived, at 11.7 a second; the lower rate is that of a normal start and counts what a listener received.
- **/imu_corrected:** The orientation is all zeros. The topic carried nothing on 2026-12-29, because /ros_robot_controller/imu_raw carried nothing. After the node starts, it publishes nothing until it has averaged 100 readings as the resting value of the turning rates: keep the robot still until then.
- **/imu:** No compass is used, so the heading is not a compass direction. The topic carried nothing on 2026-12-29, because /ros_robot_controller/imu_raw carried nothing.
- **/odom:** The filter gets no walking distance after a normal start, so only the heading changes. It carried nothing on 2026-12-29, because the motion sensor sent nothing.
- **/odom_rf2o:** Nothing publishes on it after a normal start; the maker's mapping launch file starts /rf2o_laser_odometry, which does. The robot's copy of that program turns the sign of its x and y positions and of its forward speed around, compared with the public one.
- **/tf:** The frames of legs and arm follow the commands, not a reading of the servos. /imu_filter is connected but set to publish no frame. With the motion sensor silent, on 2026-12-29, 12.8 messages a second came, because the position filter sent none.
- **/tf_static:** Sent once by each publisher; a subscriber must ask to be given the last message, or it receives nothing. The frame rgb_camera_link comes with two parents: depth_camera_link from the camera driver, with the camera's own calibration, and depth_cam_link from the maker's launch file, with no shift. A listener keeps the one that arrives last, so do not rely on this frame.
- **/robot_description:** Sent once; a subscriber must ask to be given the last message, or it receives nothing.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

A subscriber must ask for a delivery that fits the publisher, or it receives nothing. The words in the Delivery column are explained on [ROS 2 basics](ros2-basics.md#delivery-settings).

<details>
<summary>Node, direction and delivery of the same 21 topics</summary>

"you-receive" means that the robot's programs publish and you listen.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,node,direction,qos,value_source,moves_robot,known_by where=page:api/sensor-interfaces.md notes=no -->
| Topic | Node | Direction | Delivery | What the values are | Moves the robot | Known by |
|---|---|---|---|---|---|---|
| /ros_robot_controller/battery | /ros_robot_controller | you-receive | reliable, volatile, last 1 | sensor-reading | no | Hiwonder's code |
| /ros_robot_controller/imu_raw | /ros_robot_controller | you-receive | reliable, volatile, last 1 | sensor-reading | no | Hiwonder's code |
| /ros_robot_controller/sbus | /ros_robot_controller | you-receive | reliable, volatile, last 1 | sensor-reading | no | Hiwonder's code |
| /ros_robot_controller/enable_reception | /ros_robot_controller | you-send | reliable, volatile, last 1 | does not apply | no | Hiwonder's code |
| /scan_raw | /LD19 | you-receive | reliable, volatile | sensor-reading | no | measured |
| /scan | /scan_to_scan_filter_chain | you-receive | reliable, volatile | computed | no | measured |
| /depth_cam/rgb/image_raw | /aurora/aurora | you-receive | reliable, volatile | sensor-reading | no | measured |
| /depth_cam/rgb/camera_info | /aurora/aurora | you-receive | reliable, volatile | computed | no | measured |
| /depth_cam/depth/image_raw | /aurora/aurora | you-receive | reliable, volatile | sensor-reading | no | measured |
| /depth_cam/depth/camera_info | /aurora/aurora | you-receive | reliable, volatile | computed | no | measured |
| /depth_cam/points2 | /aurora/aurora | you-receive | reliable, volatile | computed | no | measured |
| /depth_cam/ir/image | /aurora/aurora | you-receive | reliable, volatile | sensor-reading | no | measured |
| /imu_corrected | /imu_calib | you-receive | reliable, volatile | computed | no | measured |
| /imu | /imu_filter | you-receive | reliable, volatile | computed | no | measured |
| /odom | /ekf_filter_node | you-receive | reliable, volatile | computed | no | measured |
| /odom_rf2o | /ekf_filter_node | you-send | best effort, volatile | does not apply | no | measured |
| /set_pose | /ekf_filter_node | you-send | reliable, volatile | does not apply | no | measured |
| /diagnostics | /ekf_filter_node | you-receive | reliable, volatile | computed | no | measured |
| /tf | /robot_state_publisher | you-receive | reliable, volatile | computed | no | measured |
| /tf_static | /robot_state_publisher | you-receive | reliable, transient local | computed | no | measured |
| /robot_description | /robot_state_publisher | you-receive | reliable, transient local | does not apply | no | measured |
<!-- END GENERATED -->

</details>

### Fields of the messages

The message types are mostly standard ones, but their definitions do not say everything, for example the unit or the value for a missing reading. This table fills that gap.

<details>
<summary>Unit, values and meaning of 11 message fields</summary>

Look for the topic first, then for the field in its message.

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=interface,part,field,unit,allowed,meaning,known_by where=page:api/sensor-interfaces.md -->
| Used on | Part of | Field | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| /ros_robot_controller/battery | message | data | mV | 10753 to 12062 on the battery on 2026-12-28; 3410 to 3484 with the board on USB power alone on 2026-12-29 | Supply voltage at the control board. | measured |
| /ros_robot_controller/sbus | message | header | does not apply | time of publishing; the frame name is left empty | When the node published the values. | Hiwonder's code |
| /ros_robot_controller/sbus | message | channel | does not apply | 16 numbers, about -1 to 1. When the receiver reports a lost signal no message comes, and all reports of the board stop. | Positions of the channels of the remote control. | Hiwonder's code |
| /ros_robot_controller/enable_reception | message | data | does not apply | true: read. false: stop reading. | Whether the node reads what the control board sends. | Hiwonder's code |
| /scan_raw | message | ranges | m | NaN: no reading, and always NaN from 120 to 240 degrees, the sector behind the robot, which the driver blanks. | Distance in each direction; the first is straight ahead, the next ones go round to the left in steps of `angle_increment`. | Hiwonder's code |
| /scan | message | ranges | m | NaN: no reading, and always NaN from 120 to 240 degrees, the sector behind the robot, which the driver blanks. -infinity: 0.2 m or nearer. +infinity: 15 m or farther. | Distance in each direction; the first is straight ahead, the next ones go round to the left in steps of `angle_increment`. | Hiwonder's code |
| /depth_cam/depth/image_raw | message | data | mm (part maker's document) | 0: no reading. Otherwise about 150 to 4000, the limits set in the launch file. Two bytes for each pixel, low byte first. | Distance for each pixel, row by row from the top left. | measured |
| /depth_cam/points2 | message | data | m | 256000 points of 32 bytes in one row. The valid points stand first; the unused rest is 0, 0, 0. | x, y and z of each point in the frame depth_camera_link, and its color. | part maker's document |
| /ros_robot_controller/imu_raw | message | linear_acceleration | m/s2 | about 9.8 on z when the robot stands level | Acceleration along the axes of the frame imu_link, gravity included. | Hiwonder's code |
| /ros_robot_controller/imu_raw | message | angular_velocity | rad/s | on the examined robot at rest about -0.09 (x), 0.06 (y) and -0.006 (z) | Turning rate about the same axes. | Hiwonder's code |
| /ros_robot_controller/imu_raw | message | orientation | does not apply | always 0 in all four numbers | Not filled in, and not a valid orientation; take it from `/imu`. | Hiwonder's code |

- **/ros_robot_controller/battery:** By the published firmware the board smooths the value (each 0.05 s, 5 percent of the new reading) and counts anything above 20000 as 0. Below 9600 and above 4900 for about 10 seconds it sounds its low-battery alarm; nothing is switched off.
- **/ros_robot_controller/sbus:** On a lost signal the library makes 0.5 for every channel but the whole number 0 for places 4 to 7, counted from 0. The message field takes floating-point numbers only, so by the code it refuses the list, and the error ends the thread that publishes. The board has no socket for such a receiver.
- **/scan_raw:** Ahead is measured: in the walk of 2026-12-28 the first readings shrank while the robot walked ahead. That the readings go round to the left is how the maker's lidar program reads them. The number of readings changes from turn to turn, about 504: take the length of the list each time. The driver also blanks small, weakly reflecting things nearer than 5 m, and its fields range_min and range_max (0.02 and 25) are fixed numbers, not the lidar's limits.
- **/scan:** Leave out the values that are not finite before you look for the smallest distance: minus infinity would always win.
- **/depth_cam/depth/image_raw:** A picture of a room of 2026-12-28 held values up to 3998, which fits. The message names the format mono16.
- **/depth_cam/points2:** Leave out the points at 0, 0, 0; the field is_dense says true in spite of them. The place of a point in the list does not tell its pixel.
- **/ros_robot_controller/imu_raw:** More than 4 times gravity (39 m/s2) along an axis is cut off: the published firmware sets the sensor to that range.
- **/ros_robot_controller/imu_raw:** Turning faster than 64 degrees per second (1.12 rad/s) about an axis is cut off: the published firmware sets the sensor to that range. The values at rest are an offset of this unit's sensor; `/imu_corrected` and `/imu` have it nearly removed.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Services of the position filter

A service is a request that a program answers. The position filter offers three. None moves the robot or needs anything first, and none was called on the examined robot.

<!-- BEGIN GENERATED table file=data/api/services.yaml columns=name,type,effect,known_by where=page:api/sensor-interfaces.md -->
| Service | Type | Effect | Known by |
|---|---|---|---|
| /set_pose | robot_localization/srv/SetPose | Sets the position filter to a given position and heading. | part maker's document |
| /enable | std_srvs/srv/Empty | Switches the position filter on if it was set to start switched off; after a normal start it changes nothing. | part maker's document |
| /toggle | robot_localization/srv/ToggleFilterProcessing | Switches the use of new sensor readings by the position filter on or off, while it goes on publishing. | part maker's document |

- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

### Settings of the position filter

You need these only if you give the filter another input or want it to trust one more than another. A change takes effect when the filter is started again. The names follow a pattern: `odom0` is the first odometry input and `imu0` the first motion sensor, and
a name such as `imu0_queue_size` sets something for that input.

<details>
<summary>Every setting of `/ekf_filter_node`: effect, value as shipped and unit</summary>

A value without a source in brackets is the program's default, which the maker did not change.

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,shipped_value,unit,live_change,known_by where=page:api/sensor-interfaces.md,node:/ekf_filter_node -->
| Parameter | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|
| frequency | How often the filter puts out an estimate. It starts only after its first input message. | 30.0 (Hiwonder's code) | Hz | no | part maker's document |
| sensor_timeout | After this time without an input the filter goes on by prediction alone. | 0.1 (Hiwonder's code) | s | no | part maker's document |
| two_d_mode | If true, height, roll and pitch and their rates are held at zero, so the filter follows only movement on a flat floor. | true (Hiwonder's code) | does not apply | no | part maker's document |
| odom0 | The topic from which the filter takes odometry. After a normal start nothing publishes on it. | odom_rf2o (Hiwonder's code) | does not apply | no | part maker's document |
| odom0_config | Which values of the odometry messages the filter uses: here the forward speed and the turning rate. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | [false, false, false, false, false, false, true, false, false, false, false, true, false, false, false] (Hiwonder's code) | does not apply | no | part maker's document |
| odom0_differential | If true, positions from this input are turned into speeds before they are used. | false (Hiwonder's code) | does not apply | no | part maker's document |
| odom0_relative | If true, positions from this input are taken relative to its first message. | false (Hiwonder's code) | does not apply | no | part maker's document |
| odom0_queue_size | How many messages of this input can wait between two steps of the filter. | 10 (Hiwonder's code) | messages | no | part maker's document |
| odom0_pose_rejection_threshold | A position from this input that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 | Mahalanobis distance | no | part maker's document |
| odom0_twist_rejection_threshold | A speed from this input that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 | Mahalanobis distance | no | part maker's document |
| imu0 | The topic from which the filter takes IMU messages: /imu, the output of the orientation filter. | imu (Hiwonder's code) | does not apply | no | part maker's document |
| imu0_config | Which values of the IMU messages the filter uses: here the heading and the turning rate about the vertical axis. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | [false, false, false, false, false, true, false, false, false, false, false, true, false, false, false] (Hiwonder's code) | does not apply | no | part maker's document |
| imu0_differential | If true, the orientation from the IMU is turned into turning rates before it is used. | false (Hiwonder's code) | does not apply | no | part maker's document |
| imu0_relative | If true, the heading is taken relative to the first IMU message, so the heading of /odom starts near 0. | true (Hiwonder's code) | does not apply | no | part maker's document |
| imu0_queue_size | How many IMU messages can wait between two steps of the filter. | 10 (Hiwonder's code) | messages | no | part maker's document |
| imu0_remove_gravitational_acceleration | If true, gravity is subtracted from the acceleration before the filter uses it. As shipped imu0_config uses no acceleration, so this changes nothing. | true (Hiwonder's code) | does not apply | no | part maker's document |
| imu0_pose_rejection_threshold | An orientation from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 | Mahalanobis distance | no | part maker's document |
| imu0_twist_rejection_threshold | A turning rate from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 | Mahalanobis distance | no | part maker's document |
| imu0_linear_acceleration_rejection_threshold | An acceleration from the IMU that is farther than this from the estimate is thrown away. The default is the largest number there is, so nothing is thrown away. | 1.7976931348623157e+308 | Mahalanobis distance | no | part maker's document |
| odom1 | The topic of a second odometry input. The filter looks for the next free name of each kind; as shipped there is none. | not set | does not apply | no | part maker's document |
| imu1 | The topic of a second IMU. The filter looks for the next free name of each kind; as shipped there is none. | not set | does not apply | no | part maker's document |
| pose0 | The topic of an input that gives only a position. The filter looks for the next free name of each kind; as shipped there is none. | not set | does not apply | no | part maker's document |
| twist0 | The topic of an input that gives only speeds. The filter looks for the next free name of each kind; as shipped there is none. | not set | does not apply | no | part maker's document |
| odom_frame | The name of the frame in which positions are smooth but drift over time. | odom (Hiwonder's code) | does not apply | no | part maker's document |
| map_frame | The name of the frame of a map. The filter publishes it only if world_frame has the same name, which is not so as shipped. | map (Hiwonder's code) | does not apply | no | part maker's document |
| base_link_frame | The name of the frame fixed to the robot. | base_footprint (Hiwonder's code) | does not apply | no | part maker's document |
| base_link_frame_output | The name of the robot's frame in what the filter puts out, if it is to differ from base_link_frame. | base_footprint | does not apply | no | part maker's document |
| world_frame | The frame against which the estimate is given; it decides which transform the filter publishes. As shipped that is odom to base_footprint. | odom (Hiwonder's code) | does not apply | no | part maker's document |
| tf_prefix | Text put before every frame name of the filter. | not set | does not apply | no | part maker's document |
| publish_tf | If true, the filter publishes the transform from world_frame to base_link_frame on /tf. | true (Hiwonder's code) | does not apply | no | part maker's document |
| publish_acceleration | If true, the filter also publishes its estimate of the acceleration. | false (Hiwonder's code) | does not apply | no | part maker's document |
| transform_time_offset | Time added to the stamp of the published transform. | 0.0 (Hiwonder's code) | s | no | part maker's document |
| transform_timeout | How long the filter waits for a transform that it needs; 0.0 means it takes the newest one and does not wait. | 0.0 (Hiwonder's code) | s | no | part maker's document |
| initial_state | The state the filter starts from. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. Not set means that it starts at zero. | not set | does not apply | no | part maker's document |
| process_noise_covariance | How uncertain the filter's own prediction becomes with time. The larger a value is compared with the uncertainty of an input, the faster the estimate follows that input. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | a 15 by 15 matrix, zero except for its diagonal: [0.05, 0.05, 0.06, 0.03, 0.03, 0.06, 0.025, 0.025, 0.04, 0.01, 0.01, 0.2, 0.01, 0.01, 0.015] (Hiwonder's code) | does not apply | no | part maker's document |
| initial_estimate_covariance | How uncertain the starting state is. Small values make the filter slow to move away from its start. The 15 places are x, y, z, roll, pitch, yaw, their six rates in the same order, and the three accelerations. | a 15 by 15 matrix, zero except for its diagonal: 1e-09 everywhere (Hiwonder's code) | does not apply | no | part maker's document |
| dynamic_process_noise_covariance | If true, process_noise_covariance is scaled with the robot's speed, so that the uncertainty stops growing while the robot stands. | false | does not apply | no | part maker's document |
| use_control | If true, the filter also uses the velocity commands on /controller/cmd_vel to predict the movement. | false (Hiwonder's code) | does not apply | no | part maker's document |
| control_timeout | After this time without a velocity command the filter stops using the last one. It has an effect only if use_control is true. | 0.2 (Hiwonder's code) | s | no | part maker's document |
| smooth_lagged_data | If true, the filter goes back in time when a late message arrives and works its way forward again. | false | does not apply | no | part maker's document |
| history_length | How far back the filter can go; used only if smooth_lagged_data is true. | 0.0 | s | no | part maker's document |
| permit_corrected_publication | If true, the filter publishes a corrected estimate for a time it has already reported when a late message arrives. | false (Hiwonder's code) | does not apply | no | part maker's document |
| predict_to_current_time | If true, each estimate is carried forward to the present; if false, only to the time of the newest message. | false | does not apply | no | part maker's document |
| reset_on_time_jump | If true, the filter starts afresh when the time in its messages jumps back; made for replaying recordings. | false | does not apply | no | part maker's document |
| disabled_at_startup | If true, the filter does not run until it is switched on. | false | does not apply | no | part maker's document |
| gravitational_acceleration | The gravity that is subtracted if imu0_remove_gravitational_acceleration is true. | 9.80665 | m/s^2 | no | part maker's document |
| print_diagnostics | If true, the filter adds messages about its settings and inputs to what it publishes on /diagnostics. With false it still reports there how often it puts out an estimate. | false (Hiwonder's code) | does not apply | no | part maker's document |
| debug | If true, the filter writes a very large amount of detail to a file. | false (Hiwonder's code) | does not apply | no | part maker's document |
| diagnostic_updater.period | The time between two diagnostic messages. (part maker's document) | 1.0 | s (part maker's document) | no (part maker's document) | measured |

- **two_d_mode:** Because of this setting /odom never shows the body's height, roll or pitch; take the tilt from /imu.
- **odom0:** The maker's mapping launch file starts the program that publishes /odom_rf2o, rf2o_laser_odometry; the normal start does not. On 2026-12-29 the topic had one subscriber and no publisher.
- **process_noise_covariance:** Only the twelfth place, the turning rate about the vertical axis, differs from the program's default: 0.2 in place of 0.02.
- **use_control:** The settings file also gives control_config and the limits and gains of acceleration; the filter reads those only if use_control is true, so the running node does not list them.
- **print_diagnostics:** The filter's document reads as if false gave no messages. On 2026-12-29 the value was false and /diagnostics still carried one message a second.
- **debug:** The settings file names a debug file whose path is only a placeholder, /path/to/debug/file.txt; name a real one before setting this to true.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Settings of the programs that publish the frames

Two standard programs make the frames. `/joint_state_publisher` collects the commanded angles of the joints on `/joint_states`, and `/robot_state_publisher` works out from them and from the robot model where every part is. How they work together is on
[robot description](../rebuild/robot-description.md#the-two-programs-that-publish-the-frames).

<details>
<summary>The 8 settings of `/joint_state_publisher` and the 4 of `/robot_state_publisher`</summary>

The first program collects the joint positions:

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,shipped_value,unit,live_change,known_by where=page:api/sensor-interfaces.md,node:/joint_state_publisher -->
| Parameter | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|
| source_list | The topics from which the node takes joint positions. It joins them into the messages on /joint_states. (part maker's document) | [/controller_manager/joint_states] (Hiwonder's code) | does not apply | no (part maker's document) | measured |
| rate | How often the node publishes on /joint_states. (part maker's document) | 20.0 (Hiwonder's code) | Hz | no (part maker's document) | measured |
| delta | If above 0, the node moves every joint by this much in each message, for a demonstration without a robot. (part maker's document) | 0.0 | does not apply | no (part maker's document) | measured |
| publish_default_positions | If true, joints for which no position has arrived are published too, at a default position. (part maker's document) | true | does not apply | no (part maker's document) | measured |
| publish_default_velocities | If true, a default speed is published for every joint. (part maker's document) | false | does not apply | no (part maker's document) | measured |
| publish_default_efforts | If true, a default force is published for every joint. (part maker's document) | false | does not apply | no (part maker's document) | measured |
| use_mimic_tags | If true, joints that the robot model marks as following another joint are moved with it. (part maker's document) | true | does not apply | no (part maker's document) | measured |
| use_smallest_joint_limits | If true, the narrower limits in the robot model's safety entries are respected. (part maker's document) | true | does not apply | no (part maker's document) | measured |
<!-- END GENERATED -->

The second one makes the frames:

<!-- BEGIN GENERATED table file=data/api/parameters.yaml columns=name,effect,shipped_value,unit,live_change,known_by where=page:api/sensor-interfaces.md,node:/robot_state_publisher -->
| Parameter | Effect | Value as shipped | Unit | Can change while running | Known by |
|---|---|---|---|---|---|
| robot_description | The robot model from which the node works out where every part of the robot is. A changed model is published again on /robot_description. (part maker's document) | the whole robot model as XML text (Hiwonder's code) | does not apply | yes (part maker's document) | measured |
| publish_frequency | The highest rate at which the transforms of the moving joints are published on /tf. (part maker's document) | 20.0 | Hz | yes (part maker's document) | measured |
| ignore_timestamp | If true, joint positions are used even if their time stamp is not newer than the last. (part maker's document) | false | does not apply | yes (part maker's document) | measured |
| frame_prefix | Text put before every frame name that the node publishes. (part maker's document) | '' (Hiwonder's code) | does not apply | yes (part maker's document) | measured |

- **robot_description:** The launch file makes the text from rospider_description/urdf/rospider.xacro when the robot starts. Joints and links of the model are on the mechanical page.
<!-- END GENERATED -->

</details>

**Next:** [display, buzzer, lights, buttons and gamepad](using-display-and-controls.md), to talk with a person, or [network services](network-services.md), to read the same topics from a device without ROS 2.

## Open questions

The gaps are trials, not names or types. Still missing are a battery warning, a sound recording, and a call of `/set_pose`. The voice topics need a microphone unit before anybody can check them.

<!-- BEGIN GENERATED unknowns files=data/api/topics.yaml,data/api/services.yaml,data/api/message-fields.yaml,data/api/parameters.yaml where=page:api/sensor-interfaces.md -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Read one value now:** run the command on the robot and enter its exact output.
- TODO(robot-on): **Battery:** a tested program that warns when the battery falls below a voltage chosen by its user.
- TODO(robot-on): **Sound and wake word:** the messages published for a wake word, with a device connected.
- TODO(robot-on): **Sound and wake word:** a tested program that records a sound and plays one, and whether it needs ROS.
- TODO(robot-on): **Position filter:** call `/set_pose` with a heading and see whether `/odom` takes it.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>19 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>18 places cited</summary>

  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/controller/config/ekf.yaml
  - src/driver/controller/launch/odom_publisher.launch.py (the node is commented out in the list it returns)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions enable_reception and pub_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/imu_filter.launch.py
  - src/driver/controller/launch/controller.launch.py, ekf_filter_node
  - src/simulations/rospider_description/launch/robot_description.launch.py
  - src/driver/ros_robot_controller_msgs/msg/Sbus.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_sbus_data
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function enable_reception
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_imu_data
  - src/slam/launch/include/robot.launch.py rf2o_laser_odometry

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): page 33
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.15
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9))
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
  - address 0x0800F0D4
  - address 0x0800F16E
  - address 0x0800EFE8
  - address 0x0800E8D0
  - address 0x0800E684
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
  - file src/demo.cpp, function ToLaserscanMessagePublish
  - file ldlidar_driver/src/filter/tofbf.cpp, function NearFilter
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))

  <details>
  <summary>6 places cited</summary>

  - src/aurora900_ros2_device.cc, function SetDeviceParams
  - file src/ros2_device.cc, function FramePublisherThread
  - file src/camera_parameters.cc, functions GetRgbCameraInfo and GetIrCameraInfo
  - file src/camera_parameters.cc, function PublishDepthToRgbTf
  - file src/ros2_device.cc, function depth_frame_publish
  - file src/ros2_device.cc, function PointCloudFrameToColorRos

  </details>

- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide)): page 35
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): file tf2/src/static_cache.cpp, function insertData
- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source)): file joint_state_publisher/joint_state_publisher/joint_state_publisher.py, class JointStatePublisher
- [robot_state_publisher](https://github.com/ros/robot_state_publisher/tree/3.0.3) ([details](../overview/references.md#ros-robot-state-publisher-source)): file src/robot_state_publisher.cpp, class RobotStatePublisher
- [diagnostic_updater](https://github.com/ros/diagnostics/tree/4.0.6/diagnostic_updater) ([details](../overview/references.md#ros-diagnostic-updater-source)): file include/diagnostic_updater/diagnostic_updater.hpp
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source))

  <details>
  <summary>37 places cited</summary>

  - doc/state_estimation_nodes.rst, set_pose
  - src/ros_filter.cpp, function setPoseSrvCallback
  - src/ros_filter.cpp, function enableFilterSrvCallback
  - src/ros_filter.cpp, function toggleFilterProcessingCallback
  - file src/ros_filter.cpp at tag 3.5.3, function loadParams
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~frequency
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~sensor_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~two_d_mode
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_config
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_differential
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_relative
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_queue_size
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[sensor]_threshold
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~imuN_remove_gravitational_acceleration
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~[frame]
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~publish_tf
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~publish_acceleration
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~transform_time_offset
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~transform_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~initial_state
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~process_noise_covariance
  - file src/filter_base.cpp at tag 3.5.3, function reset
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~initial_estimate_covariance
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~dynamic_process_noise_covariance
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~use_control
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~control_timeout
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~smooth_lagged_data
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~history_length
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~permit_corrected_publication
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~predict_to_current_time
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~reset_on_time_jump
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~disabled_at_startup
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~gravitational_acceleration
  - file src/ros_filter.cpp at tag 3.5.3, functions loadParams and initialize
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~print_diagnostics
  - file doc/state_estimation_nodes.rst at tag 3.5.3, section ~debug

  </details>

- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source))
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
