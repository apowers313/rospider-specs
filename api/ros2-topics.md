<!--
title: ROS 2 topics
description: "The ROS 2 topics of the robot -- type, direction, measured rate, which topics can make the robot move, meaning, coordinate frame, delivery settings, and the nodes at each end."
part: api
status: draft
order: 16
group: ROS 2 reference
-->
# ROS 2 topics

Topics are the named channels on which the robot's programs pass readings and commands to each other. Your own program joins in at the
same places: it listens on a topic to read a sensor, and publishes on one to make the robot act. Most programs need only a few:
`/controller/traveling` to walk, `/servo_controller` to move joints, and `/scan`, `/depth_cam/rgb/image_raw`, `/imu` and
`/ros_robot_controller/battery` to read. Look up the others here, by what they are for; `ros2 topic list -t` prints those of your own
robot. Remember that a command topic belongs to nobody: several programs can send on it at once, and some commands go on after the
sender has ended.

Names, types and rates of the topics that are there after a normal start were read on the examined robot. What the maker's own topics
mean comes mostly from the maker's code, and most commands were not tried. The topics that exist only at times are known from the code
alone, except the infrared picture.

Read first: [ROS 2 basics on this robot](ros2-basics.md), which explains the words and gets you a shell.

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

## How topics join the robot's programs

The drawing shows the topics that matter most as arrows between the programs. Commands run from your program at the top to
the control board on the left, and readings run to your program at the bottom.

```mermaid
flowchart TB
  send(["Your program<br/>sends a command"])
  walk["Walking program<br/>/controller"]
  servo["Servo program<br/>/controller_manager"]
  driver["Board driver<br/>/ros_robot_controller"]
  board["Control board<br/>and 24 servos"]
  frames["/joint_state_publisher,<br/>then /robot_state_publisher"]
  motion["/imu_calib,<br/>then /imu_filter"]
  lidar["Lidar driver<br/>/LD19"]
  filter["Range filter<br/>/scan_to_scan_filter_chain"]
  camera["Camera driver<br/>/aurora/aurora"]
  read(["Your program<br/>listens"])
  send -- "/controller/traveling" --> walk
  send -- "/servo_controller" --> servo
  walk -- "/servo_controller" --> servo
  servo -- "/ros_robot_controller/<br/>bus_servo/set_position" --> driver
  driver <-- "serial link" --> board
  servo -- "/controller_manager/<br/>joint_states" --> frames
  frames -- "/tf" --> read
  driver -- "/ros_robot_controller/<br/>battery" --> read
  driver -- "/ros_robot_controller/<br/>imu_raw" --> motion
  motion -- "/imu" --> read
  lidar -- "/scan_raw" --> filter
  filter -- "/scan" --> read
  camera -- "/depth_cam/..." --> read
```

Follow the command "walk five steps". Your program publishes it on `/controller/traveling`. The walking program listens there. In ROS 2 it is
the *node* `/controller`; a node is a running program, or a part of one, that has a name. It works out the positions of the 18 leg servos, step
by step, and publishes them on `/servo_controller`, the same topic on which you can command single servos yourself.

