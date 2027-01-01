<!--
title: ROS 2 message types
description: "The message, service and action types the robot uses -- what each carries, which package defines it, the units and allowed values of its fields, and where its exact definition is."
part: api
status: draft
order: 18
group: ROS 2 reference
-->
# ROS 2 message types

A message type fixes what a message between two of the robot's programs holds: which fields, in which order, each with which kind of value. Every
[topic, service and action](ros2-basics.md), the three ways in which the programs talk, has one type, and your program must use the same one. Most programs need only a few:
`kinematics_msgs/msg/Traveling` to walk, `servo_controller_msgs/msg/ServosPosition` to move joints, and
`sensor_msgs/msg/LaserScan`, `sensor_msgs/msg/Image` and `sensor_msgs/msg/Imu` to read the lidar, the camera and the motion
sensor. Remember one thing before you send any of the maker's types: a field that you leave out arrives as 0 or empty, and
for some fields 0 is a command.

This page rests on the maker's definition files, compared with those on the examined robot, and on the programs that fill and
read the fields. Most values were read from that code and not tried on the robot; the tables mark what was measured.

Look here for what a type carries, its units and its allowed values. The exact data type and order of every field of the maker's
own types is on [interface definitions](../rebuild/interface-definitions.md#every-type-field-by-field). Which topic or service uses a type is on
[topics](ros2-topics.md) and [services and actions](ros2-services.md). Read first: [ROS 2 basics](ros2-basics.md), if the words topic, service and node are new to you.

Types come in packages, one for each job. The drawing shows which package travels between which programs. Follow a command
to walk through the walking program: it changes its type twice on the way to the servos. The two packages for language models and for speech are not drawn.

```mermaid
flowchart TB
  sensors["Lidar, camera and<br/>motion sensor programs"]
  sensors -- "sensor_msgs:<br/>readings" --> you(["Your program"])
  you -- "kinematics_msgs:<br/>a walk, a stance" --> walk["Walking program<br/>/controller"]
  you -- "servo_controller_msgs:<br/>positions with a unit" --> servo["Servo program<br/>/controller_manager"]
  walk -- "servo_controller_msgs" --> servo
  servo -- "ros_robot_controller_msgs:<br/>servo counts" --> driver["Board driver<br/>/ros_robot_controller"]
  you <-- "arm_kinematics_msgs:<br/>question and answer" --> arm["Arm calculation<br/>/arm_kinematics"]
  you <-- "interfaces:<br/>settings and results" --> modes["Phone app modes<br/>and examples"]
```

## How a type carries a command

Follow one walking command. Your program publishes it on the topic `/controller/traveling`, whose type is
`kinematics_msgs/msg/Traveling`. The name has three parts: the package that defines the type, its kind, and its own name. The kind is
`msg` for a message on a topic, `srv` for a service with a request and a reply, and `action` for a longer job with a result.

The definition of `Traveling` lists nine fields, from `gait` to `interrupt`, each with a data type. Your program fills them, and ROS 2
sends the values in the order of the definition. The walking program (`/controller`) takes the message apart by its own copy of
the definition and works out the leg positions.

It passes them on as `servo_controller_msgs/msg/ServosPosition`, a list of servo numbers and positions with their unit. The servo program
(`/controller_manager`) turns these into [servo counts](servo-control.md#how-a-position-command-reaches-a-joint), the servo's own unit
of position: 0 to 1000 over 240 degrees. It hands them to the board driver
(`/ros_robot_controller`), which passes them to the control board and so to the servos. This last type is also called `ServosPosition`, but it
comes from `ros_robot_controller_msgs` and has no field for a unit.

This has three consequences. First, always name a type with its package, because `ServosPosition`, `RunActionSet`, `SetBox` and others exist
in two or more packages and are [different types](../rebuild/interface-definitions.md#every-type-field-by-field).

Second, both ends need the same definition. A program built from a different definition than the robot's cannot talk to the robot. If only a field is out
of place, the receiver can even read wrong numbers without a clear error.

Third, a definition does not tell what a number means. It gives a name and a number type, but not whether a length is in meters or
millimeters. This page adds that under [units and allowed values](#units-and-allowed-values-of-the-fields).

How this is known: the definitions, and what each program does with a message, are Hiwonder's code. The topics between the three programs are measured
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)).

## Look up a type on the robot

Because both ends need the same definition, the robot's copy is the one that counts. Ask the robot for it whenever you need the fields of
a type. The robot must be switched on; the command only reads and moves nothing. Type it in
[a shell in the container](../software/container.md#getting-a-shell-with-ros-ready), the closed-off Linux system on the robot's
computer that holds ROS 2. No run of this command on the examined robot is recorded:

```sh
ros2 interface show kinematics_msgs/msg/Traveling
```

You should see the nine fields, each with its data type. For another type, put its full name in place of the last
word: `ros2 interface show <type>`. To list every installed type, use `ros2 interface list`. On the examined robot it printed
646 types, including public ones that nothing on the robot uses. That output is kept as
[ros-interfaces.txt](../evidence/2026-12-29-computer-and-container/ros-interfaces.txt).

How this is known: the list is measured (2026-12-29); the nine fields are Hiwonder's code.

## Types by job

To look up a type you first need its name. The maker defines seven packages of types, one for each job, and uses public packages for
the rest. Go to the section of your job and pick a type by its purpose. The page named there explains how to use it. Types that no program uses are left out here and
listed [at the end](#types-that-nothing-uses).

### Walking and body: `kinematics_msgs`

These types go to the walking program; `Traveling` is the one for a counted walk. All are explained on [walking](walking.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:kinematics_msgs,page:api/walking.md sort=name -->
| Type | Purpose |
|---|---|
| kinematics_msgs/msg/Euler | Three angles: roll, pitch and yaw. Part of Pose and SetHead. |
| kinematics_msgs/msg/LegPosition | A foot position for one leg, with the time for it. |
| kinematics_msgs/msg/Pose | A position and a tilt of the body. |
| kinematics_msgs/msg/TransformEuler | A shift and a tilt of the body, with the time for them. |
| kinematics_msgs/msg/Traveling | A walking command: gait, step length and height, direction, turn, time and number of steps; or a stop or a stance. |
| kinematics_msgs/srv/SetPose1 | Asks for a built-in stance by its name. |
<!-- END GENERATED -->

Two more types for walking are in the package `interfaces`: `interfaces/msg/RunActionSet` names a stored motion or
dance, and `interfaces/msg/CmdParam` sets stance, gait, step height and step time for later velocity commands. A velocity
itself is the public type `geometry_msgs/msg/Twist`.

### Servo positions: `servo_controller_msgs`

One level below a walk stand the positions of single servos. `ServosPosition` is the usual way to move any joint, and
`ServoStateList` reports what was commanded. Both are explained on [servo control](servo-control.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:servo_controller_msgs sort=name -->
| Type | Purpose |
|---|---|
| servo_controller_msgs/msg/ServoPosition | One servo number and its position. Part of ServosPosition. |
| servo_controller_msgs/msg/ServoState | The state of one servo. Part of ServoStateList. |
| servo_controller_msgs/msg/ServoStateList | The state of all servos. |
| servo_controller_msgs/msg/ServosPosition | Positions for one or more servos, with their unit and the time for the move. |
<!-- END GENERATED -->

Do not take a state for a measurement. Its position is the last command, not a reading, and its goal, error and voltage are always 0.

### Control board: `ros_robot_controller_msgs`

The lowest level is the control board, the maker's board that drives the servos. Its package also serves the display, the buzzer, the light and
the buttons. Pick by purpose, but move servos with the package above: the board driver does not check the values that the servo program limits,
and [a wrong one can end it](#some-values-end-a-program).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose,page where=package:ros_robot_controller_msgs sort=name -->
| Type | Purpose | Page |
|---|---|---|
| ros_robot_controller_msgs/msg/BusServoState | The settings of one servo, each as a list. Part of SetBusServoState and of the reply of GetBusServoState. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/ButtonState | A button of the control board and what happened to it. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| ros_robot_controller_msgs/msg/BuzzerState | A sound for the buzzer. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| ros_robot_controller_msgs/msg/GetBusServoCmd | Which values to read from one servo. Part of the request of GetBusServoState. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/GetPWMServoCmd | Which values to read from one pulse-width servo. Part of the request of GetPWMServoState. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/LedState | A blinking pattern for a light. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| ros_robot_controller_msgs/msg/MotorState | One motor number and its speed. Part of MotorsState. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/MotorsState | Speeds for one or more wheel motors. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/OLEDState | A line of text for the display. | [api/using-display-and-controls.md](using-display-and-controls.md) |
| ros_robot_controller_msgs/msg/PWMServoState | The state of one pulse-width servo. Part of SetPWMServoState and of the reply of GetPWMServoState. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/Sbus | The channels of a model aircraft remote control. | [api/sensor-interfaces.md](sensor-interfaces.md) |
| ros_robot_controller_msgs/msg/ServoPosition | One servo number and its position in counts. Part of ServosPosition. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/ServosPosition | Positions for one or more servos in counts, with the time for the move; the form handed to the control board. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/SetBusServoState | Settings and commands for one or more servos. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/msg/SetPWMServoState | Positions and offsets for pulse-width servos. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/srv/GetBusServoState | Reads values that the servos hold. | [api/servo-control.md](servo-control.md) |
| ros_robot_controller_msgs/srv/GetPWMServoState | Meant to read pulse-width servos. | [api/servo-control.md](servo-control.md) |
<!-- END GENERATED -->

The types for wheel motors, pulse-width servos and the remote control have no use on this robot, because by the
schematic the control board has no circuit or socket for them.

### Arm calculation: `arm_kinematics_msgs`

To bring the gripper to a place, you need the positions of the five arm servos. The arm calculation (`/arm_kinematics`) works them out
and moves nothing. Begin with `SetRobotPose`: it takes a place for the gripper and
returns servo positions, which you then send yourself as `ServosPosition`. All are explained on [manipulator](manipulator.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:arm_kinematics_msgs sort=name -->
| Type | Purpose |
|---|---|
| arm_kinematics_msgs/msg/JointRange | The smallest and largest angle of a joint. Part of JointsRange. |
| arm_kinematics_msgs/msg/JointsRange | The angle ranges of the five arm joints. |
| arm_kinematics_msgs/msg/Link | The lengths of the arm's five parts. |
| arm_kinematics_msgs/srv/GetJointRange | Reads the angle ranges of the arm joints. |
| arm_kinematics_msgs/srv/GetLink | Reads the lengths of the arm's parts. |
| arm_kinematics_msgs/srv/GetRobotPose | Reads the pose of the gripper. |
| arm_kinematics_msgs/srv/SetJointRange | Changes the angle ranges of the arm joints. |
| arm_kinematics_msgs/srv/SetJointValue | Hands over arm servo positions and returns the pose of the gripper. |
| arm_kinematics_msgs/srv/SetLink | Changes the lengths of the arm's parts. |
| arm_kinematics_msgs/srv/SetRobotPose | Hands over a gripper position and returns arm servo positions. |
<!-- END GENERATED -->

### Phone app modes and examples: `interfaces`

The maker's ready-made programs, which follow a line or find a color, share this package. Its messages mostly report what a camera program found, often in pairs: `ObjectInfo` is one object,
`ObjectsInfo` the list. Its services hand over a setting, and most are named after the kind of value, not after what it is for. `SetString`, for example, hands a color name
to the line follower. What a value does in each program is on [maker applications](maker-applications.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:interfaces,page:api/maker-applications.md sort=name -->
| Type | Purpose |
|---|---|
| interfaces/msg/ApriltagInfo | A recognized printed tag: number and place in the picture. |
| interfaces/msg/ApriltagsInfo | The recognized printed tags. |
| interfaces/msg/ColorDetect | A color to look for and the way to look for it. Part of the request of SetColorDetectParam. |
| interfaces/msg/ColorInfo | A recognized colored area: color, place, size and angle. |
| interfaces/msg/ColorsInfo | The recognized colored areas. |
| interfaces/msg/LineROI | Three parts of a picture, for following a line. |
| interfaces/msg/ObjectInfo | A recognized object: name, frame in the picture, certainty, picture size and angle. |
| interfaces/msg/ObjectsInfo | The recognized objects. |
| interfaces/msg/PixelPosition | A point of a picture. Part of Points. |
| interfaces/msg/Points | A list of points of a picture. |
| interfaces/msg/Pose2D | A place and heading on the map. |
| interfaces/msg/ROI | A part of a picture, with a weight. |
| interfaces/srv/SetBox | Hands over a frame in the picture. |
| interfaces/srv/SetCircleROI | Hands over the part of the picture to search. |
| interfaces/srv/SetColorDetectParam | Hands over the colors to look for. |
| interfaces/srv/SetFloat64 | Hands over a number. |
| interfaces/srv/SetFloat64List | Hands over a list of numbers. |
| interfaces/srv/SetInt64 | Hands over a whole number. |
| interfaces/srv/SetLineROI | Hands over the three parts of the picture in which to look for a line. |
| interfaces/srv/SetPoint | Hands over a point, such as a place in the picture. |
| interfaces/srv/SetPose2D | Hands over a place on the map. |
| interfaces/srv/SetString | Hands over a text, such as the name of a color. |
| interfaces/srv/SetStringList | Hands over a list of texts. |
<!-- END GENERATED -->

### Language models: `large_models_msgs`

The ready-made programs that use a language model have a package of their own. Take care with it, because it is the only one in which the examined robot and the public code differ.
The notes below the table say in what, and [where each type is defined](#where-each-type-is-defined) says what to do. The programs are on [maker applications](maker-applications.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:large_models_msgs,page:api/maker-applications.md sort=name -->
| Type | Purpose |
|---|---|
| large_models_msgs/msg/Tools | A call of a function by a language model, and its result. |
| large_models_msgs/srv/SetBox | Hands over a frame in the picture with an offset and a name. |
| large_models_msgs/srv/SetContent | Hands over a question, with or without a picture, and the language model to ask. |
| large_models_msgs/srv/SetInt32 | Hands over a whole number. |
| large_models_msgs/srv/SetModel | Chooses the language model and its settings. |
| large_models_msgs/srv/SetString | Hands over a text. |
| large_models_msgs/srv/SetTools | Hands over the functions that a language model may call. |

- **large_models_msgs/msg/Tools, large_models_msgs/srv/SetTools:** Only in the public code; the examined robot does not have it.
- **large_models_msgs/srv/SetModel:** The robot's version lacks the last two fields of the public one, `enable_search` and `enable_think`.
<!-- END GENERATED -->

### Speech without the internet: `xf_mic_asr_offline_msgs`

The last package of the maker's serves the ring of six microphones, which only the Ultimate kit has. The examined robot is an [Advanced kit](../hardware/sensors.md) and
has none. The two services are also on [maker applications](maker-applications.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:xf_mic_asr_offline_msgs sort=name -->
| Type | Purpose |
|---|---|
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | Starts recognizing speech without the internet and returns the words. |
| xf_mic_asr_offline_msgs/srv/SetString | Hands over a text, such as a wake word. |
<!-- END GENERATED -->

### Sensors: the public package `sensor_msgs`

So far the types were the maker's. The sensors speak in public types, so to read them you need none of the maker's packages. The readings are explained on
[sensor interfaces](sensor-interfaces.md), the joints on [servo control](servo-control.md), and the gamepad on
[display and controls](using-display-and-controls.md).

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,purpose where=package:sensor_msgs sort=name -->
| Type | Purpose |
|---|---|
| sensor_msgs/msg/CameraInfo | The lens values of a camera. |
| sensor_msgs/msg/Image | A picture. |
| sensor_msgs/msg/Imu | Orientation, turning rate and acceleration. |
| sensor_msgs/msg/JointState | Names, positions, speeds and efforts of joints. |
| sensor_msgs/msg/Joy | The sticks and buttons of a gamepad. |
| sensor_msgs/msg/LaserScan | The distances of one turn of a lidar. |
| sensor_msgs/msg/PointCloud2 | Points in space. |
<!-- END GENERATED -->

The battery voltage is not among them. It comes as a bare number, `std_msgs/msg/UInt16`, in millivolts.

### Other public types

Besides the sensors, four kinds of work use public types. The [complete table](#public-types) holds these and the rest, such as
odometry (a position estimated from movement), coordinate frames and log lines.

- Simple values and switches: `std_msgs` carries a number, a text, or true and false. The services of `std_srvs` enter, start, stop and
  switch the maker's modes.
- Map and navigation: the map, the path and the goals of `nav_msgs`, `nav2_msgs`, `slam_toolbox` and `geometry_msgs/msg/PoseStamped` are explained on
  [mapping and navigation](../rebuild/mapping-and-navigation-setup.md).
- Joint movements in time: the action `control_msgs/action/FollowJointTrajectory`, called a trajectory action on this page, moves legs, arm or gripper through a list of points.
- Questions about ROS 2 itself: `rosapi_msgs` holds 25 services for clients of the [bridge for web clients](network-services.md#bridge-for-web-clients).
  A program with ROS 2 does not need them.

How this is known: the maker's types and their use are Hiwonder's code; that the goal, error and voltage of a servo state stay 0 is measured.
The public types were measured on the examined robot, except
those of `nav2_msgs` and `slam_toolbox`, which come from the documents of these parts. That motors, pulse-width servos and
remote control have no circuit or socket is read from the maker's schematic.

## Units and allowed values of the fields

With the type chosen, you have to fill its fields with the right numbers. The definition does not help there, so units, ranges and special values
were traced in the code that reads each field. Four things go wrong most easily, and each has a section here. The folded tables after them give every field.

### Units change from one program to the next

The programs do not share one set of units. The walking program counts in millimeters, but the arm calculation in meters and a velocity in meters per second. So convert
whenever you pass a value from one row of this table to another:

| Where | Lengths | Angles |
|---|---|---|
| Walking and body, except velocities | mm | rad |
| Velocity command (`/controller/cmd_vel`) | m/s | rad/s |
| Arm calculation | m | degrees |
| Servo program (`/servo_controller`) | none | servo counts, rad or degrees, as `position_unit` says |
| Trajectory actions and joint states | none | rad |
| Board driver | none | servo counts, 0 to 1000 |

A time in the maker's types is in seconds. The arm calculation also returns servo counts, which you can send on as they are.

### A field left out is 0, and 0 can be a command

A field of the maker's types that you do not set arrives as 0, false or empty, because
[no definition holds another default](../rebuild/interface-definitions.md#how-a-definition-becomes-a-message). In a walking command
without `steps` that means a walk without end; in a body posture without `position.z` it means a height of 0. So write out every field of a message that moves the robot.

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=body-height-is-absolute form=short -->
- HAZARD: A message on `/controller/set_pose_euler` whose height is left at 0 lowers the body onto the floor. ([full text](walking.md#put-the-body-in-a-posture))
<!-- END GENERATED -->

### Some values end a program

A wrong unit gives a wrong number, and not every program survives one. A value can fit its data type and still be out of range, and the maker's programs check only some of their fields.
By the code, a value that a program cannot use often raises an error that ends the program (not tried on the robot). An unknown stance name or a leg number outside 1 to 6 ends the walking program.

The board driver is the worst case, because all 24 servos are commanded through it and nothing starts it again. So check your numbers before you send them.
By the code each of these messages ends it:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-message-out-of-range form=short -->
- HAZARD: A servo number above 255, an offset outside -128 to 127 or a list that is too short ends the program that drives every servo. ([full text](servo-control.md#settings-that-a-servo-keeps))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=beep-time-out-of-range form=short -->
- HAZARD: A time below 0 or above 65.535 seconds sent to the buzzer or the light ends the program that drives every servo. ([full text](using-display-and-controls.md#buzzer))
<!-- END GENERATED -->

### Some fields do nothing, or not what they say

The last trap is quieter, because nothing fails. These fields are accepted and ignored, so setting them has no effect:

- `interrupt` of the walking command, of the stored motions and of `/controller/set_pose_1`;
- `duration` of `/arm_kinematics/set_pose_target`, which moves nothing;
- in `/controller/cmd_vel` everything but `linear.x`, `linear.y` and `angular.z`;
- in the three trajectory actions all speeds, accelerations, forces and tolerances.

Other fields come back without saying anything. `success` is always true when you ask for an arm position, a gripper pose or a servo's state, so test another field.
`SetRobotPose` found nothing if `pulse` is empty. `GetRobotPose` and `SetJointValue` say it in `solution`. In the reply of `GetBusServoState` a value that was not read is an empty list.

The motion sensor's raw message on `/ros_robot_controller/imu_raw` holds an `orientation` of zeros, so take the orientation from `/imu`.
One name even misleads:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

### Every field

For the exact unit and range of one field, open the table of your job and find the type, then the field. A type can mean different things on different topics, so
each row also names the topic, service or action it holds for. How to use the fields is on the page of the job, linked under [types by job](#types-by-job); for the last
table that is [examples with camera pictures](../rebuild/example-programs-camera-pictures.md).

<details>
<summary>Fields for walking and stance, 39 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/walking.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| geometry_msgs/msg/Twist | linear.x | /controller/cmd_vel | m/s | -0.12 to 0.12; values beyond are cut to it | Speed ahead; negative is backward. | Hiwonder's code |
| geometry_msgs/msg/Twist | linear.y | /controller/cmd_vel | m/s | -0.10 to 0.10; values beyond are cut to it | Speed sideways; positive is to the left. | Hiwonder's code |
| geometry_msgs/msg/Twist | angular.z | /controller/cmd_vel | rad/s | -0.6 to 0.6; values beyond are cut to it | Turning speed; positive is to the left. | Hiwonder's code |
| geometry_msgs/msg/Twist | linear.z, angular.x, angular.y | /controller/cmd_vel | does not apply | ignored | Not read by the node. | Hiwonder's code |
| interfaces/msg/CmdParam | pose | /step_controller/cmd_param | does not apply | DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE or SIDE_SHIFT_POSE; by the code any other text ends /controller and /perform_actions | Stance to take, in 2 seconds. | Hiwonder's code |
| interfaces/msg/CmdParam | gait | /step_controller/cmd_param | does not apply | 1: ripple gait. 2: tripod gait. | Gait for later velocity commands. | Hiwonder's code |
| interfaces/msg/CmdParam | height | /step_controller/cmd_param | mm | not checked; the maker's programs use 20, object_tracking and one transport example 10 | Step height for later velocity commands. | Hiwonder's code |
| interfaces/msg/CmdParam | period | /step_controller/cmd_param | s | not checked; the maker's programs use 1.0 | Time for one step, for later velocity commands. | Hiwonder's code |
| interfaces/msg/RunActionSet | action_path | /controller/run_actionset | does not apply | name of a stored motion without its ending; dance_1, dance_2, dance_3; stop | Which motion to run. A name without a file does nothing. | Hiwonder's code |
| interfaces/msg/RunActionSet | interrupt | /controller/run_actionset | does not apply | ignored | Not read by the node. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | leg_id | /controller/set_leg_absolute | does not apply | 1 to 6; by the code another number ends the node /controller | The leg: 1 front left, then counterclockwise seen from above: 2 middle left, 3 rear left, 4 rear right, 5 middle right, 6 front right. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | duration | /controller/set_leg_absolute | s | 0.02 to 30; shorter or longer times are set to these | Time for the move. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | position | /controller/set_leg_absolute | mm | x ahead, y left, z up, from the center of the body; by the code a point the leg cannot reach raises an error that ends the node /controller | Where the foot goes. In the standard stance leg 2 has its foot at x 0, y 183.5, z -70. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | leg_id | /controller/set_leg_relatively | does not apply | 1 to 6; by the code another number ends the node /controller | The leg: 1 front left, then counterclockwise seen from above: 2 middle left, 3 rear left, 4 rear right, 5 middle right, 6 front right. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | duration | /controller/set_leg_relatively | s | 0.02 to 30; shorter or longer times are set to these | Time for the move. | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | position | /controller/set_leg_relatively | mm | x ahead, y left, z up; by the code a point the leg cannot reach raises an error that ends the node /controller | How far the foot goes from its place in the stored stance. | Hiwonder's code |
| kinematics_msgs/msg/Pose | position.x, position.y | /controller/set_pose_euler | mm | 0: centered over the feet; not limited by the node. The maker's PC program offers -50 to 50. | Shift of the body ahead (x) and to the left (y) from the stance. | Hiwonder's code |
| kinematics_msgs/msg/Pose | position.z | /controller/set_pose_euler | mm | The present height is 120 after the programs start, 130 after the stance DEFAULT_POSE, 160 after SLAM_POSE. Not limited by the node; the maker's PC program offers 90 to 210. | Body height on the scale of the built-in stances; larger is higher. | Hiwonder's code |
| kinematics_msgs/msg/Pose | orientation.roll, orientation.pitch, orientation.yaw | /controller/set_pose_euler | rad | 0: level; not limited by the node. The maker's PC program offers 20 degrees either way for roll and pitch and 25 for yaw, sent in radians. | Tilt and turn of the body over standing feet. | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | translation.x, translation.y | /controller/pose_transform_euler | mm | in effect 0: a sum of 0.60 (x) or 0.14 (y) and more is refused | Shift of the body ahead (x) and to the left (y). | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | translation.z | /controller/pose_transform_euler | mm | the sum of all calls since the start or the last Traveling message with gait -2 stays below 40 up or down; a part that passes it is refused | Change of the body height; positive raises the body. | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | rotation.x, rotation.y | /controller/pose_transform_euler | rad | the sum of all calls since the start or the last Traveling message with gait -2 stays below 0.20 either way; a part that passes it is refused | Roll and pitch to add. | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | rotation.z | /controller/pose_transform_euler | rad | the sum of all calls since the start or the last Traveling message with gait -2 stays below 0.40 either way; a part that passes it is refused | Yaw to add, over standing feet. | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | duration | /controller/pose_transform_euler | s | any; the change takes at least one round of 0.02 s | Time for the change. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | gait | /controller/traveling | does not apply | 0, 1, 2, -1, -2, 11, 12 or 13 | Which gait, or which other action. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | stride | /controller/traveling | mm | 0 to 65 by the maker; the node does not check it | How far a foot swings through the air in one step. The body goes 1.5 times as far. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | height | /controller/traveling | mm; percent of the body height if relative_height is true | 0 to 50 mm by the maker; the node does not check it | How high a foot is lifted in a step. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | direction | /controller/traveling | rad | 0: ahead. pi/2: left. pi: back. 3*pi/2: right. The node does not check it. | Direction of travel; the body does not turn. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | rotation | /controller/traveling | rad per step, but the robot turns further (measured) | positive: to the left. negative: to the right. The leg library's help text names -1 to 1. | How far the body turns in one step. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | time | /controller/traveling | s | use values above 0; the code does not check it | Time for one step. With gait 0, -1 or -2: the time for moving to the standing pose or stance. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | steps | /controller/traveling | count | 0: walk without end. 1 and up: that many steps. | Number of steps to take. | Hiwonder's code |
| kinematics_msgs/msg/Traveling | relative_height | /controller/traveling | does not apply | true or false | Whether height is a share of the body height in percent (true) or a length in mm (false). | Hiwonder's code |
| kinematics_msgs/msg/Traveling | interrupt | /controller/traveling | does not apply | true or false; it makes no difference | Nothing: the node accepts the value and does not use it. A new command always replaces the waiting one. | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | pose | /controller/set_pose_1 | does not apply | DEFAULT_POSE, DEFAULT_POSE_M, NARROW_POSE, SLAM_POSE, HOLE_POSE, SHRINK_POSE or SIDE_SHIFT_POSE; by the code any other name ends the node /controller | Stance to take. | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | duration | /controller/set_pose_1 | s | above 0 | Time for taking the stance. | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | interrupt | /controller/set_pose_1 | does not apply | ignored | Not read by the node. | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | result | /controller/set_pose_1 | does not apply | 0 | 0 once the request has been taken over; the stance follows. The value -1 meant for errors does not arrive, by the code. | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | message | /controller/set_pose_1 | does not apply | always empty | Meant for the text of an error; the node writes that to a field that does not exist. | Hiwonder's code |
| std_msgs/msg/Bool | data | /action_complete | does not apply | true or false | False: a stored motion or dance has begun. True: it has ended. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for servos and control board, 43 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/servo-control.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| control_msgs/action/FollowJointTrajectory | trajectory.joint_names | /leg_controller/follow_joint_trajectory | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.positions | /leg_controller/follow_joint_trajectory | rad | cut to the range of the servo | Joint angles of the point. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.time_from_start | /leg_controller/follow_joint_trajectory | s | rising, and above 0 for the first point | When the point is to be reached. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | /leg_controller/follow_joint_trajectory | does not apply | ignored | Not read by the program. | Hiwonder's code |
| ros_robot_controller_msgs/msg/MotorsState | data.id | /ros_robot_controller/set_motor | does not apply | 1 and up | Motor number. | Hiwonder's code |
| ros_robot_controller_msgs/msg/MotorsState | data.rps | /ros_robot_controller/set_motor | turns per second | 0: stop | Speed. | Hiwonder's code |
| ros_robot_controller_msgs/msg/ServosPosition | duration | /ros_robot_controller/bus_servo/set_position | s | 0 to 65.535; not checked, longer times wrap round | Time for the move. | Hiwonder's code |
| ros_robot_controller_msgs/msg/ServosPosition | position.id | /ros_robot_controller/bus_servo/set_position | does not apply | 1 to 24 | Servo number; not checked. A number above 255 raises an error that ends the node. | Hiwonder's code |
| ros_robot_controller_msgs/msg/ServosPosition | position.position | /ros_robot_controller/bus_servo/set_position | servo counts | 0 to 1000; not checked | Where the servo goes. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.present_id | /ros_robot_controller/bus_servo/set_state | does not apply | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. | The servo that the entry is for; an entry without it is skipped. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.target_id | /ros_robot_controller/bus_servo/set_state | does not apply | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. | New number for the servo. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.position | /ros_robot_controller/bus_servo/set_state | servo counts | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. 0 to 1000; not checked. | Where the servo goes. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.offset | /ros_robot_controller/bus_servo/set_state | servo counts | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. From -128 to 127, other values raise an error that ends the node; the maker's PC program allows -125 to 125. | Correction of the servo's zero. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.voltage, state.temperature | /ros_robot_controller/bus_servo/set_state | does not apply | ignored | Not read by the node. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.position_limit | /ros_robot_controller/bus_servo/set_state | servo counts | three numbers: 1, then the lowest and the highest position | Range that the servo accepts. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.voltage_limit | /ros_robot_controller/bus_servo/set_state | mV | three numbers: 1, then the lowest and the highest supply voltage | Supply range outside which the servo switches its motor off, so the joint goes limp. Nothing is announced. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.max_temperature_limit | /ros_robot_controller/bus_servo/set_state | degrees Celsius | two numbers: 1 to use the field, then the value. Left empty, or with 0 first, the field does nothing. The published firmware cuts it to 100. | Inside temperature above which the servo switches its motor off, so the joint goes limp until it has cooled. Nothing is announced. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.enable_torque | /ros_robot_controller/bus_servo/set_state | does not apply | two numbers: 1 to use the field, then 0 to hold or 1 to let go (Hiwonder's code) | Switches the holding force, but the opposite way of its name. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.save_offset | /ros_robot_controller/bus_servo/set_state | does not apply | 1 as the first number: do it. Empty or 0: do nothing. | Makes the servo keep its present offset. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | state.stop | /ros_robot_controller/bus_servo/set_state | does not apply | 1 as the first number: do it. Empty or 0: do nothing. | Stops the servo's move under way. | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | duration | /ros_robot_controller/bus_servo/set_state | s | 0 to 65.535; not checked | Time for the move, if any entry holds a position. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | cmd.id | /ros_robot_controller/bus_servo/get_state | does not apply | 1 to 24; 254 asks whichever servo is there and is of use only with a single servo | The servo to ask. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | cmd.get_id, cmd.get_position, cmd.get_offset, cmd.get_temperature, cmd.get_position_limit, cmd.get_voltage_limit, cmd.get_max_temperature_limit | /ros_robot_controller/bus_servo/get_state | does not apply | 0: do not ask. Any other number: ask. | Whether to read this value. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | cmd.get_voltage, cmd.get_torque_state | /ros_robot_controller/bus_servo/get_state | does not apply | only 0 | Never set them: the node calls functions that do not exist, and ends. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | success | /ros_robot_controller/bus_servo/get_state | does not apply | always true | Says nothing about the servos. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.present_id | /ros_robot_controller/bus_servo/get_state | does not apply | one number, or empty | The servo's number. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.position | /ros_robot_controller/bus_servo/get_state | servo counts | one number, or empty | The servo's real position. A position below 0 does not fit the field and ends the node. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.offset | /ros_robot_controller/bus_servo/get_state | servo counts | one number, or empty | Correction of the servo's zero. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.temperature | /ros_robot_controller/bus_servo/get_state | degrees Celsius | one number, or empty | Temperature of the servo. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.position_limit | /ros_robot_controller/bus_servo/get_state | servo counts | two numbers, or empty | Lowest and highest position that the servo accepts. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.voltage_limit | /ros_robot_controller/bus_servo/get_state | mV | two numbers, or empty | Lowest and highest supply voltage at which the servo keeps its motor on. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.max_temperature_limit | /ros_robot_controller/bus_servo/get_state | degrees Celsius | one number, or empty | Highest temperature without a fault. | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | state.target_id, state.save_offset, state.stop | /ros_robot_controller/bus_servo/get_state | does not apply | always empty | Never filled in. | Hiwonder's code |
| sensor_msgs/msg/JointState | position | /controller_manager/joint_states | rad | about -2.09 to 2.09; 0 is count 500 | Last commanded angle of the joint with the same place in name, not a reading. | Hiwonder's code |
| sensor_msgs/msg/JointState | velocity, effort | /controller_manager/joint_states | does not apply | always empty | Never filled in by the maker's program. | measured |
| servo_controller_msgs/msg/ServoStateList | header | /controller_manager/servo_states | does not apply | time of publishing; the frame is the parameter base_frame of the node, base_footprint after a normal start | When the list was made. The message /controller_manager/joint_states made in the same round has the same header. | Hiwonder's code |
| servo_controller_msgs/msg/ServoStateList | servo_state.id | /controller_manager/servo_states | does not apply | 1 to 24 | Servo number. | Hiwonder's code |
| servo_controller_msgs/msg/ServoStateList | servo_state.position | /controller_manager/servo_states | servo counts | 0 to 1000 | Last commanded position, not a reading. | Hiwonder's code |
| servo_controller_msgs/msg/ServoStateList | servo_state.goal, servo_state.error, servo_state.voltage | /controller_manager/servo_states | does not apply | always 0 | Never filled in by the maker's program. | measured |
| servo_controller_msgs/msg/ServosPosition | duration | /servo_controller | s | 0.02 to 30; shorter or longer times are set to these | Time for the move, the same for all servos of the message. | Hiwonder's code |
| servo_controller_msgs/msg/ServosPosition | position_unit | /servo_controller | does not apply | pulse, rad or deg; with any other text the message is ignored | Unit of the positions. | Hiwonder's code |
| servo_controller_msgs/msg/ServosPosition | position.id | /servo_controller | does not apply | 1 to 24; other numbers are left out | Servo number. | Hiwonder's code |
| servo_controller_msgs/msg/ServosPosition | position.position | /servo_controller | servo counts, rad or deg, as position_unit says | 0 to 1000 counts; values beyond are cut to it. As an angle, 0 is count 500 and the range about 2.09 rad (120 degrees) either way. | Where the servo goes. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for the arm, 29 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/manipulator.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| arm_kinematics_msgs/srv/GetJointRange | data.joint1 to data.joint5, each .min and .max | /arm_kinematics/get_joint_range | degrees | by the maker's file at the start: joints 1, 3 and 5 from -120 to 120, joint 2 from -180 to 0, joint 4 from -200 to 20, each widened by 0.2 | Range of the joint that the calculation allows. | Hiwonder's code |
| arm_kinematics_msgs/srv/GetLink | data.base_link, data.link1, data.link2, data.link3, data.end_effector_link | /arm_kinematics/get_link | m | five lengths | Height of the base, the three parts of the arm, and the gripper. | Hiwonder's code |
| arm_kinematics_msgs/srv/GetRobotPose | success | /arm_kinematics/get_current_pose | does not apply | always true | Says nothing about the result. | Hiwonder's code |
| arm_kinematics_msgs/srv/GetRobotPose | solution | /arm_kinematics/get_current_pose | does not apply | true or false | Whether a pose was found; without one `pose` holds zeros, and 1 in `orientation.w`. | Hiwonder's code |
| arm_kinematics_msgs/srv/GetRobotPose | pose | /arm_kinematics/get_current_pose | m; the orientation is a quaternion | x ahead, y left, z up; the gripper's own x lies along it, and a level gripper straight ahead has the orientation 0, 0, 0, 1 | Where the gripper is with the last commanded positions. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointRange | data.joint1 to data.joint5, each .min and .max | /arm_kinematics/set_joint_range | degrees | not checked | Range of the joint that the calculation allows. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointValue | joint_value | /arm_kinematics/set_joint_value_target | servo counts | five numbers from 0 to 1000, for servos 19 to 23 | The arm positions to calculate the pose for. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointValue | success | /arm_kinematics/set_joint_value_target | does not apply | always true | Says nothing about the result. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointValue | solution | /arm_kinematics/set_joint_value_target | does not apply | true or false | Whether a pose was found; without one `pose` holds zeros, and 1 in `orientation.w`. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointValue | pose | /arm_kinematics/set_joint_value_target | m; the orientation is a quaternion | x ahead, y left, z up; the gripper's own x lies along it, and a level gripper straight ahead has the orientation 0, 0, 0, 1 | Where the gripper is with the given positions. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetLink | data.base_link, data.link1, data.link2, data.link3, data.end_effector_link | /arm_kinematics/set_link | m | not checked | Height of the base, the three parts of the arm, and the gripper. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | position | /arm_kinematics/set_pose_target | m | three numbers: x, y, z | Where the gripper should be. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | pitch | /arm_kinematics/set_pose_target | degrees | -180 to 180; positive points down, 90 straight down | Pitch of the gripper that is tried first. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | pitch_range | /arm_kinematics/set_pose_target | degrees | two numbers, lowest and highest; the maker's programs use -180 and 180, or -90 and 90 | Range in which another pitch is looked for if the first has no solution. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | resolution | /arm_kinematics/set_pose_target | degrees | 0 for a wrist that is not turned; the maker's programs send 1.0 | Meant as the step of that search, but taken as the roll of the gripper. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | duration | /arm_kinematics/set_pose_target | does not apply | ignored | Not read by the node; it moves nothing. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | success | /arm_kinematics/set_pose_target | does not apply | always true | Says nothing about the result. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | pulse | /arm_kinematics/set_pose_target | servo counts | five numbers from 0 to 1000 for servos 19 to 23, or empty if there is no solution | The positions to send on /servo_controller. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | current_pulse | /arm_kinematics/set_pose_target | servo counts | five numbers, or empty | The last commanded positions of the same servos. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | rpy | /arm_kinematics/set_pose_target | degrees | three numbers, or empty | Roll, pitch and yaw that the gripper will have. | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | min_variation | /arm_kinematics/set_pose_target | servo counts | 0 and up; 0 also without a solution | Sum of the moves of the five servos. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.joint_names | /arm_controller/follow_joint_trajectory | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.positions | /arm_controller/follow_joint_trajectory | rad | cut to the range of the servo | Joint angles of the point. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.time_from_start | /arm_controller/follow_joint_trajectory | s | rising, and above 0 for the first point | When the point is to be reached. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | /arm_controller/follow_joint_trajectory | does not apply | ignored | Not read by the program. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.joint_names | /gripper_controller/follow_joint_trajectory | does not apply | every joint of the group; further names are ignored | Order of the angles in the points. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.positions | /gripper_controller/follow_joint_trajectory | rad | cut to the range of the servo | Joint angles of the point. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.time_from_start | /gripper_controller/follow_joint_trajectory | s | rising, and above 0 for the first point | When the point is to be reached. | Hiwonder's code |
| control_msgs/action/FollowJointTrajectory | trajectory.points.velocities, trajectory.points.accelerations, trajectory.points.effort, path_tolerance, goal_tolerance, goal_time_tolerance | /gripper_controller/follow_joint_trajectory | does not apply | ignored | Not read by the program. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for display, buzzer, lights, buttons and gamepad, 30 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/using-display-and-controls.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| ros_robot_controller_msgs/msg/ButtonState | id | /ros_robot_controller/button | does not apply | 1 or 2 | The button of the control board: 1 is K1, 2 is K2. | Hiwonder's code |
| ros_robot_controller_msgs/msg/ButtonState | state | /ros_robot_controller/button | does not apply | 1: pressed. 0: clicked, sent when a short press is over, but nearly always lost. | What happened. | Hiwonder's code |
| ros_robot_controller_msgs/msg/BuzzerState | freq | /ros_robot_controller/set_buzzer | Hz | 10 to 20000; below 10 is silence, above 20000 is cut to 20000 (Hiwonder's firmware file) | Pitch of the sound. | Hiwonder's code |
| ros_robot_controller_msgs/msg/BuzzerState | on_time | /ros_robot_controller/set_buzzer | s | 0 to 65.535; 0 is silence and stops a sound under way. By the code a value outside raises an error that ends the node that drives the servos. | Length of each sound. | Hiwonder's code |
| ros_robot_controller_msgs/msg/BuzzerState | off_time | /ros_robot_controller/set_buzzer | s | above 0 to 65.535; 0 gives one unbroken tone without end. By the code a value outside raises an error that ends the node that drives the servos. | Pause after each sound. | Hiwonder's code |
| ros_robot_controller_msgs/msg/BuzzerState | repeat | /ros_robot_controller/set_buzzer | count | 1 and up: that many sounds. 0: without end. (Hiwonder's firmware file) | Number of sounds. | Hiwonder's code |
| ros_robot_controller_msgs/msg/LedState | id | /ros_robot_controller/set_led | does not apply | only 1, the light LED1 of the control board; other numbers are ignored (Hiwonder's firmware file) | Which light. | Hiwonder's code |
| ros_robot_controller_msgs/msg/LedState | on_time | /ros_robot_controller/set_led | s | 0 to 65.535; 0 switches the light off. By the code a value outside raises an error that ends the node that drives the servos. | Time lit in each blink. | Hiwonder's code |
| ros_robot_controller_msgs/msg/LedState | off_time | /ros_robot_controller/set_led | s | 0 to 65.535; 0 keeps the light on. By the code a value outside raises an error that ends the node that drives the servos. | Time dark in each blink. | Hiwonder's code |
| ros_robot_controller_msgs/msg/LedState | repeat | /ros_robot_controller/set_led | count | 1 and up: that many blinks, after which the light is off. 0: without end. (Hiwonder's firmware file) | Number of blinks. | Hiwonder's code |
| ros_robot_controller_msgs/msg/OLEDState | index | /ros_robot_controller/set_oled | does not apply | 1 or 2; other numbers are ignored (Hiwonder's firmware file) | The line of the display: 1 the first, 2 the second. The third line, the battery voltage, belongs to the firmware. | Hiwonder's code |
| ros_robot_controller_msgs/msg/OLEDState | text | /ros_robot_controller/set_oled | does not apply | plain ASCII, never more than 23 characters; an empty text clears the line (Hiwonder's firmware file) | What the line shows. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes | /ros_robot_controller/joy | does not apply | 8 numbers, each -1 to 1 | Sticks, L2, R2 and direction pad; the following rows name each number, counted from 0. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[0] | /ros_robot_controller/joy | does not apply | -1 to 1; 0 at rest | Left stick: left +, right -. The robot walks to that side, in both modes. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[1] | /ros_robot_controller/joy | does not apply | -1 to 1; 0 at rest | Left stick: up +, down -. The robot walks ahead or back, in both modes. How far the stick is pushed does not change the speed; below 0.1 counts as 0. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[2] | /ros_robot_controller/joy | does not apply | -1 to 1; 0 at rest | Right stick: left +, right -. The robot turns to that side, in both modes. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[3] | /ros_robot_controller/joy | does not apply | -1 to 1; 0 at rest | Right stick: up +, down -. Raises or lowers the body by 5 mm at each message, in both modes. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[4] | /ros_robot_controller/joy | does not apply | 0 or 1 | R2, a button in spite of its place. Body mode: step height 2 mm less, not below 14. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 22 by -10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[5] | /ros_robot_controller/joy | does not apply | 0 or 1 | L2, a button in spite of its place. Body mode: step time 0.1 s longer, up to 3.0. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 21 by +10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[6] | /ros_robot_controller/joy | does not apply | -1, 0 or 1 | Direction pad: left 1, right -1. Body mode: small steps to that side. Arm mode: servo 19 by +10 or -10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | axes[7] | /ros_robot_controller/joy | does not apply | -1, 0 or 1 | Direction pad: up 1, down -1. Body mode: small steps ahead or back. Arm mode: servo 20 by -10 or +10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons | /ros_robot_controller/joy | does not apply | 16 numbers, 0 or 1 | The buttons; the following rows name each place that is used, counted from 0. The other places are always 0. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[0] | /ros_robot_controller/joy | does not apply | 0 or 1 | Cross (A). Body mode: pitch by -2 degrees. Arm mode: servo 24, the gripper, by -10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[1] | /ros_robot_controller/joy | does not apply | 0 or 1 | Circle (B). Body mode: turn right. Arm mode: servo 23 by +10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[3] | /ros_robot_controller/joy | does not apply | 0 or 1 | Square (X). Body mode: turn left. Arm mode: servo 23 by -10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[4] | /ros_robot_controller/joy | does not apply | 0 or 1 | Triangle (Y). Body mode: pitch by +2 degrees. Arm mode: servo 24, the gripper, by +10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[6] | /ros_robot_controller/joy | does not apply | 0 or 1 | L1. Body mode: step time 0.1 s shorter, not below 0.8. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 21 by -10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[7] | /ros_robot_controller/joy | does not apply | 0 or 1 | R1. Body mode: step height 2 mm more, up to 80. It also makes a standing robot step in place, unless START was the last command. Arm mode: servo 22 by +10 counts. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[10] | /ros_robot_controller/joy | does not apply | 0 or 1 | SELECT. Nothing by itself; held while START is pressed, it switches between body mode and arm mode. | Hiwonder's code |
| sensor_msgs/msg/Joy | buttons[11] | /ros_robot_controller/joy | does not apply | 0 or 1 | START. Takes the standard stance, which ends a walk, puts the arm in its rest pose and beeps once. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for the sensors, 11 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/sensor-interfaces.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| ros_robot_controller_msgs/msg/Sbus | header | /ros_robot_controller/sbus | does not apply | time of publishing; the frame name is left empty | When the node published the values. | Hiwonder's code |
| ros_robot_controller_msgs/msg/Sbus | channel | /ros_robot_controller/sbus | does not apply | 16 numbers, about -1 to 1. When the receiver reports a lost signal no message comes, and all reports of the board stop. | Positions of the channels of the remote control. | Hiwonder's code |
| sensor_msgs/msg/Image | data | /depth_cam/depth/image_raw | mm (part maker's document) | 0: no reading. Otherwise about 150 to 4000, the limits set in the launch file. Two bytes for each pixel, low byte first. | Distance for each pixel, row by row from the top left. | measured |
| sensor_msgs/msg/Imu | linear_acceleration | /ros_robot_controller/imu_raw | m/s2 | about 9.8 on z when the robot stands level | Acceleration along the axes of the frame imu_link, gravity included. | Hiwonder's code |
| sensor_msgs/msg/Imu | angular_velocity | /ros_robot_controller/imu_raw | rad/s | on the examined robot at rest about -0.09 (x), 0.06 (y) and -0.006 (z) | Turning rate about the same axes. | Hiwonder's code |
| sensor_msgs/msg/Imu | orientation | /ros_robot_controller/imu_raw | does not apply | always 0 in all four numbers | Not filled in, and not a valid orientation; take it from `/imu`. | Hiwonder's code |
| sensor_msgs/msg/LaserScan | ranges | /scan_raw | m | NaN: no reading, and always NaN from 120 to 240 degrees, the sector behind the robot, which the driver blanks. | Distance in each direction; the first is straight ahead, the next ones go round to the left in steps of `angle_increment`. | Hiwonder's code |
| sensor_msgs/msg/LaserScan | ranges | /scan | m | NaN: no reading, and always NaN from 120 to 240 degrees, the sector behind the robot, which the driver blanks. -infinity: 0.2 m or nearer. +infinity: 15 m or farther. | Distance in each direction; the first is straight ahead, the next ones go round to the left in steps of `angle_increment`. | Hiwonder's code |
| sensor_msgs/msg/PointCloud2 | data | /depth_cam/points2 | m | 256000 points of 32 bytes in one row. The valid points stand first; the unused rest is 0, 0, 0. | x, y and z of each point in the frame depth_camera_link, and its color. | part maker's document |
| std_msgs/msg/Bool | data | /ros_robot_controller/enable_reception | does not apply | true: read. false: stop reading. | Whether the node reads what the control board sends. | Hiwonder's code |
| std_msgs/msg/UInt16 | data | /ros_robot_controller/battery | mV | 10753 to 12062 on the battery on 2026-12-28; 3410 to 3484 with the board on USB power alone on 2026-12-29 | Supply voltage at the control board. | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for the phone app programs, 11 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:api/maker-applications.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| interfaces/msg/Points | points.x, points.y | /hand_trajectory/points | pixels | from the top left of the mirrored picture; fewer than 5 points are ignored by /hand_gesture | The path of the middle of the hand. | Hiwonder's code |
| interfaces/msg/RunActionSet | action_path | /perform_actions/actions | does not apply | dance_1, dance_2, dance_3 or stop | Which dance to run. | Hiwonder's code |
| interfaces/srv/SetFloat64 | data | /line_following/set_threshold | does not apply | not checked; 0.5 at the start | How far a pixel may differ from the chosen color; larger accepts more. | Hiwonder's code |
| interfaces/srv/SetFloat64 | data | /intelligent_kick/set_threshold | does not apply | not checked; 0.5 at the start | How far a pixel may differ from the chosen color; larger accepts more. | Hiwonder's code |
| interfaces/srv/SetFloat64List | data | /lidar_app/set_param | m, degrees, m/s | exactly three numbers: threshold 0.3 to 1.5, scan angle 0 to 90, speed above 0. After entering: 0.6, 90 and 0.05. | Distance at which the mode reacts, full width of the scan ahead that it looks at (half to each side), and walking speed. | Hiwonder's code |
| interfaces/srv/SetInt64 | data | /lidar_app/set_running | does not apply | 0: nothing. 1: avoid obstacles. 2: follow. 3: turn toward the nearest thing (guard). | What the mode does. | Hiwonder's code |
| interfaces/srv/SetPoint | data.x, data.y | /line_following/set_target_color | share of the picture's width and height | 0 to 1 from the top left; -1 for both: stop taking a color | Point of the camera picture whose color to take. | Hiwonder's code |
| interfaces/srv/SetPoint | data.x, data.y | /intelligent_kick/set_target_color | share of the picture's width and height | 0 to 1 from the top left; -1 for both: stop taking a color | Point of the camera picture whose color to take. | Hiwonder's code |
| interfaces/srv/SetString | data | /line_following/set_color | does not apply | red, green, blue, black or white, if the maker's color file also holds it | Name of the color. | Hiwonder's code |
| interfaces/srv/SetString | data | /intelligent_kick/set_color | does not apply | a color name of the maker's color file: red, green, blue, yellow, black or white, unless the file was changed | Name of the color. | Hiwonder's code |
| std_msgs/msg/String | data | /hand_trajectory/gesture | does not apply | None, fist, five, two, rock, OK or thumbs_up | The hand sign. | Hiwonder's code |
<!-- END GENERATED -->

</details>

<details>
<summary>Fields for the camera picture examples, 17 rows</summary>

<!-- BEGIN GENERATED table file=data/api/message-fields.yaml columns=type,field,interface,unit,allowed,meaning,known_by where=page:rebuild/example-programs-camera-pictures.md sort=type notes=no -->
| Type | Field | Used on | Unit | Values | Meaning | Known by |
|---|---|---|---|---|---|---|
| interfaces/msg/ApriltagInfo | id | /apriltag_detect/apriltag_info | does not apply | 0 to 586 | Number of the tag in the family tag36h11. | Hiwonder's code |
| interfaces/msg/ApriltagInfo | x, y | /apriltag_detect/apriltag_info | pixels | from the upper left of the picture | Not the middle of the tag but the lower left corner of the text drawn below it: for a one-digit number 15 to the left of the middle and 39 below it. | Hiwonder's code |
| interfaces/msg/ApriltagInfo | w | /apriltag_detect/apriltag_info | pixels | about 0 for a tag turned by 90 degrees, below 0 for one upside down | How far the lower right corner of the tag lies to the right of the lower left one. | Hiwonder's code |
| interfaces/msg/ApriltagInfo | d | /apriltag_detect/apriltag_info | half the edge of the tag's black square | cut to a whole number | Distance from the lens to the tag along the camera's line of sight. Times half the edge length it is a length: for a 50 mm tag, 15 means 375 to 400 mm. | Hiwonder's code |
| interfaces/msg/ColorDetect | color_name | /color_detect/set_param | does not apply | red, green, blue, black, white; an empty name is skipped. A name without limits in lab_config.yaml ends the processing; yellow has limits but cannot be drawn and ends it too | A color to look for. | Hiwonder's code |
| interfaces/msg/ColorDetect | detect_type | /color_detect/set_param | does not apply | line, rect; any other text counts as circle, for which the maker's programs write circle. A color has one kind: named twice in a call, the last kind counts for both entries | The kind of result wanted. | Hiwonder's code |
| interfaces/msg/ColorInfo | color | /color_detect/color_info | does not apply | one of the names given to /color_detect/set_param | The color of the area. | Hiwonder's code |
| interfaces/msg/ColorInfo | width, height | /color_detect/color_info | pixels | those of the picture that came in: 640 and 400 with the robot's camera | Size of the whole camera picture. | Hiwonder's code |
| interfaces/msg/ColorInfo | x, y | /color_detect/color_info | pixels | from the upper left of the whole picture, x to the right, y down | The middle of the area. For the kind line, x is the weighted middle of the strips and y is always height - 50, so 350 with the robot's camera. | Hiwonder's code |
| interfaces/msg/ColorInfo | radius | /color_detect/color_info | pixels | 0 for the kinds rect and line | Radius of the smallest circle around the area. | Hiwonder's code |
| interfaces/msg/ColorInfo | angle | /color_detect/color_info | degrees | above 0 to 90 as OpenCV gives it, cut to a whole number; 0 for the kinds circle and line | Turn of the smallest box around the area. | Hiwonder's code |
| interfaces/msg/ColorsInfo | data | /color_detect/color_info | does not apply | 0 to 3 entries: the line, then the rect, then the circle | The areas found, at most one of each kind. | Hiwonder's code |
| interfaces/msg/ROI | y_min, y_max, x_min, x_max | /color_detect/set_circle_roi | pixels | not checked; rows y_min to y_max - 1 and columns x_min to x_max - 1 | The part of the picture to search. | Hiwonder's code |
| interfaces/msg/ROI | y_min, y_max, x_min, x_max | /color_detect/set_rect_roi | pixels | not checked; rows y_min to y_max - 1 and columns x_min to x_max - 1 | The part of the picture to search. | Hiwonder's code |
| interfaces/msg/ROI | y_min, y_max, x_min, x_max | /color_detect/set_line_roi | pixels | not checked; a strip must hold pixels of the picture, which has 400 rows with the robot's camera | One of the strips roi_up, roi_center and roi_down. | Hiwonder's code |
| interfaces/msg/ROI | scale | /color_detect/set_line_roi | does not apply | the maker's settings file has 0.1, 0.2 and 0.7; the program takes the sum to be 1 | Weight of this strip in the middle of the line. It travels as a 32-bit float, so with 0.1, 0.2 and 0.7 the reported x can be one pixel too small. | Hiwonder's code |
| interfaces/srv/SetString | data | /color_track/set_color | does not apply | red, green, blue, black, white | The color to follow. | Hiwonder's code |
<!-- END GENERATED -->

</details>

How this is known: this whole section, from the units on, is Hiwonder's code, read and mostly not tried on the robot. The last column of each table, or a mark in a cell, shows the exceptions.
What the two packets behind `enable_torque` do is [measured](../evidence/2026-12-30-servo-holding/README.md).

## Using the types in your own program

Once you know the type and its values, your program needs the definition itself. Which way you get it depends on where the program runs:

- In the container the types are there already. The maker's shell start-up file loads the workspace, the folder with the maker's programs, and with it the maker's types; see
  [the container](../software/container.md#getting-a-shell-with-ros-ready).
- On another computer with ROS 2 you build the maker's packages first, as described on
  [interface definitions](../rebuild/interface-definitions.md#build-the-packages) (not tried). Public types come with ROS 2 or with the public package that defines
  them; how ROS 2 builds packages in general is in the [ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation).
- Without ROS 2 you can use [network services](network-services.md), with the messages of the
  [rosbridge protocol](../overview/references.md#robotwebtools-rosbridge-protocol).

How this is known: the robot's own start-up file, read. The other two ways were not tried.

## Where each type is defined

To build or check a copy you need the definition files. The maker's lie unchanged in [upstream](../upstream/README.md), copied
from [Hiwonder's code](../overview/references.md#maker-code). A public type is defined in the package that its name begins with.

The files equal those on the examined robot except in `large_models_msgs`. There `Tools` and `SetTools` are missing on the robot, and
its `SetModel` lacks the last two public fields, `enable_search` and `enable_think`. So a program for the language model nodes has to be built
from the robot's own copy, or from the public files with [three changes](../rebuild/interface-definitions.md#where-the-robot-differs-from-the-public-files).

If you pass the files on, look at the license first. The maker's whole repository is published under the MIT license, but the package files say something else: `large_models_msgs` names
Apache-2.0, and in the maker's other message packages the line for the license was never filled in.

How this is known: the comparison of the files is measured; the licenses are Hiwonder's code (`package.xml` of each package).

## Reference

Use these tables when you have a full name and want its page, its kind or its definition file. They hold every type, also those that nothing uses.

### Types of the maker

Of these 90 types, 88 are on the examined robot. The column "Same on the robot" shows the three that differ.

<details>
<summary>All 90 types that the maker defines, with their definition files</summary>

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,kind,purpose,page,definition,same_on_robot,known_by where=origin:maker-custom sort=name notes=no -->
| Type | Kind | Purpose | Page | Definition | Same on the robot | Known by |
|---|---|---|---|---|---|---|
| arm_kinematics_msgs/msg/JointRange | message | The smallest and largest angle of a joint. Part of JointsRange. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/msg/JointRange.msg | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/msg/JointsRange | message | The angle ranges of the five arm joints. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/msg/JointsRange.msg | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/msg/Link | message | The lengths of the arm's five parts. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/msg/Link.msg | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/GetJointRange | service | Reads the angle ranges of the arm joints. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/GetJointRange.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/GetLink | service | Reads the lengths of the arm's parts. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/GetLink.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/GetRobotPose | service | Reads the pose of the gripper. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/GetRobotPose.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointRange | service | Changes the angle ranges of the arm joints. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/SetJointRange.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/SetJointValue | service | Hands over arm servo positions and returns the pose of the gripper. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/SetJointValue.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/SetLink | service | Changes the lengths of the arm's parts. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/SetLink.srv | yes (measured) | Hiwonder's code |
| arm_kinematics_msgs/srv/SetRobotPose | service | Hands over a gripper position and returns arm servo positions. | [api/manipulator.md](manipulator.md) | upstream/arm_kinematics_msgs/srv/SetRobotPose.srv | yes (measured) | Hiwonder's code |
| interfaces/msg/ApriltagInfo | message | A recognized printed tag: number and place in the picture. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ApriltagInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ApriltagsInfo | message | The recognized printed tags. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ApriltagsInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/CmdParam | message | A stance with gait, step height and step time for later velocity commands. | [api/walking.md](walking.md) | upstream/interfaces/msg/CmdParam.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ColorDetect | message | A color to look for and the way to look for it. Part of the request of SetColorDetectParam. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ColorDetect.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ColorInfo | message | A recognized colored area: color, place, size and angle. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ColorInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ColorsInfo | message | The recognized colored areas. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ColorsInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/LineROI | message | Three parts of a picture, for following a line. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/LineROI.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ObjectInfo | message | A recognized object: name, frame in the picture, certainty, picture size and angle. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ObjectInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ObjectsInfo | message | The recognized objects. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ObjectsInfo.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/PixelPosition | message | A point of a picture. Part of Points. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/PixelPosition.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/Point2D | message | A picture size and a point in it. None of the maker's Python programs uses it. | does not apply | upstream/interfaces/msg/Point2D.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/Points | message | A list of points of a picture. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/Points.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/Pose2D | message | A place and heading on the map. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/Pose2D.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/ROI | message | A part of a picture, with a weight. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/msg/ROI.msg | yes (measured) | Hiwonder's code |
| interfaces/msg/RunActionSet | message | The name of a stored motion or dance. | [api/walking.md](walking.md) | upstream/interfaces/msg/RunActionSet.msg | yes (measured) | Hiwonder's code |
| interfaces/srv/GetPose | service | Reads a position and an orientation. None of the maker's Python programs uses it. | does not apply | upstream/interfaces/srv/GetPose.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetBox | service | Hands over a frame in the picture. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetBox.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetCircleROI | service | Hands over the part of the picture to search. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetCircleROI.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetColorDetectParam | service | Hands over the colors to look for. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetColorDetectParam.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetColorRGBA | service | Hands over a color. None of the maker's Python programs uses it. | does not apply | upstream/interfaces/srv/SetColorRGBA.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetFloat64 | service | Hands over a number. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetFloat64.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetFloat64List | service | Hands over a list of numbers. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetFloat64List.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetInt64 | service | Hands over a whole number. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetInt64.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetLineROI | service | Hands over the three parts of the picture in which to look for a line. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetLineROI.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetPoint | service | Hands over a point, such as a place in the picture. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetPoint.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetPose | service | Hands over a position and an orientation and returns servo positions. None of the maker's Python programs uses it. | does not apply | upstream/interfaces/srv/SetPose.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetPose2D | service | Hands over a place on the map. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetPose2D.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetString | service | Hands over a text, such as the name of a color. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetString.srv | yes (measured) | Hiwonder's code |
| interfaces/srv/SetStringList | service | Hands over a list of texts. | [api/maker-applications.md](maker-applications.md) | upstream/interfaces/srv/SetStringList.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/Euler | message | Three angles: roll, pitch and yaw. Part of Pose and SetHead. | [api/walking.md](walking.md) | upstream/kinematics_msgs/msg/Euler.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/FeetPositions | message | Six poses, one for each foot. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/msg/FeetPositions.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/LegJoints | message | Four joint angles of a leg. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/msg/LegJoints.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/LegPosition | message | A foot position for one leg, with the time for it. | [api/walking.md](walking.md) | upstream/kinematics_msgs/msg/LegPosition.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/LegsJoints | message | The joint angles of six legs. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/msg/LegsJoints.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/Pose | message | A position and a tilt of the body. | [api/walking.md](walking.md) | upstream/kinematics_msgs/msg/Pose.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/RunActionSet | message | The name of a stored motion and how often to run it. The programs use the type of the same name in interfaces instead. | does not apply | upstream/kinematics_msgs/msg/RunActionSet.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/SetHead | message | A tilt of a head, with the time for it. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/msg/SetHead.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/State | message | A supply voltage. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/msg/State.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/TransformEuler | message | A shift and a tilt of the body, with the time for them. | [api/walking.md](walking.md) | upstream/kinematics_msgs/msg/TransformEuler.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/msg/Traveling | message | A walking command: gait, step length and height, direction, turn, time and number of steps; or a stop or a stance. | [api/walking.md](walking.md) | upstream/kinematics_msgs/msg/Traveling.msg | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/PoseTransform | service | Asks for a shift and a rotation of the body. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/PoseTransform.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SetFloat64 | service | Hands over a number. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/SetFloat64.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SetFloat64List | service | Hands over a list of numbers. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/SetFloat64List.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SetInt64 | service | Hands over a whole number. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/SetInt64.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SetPose1 | service | Asks for a built-in stance by its name. | [api/walking.md](walking.md) | upstream/kinematics_msgs/srv/SetPose1.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SetPose2 | service | Asks for a stance by its foot positions. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/SetPose2.srv | yes (measured) | Hiwonder's code |
| kinematics_msgs/srv/SimpleMoving | service | Asks for a simple movement by its number. None of the maker's Python programs uses it. | does not apply | upstream/kinematics_msgs/srv/SimpleMoving.srv | yes (measured) | Hiwonder's code |
| large_models_msgs/msg/AgentResult | message | Actions and an answer of a language model. None of the maker's Python programs uses it. | does not apply | upstream/large_models_msgs/msg/AgentResult.msg | yes (measured) | Hiwonder's code |
| large_models_msgs/msg/Tools | message | A call of a function by a language model, and its result. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/msg/Tools.msg | no (measured) | Hiwonder's code |
| large_models_msgs/msg/Transport | message | An action, an object and its position. None of the maker's Python programs uses it. | does not apply | upstream/large_models_msgs/msg/Transport.msg | yes (measured) | Hiwonder's code |
| large_models_msgs/srv/SetBox | service | Hands over a frame in the picture with an offset and a name. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetBox.srv | yes (measured) | Hiwonder's code |
| large_models_msgs/srv/SetContent | service | Hands over a question, with or without a picture, and the language model to ask. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetContent.srv | yes (measured) | Hiwonder's code |
| large_models_msgs/srv/SetInt32 | service | Hands over a whole number. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetInt32.srv | yes (measured) | Hiwonder's code |
| large_models_msgs/srv/SetModel | service | Chooses the language model and its settings. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetModel.srv | no (measured) | Hiwonder's code |
| large_models_msgs/srv/SetString | service | Hands over a text. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetString.srv | yes (measured) | Hiwonder's code |
| large_models_msgs/srv/SetTools | service | Hands over the functions that a language model may call. | [api/maker-applications.md](maker-applications.md) | upstream/large_models_msgs/srv/SetTools.srv | no (measured) | Hiwonder's code |
| large_models_msgs/srv/SetTransportObject | service | Hands over a list of objects to carry. None of the maker's Python programs uses it. | does not apply | upstream/large_models_msgs/srv/SetTransportObject.srv | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/BusServoState | message | The settings of one servo, each as a list. Part of SetBusServoState and of the reply of GetBusServoState. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/BusServoState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/ButtonState | message | A button of the control board and what happened to it. | [api/using-display-and-controls.md](using-display-and-controls.md) | upstream/ros_robot_controller_msgs/msg/ButtonState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/BuzzerState | message | A sound for the buzzer. | [api/using-display-and-controls.md](using-display-and-controls.md) | upstream/ros_robot_controller_msgs/msg/BuzzerState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | Which values to read from one servo. Part of the request of GetBusServoState. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/GetBusServoCmd.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/GetPWMServoCmd | message | Which values to read from one pulse-width servo. Part of the request of GetPWMServoState. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/GetPWMServoCmd.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/LedState | message | A blinking pattern for a light. | [api/using-display-and-controls.md](using-display-and-controls.md) | upstream/ros_robot_controller_msgs/msg/LedState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/MotorState | message | One motor number and its speed. Part of MotorsState. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/MotorState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/MotorsState | message | Speeds for one or more wheel motors. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/MotorsState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/OLEDState | message | A line of text for the display. | [api/using-display-and-controls.md](using-display-and-controls.md) | upstream/ros_robot_controller_msgs/msg/OLEDState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/PWMServoState | message | The state of one pulse-width servo. Part of SetPWMServoState and of the reply of GetPWMServoState. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/PWMServoState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/Sbus | message | The channels of a model aircraft remote control. | [api/sensor-interfaces.md](sensor-interfaces.md) | upstream/ros_robot_controller_msgs/msg/Sbus.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/ServoPosition | message | One servo number and its position in counts. Part of ServosPosition. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/ServoPosition.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/ServosPosition | message | Positions for one or more servos in counts, with the time for the move; the form handed to the control board. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/ServosPosition.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetBusServoState | message | Settings and commands for one or more servos. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/SetBusServoState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/msg/SetPWMServoState | message | Positions and offsets for pulse-width servos. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/msg/SetPWMServoState.msg | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetBusServoState | service | Reads values that the servos hold. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/srv/GetBusServoState.srv | yes (measured) | Hiwonder's code |
| ros_robot_controller_msgs/srv/GetPWMServoState | service | Meant to read pulse-width servos. | [api/servo-control.md](servo-control.md) | upstream/ros_robot_controller_msgs/srv/GetPWMServoState.srv | yes (measured) | Hiwonder's code |
| servo_controller_msgs/msg/ServoPosition | message | One servo number and its position. Part of ServosPosition. | [api/servo-control.md](servo-control.md) | upstream/servo_controller_msgs/msg/ServoPosition.msg | yes (measured) | Hiwonder's code |
| servo_controller_msgs/msg/ServoState | message | The state of one servo. Part of ServoStateList. | [api/servo-control.md](servo-control.md) | upstream/servo_controller_msgs/msg/ServoState.msg | yes (measured) | Hiwonder's code |
| servo_controller_msgs/msg/ServoStateList | message | The state of all servos. | [api/servo-control.md](servo-control.md) | upstream/servo_controller_msgs/msg/ServoStateList.msg | yes (measured) | Hiwonder's code |
| servo_controller_msgs/msg/ServosPosition | message | Positions for one or more servos, with their unit and the time for the move. | [api/servo-control.md](servo-control.md) | upstream/servo_controller_msgs/msg/ServosPosition.msg | yes (measured) | Hiwonder's code |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | service | Starts recognizing speech without the internet and returns the words. | [api/maker-applications.md](maker-applications.md) | upstream/xf_mic_asr_offline_msgs/srv/GetOfflineResult.srv | yes (measured) | Hiwonder's code |
| xf_mic_asr_offline_msgs/srv/SetString | service | Hands over a text, such as a wake word. | [api/maker-applications.md](maker-applications.md) | upstream/xf_mic_asr_offline_msgs/srv/SetString.srv | yes (measured) | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Public types

These come from ROS 2 and from public packages. The list holds the ones that the robot's own topics, services and actions use.

<details>
<summary>All 56 public types that the robot uses</summary>

<!-- BEGIN GENERATED table file=data/api/message-types.yaml columns=name,kind,purpose,package,page,known_by where=origin:off-the-shelf sort=name -->
| Type | Kind | Purpose | Package | Page | Known by |
|---|---|---|---|---|---|
| control_msgs/action/FollowJointTrajectory | action | Moves joints through a list of points in time. | control_msgs | [api/manipulator.md](manipulator.md) | measured |
| diagnostic_msgs/msg/DiagnosticArray | message | Health reports of programs. | diagnostic_msgs | does not apply | measured |
| geometry_msgs/msg/PoseStamped | message | A position and orientation with the name of its coordinate frame and a time. | geometry_msgs | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | measured |
| geometry_msgs/msg/PoseWithCovarianceStamped | message | A position and orientation with their uncertainty. | geometry_msgs | does not apply | measured |
| geometry_msgs/msg/Twist | message | A velocity: ahead, sideways, up, and turning about three axes. | geometry_msgs | [api/walking.md](walking.md) | measured |
| nav2_msgs/action/FollowWaypoints | action | Walks to several places one after another. | nav2_msgs | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | part maker's document |
| nav2_msgs/action/NavigateToPose | action | Walks to one place on the map. | nav2_msgs | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | part maker's document |
| nav_msgs/msg/OccupancyGrid | message | A map of square cells: free, taken or not known. | nav_msgs | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | measured |
| nav_msgs/msg/Odometry | message | A position and velocity, estimated from movement. | nav_msgs | does not apply | measured |
| nav_msgs/msg/Path | message | A path as a list of positions. | nav_msgs | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | measured |
| rcl_interfaces/msg/Log | message | A log line. | rcl_interfaces | does not apply | measured |
| rcl_interfaces/msg/ParameterEvent | message | A change of parameters. | rcl_interfaces | does not apply | measured |
| robot_localization/srv/SetPose | service | Hands a pose to the position filter. | robot_localization | does not apply | measured |
| robot_localization/srv/ToggleFilterProcessing | service | Switches the position filter on or off. | robot_localization | does not apply | measured |
| rosapi_msgs/srv/DeleteParam | service | Deletes a parameter of a node, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/GetActionServers | service | Lists the action servers, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/GetParam | service | Reads a parameter of a node, named node:parameter, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/GetParamNames | service | Lists the parameters of all nodes, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/GetROSVersion | service | Tells the ROS version, 2, and the name of the release, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/GetTime | service | Tells the present ROS time, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/HasParam | service | Tells whether a node has a given parameter, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Interfaces | service | Lists all message, service and action types that are installed, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/MessageDetails | service | Lists the fields of a given message type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/NodeDetails | service | Lists what a given node publishes, listens to and serves, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Nodes | service | Lists all nodes, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Publishers | service | Lists the nodes that publish on a given topic, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServiceNode | service | Tells the node that offers a given service, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServiceProviders | service | Lists the nodes that offer services of a given type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServiceRequestDetails | service | Lists the request fields of a given service type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServiceResponseDetails | service | Lists the reply fields of a given service type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServiceType | service | Tells the type of a given service, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Services | service | Lists all services, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/ServicesForType | service | Lists the services of a given type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/SetParam | service | Sets a parameter of a node, named node:parameter, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Subscribers | service | Lists the nodes that listen on a given topic, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/TopicType | service | Tells the type of a given topic, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/Topics | service | Lists all topics with their types, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/TopicsAndRawTypes | service | Lists all topics with their types and the full text of each type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosapi_msgs/srv/TopicsForType | service | Lists the topics of a given type, for clients of the bridge. | rosapi_msgs | does not apply | measured |
| rosbridge_msgs/msg/ConnectedClients | message | The clients connected to the bridge for web clients. | rosbridge_msgs | does not apply | measured |
| sensor_msgs/msg/CameraInfo | message | The lens values of a camera. | sensor_msgs | does not apply | measured |
| sensor_msgs/msg/Image | message | A picture. | sensor_msgs | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| sensor_msgs/msg/Imu | message | Orientation, turning rate and acceleration. | sensor_msgs | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| sensor_msgs/msg/JointState | message | Names, positions, speeds and efforts of joints. | sensor_msgs | [api/servo-control.md](servo-control.md) | measured |
| sensor_msgs/msg/Joy | message | The sticks and buttons of a gamepad. | sensor_msgs | [api/using-display-and-controls.md](using-display-and-controls.md) | measured |
| sensor_msgs/msg/LaserScan | message | The distances of one turn of a lidar. | sensor_msgs | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| sensor_msgs/msg/PointCloud2 | message | Points in space. | sensor_msgs | [api/sensor-interfaces.md](sensor-interfaces.md) | measured |
| slam_toolbox/srv/SaveMap | service | Saves the map that is being made; the request holds a name, the reply a result number. | slam_toolbox | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | part maker's document |
| std_msgs/msg/Bool | message | True or false. | std_msgs | does not apply | measured |
| std_msgs/msg/Int32 | message | A whole number. | std_msgs | does not apply | measured |
| std_msgs/msg/String | message | A text. | std_msgs | does not apply | measured |
| std_msgs/msg/UInt16 | message | A whole number from 0 to 65535. | std_msgs | does not apply | measured |
| std_srvs/srv/Empty | service | A request and a reply without content. | std_srvs | does not apply | measured |
| std_srvs/srv/SetBool | service | A request with true or false; the reply says success or not, with a text. | std_srvs | does not apply | measured |
| std_srvs/srv/Trigger | service | A request without a value; the reply says success or not, with a text. | std_srvs | does not apply | measured |
| tf2_msgs/msg/TFMessage | message | Coordinate frames and how they lie to each other. | tf2_msgs | does not apply | measured |
<!-- END GENERATED -->

</details>

### Types that nothing uses

The maker also defines 19 types that you can leave alone. No topic, service or action that is there after a normal start has one of them, and none of the
maker's Python programs uses them:

- in `kinematics_msgs`: FeetPositions, LegJoints, LegsJoints, SetHead, State, RunActionSet, PoseTransform, SetFloat64,
  SetFloat64List, SetInt64, SetPose2 and SimpleMoving;
- in `interfaces`: Point2D, GetPose, SetColorRGBA and SetPose;
- in `large_models_msgs`: AgentResult, Transport and SetTransportObject.

For a stored motion the programs use the `RunActionSet` of `interfaces`, not the one of `kinematics_msgs`. What each of these types was
made to carry is in the table of [the maker's types](#types-of-the-maker).

How this is known: Hiwonder's code.

**Next:** [ROS 2 nodes](ros2-nodes.md), for the programs that send and read these types, or
[interface definitions](../rebuild/interface-definitions.md), to build the types on another computer.

## Open questions

No unit or range is missing from the tables, but most come from reading code. So do not rely on a sign or a limit
before you have seen it work with the robot resting on a support. Whether a later software version changes the types is not known either.

<!-- BEGIN GENERATED unknowns files=data/api/message-types.yaml,data/api/message-fields.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Units and allowed values of the fields:** test on the robot, on a stand with the feet clear, the signs that the code does not settle, with small values. Find the ends of a range by reading the code or with a stand-in and not on the robot, because a value out of range can end the program that drives the servos.
- TODO(robot-on): **Using the types in your own program:** build the maker's message packages on another computer by the steps on the page about interface definitions, and note with which ROS 2 releases it works.
- TODO(saved-files): **Using the types in your own program:** describe how a program without ROS 2 writes the maker's types when it goes through [network services](network-services.md).
- TODO(ask-maker): whether the types change between software versions, and whether a list of changes exists.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>17 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>178 places cited</summary>

  - src/driver/kinematics_msgs/msg/Euler.msg
  - src/driver/kinematics_msgs/msg/LegPosition.msg
  - src/driver/kinematics_msgs/msg/Pose.msg
  - src/driver/kinematics_msgs/msg/TransformEuler.msg
  - src/driver/kinematics_msgs/msg/Traveling.msg
  - src/driver/kinematics_msgs/srv/SetPose1.srv
  - src/driver/servo_controller_msgs/msg/ServoPosition.msg
  - src/driver/servo_controller_msgs/msg/ServoState.msg
  - src/driver/servo_controller_msgs/msg/ServoStateList.msg
  - src/driver/servo_controller_msgs/msg/ServosPosition.msg
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/driver/ros_robot_controller_msgs/msg/ButtonState.msg
  - src/driver/ros_robot_controller_msgs/msg/BuzzerState.msg
  - src/driver/ros_robot_controller_msgs/msg/GetBusServoCmd.msg
  - src/driver/ros_robot_controller_msgs/msg/GetPWMServoCmd.msg
  - src/driver/ros_robot_controller_msgs/msg/LedState.msg
  - src/driver/ros_robot_controller_msgs/msg/MotorState.msg
  - src/driver/ros_robot_controller_msgs/msg/MotorsState.msg
  - src/driver/ros_robot_controller_msgs/msg/OLEDState.msg
  - src/driver/ros_robot_controller_msgs/msg/PWMServoState.msg
  - src/driver/ros_robot_controller_msgs/msg/Sbus.msg
  - src/driver/ros_robot_controller_msgs/msg/ServoPosition.msg
  - src/driver/ros_robot_controller_msgs/msg/ServosPosition.msg
  - src/driver/ros_robot_controller_msgs/msg/SetBusServoState.msg
  - src/driver/ros_robot_controller_msgs/msg/SetPWMServoState.msg
  - src/driver/ros_robot_controller_msgs/srv/GetBusServoState.srv
  - src/driver/ros_robot_controller_msgs/srv/GetPWMServoState.srv
  - src/driver/arm_kinematics_msgs/msg/JointRange.msg
  - src/driver/arm_kinematics_msgs/msg/JointsRange.msg
  - src/driver/arm_kinematics_msgs/msg/Link.msg
  - src/driver/arm_kinematics_msgs/srv/GetJointRange.srv
  - src/driver/arm_kinematics_msgs/srv/GetLink.srv
  - src/driver/arm_kinematics_msgs/srv/GetRobotPose.srv
  - src/driver/arm_kinematics_msgs/srv/SetJointRange.srv
  - src/driver/arm_kinematics_msgs/srv/SetJointValue.srv
  - src/driver/arm_kinematics_msgs/srv/SetLink.srv
  - src/driver/arm_kinematics_msgs/srv/SetRobotPose.srv
  - src/interfaces/msg/ApriltagInfo.msg
  - src/interfaces/msg/ApriltagsInfo.msg
  - src/interfaces/msg/ColorDetect.msg
  - src/interfaces/msg/ColorInfo.msg
  - src/interfaces/msg/ColorsInfo.msg
  - src/interfaces/msg/LineROI.msg
  - src/interfaces/msg/ObjectInfo.msg
  - src/interfaces/msg/ObjectsInfo.msg
  - src/interfaces/msg/PixelPosition.msg
  - src/interfaces/msg/Points.msg
  - src/interfaces/msg/Pose2D.msg
  - src/interfaces/msg/ROI.msg
  - src/interfaces/srv/SetBox.srv
  - src/interfaces/srv/SetCircleROI.srv
  - src/interfaces/srv/SetColorDetectParam.srv
  - src/interfaces/srv/SetFloat64.srv
  - src/interfaces/srv/SetFloat64List.srv
  - src/interfaces/srv/SetInt64.srv
  - src/interfaces/srv/SetLineROI.srv
  - src/interfaces/srv/SetPoint.srv
  - src/interfaces/srv/SetPose2D.srv
  - src/interfaces/srv/SetString.srv
  - src/interfaces/srv/SetStringList.srv
  - src/large_models/large_models_msgs/msg/Tools.msg
  - src/large_models/large_models_msgs/srv/SetBox.srv
  - src/large_models/large_models_msgs/srv/SetContent.srv
  - src/large_models/large_models_msgs/srv/SetInt32.srv
  - src/large_models/large_models_msgs/srv/SetModel.srv
  - src/large_models/large_models_msgs/srv/SetString.srv
  - src/large_models/large_models_msgs/srv/SetTools.srv
  - src/xf_mic_asr_offline_msgs/srv/GetOfflineResult.srv
  - src/xf_mic_asr_offline_msgs/srv/SetString.srv
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/move_controller.py, function set_pose_euler_callback
  - src/driver/controller/controller/pose_transformer.py, function PoseTransformer (absolutely)
  - src/driver/controller/controller/step_controller.py, org_transform
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE_TRANSFORM
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_bus_servo_position, set_bus_servo_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_position, bus_servo_set_offset and bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions set_buzzer and set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions set_buzzer_state and main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/step_controller.py, function set_step_mode
  - src/driver/kinematics/kinematics/kinematics.so, step table at 0x48E4C
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base and loop
  - src/example/example/body_control/include/square_walk.py, function move
  - src/driver/controller/controller/move.py, function MovingGenerator
  - src/driver/kinematics/kinematics/kinematics.so, function set_step_mode at 0xA7B4
  - src/driver/controller/controller/move.py, class MovingParams
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/controller/controller/move_controller.py, function cmd_vel_callback
  - src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback
  - src/driver/controller/controller/step_controller.py, function transform_pose_euler
  - src/driver/kinematics/kinematics/kinematics.so, function transform_pose at 0xA3C4
  - src/driver/controller/controller/step_controller.py, function transform_absolutely
  - src/driver/controller/controller/build_in_pose.py
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/move_controller.py, function set_leg_absolute_callback
  - src/driver/controller/controller/build_in_pose.py, DEFAULT_POSE
  - src/driver/kinematics/kinematics/kinematics.so, texts Invalid leg index and Unreachable position
  - src/driver/controller/controller/move_controller.py, function set_leg_relatively_callback
  - src/driver/controller/controller/move_controller.py, function run_actionset_callback
  - src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action
  - src/driver/controller/controller/step_controller.py, function cmd_param_callback
  - src/driver/controller/controller/move_controller.py, function set_pose1_callback
  - src/driver/servo_controller/servo_controller/controller_manager.py, function servo_controller_callback
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, class JointPositionController
  - src/driver/servo_controller/config/servo_controller.yaml
  - src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, function pulse_to_rad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_set_id and bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_offset
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_temp_limit
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function get_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_id
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_position
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_motor_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_motor_speed
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback
  - src/driver/arm_kinematics/arm_kinematics/kinematics_control.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/transform.py, base_link
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_position_ik
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_value_target_srv
  - src/driver/arm_kinematics/arm_kinematics/transform.py, function pulse2angle
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so, function get_fk
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_current_pose_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/transform.py, joint1 to joint5
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_joint_range_srv
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function get_link_srv
  - src/driver/arm_kinematics/arm_kinematics/transform.py, base_link to tool_link
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_link_srv
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_button
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function packet_report_key
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_buzzer_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_buzzer
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_led_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_oled_state
  - src/example/example/body_control/include/oled.py
  - src/driver/controller/controller/oled_show.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_oled_text
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_gamepad
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_sbus_data
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function enable_reception
  - src/peripherals/launch/include/ld19.launch.py
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_imu_data
  - src/app/app/common.py, class ColorPicker
  - src/driver/sdk/sdk/common.py, range_rgb
  - src/driver/kinematics_msgs/msg/FeetPositions.msg
  - src/driver/kinematics_msgs/msg/LegJoints.msg
  - src/driver/kinematics_msgs/msg/LegsJoints.msg
  - src/driver/kinematics_msgs/msg/RunActionSet.msg
  - src/driver/kinematics_msgs/msg/SetHead.msg
  - src/driver/kinematics_msgs/msg/State.msg
  - src/driver/kinematics_msgs/srv/PoseTransform.srv
  - src/driver/kinematics_msgs/srv/SetFloat64.srv
  - src/driver/kinematics_msgs/srv/SetFloat64List.srv
  - src/driver/kinematics_msgs/srv/SetInt64.srv
  - src/driver/kinematics_msgs/srv/SetPose2.srv
  - src/driver/kinematics_msgs/srv/SimpleMoving.srv
  - src/interfaces/msg/CmdParam.msg
  - src/interfaces/msg/Point2D.msg
  - src/interfaces/msg/RunActionSet.msg
  - src/interfaces/srv/GetPose.srv
  - src/interfaces/srv/SetColorRGBA.srv
  - src/interfaces/srv/SetPose.srv
  - src/large_models/large_models_msgs/msg/AgentResult.msg
  - src/large_models/large_models_msgs/msg/Transport.msg
  - src/large_models/large_models_msgs/srv/SetTransportObject.srv

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 1, buttons K1 and K2
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - section 2.16.2
  - section 2.16.1
  - page 58
  - section 2.11.3
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))

  <details>
  <summary>21 places cited</summary>

  - address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
  - address 0x08013D34
  - address 0x08013F08
  - address 0x08013EBC
  - address 0x0801175A, commands 0x0B and 0x0C
  - address 0x080118F2
  - address 0x08011904
  - address 0x080113C0
  - address 0x0800F418
  - address 0x0800F38C
  - address 0x0800F6C0
  - address 0x0800F7E4
  - address 0x080086F0
  - address 0x0801146C
  - address 0x0800FBA4
  - address 0x080106A0
  - address 0x080114B0
  - address 0x0800EFE8
  - address 0x0800F16E
  - address 0x0800E8D0
  - address 0x0800E684

  </details>

- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program))
  - resources/app.asar, rospider.ts
  - resources/app.asar, rospider.ts and the ranges of the sliders
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
  - section 4, command 31
  - page 9
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol))
  - pages 14, 15 (sister board: 0x0B unload, 0x0C load)
  - pages 14 and 15
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
  - file src/demo.cpp, function ToLaserscanMessagePublish
  - file ldlidar_driver/src/filter/tofbf.cpp, function NearFilter
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
  - file src/ros2_device.cc, function depth_frame_publish
  - file src/ros2_device.cc, function PointCloudFrameToColorRos
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide)): page 35
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source))
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers
- [rosbridge protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md) ([details](../overview/references.md#robotwebtools-rosbridge-protocol))
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source)): srvs/SaveMap.srv
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))
  - nav2_msgs/action/NavigateToPose.action
  - nav2_msgs/action/FollowWaypoints.action

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