The servo program (`/controller_manager`) limits the positions and publishes the result on `/ros_robot_controller/bus_servo/set_position`.
There the board driver (`/ros_robot_controller`) takes it and passes it to the control board, which drives the servos. What is checked on
this way is on [control layers](control-layers.md#how-a-command-reaches-the-servos).

An echo comes back to your program. The servo program also publishes the angles that it was told, on `/controller_manager/joint_states`.
The node `/joint_state_publisher` adds further joints of the robot model and sends them all on `/joint_states`. From these
`/robot_state_publisher` works out the [coordinate frames](sensor-interfaces.md#coordinate-frames), which tell where each body part is and
how it is turned, and publishes them on `/tf`.

Sensor readings start at the program that drives the device. Some then pass a second program, so you find them twice: the lidar's scan raw on
`/scan_raw` and filtered on `/scan`, the motion sensor's reading raw on `/ros_robot_controller/imu_raw` and corrected on `/imu`. The first part
of a name often tells the node: `/ros_robot_controller/battery` comes from the board driver.

This has three consequences:

- **The echo is not a measurement.** `/joint_states` and the leg and arm frames on `/tf` show what was commanded, not where a joint is.
- **You are one sender among many.** Eleven nodes of the maker can also publish on `/servo_controller`, and
  [nothing decides between two sources](control-layers.md#when-two-sources-command-at-once).
- **A topic can exist and be silent.** That its name is in the list does not mean that anybody sends, so check with `ros2 topic hz <topic>`
  whether messages come. The [checks for silence](ros2-basics.md#when-nothing-arrives) help further.

How this is known: which node is joined to which topic is measured
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)); what each program does with a message is
[Hiwonder's code](../overview/references.md#maker-code).

## Topics you listen to

Reading a topic moves nothing, so begin here. To see one message of a topic, type `ros2 topic echo --once <topic>` in
[a shell in the container](ros2-basics.md#get-a-shell) (no run of it on the examined robot is recorded). But do not publish on these topics,
because the robot's programs do that. On `/scan`, `/depth_cam/rgb/image_raw` and `/ros_robot_controller/imu_raw` the maker's applications,
while they run, take your message for a real reading.

All of these topics are there after a normal start unless the text says otherwise. A rate in the tables is what a listener counted while the
robot stood, not what a program was set to. "Does not apply" there means that a message comes only once or only when something happens. What is
odd about a single topic is under [remarks](#remarks-on-topics-you-listen-to).

### Sensors and position

What does the robot sense, and where does it think it is? Find the reading by its meaning in the last column. The fourth column tells whether a
sensor gave the values or a program worked them out. One such program is the position filter (`/ekf_filter_node`), which estimates position and
heading from the motion sensor (IMU). Every topic here is explained field by field on [sensor interfaces](sensor-interfaces.md).

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,rate_hz,value_source,meaning where=direction:you-receive,page:api/sensor-interfaces.md sort=name notes=no -->
| Topic | Type | Rate (Hz) | What the values are | Meaning |
|---|---|---|---|---|
| /depth_cam/depth/camera_info | sensor_msgs/msg/CameraInfo | 12.1 (measured) | computed | Lens values that belong to the depth picture. |
| /depth_cam/depth/image_raw | sensor_msgs/msg/Image | 7.5 (measured) | sensor-reading | Depth picture, 640 x 400 pixels of 16 bits; 0 where there is no reading. |
| /depth_cam/ir/image | sensor_msgs/msg/Image | 11.9 | sensor-reading | Infrared picture, 640 x 400 pixels of 8 bits. |
| /depth_cam/points2 | sensor_msgs/msg/PointCloud2 | 2.7 (measured) | computed | The depth picture as 256000 points in space, each with its color. |
| /depth_cam/rgb/camera_info | sensor_msgs/msg/CameraInfo | 12.3 (measured) | computed | Lens values that belong to the color picture. |
| /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | 6.3 (measured) | sensor-reading | Color picture, 640 x 400 pixels, 8 bits each of blue, green and red. |
| /diagnostics | diagnostic_msgs/msg/DiagnosticArray | 1.1 (measured) | computed | Health report of the position filter. |
| /imu | sensor_msgs/msg/Imu | 44.6 (measured) | computed | Turning rate, acceleration and an orientation worked out from them. |
| /imu_corrected | sensor_msgs/msg/Imu | 44.7 (measured) | computed | The motion sensor's readings with the maker's stored correction applied. |
| /odom | nav_msgs/msg/Odometry | 30.6 (measured) | computed | Position and heading of the robot since the start, as the position filter estimates them; the position stays 0. |
| /robot_description | std_msgs/msg/String | does not apply | does not apply | The robot model as text (URDF). |
| /ros_robot_controller/battery | std_msgs/msg/UInt16 | 0.9 (measured) | sensor-reading | Supply voltage at the control board, in millivolts. |
| /ros_robot_controller/imu_raw | sensor_msgs/msg/Imu | 43.3 (measured) | sensor-reading | Turning rate and acceleration as the control board reports them. |
| /ros_robot_controller/sbus | ros_robot_controller_msgs/msg/Sbus | does not apply | sensor-reading | Channels of a model aircraft remote control receiver. |
| /scan | sensor_msgs/msg/LaserScan | 10.3 (measured) | computed | The same turn, with readings nearer than 0.2 m or farther than 15 m replaced by minus or plus infinity. |
| /scan_raw | sensor_msgs/msg/LaserScan | 10.2 (measured) | sensor-reading | Every reading of one turn of the lidar: distances in meters, with signal strength. |
| /tf | tf2_msgs/msg/TFMessage | 42.8 (measured) | computed | Coordinate frames that move: the parts of legs and arm, and with a working motion sensor odom to base_footprint. |
| /tf_static | tf2_msgs/msg/TFMessage | does not apply | computed | Coordinate frames that never move. |
<!-- END GENERATED -->

Five things in this table can mislead a program:

- **Pictures come at about half the camera's rate** after a normal start: 6 to 8 a second reached the listener. With a
  [larger memory block for the camera driver](../software/operations.md#restart-the-camera-program-with-larger-shared-memory) all arrived, about 12 a second.
- **`/odom` does not tell how far the robot walked.** Only its heading changes; the position stays 0.
- **`/imu`, `/imu_corrected` and `/odom` go silent together** when `/ros_robot_controller/imu_raw` does. That happened while the control
  board had only USB power; why is not established.
- **`/robot_description` and `/tf_static` are sent once.** Ask for the kept message ("transient local"), or you receive nothing.
- **`/depth_cam/ir/image` is off** until the camera driver is [started with it switched on](#topics-that-exist-only-at-times).

### Joints and servos

What the robot says about its joints is the echo from above, so all three topics repeat the last command. They are explained on
[servo control](servo-control.md). Take `/joint_states` for all joints of the robot model, and `/controller_manager/servo_states` for the
servos in counts, the unit in which a servo is told its position.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,rate_hz,meaning where=direction:you-receive,page:api/servo-control.md sort=name notes=no -->
| Topic | Type | Rate (Hz) | Meaning |
|---|---|---|---|
| /controller_manager/joint_states | sensor_msgs/msg/JointState | 45.9 (measured) | The last commanded angle of each of the 24 joints, in radians. |
| /controller_manager/servo_states | servo_controller_msgs/msg/ServoStateList | 45.8 (measured) | The last commanded position of each of the 24 servos, in servo counts. |
| /joint_states | sensor_msgs/msg/JointState | 21.4 (measured) | The same angles as /controller_manager/joint_states, with further joints of the robot model added. |
<!-- END GENERATED -->

A blocked or limp leg therefore looks normal here. No topic tells where a servo really is. The safer way to find out is to
[ask the servo](servo-control.md#ask-a-servo-where-it-really-is) through the control board, with the robot's programs stopped.

### Buttons and gamepad

A person also gives the robot input, and the board driver publishes it. Both topics are explained on
[display and controls](using-display-and-controls.md#buttons).

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning where=direction:you-receive,page:api/using-display-and-controls.md sort=name notes=no -->
| Topic | Type | Meaning |
|---|---|---|
| /ros_robot_controller/button | ros_robot_controller_msgs/msg/ButtonState | A press or a click of one of the buttons K1 and K2 of the control board. |
| /ros_robot_controller/joy | sensor_msgs/msg/Joy | Sticks and buttons of the gamepad. |
<!-- END GENERATED -->

`/ros_robot_controller/joy` never rests: about 21 messages a second came with all values 0 while no gamepad was in use. So look at the values, not at whether messages
come. Here above all, only listen: the gamepad program `/joystick_control` takes a message that you publish for the real gamepad, and then the robot can walk without end.

<!-- BEGIN GENERATED hazards id=gamepad-moves-robot form=short -->
- HAZARD: The gamepad is live whenever the robot's programs run; a touched stick makes the robot walk. ([full text](using-display-and-controls.md#gamepad))
<!-- END GENERATED -->

### What the maker's programs report

The remaining topics tell what the robot's programs are doing. The table holds those of the phone app's modes. A mode is a ready-made program of the
maker, such as following a line, that waits until it is entered ([maker applications](maker-applications.md)). Use these topics to see what a mode
recognizes. Until the mode is entered they stay silent, except the picture of `/intelligent_kick`.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning where=direction:you-receive,page:api/maker-applications.md,after_normal_start:yes sort=name notes=no -->
| Topic | Type | Meaning |
|---|---|---|
| /hand_trajectory/gesture | std_msgs/msg/String | The hand sign that has been held for some pictures, as a word: None, fist, five, two, rock, OK or thumbs_up. |
| /hand_trajectory/image_result | sensor_msgs/msg/Image | The camera picture, mirrored, with the recognized hand drawn in. |
| /hand_trajectory/points | interfaces/msg/Points | The path of a hand through the picture, sent when the hand closes to a fist. |
| /intelligent_kick/image_result | sensor_msgs/msg/Image | The camera picture with the recognized ball and the kicking point drawn in. |
| /line_following/image_result | sensor_msgs/msg/Image | The camera picture with the recognized line drawn in. |
<!-- END GENERATED -->

Do not publish on `/hand_trajectory/gesture` or `/hand_trajectory/points`, because the mode `hand_gesture` acts on both and moves the robot.
A gesture can start a stored motion even after the mode was left. A path of points makes the robot walk, and by the code a second path during
that walk leaves it [walking without end](walking.md#stop-the-robot) (not tried on the robot).

Five single topics complete the group. The first tells your program when it can start the next stored motion, a movement that the robot holds under a name:

- `/action_complete` (`std_msgs/msg/Bool`) is false while a stored motion or dance runs and true when it has ended;
  see [walking](walking.md#play-a-stored-motion).
- `/client_count` (`std_msgs/msg/Int32`) and `/connected_clients` (`rosbridge_msgs/msg/ConnectedClients`) tell who uses the
  [bridge for web clients](network-services.md#bridge-for-web-clients).
- `/rosout` (`rcl_interfaces/msg/Log`) carries the log lines of all nodes, and `/parameter_events`
  (`rcl_interfaces/msg/ParameterEvent`) every change of a parameter, a setting of a node. Both are part of ROS 2 itself.

How this is known: types and rates are measured, most rates on 2026-12-28 with the robot standing on its battery. The meaning of the maker's own topics is
Hiwonder's code. That the motion sensor's topics were silent was measured on 2026-12-29.

## Topics you send to

On the other topics the robot's programs listen, so here your message is a command or a setting. The first table holds the commands that can move a joint or let
it go limp, the second the rest.

### Topics that can move the robot

Before you publish on one of these, know how to [stop the robot](walking.md#stop-the-robot), because some commands do not end by themselves. Then read the
hazards of the topic. Two walks without end are at the top of this page. The others follow here, first for walking and posture, then for single servos. A gait in them
is the order in which the feet take turns.

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=gait-3-can-tip form=short -->
- HAZARD: The undocumented gait 3 leaves the robot on two feet for part of every step. ([full text](walking.md#how-the-feet-take-turns))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=stored-motion-stop-jumps form=short -->
- HAZARD: The name `stop` on `/controller/run_actionset` makes all legs and the arm jump to the start pose within 0.2 seconds. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=stored-motion-of-another-robot form=short -->
- HAZARD: The stored motion `wave_and_grip` sends legs and arm to positions meant for another robot. ([full text](walking.md#play-a-stored-motion))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range form=short -->
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](servo-control.md#settings-that-a-servo-keeps))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

Choose the row by its meaning, then look at "Ends by itself": "no" means that the robot goes on until something stops it, and "depends" that a
field of the message decides. The last column leads to the page with every field.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning,ends_by_itself,page where=direction:you-send,moves_robot:yes sort=name notes=no -->
| Topic | Type | Meaning | Ends by itself | Page |
|---|---|---|---|---|
| /controller/cmd_vel | geometry_msgs/msg/Twist | Walk at a given velocity until another command arrives. | no | [api/walking.md](walking.md) |
| /controller/pose_transform_euler | kinematics_msgs/msg/TransformEuler | Shift and tilt the body by a given amount while the feet stay where they are, in a given time. | yes | [api/walking.md](walking.md) |
| /controller/run_actionset | interfaces/msg/RunActionSet | Run a stored motion by its name, or stop the one that runs. | yes | [api/walking.md](walking.md) |
| /controller/set_leg_absolute | kinematics_msgs/msg/LegPosition | Move the foot of one leg to a position given from the center of the body. | yes | [api/walking.md](walking.md) |
| /controller/set_leg_relatively | kinematics_msgs/msg/LegPosition | Move the foot of one leg by a given distance from where the stored stance has it. | yes | [api/walking.md](walking.md) |
| /controller/set_pose_euler | kinematics_msgs/msg/Pose | Take a given body position and tilt over standing feet, in 0.4 s. | yes | [api/walking.md](walking.md) |
| /controller/traveling | kinematics_msgs/msg/Traveling | Walk a number of gait steps, stop, or take a standard stance. | depends (Hiwonder's code) | [api/walking.md](walking.md) |
| /goal_pose | geometry_msgs/msg/PoseStamped | A place on the map to walk to. | depends | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /perform_actions/actions | interfaces/msg/RunActionSet | Run one of the three dances, or stop the one that runs. | yes | [api/maker-applications.md](maker-applications.md) |
| /ros_robot_controller/bus_servo/set_position | ros_robot_controller_msgs/msg/ServosPosition | Move one or more servos, handed to the control board without a check. | yes | [api/servo-control.md](servo-control.md) |
| /ros_robot_controller/bus_servo/set_state | ros_robot_controller_msgs/msg/SetBusServoState | Change what a servo stores or does: ID, offset, limits, holding force, stop; it can also move servos. | yes | [api/servo-control.md](servo-control.md) |
| /servo_controller | servo_controller_msgs/msg/ServosPosition | Move one or more servos to given positions in a given time. | yes | [api/servo-control.md](servo-control.md) |
| /step_controller/cmd_param | interfaces/msg/CmdParam | Take a built-in stance in 2 seconds and set gait, step height and step time for later velocity commands. | yes | [api/walking.md](walking.md) |
<!-- END GENERATED -->

For most programs `/controller/traveling` with a number of steps and `/servo_controller` are enough. The first ends by itself, and at the second the servo program limits
what you send. The two `/ros_robot_controller/bus_servo` topics skip that check, because they lead straight to the board driver. Four more need care (none was tried on
the robot):

- `/controller/set_leg_absolute` and `/controller/set_leg_relatively` end the walking program if the leg number is wrong or
  [the foot cannot reach the point](walking.md#a-foot-position-out-of-reach-ends-the-walking-program).
- `/step_controller/cmd_param` ends it too if [the name of the stance is unknown](walking.md#a-wrong-pose-name-ends-the-walking-program).
- `/goal_pose` exists only while navigation runs. At the goal the legs go on stepping on the spot, so afterwards send a `Traveling` message, the type
  of `/controller/traveling`, with `gait` 0.

Who else sends on each topic is under [remarks](#remarks-on-topics-you-send-to).

How this is known: Hiwonder's code. `/controller/traveling` was also used for every walk of 2026-12-28.

### Topics that set something and move nothing

The other topics work the display, the buzzer and a light, or tell the position filter and navigation where the robot is. For a first message that moves nothing, use
`/ros_robot_controller/set_oled`, which [writes on the display](using-display-and-controls.md#display) (not tried from a program). Two mistakes here can still stop the servos:

- HAZARD: Do not publish on `/joint_controller`, although its name invites it. By the code one message with a known joint name
  [ends the servo program](servo-control.md#a-message-on-joint_controller-breaks-the-servo-program), through which all walking and arm commands pass (not tried on the robot).

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](using-display-and-controls.md#buzzer))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,type,meaning,page where=direction:you-send,moves_robot:no sort=name notes=no -->
| Topic | Type | Meaning | Page |
|---|---|---|---|
| /initialpose | geometry_msgs/msg/PoseWithCovarianceStamped | Tells navigation where the robot stands on the map. | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /joint_controller | sensor_msgs/msg/JointState | Meant for joint angles by joint name; by the code it does not work. | [api/servo-control.md](servo-control.md) |
| /odom_rf2o | nav_msgs/msg/Odometry | Movement worked out from the lidar, as input of the position filter. | [api/sensor-interfaces.md](sensor-interfaces.md) |
| /ros_robot_controller/enable_reception | std_msgs/msg/Bool | Switch reading from the control board on (true) or off (false). | [api/sensor-interfaces.md](sensor-interfaces.md) |
| /ros_robot_controller/pwm_servo/set_state | ros_robot_controller_msgs/msg/SetPWMServoState | Move servos of another kind (pulse width) or set their offsets. | [api/servo-control.md](servo-control.md) |
| /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | Sound the buzzer of the control board. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| /ros_robot_controller/set_led | ros_robot_controller_msgs/msg/LedState | Switch or blink the light LED1 of the control board. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| /ros_robot_controller/set_motor | ros_robot_controller_msgs/msg/MotorsState | Set the speed of wheel motors. | [api/servo-control.md](servo-control.md) |
| /ros_robot_controller/set_oled | ros_robot_controller_msgs/msg/OLEDState | Write one line of text on the display. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| /set_pose | geometry_msgs/msg/PoseWithCovarianceStamped | Set the position filter to a given position and heading. | [api/sensor-interfaces.md](sensor-interfaces.md) |
<!-- END GENERATED -->

The row to leave alone is `/ros_robot_controller/enable_reception`. After false the reports of the control board are silent until you send true, and
[a request for a servo's state blocks the board driver](sensor-interfaces.md#topics-to-leave-alone). Three rows are of no use after a normal start: `/initialpose` exists only
while the robot navigates on a stored map, and `/ros_robot_controller/set_motor` and `/ros_robot_controller/pwm_servo/set_state`
[lead nowhere](#topics-that-look-useful-and-do-nothing).

How this is known: Hiwonder's code; `/set_pose` and `/odom_rf2o` are measured in the running graph. That `/ros_robot_controller/set_motor` and
`/ros_robot_controller/pwm_servo/set_state` move nothing is inferred.

## Topics that exist only at times

Most topics above are there after a normal start. If one is missing on your robot, look here for what it needs first. Examples, mapping and navigation are programs that you
start by hand. The voice programs also start by themselves if the maker's [voice device is plugged in](using-display-and-controls.md#spoken-orders). The infrared picture is a setting of the
camera driver. Find the topic, and the second column tells what it needs. Many of these programs
[move the robot as soon as they start](ros2-launch-files.md#launch-files-that-can-move-the-robot), so look there before you start one.

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,precondition,type,meaning,page where=after_normal_start:no sort=name notes=no -->
| Topic | Needed first | Type | Meaning | Page |
|---|---|---|---|---|
| /apriltag_detect/apriltag_info | The example apriltag_recognition runs. | interfaces/msg/ApriltagsInfo | The printed tags found in one camera picture; one message for each picture, with an empty list if there is none. | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /apriltag_detect/image_result | The example apriltag_recognition runs. | sensor_msgs/msg/Image | The camera picture (rgb8) with corners, axes and number of each tag drawn into it. | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /ar/image_result | The example ar runs. | sensor_msgs/msg/Image | The camera picture (rgb8) with a model drawn on each printed tag. | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /asr_node/voice_words | The launch file mic_init.launch.py runs, with either voice unit. | std_msgs/msg/String | The recognized order as text, for example go forward, or a report such as wake word heard or fallen asleep. | [rebuild/voice-programs.md](../rebuild/voice-programs.md) |
| /awake_node/angle | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | std_msgs/msg/Int32 | Direction of the voice in degrees, 0 to 359, sent once directly after each awake_flag; 90 is ahead and larger numbers lie to the right. | [rebuild/voice-programs.md](../rebuild/voice-programs.md) |
| /awake_node/awake_flag | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | std_msgs/msg/Bool | True each time the six-microphone array reports the wake word; false is never sent. | [rebuild/voice-programs.md](../rebuild/voice-programs.md) |
| /color_detect/color_info | The example color_detect runs. Until /color_detect/set_param has named a color, every message is an empty list. | interfaces/msg/ColorsInfo | The colored areas found in one camera picture; one message for each picture, with an empty list if there is none. | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /color_detect/image_result | The example color_detect runs. | sensor_msgs/msg/Image | The camera picture (bgr8) with the areas found drawn into it. | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) |
| /depth_cam/ir/image | The camera program started with its setting ir_enable at true; the maker's launch file has it at false. | sensor_msgs/msg/Image | Infrared picture, 640 x 400 pixels of 8 bits. | [api/sensor-interfaces.md](sensor-interfaces.md) |
| /face_tracking/image_result | Start `face_track.launch.py` first. | sensor_msgs/msg/Image | The camera picture, bgr8, with the boxes and key points of the faces drawn in. | [rebuild/example-programs-hands-and-bodies.md](../rebuild/example-programs-hands-and-bodies.md) |
| /goal_pose | navigation runs | geometry_msgs/msg/PoseStamped | A place on the map to walk to. | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /initialpose | navigation on a stored 2-D map runs | geometry_msgs/msg/PoseWithCovarianceStamped | Tells navigation where the robot stands on the map. | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /map | mapping or navigation runs | nav_msgs/msg/OccupancyGrid | The floor map: 0 free, 100 taken, -1 not known, one value for each cell. | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /object_tracking/image_result | app/object_tracking_node.launch.py runs with debug false, and /object_tracking/enter was called. | sensor_msgs/msg/Image | The camera picture (rgb8) with a ring around the object and a dot at the place to which the robot brings it. | [api/maker-applications.md](maker-applications.md) |
| /plan | navigation runs and has a goal | nav_msgs/msg/Path | The path that the planner found to the goal. | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /voice_control/voice_words | The launch file mic_init.launch.py runs with MIC_TYPE set to xf. | std_msgs/msg/String | The same recognized order, sent by the recognizer itself before it answers the request. | [rebuild/voice-programs.md](../rebuild/voice-programs.md) |
| /yolo/object_detect | Start `yolo_detect.launch.py` or `garbage_classification.launch.py` first. | interfaces/msg/ObjectsInfo | The objects recognized in one picture; an empty list if there are none. | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) |
| /yolo/object_image | Start `yolo_detect.launch.py` or `garbage_classification.launch.py` first. | sensor_msgs/msg/Image | The camera picture, bgr8, with boxes, names and rate drawn in; unchanged while the recognition is off. | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) |
| /yolo_detect_demo/object_detect | Start `yolo_detect_demo.launch.py` first. | interfaces/msg/ObjectsInfo | The objects recognized in one picture; an empty list if there are none. | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) |
| /yolo_detect_demo/object_image | Start `yolo_detect_demo.launch.py` first. | sensor_msgs/msg/Image | The camera picture, bgr8, with boxes, names and rate drawn in; unchanged while the recognition is off. | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) |
<!-- END GENERATED -->

The programs with a spoken language model bring topics of their own. They are on
[speech and answers](../rebuild/large-model-programs.md#interfaces).

How this is known: Hiwonder's code; the infrared picture was measured on 2026-12-28.

## Topics that look useful and do nothing

The opposite also happens: a topic is in the list, but the robot has nothing behind it. The maker's board driver offers what the maker's other boards
can do, so three of its topics lead nowhere on this robot:

- `/ros_robot_controller/set_motor`: the control board has no motor outputs ([Hiwonder's
  schematic](../overview/references.md#maker-schematic) sheets 1 and 2).
- `/ros_robot_controller/pwm_servo/set_state`: the board has no socket for a pulse-width servo (the same sheets).
- `/ros_robot_controller/sbus`: it needs a radio receiver on a pin of the microcontroller that the board does not lead out
  (sheet 1). No message was seen on 2026-12-29.

A fourth waits for a sender: the position filter listens on `/odom_rf2o`, but nothing publishes there after a normal start. The maker's
mapping launch file starts the program that does, `/rf2o_laser_odometry`.

How this is known: Hiwonder's schematic and Hiwonder's code; that nobody sends on `/odom_rf2o` is measured.

## Topics that the maker's phone and PC programs send

Your program may share the command topics with a person at a phone. The [phone app](../overview/references.md#maker-android-app) holds the names of `/controller/traveling`,
`/controller/pose_transform_euler`, `/controller/run_actionset` and `/servo_controller`. The [PC program](../overview/references.md#maker-pc-program) holds
`/controller/traveling` and `/controller/set_pose_euler`. While one of them is connected it can command motion beside your program, so close it before you test.
What the phone app does on each screen is on [maker applications](maker-applications.md).

The phone app also holds `/controller/set_head_absolute` and `/rospider_controller/traveling`, which do not exist on the robot.

How this is known: the names were read in the two programs, which were not run.

## Reference

The tables above leave out what you need only for a single topic. It is here in three folded tables: one for the topics you listen to, one for those you send to, and one
with the two ends of every topic.

### Remarks on topics you listen to

Open this list when a value looks wrong or a topic is silent. The notes under its table tell what is odd about a topic; the table adds the
coordinate frame, the axes to which the values refer.

<details>
<summary>Topics you listen to: kind of values, rate, coordinate frame and remarks</summary>

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,value_source,rate_hz,frame,after_normal_start,page,known_by where=direction:you-receive sort=name -->
| Topic | What the values are | Rate (Hz) | Frame | There after a normal start | Page | Known by |
|---|---|---|---|---|---|---|
| /action_complete | computed | does not apply | does not apply | yes (measured) | [api/walking.md](walking.md) | Hiwonder's code |
| /apriltag_detect/apriltag_info | computed | not recorded | does not apply | no | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | Hiwonder's code |
| /apriltag_detect/image_result | computed | not recorded | does not apply | no | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | Hiwonder's code |
| /ar/image_result | computed | not recorded | does not apply | no | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | Hiwonder's code |
| /asr_node/voice_words | sensor-reading | does not apply | does not apply | no | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Hiwonder's code |
| /awake_node/angle | sensor-reading | does not apply | does not apply | no | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Hiwonder's code |
| /awake_node/awake_flag | sensor-reading | does not apply | does not apply | no | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Hiwonder's code |
| /client_count | computed | does not apply | does not apply | yes | [api/network-services.md](network-services.md) | measured |
| /color_detect/color_info | computed | not recorded | does not apply | no | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | Hiwonder's code |
| /color_detect/image_result | computed | not recorded | does not apply | no | [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | Hiwonder's code |
| /connected_clients | computed | does not apply | does not apply | yes | [api/network-services.md](network-services.md) | measured |
| /controller_manager/joint_states | last-command | 45.9 (measured) | base_footprint | yes (measured) | [api/servo-control.md](servo-control.md) | Hiwonder's code |
| /controller_manager/servo_states | last-command | 45.8 (measured) | base_footprint | yes (measured) | [api/servo-control.md](servo-control.md) | Hiwonder's code |
| /depth_cam/depth/camera_info | computed | 12.1 (measured) | depth_camera_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /depth_cam/depth/image_raw | sensor-reading | 7.5 (measured) | depth_camera_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /depth_cam/ir/image | sensor-reading | 11.9 | depth_camera_link | no | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /depth_cam/points2 | computed | 2.7 (measured) | depth_camera_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /depth_cam/rgb/camera_info | computed | 12.3 (measured) | rgb_camera_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /depth_cam/rgb/image_raw | sensor-reading | 6.3 (measured) | rgb_camera_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /diagnostics | computed | 1.1 (measured) | none; the field is empty | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /face_tracking/image_result | computed | unknown (read it from the robot while it is switched on) | none; the field is empty | no | [rebuild/example-programs-hands-and-bodies.md](../rebuild/example-programs-hands-and-bodies.md) | Hiwonder's code |
| /hand_trajectory/gesture | computed | does not apply | does not apply | yes (measured) | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /hand_trajectory/image_result | computed | does not apply | none; the field is empty | yes (measured) | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /hand_trajectory/points | computed | does not apply | does not apply | yes (measured) | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /imu | computed | 44.6 (measured) | imu_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /imu_corrected | computed | 44.7 (measured) | imu_link | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /intelligent_kick/image_result | computed | 6.9 (measured) | none; the field is empty | yes (measured) | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /joint_states | last-command | 21.4 (measured) | none; the field is empty | yes | [api/servo-control.md](servo-control.md) | measured |
| /line_following/image_result | computed | does not apply | none; the field is empty | yes (measured) | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /map | computed | does not apply | map | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Hiwonder's code |
| /object_tracking/image_result | computed | does not apply | none; the field is empty | no | [api/maker-applications.md](maker-applications.md) | Hiwonder's code |
| /odom | computed | 30.6 (measured) | odom | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /parameter_events | does not apply | does not apply | does not apply | yes | [api/ros2-topics.md](ros2-topics.md) | measured |
| /plan | computed | does not apply | map | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Hiwonder's code |
| /robot_description | does not apply | does not apply | does not apply | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /ros_robot_controller/battery | sensor-reading | 0.9 (measured) | does not apply | yes (measured) | [api/sensor-interfaces.md](sensor-interfaces.md) | Hiwonder's code |
| /ros_robot_controller/button | sensor-reading | does not apply | does not apply | yes (measured) | [api/using-display-and-controls.md](using-display-and-controls.md) | Hiwonder's code |
| /ros_robot_controller/imu_raw | sensor-reading | 43.3 (measured) | imu_link | yes (measured) | [api/sensor-interfaces.md](sensor-interfaces.md) | Hiwonder's code |
| /ros_robot_controller/joy | sensor-reading | 20.7 (measured) | none; the field is empty | yes (measured) | [api/using-display-and-controls.md](using-display-and-controls.md) | Hiwonder's code |
| /ros_robot_controller/sbus | sensor-reading | does not apply | none; the node does not fill the field | yes (measured) | [api/sensor-interfaces.md](sensor-interfaces.md) | Hiwonder's code |
| /rosout | does not apply | does not apply | does not apply | yes | [api/ros2-topics.md](ros2-topics.md) | measured |
| /scan | computed | 10.3 (measured) | lidar_frame | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /scan_raw | sensor-reading | 10.2 (measured) | lidar_frame | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /tf | computed | 42.8 (measured) | named in each entry | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /tf_static | computed | does not apply | named in each entry | yes | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| /voice_control/voice_words | sensor-reading | does not apply | does not apply | no | [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Hiwonder's code |
| /yolo/object_detect | computed | unknown (read it from the robot while it is switched on) | does not apply | no | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) | Hiwonder's code |
| /yolo/object_image | computed | unknown (read it from the robot while it is switched on) | none; the field is empty | no | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) | Hiwonder's code |
| /yolo_detect_demo/object_detect | computed | unknown (read it from the robot while it is switched on) | does not apply | no | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) | Hiwonder's code |
| /yolo_detect_demo/object_image | computed | unknown (read it from the robot while it is switched on) | none; the field is empty | no | [rebuild/example-programs-object-detection.md](../rebuild/example-programs-object-detection.md) | Hiwonder's code |

- **/action_complete:** /controller listens too and starts no new stored motion while the last message was false. A stored motion that is stopped sends no true of its own; the true comes from the motion init_pose that follows.
- **/apriltag_detect/image_result, /ar/image_result, /color_detect/image_result:** The header is empty: no time and no frame.
- **/asr_node/voice_words:** Two programs with the same node name publish it, one for each voice unit; only one of them runs. The exact texts are in the section on what the words look like.
- **/awake_node/angle:** That 90 is ahead follows from what /voice_control_move does with the number; no array was tried.
- **/client_count:** Sent when a client comes or goes. The node publishes on it from two places.
- **/connected_clients:** Sent when a client comes or goes.
- **/controller_manager/joint_states:** Speed and effort are empty.
- **/controller_manager/servo_states:** The fields goal, error and voltage are always 0.
- **/depth_cam/depth/camera_info, /depth_cam/rgb/camera_info:** The camera's own calibration, read from it when the driver starts, not measured for each picture; the same in every reading.
- **/depth_cam/depth/image_raw:** With the camera program's larger memory block all pictures arrived, at 11.9 a second; the lower rate is that of a normal start and counts what a listener received.
- **/depth_cam/points2:** One message is 8.2 MB. With the camera program's larger memory block all pictures arrived, at 11.7 a second; the lower rate is that of a normal start and counts what a listener received.
- **/depth_cam/rgb/image_raw:** With the camera program's larger memory block all pictures arrived, at 11.9 a second; the lower rate is that of a normal start and counts what a listener received. The maker's applications take any message published here for sensor data while they run.
- **/face_tracking/image_result:** The header is empty, its time too.
- **/hand_trajectory/gesture:** Messages come only after the services enter and start of /hand_trajectory were called. Once the mode hand_gesture has been entered, and also after it was left again, the eleventh message in a row with the same word starts a stored motion (sooner if the mode was entered more than once): leaving the mode does not end its listening. The public version of the code says yes where the robot says two.
- **/hand_trajectory/image_result:** Messages come only after the service /hand_trajectory/enter was called. The encoding is rgb8, the size that of the camera picture.
- **/hand_trajectory/points:** Messages come only after the services enter and start of /hand_trajectory were called. While the mode hand_gesture is entered and set running, a path of 5 points or more sent here makes the robot walk in its direction for a time that grows with the number of points, 1 s for 3 points. By the code a second path that arrives during such a walk ends the timer but not the walk: the robot walks on until it is told to stop.
- **/imu:** No compass is used, so the heading is not a compass direction. The topic carried nothing on 2026-12-29, because /ros_robot_controller/imu_raw carried nothing.
- **/imu_corrected:** The orientation is all zeros. The topic carried nothing on 2026-12-29, because /ros_robot_controller/imu_raw carried nothing. After the node starts, it publishes nothing until it has averaged 100 readings as the resting value of the turning rates: keep the robot still until then.
- **/intelligent_kick/image_result:** Published from the start, also when the mode is not entered, but not if the program was started with debug:=true. The encoding is rgb8, the size that of the camera picture.
- **/line_following/image_result:** Messages come only after the service /line_following/enter was called.
- **/map:** While mapping /slam_toolbox publishes it every 2 s, if somebody listens; on a stored map /map_server publishes it once and keeps it for late listeners; with a 3-D map /rtabmap publishes it.
- **/odom:** The filter gets no walking distance after a normal start, so only the heading changes. It carried nothing on 2026-12-29, because the motion sensor sent nothing.
- **/parameter_events, /rosout:** Part of ROS 2 itself.
- **/robot_description:** Sent once; a subscriber must ask to be given the last message, or it receives nothing.
- **/ros_robot_controller/battery:** The board reports it about every 1.05 s. It read 3410 to 3484 with the board on USB power alone (2026-12-29) and 11261 on the battery (2026-12-28). A comment in the maker's code calls the unit mAh; the values show that it is millivolts. The maker's manual says to stop and charge below 10 V; the board's own alarm comes later, below 9.6 V, and only beeps.
- **/ros_robot_controller/button:** Use the press; the click is nearly always lost on the way. Long, double and triple presses are reported by the board but dropped by the node. No program of the maker's listens; the board itself beeps at a click. The buttons KEY1 and KEY2 of the computer's expansion board do not appear here. Another source says: A comment in the maker's code says that state 0 means pressed and 1 released; the code sends 1 when the board reports pressed and 0 when it reports a click.
- **/ros_robot_controller/imu_raw:** The orientation is all zeros. The board reports about 114 readings a second; the node passes on about 44. The topic carried nothing on 2026-12-29, when the control board had only USB power; its battery and gamepad messages did come, and why the motion sensor was silent is not established. The maker's applications take any message published here for sensor data while they run.
- **/ros_robot_controller/joy:** Published all the time, about 21 times a second, with all values 0 while no gamepad was in use; the receiver was plugged in. The board sends about 20 reports a second to the computer, and by its code the node passes on all of them, because its rounds of 22 to 28 ms are shorter than the time between two reports. Reading it is harmless; a message that you publish on it is taken for the gamepad by /joystick_control and can make the robot walk. The board passes the gamepad's state on and does not act on it itself.
- **/ros_robot_controller/sbus:** No message was seen. By the schematic the control board has no socket for such a receiver, though the published firmware would report one.
- **/scan:** The sector from 120 to 240 degrees behind the robot stays blank (NaN), as in /scan_raw. The maker's applications take any message published here for sensor data while they run.
- **/scan_raw:** Directions without a reading hold NaN, and so does the whole sector from 120 to 240 degrees behind the robot, which the driver is set to blank. The time in the header is that of publishing, not of the first reading.
- **/tf:** The frames of legs and arm follow the commands, not a reading of the servos. /imu_filter is connected but set to publish no frame. With the motion sensor silent, on 2026-12-29, 12.8 messages a second came, because the position filter sent none.
- **/tf_static:** Sent once by each publisher; a subscriber must ask to be given the last message, or it receives nothing. The frame rgb_camera_link comes with two parents: depth_camera_link from the camera driver, with the camera's own calibration, and depth_cam_link from the maker's launch file, with no shift. A listener keeps the one that arrives last, so do not rely on this frame.
- **/voice_control/voice_words:** None of the maker programs listens to it.
- **/yolo/object_detect:** Nothing comes while the recognition is off.
- **/yolo/object_image:** The header is empty, its time too, so the picture cannot be paired with the camera's by time stamp.
- **/yolo_detect_demo/object_detect:** Here width and height are those of the whole picture, and a turned box is center x, center y, width, height: not as on /yolo/object_detect.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Remarks on topics you send to

Open this list before you use a command topic for the first time. Its notes tell the limits, what a wrong value does and how a command ends. The table names every other
program that can send on the topic. The Hazards column gives the ids of records in `data/hazards.yaml`; [hazards](../overview/hazards.md) prints each in full.

<details>
<summary>Topics you send to: end, hazards, other senders and remarks</summary>

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,ends_by_itself,hazards,other_publishers,used_by_maker_programs,after_normal_start,known_by where=direction:you-send sort=name -->
| Topic | Ends by itself | Hazards | Other publishers | Used by the maker's phone or PC program | There after a normal start | Known by |
|---|---|---|---|---|---|---|
| /controller/cmd_vel | no | velocity-command-never-ends | /controller_client; /hand_gesture; /intelligent_kick; /lidar_app; /line_following (measured) | does not apply | yes (measured) | Hiwonder's code |
| /controller/pose_transform_euler | yes | does not apply | /controller_client (measured) | phone-app (Hiwonder's code) | yes (measured) | Hiwonder's code |
| /controller/run_actionset | yes | stored-motion-stop-jumps; stored-motion-of-another-robot | /controller_client (measured) | phone-app (Hiwonder's code) | yes (measured) | Hiwonder's code |
| /controller/set_leg_absolute | yes | does not apply | /controller_client (measured) | does not apply | yes (measured) | Hiwonder's code |
| /controller/set_leg_relatively | yes | does not apply | /controller_client (measured) | does not apply | yes (measured) | Hiwonder's code |
| /controller/set_pose_euler | yes | body-height-is-absolute | /controller_client (measured) | pc-program (Hiwonder's code) | yes (measured) | Hiwonder's code |
| /controller/traveling | depends (Hiwonder's code) | zero-steps-means-forever; gait-3-can-tip | /controller_client | phone-app; pc-program (Hiwonder's code) | yes | measured |
| /goal_pose | depends | velocity-command-never-ends | does not apply | does not apply | no | Hiwonder's code |
| /initialpose | does not apply | does not apply | does not apply | does not apply | no | Hiwonder's code |
| /joint_controller | does not apply | does not apply | /init_pose (measured) | does not apply | yes (measured) | Hiwonder's code |
| /odom_rf2o | does not apply | does not apply | does not apply | does not apply | yes | measured |
| /perform_actions/actions | yes | does not apply | /controller (measured) | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_position | yes | servo-message-out-of-range | /servo_manager (measured) | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/bus_servo/set_state | yes | servos-go-limp; enable-torque-releases-servo; servo-id-write-reaches-all; servo-message-out-of-range | does not apply | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/enable_reception | no | does not apply | does not apply | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/pwm_servo/set_state | does not apply | does not apply | does not apply | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/set_buzzer | depends | beep-time-out-of-range | /hand_gesture; /hand_trajectory; /joystick_control; /startup | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/set_led | depends | beep-time-out-of-range | does not apply | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/set_motor | no | does not apply | does not apply | does not apply | yes (measured) | Hiwonder's code |
| /ros_robot_controller/set_oled | no | does not apply | /oled_show; /startup | does not apply | yes (measured) | Hiwonder's code |
| /servo_controller | yes | does not apply | /controller; /hand_gesture; /init_pose; /intelligent_kick; /joint_control; /joystick_control; /lidar_app; /line_following; /perform_actions; /self_balancing; /step_controller (measured) | phone-app (Hiwonder's code) | yes (measured) | Hiwonder's code |
| /set_pose | does not apply | does not apply | does not apply | does not apply | yes | measured |
| /step_controller/cmd_param | yes | does not apply | /joystick_control (measured) | does not apply | yes (measured) | Hiwonder's code |

- **/controller/cmd_vel:** A velocity of zero is a command like any other and does not stop the legs: by the code the feet go on being lifted in place, and a zero sent to a standing robot starts this. The maker's manual says the same of the gamepad, whose sticks send zero when they are let go: the robot goes on stepping in place. To stop, publish a `Traveling` message with `gait` 0 (ends the step, then stands) or -2 (standard stance at once). Unless changed through /step_controller/cmd_param or a `Traveling` message with `gait` 11 to 13, velocity walking uses the tripod gait, a step height of 20 mm and 1.0 s for a step.
- **/controller/pose_transform_euler:** The node adds up what it was asked and leaves out any part that would pass a limit: 40 mm up or down, 0.2 rad of roll or pitch, 0.4 rad of yaw. The limits for shifts ahead and to the side are 0.60 and 0.14 in the same millimeters, so in effect such shifts are refused. A `Traveling` message with `gait` -2 sets the sums back to zero. After a refusal the node counts the body as being at the limit although it did not move there, so later changes the other way can go past the limit on that side.
- **/controller/run_actionset:** Any name but stop is ignored while another stored motion runs. The name stop ends that motion after its present step and 0.5 s later sends all servos to the stored pose init_pose in 0.2 s, a fast jump of legs and arm; it does so also when nothing was running. If the present step lasts longer than that half second, by the code init_pose is left out and /action_complete stays false, so later motions are ignored until stop is sent once more. dance_1 and dance_2 also walk. The names dance_1, dance_2 and dance_3 are handed to /perform_actions; any other name is a file with the ending .d6a in the maker's folder ActionGroups.
- **/controller/set_leg_absolute:** The node does not remember the new foot position: the next walk or body command starts from the stance before it. Nothing checks whether the robot still stands safely. By the code a leg number outside 1 to 6, or a point the leg cannot reach, raises an error that nothing catches and that ends /controller: the robot then stands but no longer answers walking or body commands. Not tried.
- **/controller/set_leg_relatively:** The distance counts from the stance that the node remembers, not from where an earlier single leg command left the foot, so repeating the message does not move the foot further. By the code a leg number outside 1 to 6, or a point the leg cannot reach, raises an error that nothing catches and that ends /controller: the robot then stands but no longer answers walking or body commands. Not tried.
- **/controller/set_pose_euler:** The values are absolute and are not limited by the node.
- **/controller/traveling:** The message was used for every walk and turn of 2026-12-28.
- **/goal_pose:** At the goal Nav2 sends a velocity of zero, which by the maker's code leaves the legs stepping on the spot. Send a Traveling message with gait 0 afterwards.
- **/joint_controller:** Do not use it: the function hands the servo program a servo number where a move time belongs and one number where a list belongs, which raises an error that nothing catches. By the code that ends /controller_manager, the program that passes on all servo positions; not tried.
- **/odom_rf2o:** Nothing publishes on it after a normal start; the maker's mapping launch file starts /rf2o_laser_odometry, which does. The robot's copy of that program turns the sign of its x and y positions and of its forward speed around, compared with the public one.
- **/perform_actions/actions:** /controller sends it; publish on /controller/run_actionset instead, which ignores a new motion while another one runs.
- **/ros_robot_controller/bus_servo/set_position:** Use /servo_controller instead: it limits the values, and the joint states then show the command. A move time above 65.5 s is cut to its last 16 bits of milliseconds here. A servo number above 255 raises an error that ends the node.
- **/ros_robot_controller/bus_servo/set_state:** Of the maker's programs that run, none publishes on it. By the code a list with fewer numbers than its field needs, a servo number above 255 or an offset outside -128 to 127 raises an error that ends the node, and with it all servo control.
- **/ros_robot_controller/enable_reception:** After false, battery, motion sensor, button and gamepad messages end until true is sent, but servo commands still go out. Do not ask for a servo's state then: the request waits without end and blocks the whole node, servo commands and the message true included.
- **/ros_robot_controller/pwm_servo/set_state:** A leftover of another robot of the maker, by the schematic: the control board has no socket for such servos. The published firmware has no function for this command and drops it.
- **/ros_robot_controller/set_buzzer:** Ends after `repeat` sounds; with `repeat` 0 or `off_time` 0 it sounds until a message with `on_time` 0 comes. A new message replaces the sound under way within about 0.03 s. This topic was not tried from a program; the board's own buzzer command was, and it sounded (reported by its owner).
- **/ros_robot_controller/set_led:** Only number 1 works. By the published firmware the light is on from power-on until the first message; after a counted blink it is off, and with `repeat` 0 it blinks without end. The light LED1 of the computer's expansion board is another one and cannot be reached here. By the published firmware file, which reads the three times one byte later than the maker's library sends them, on, off and repeat would come out wrong; the examined board probably runs another version (inferred). Not tried.
- **/ros_robot_controller/set_motor:** A leftover of a wheeled robot of the maker, by the schematic: the control board has no motor circuit. The published firmware has no function for this command and drops it.
- **/ros_robot_controller/set_oled:** The text appears within about half a second and stays until it is overwritten or the control board restarts. /oled_show and /startup write lines 1 and 2 (a network name and the network address) after the start, the second about 100 seconds after it, and then end; write yours after that. The maker's programs wait 0.2 s between two lines. No graphics and no choice of font. Not tried from a program of our own.
- **/servo_controller:** All motion of legs and arm goes through this topic, except the three actions.
- **/step_controller/cmd_param:** A walk under way ends when the stance is taken. All four nodes of this name listen; by the code only those inside /controller and /perform_actions act on it, because the other two programs never let theirs run. By the code an unknown stance name raises an error that nothing catches and ends /controller and /perform_actions; not tried.
<!-- END GENERATED -->

</details>

### Nodes and delivery settings of every topic

Use this table when you write one end of a topic yourself. A subscriber whose delivery settings do not match receives nothing and sees no error, so compare yours with
the column Delivery; [ROS 2 basics](ros2-basics.md#delivery-settings) explains the words. The settings are part of ROS 2 itself
([ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation)). The column Node names the robot's main node on the topic: the one that listens where you send, and the one that
publishes where you listen. Every publisher and subscriber, with its history depth, is on [ROS 2 set-up](../rebuild/ros-setup.md#every-end-of-the-graph).

<details>
<summary>Every topic with its direction, main node, delivery, other listeners and origin</summary>

<!-- BEGIN GENERATED table file=data/api/topics.yaml columns=name,direction,node,qos,other_publishers,other_subscribers,origin sort=name notes=no -->
| Topic | Direction | Node | Delivery | Other publishers | Other subscribers | Origin |
|---|---|---|---|---|---|---|
| /action_complete | you-receive | /controller | reliable, volatile, last 1 | /perform_actions (measured) | /controller (measured) | custom (Hiwonder) |
| /apriltag_detect/apriltag_info | you-receive | /apriltag_detect | reliable, volatile, last 1 | does not apply | /apriltag_position; /object_tracking; /automatic_pick | custom (Hiwonder) |
| /apriltag_detect/image_result | you-receive | /apriltag_detect | reliable, volatile, last 1 | does not apply | /apriltag_position; /object_tracking | custom (Hiwonder) |
| /ar/image_result | you-receive | /ar | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /asr_node/voice_words | you-receive | /asr_node | reliable, volatile, last 1 | does not apply | /voice_control_move | custom (Hiwonder) |
| /awake_node/angle | you-receive | /awake_node | reliable, volatile, last 1 | does not apply | /voice_control_move | custom (Hiwonder) |
| /awake_node/awake_flag | you-receive | /awake_node | reliable, volatile, last 1 | does not apply | /asr_node | custom (Hiwonder) |
| /client_count | you-receive | /rosbridge_websocket | reliable, transient local | does not apply | does not apply | off the shelf |
| /color_detect/color_info | you-receive | /color_detect | reliable, volatile, last 1 | does not apply | /color_recognition; /color_position; /color_track | custom (Hiwonder) |
| /color_detect/image_result | you-receive | /color_detect | reliable, volatile, last 1 | does not apply | /color_recognition; /color_position | custom (Hiwonder) |
| /connected_clients | you-receive | /rosbridge_websocket | reliable, transient local | does not apply | does not apply | off the shelf |
| /controller/cmd_vel | you-send | /controller | reliable, volatile, last 1 | /controller_client; /hand_gesture; /intelligent_kick; /lidar_app; /line_following (measured) | does not apply | custom (Hiwonder) |
| /controller/pose_transform_euler | you-send | /controller | reliable, volatile, last 1 | /controller_client (measured) | does not apply | custom (Hiwonder) |
| /controller/run_actionset | you-send | /controller | reliable, volatile, last 1 | /controller_client (measured) | does not apply | custom (Hiwonder) |
| /controller/set_leg_absolute | you-send | /controller | reliable, volatile, last 1 | /controller_client (measured) | does not apply | custom (Hiwonder) |
| /controller/set_leg_relatively | you-send | /controller | reliable, volatile, last 1 | /controller_client (measured) | does not apply | custom (Hiwonder) |
| /controller/set_pose_euler | you-send | /controller | reliable, volatile, last 1 | /controller_client (measured) | does not apply | custom (Hiwonder) |
| /controller/traveling | you-send | /controller | reliable, volatile, last 1 (Hiwonder's code) | /controller_client | does not apply | custom (Hiwonder) |
| /controller_manager/joint_states | you-receive | /controller_manager | reliable, volatile, last 1 | does not apply | /joint_state_publisher (measured) | custom (Hiwonder) |
| /controller_manager/servo_states | you-receive | /controller_manager | reliable, volatile, last 1 | does not apply | /arm_kinematics; /joystick_control (measured) | custom (Hiwonder) |
| /depth_cam/depth/camera_info | you-receive | /aurora/aurora | reliable, volatile | does not apply | does not apply | off the shelf |
| /depth_cam/depth/image_raw | you-receive | /aurora/aurora | reliable, volatile | does not apply | does not apply | off the shelf |
| /depth_cam/ir/image | you-receive | /aurora/aurora | reliable, volatile | does not apply | does not apply | off the shelf |
| /depth_cam/points2 | you-receive | /aurora/aurora | reliable, volatile | does not apply | does not apply | off the shelf |
| /depth_cam/rgb/camera_info | you-receive | /aurora/aurora | reliable, volatile | does not apply | does not apply | off the shelf |
| /depth_cam/rgb/image_raw | you-receive | /aurora/aurora | reliable, volatile | does not apply | /intelligent_kick | off the shelf |
| /diagnostics | you-receive | /ekf_filter_node | reliable, volatile | does not apply | does not apply | off the shelf |
| /face_tracking/image_result | you-receive | /face_tracking | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /goal_pose | you-send | /bt_navigator | reliable, volatile | does not apply | does not apply | off the shelf |
| /hand_trajectory/gesture | you-receive | /hand_trajectory | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /hand_trajectory/image_result | you-receive | /hand_trajectory | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /hand_trajectory/points | you-receive | /hand_trajectory | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /imu | you-receive | /imu_filter | reliable, volatile | does not apply | /ekf_filter_node | off the shelf |
| /imu_corrected | you-receive | /imu_calib | reliable, volatile | does not apply | /imu_filter | unknown |
| /initialpose | you-send | /amcl | reliable, volatile | does not apply | does not apply | off the shelf |
| /intelligent_kick/image_result | you-receive | /intelligent_kick | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /joint_controller | you-send | /controller_manager | reliable, volatile, last 1 | /init_pose (measured) | does not apply | custom (Hiwonder) |
| /joint_states | you-receive | /joint_state_publisher | reliable, volatile | does not apply | /robot_state_publisher | off the shelf |
| /line_following/image_result | you-receive | /line_following | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /map | you-receive | /slam_toolbox | reliable, transient local, last 1 | does not apply | does not apply | off the shelf |
| /object_tracking/image_result | you-receive | /object_tracking | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /odom | you-receive | /ekf_filter_node | reliable, volatile | does not apply | does not apply | off the shelf |
| /odom_rf2o | you-send | /ekf_filter_node | best effort, volatile | does not apply | does not apply | off the shelf |
| /parameter_events | you-receive | does not apply | reliable, volatile | does not apply | does not apply | off the shelf |
| /perform_actions/actions | you-send | /perform_actions | reliable, volatile, last 1 | /controller (measured) | does not apply | custom (Hiwonder) |
| /plan | you-receive | /planner_server | reliable, volatile, last 1 | does not apply | does not apply | off the shelf |
| /robot_description | you-receive | /robot_state_publisher | reliable, transient local | does not apply | /joint_state_publisher | off the shelf |
| /ros_robot_controller/battery | you-receive | /ros_robot_controller | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/bus_servo/set_position | you-send | /ros_robot_controller | reliable, volatile, last 10 | /servo_manager (measured) | does not apply | custom (Hiwonder) |
| /ros_robot_controller/bus_servo/set_state | you-send | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/button | you-receive | /ros_robot_controller | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/enable_reception | you-send | /ros_robot_controller | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/imu_raw | you-receive | /ros_robot_controller | reliable, volatile, last 1 | does not apply | /imu_calib; /self_balancing (measured) | custom (Hiwonder) |
| /ros_robot_controller/joy | you-receive | /ros_robot_controller | reliable, volatile, last 1 | does not apply | /joystick_control (measured) | custom (Hiwonder) |
| /ros_robot_controller/pwm_servo/set_state | you-send | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/sbus | you-receive | /ros_robot_controller | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/set_buzzer | you-send | /ros_robot_controller | reliable, volatile, last 5 | /hand_gesture; /hand_trajectory; /joystick_control; /startup | does not apply | custom (Hiwonder) |
| /ros_robot_controller/set_led | you-send | /ros_robot_controller | reliable, volatile, last 5 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/set_motor | you-send | /ros_robot_controller | reliable, volatile, last 10 | does not apply | does not apply | custom (Hiwonder) |
| /ros_robot_controller/set_oled | you-send | /ros_robot_controller | reliable, volatile, last 5 | /oled_show; /startup | does not apply | custom (Hiwonder) |
| /rosout | you-receive | does not apply | reliable, transient local | does not apply | does not apply | off the shelf |
| /scan | you-receive | /scan_to_scan_filter_chain | reliable, volatile | does not apply | does not apply | off the shelf |
| /scan_raw | you-receive | /LD19 | reliable, volatile | does not apply | /scan_to_scan_filter_chain | off the shelf |
| /servo_controller | you-send | /controller_manager | reliable, volatile, last 1 | /controller; /hand_gesture; /init_pose; /intelligent_kick; /joint_control; /joystick_control; /lidar_app; /line_following; /perform_actions; /self_balancing; /step_controller (measured) | does not apply | custom (Hiwonder) |
| /set_pose | you-send | /ekf_filter_node | reliable, volatile | does not apply | does not apply | off the shelf |
| /step_controller/cmd_param | you-send | /step_controller | reliable, volatile, last 1 | /joystick_control (measured) | does not apply | custom (Hiwonder) |
| /tf | you-receive | /robot_state_publisher | reliable, volatile | /ekf_filter_node; /imu_filter | /transform_listener_impl_&lt;random> | off the shelf |
| /tf_static | you-receive | /robot_state_publisher | reliable, transient local | /aurora/aurora; /static_transform_publisher_&lt;random> | /transform_listener_impl_&lt;random> | off the shelf |
| /voice_control/voice_words | you-receive | /voice_control | reliable, volatile, last 10 | does not apply | does not apply | custom (Hiwonder) |
| /yolo/object_detect | you-receive | /yolo | reliable, volatile, last 1 | does not apply | /garbage_classification | custom (Hiwonder) |
| /yolo/object_image | you-receive | /yolo | reliable, volatile, last 1 | does not apply | /garbage_classification | custom (Hiwonder) |
| /yolo_detect_demo/object_detect | you-receive | /yolo_detect_demo | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
| /yolo_detect_demo/object_image | you-receive | /yolo_detect_demo | reliable, volatile, last 1 | does not apply | does not apply | custom (Hiwonder) |
<!-- END GENERATED -->

</details>

### The list as the robot printed it

To compare your robot with the examined one, print its list with the [commands that list what exists](ros2-basics.md#commands-that-list-what-exists)
and hold it against these two files:

- [ros-topics.txt](../evidence/2026-12-29-computer-and-container/ros-topics.txt): the 53 topics
  that `ros2 topic list -t` printed on 2026-12-29, with their types.
- [ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json): for each topic
  also the delivery settings of both ends, the rate over 8 seconds and the first message. It holds
  six more topics, which belong to the three [actions](ros2-services.md#actions) and are hidden from the plain list.

That reading was taken with the control board on USB power only, so the battery fed neither the board nor the
servos; the maker's programs were running as started at power-on. The motion sensor's
topics carried no message in it.

How this is known: measured.

**Next:** [services and actions](ros2-services.md) for the requests that get an answer, or [message types](ros2-message-types.md) for the fields of the messages on these topics.

## Open questions

What is missing concerns rates and rare topics, not the names and types that a program needs. Do not build on the rate of a recognition example before you have
measured it, and expect small differences in the other rates, because they were counted over seconds, with the robot standing.

<!-- BEGIN GENERATED unknowns files=data/api/topics.yaml -->
**Read it from the robot while it is switched on** (5)

- `data/api/topics.yaml` yolo-object-detect, yolo-object-image, yolo-detect-demo-object-detect, yolo-detect-demo-object-image, face-tracking-image-result, rate hz: one message for each picture that the node gets through; run the example and read `ros2 topic hz`
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Topics you listen to:** measure the rates again over several minutes, with the robot on its battery, standing and walking.
- TODO(robot-on): **Topics that exist only at times:** with the robot on a stand, the feet clear and the arm free, because these starts move the legs, start the mapping, navigation and voice programs one at a time and save the topics each one adds. Copy `/home/ubuntu/.ros/rtabmap.db` first, because the mapping in three dimensions deletes it.
- TODO(robot-on): which topics have a publisher but never carry a message, seen over a longer time and with the robot on its battery.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>18 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>64 places cited</summary>

  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_sbus
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/imu_filter.launch.py
  - src/driver/controller/config/ekf.yaml
  - src/driver/controller/launch/controller.launch.py, ekf_filter_node
  - src/simulations/rospider_description/launch/robot_description.launch.py
  - src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states
  - src/driver/servo_controller/servo_controller/controller_manager.py, function __init__
  - src/simulations/rospider_description/launch/robot_description.launch.py, source_list and rate
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function packet_report_key
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad
  - src/bringup/launch/bringup.launch.py, joystick_control_launch
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/driver/kinematics/kinematics/kinematics.so, gait tables at 0x48E4C
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit
  - src/driver/controller/controller/move_controller.py, line 68
  - src/driver/controller/controller/move_controller.py, line 70
  - src/driver/controller/controller/move_controller.py, function cmd_vel_callback
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/move.py, function CmdVelGenerator
  - src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer
  - src/driver/controller/controller/step_controller.py, function transform_absolutely
  - src/driver/controller/controller/move_controller.py, function set_leg_absolute_callback
  - src/driver/controller/controller/step_controller.py, function set_leg_position
  - src/driver/kinematics/kinematics/kinematics.so, texts Invalid leg index and Unreachable position
  - src/driver/controller/controller/move_controller.py, function set_leg_relatively_callback
  - src/driver/servo_controller/servo_controller/action_group_controller.py, class ActionGroupController
  - src/driver/controller/controller/step_controller.py, function cmd_param_callback
  - src/driver/servo_controller/servo_controller/controller_manager.py, function servo_controller_callback
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
  - src/navigation/launch/include/navigation_base.launch.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/servo_controller/servo_controller/controller_manager.py, function joint_controller_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_motor_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions enable_reception and pub_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_buzzer_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_led_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_oled_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_oled_text
  - src/driver/controller/controller/oled_show.py
  - src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action
  - src/driver/controller/controller/move_controller.py, function action_complete_callback

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic))
  - sheets 1 and 2
  - sheet 2, servo sockets
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - page 33
  - page 57
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>10 places cited</summary>

  - address 0x0800F0D4
  - address 0x0800F16E
  - address 0x0800F38C
  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x080113C0
  - address 0x0800F7E4
  - address 0x0800FBA4
  - address 0x0801146C
  - address 0x080106A0
  - address 0x080114B0

  </details>

- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app))
  - classes.dex, text /controller/traveling
  - classes.dex, text /controller/pose_transform_euler
  - classes.dex, text /controller/run_actionset
  - classes.dex, text /servo_controller
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program)): resources/app.asar, rospider.ts
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 31
  - section 4, command 13
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [SpiderPi Pro code](https://github.com/Hiwonder/SpiderPi-Pro) ([details](../overview/references.md#maker-spiderpi-pro-source)): section "action_groups/wave_and_grip.d6a"
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source)): file src/demo.cpp, function ToLaserscanMessagePublish
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
  - file src/ros2_device.cc, function FramePublisherThread
  - file src/camera_parameters.cc, functions GetRgbCameraInfo and GetIrCameraInfo
  - file src/camera_parameters.cc, function PublishDepthToRgbTf
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): file tf2/src/static_cache.cpp, function insertData
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source)): rosbridge_server/src/rosbridge_server/client_manager.py
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source)): doc/state_estimation_nodes.rst, set_pose
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
