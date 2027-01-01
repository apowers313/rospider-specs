<!--
title: ROS 2 nodes
description: "Every ROS 2 node on the robot -- what it does, which package it comes from, what starts it, which devices it holds, and what stops working when it ends."
part: api
status: draft
order: 19
group: ROS 2 reference
-->
# ROS 2 nodes

A node is a program of the robot, or a part of one, that has a name in ROS 2, the system through which programs exchange messages.
After a normal start 44 nodes read the sensors, work out every step and pass servo positions to the control board. Your own program
reads and commands the robot through them. A walk passes three programs: the walking program (`/controller`), the servo program
(`/controller_manager`) and the board driver (`/ros_robot_controller`). What the nodes send each other is on [topics](ros2-topics.md)
and [services and actions](ros2-services.md). Remember that nothing starts a node again when it ends, and that without the board driver
no servo can be commanded.

This page rests on the list of nodes that the examined robot printed, on the maker's code, and on the published code of the ready-made
programs. No node was ended to see what fails, so every statement about what stops with a node is inferred. Read first:
[ROS 2 basics on this robot](ros2-basics.md).

## How the nodes work together

The drawing follows one push of the gamepad's stick down to the servos. The large boxes are programs and the small ones nodes: see how
one program can hold several.

```mermaid
flowchart TB
  pad(["Gamepad, through<br/>the control board"]) --> drv1["Board driver<br/>/ros_robot_controller"]
  drv1 -- "stick positions" --> gamepad
  subgraph gamepad ["Program joystick_control"]
    direction LR
    joy["/joystick_control"] --> cc["Helper<br/>/controller_client"]
  end
  gamepad -- "a velocity" --> walking
  subgraph walking ["Program move_controller"]
    direction LR
    ctl["/controller"] --> step["/step_controller"] --> jc["/joint_control"]
  end
  walking -- "positions of the leg servos" --> servo
  subgraph servo ["Program servo_controller"]
    direction LR
    cm["/controller_manager"] --> sm["/servo_manager"]
  end
  servo -- "limited positions" --> drv2["The same board driver<br/>/ros_robot_controller"]
  drv2 --> servos(["Control board,<br/>then the servos"])
```

You push the left stick ahead. The gamepad's receiver is plugged into the control board, so the push enters ROS 2 through the board
driver, which publishes the positions of the sticks on the topic (a named channel) `/ros_robot_controller/joy`. The gamepad program,
`/joystick_control`, listens there and decides on a walking command. It does not send the command itself. Its helper node
`/controller_client` does that, on `/controller/cmd_vel`.

The walking program, `/controller`, receives the command. Two more nodes live in the same program: `/step_controller` calculates each
step, and `/joint_control` converts the leg angles to servo counts, the unit in which a servo is told its position. The result goes out
on `/servo_controller` to the servo program. There `/controller_manager` takes it, limits it and hands it to `/servo_manager`, which limits
it again and passes it to the board driver. So the push leaves ROS 2 where it came in, at the control board, and the legs move. When you
let the stick go, one last command with speed 0 takes the same way. That is not a stop: the robot steps on the spot until you press
START (not tried on the robot).

The other nodes stand around this path. The phone app's modes send their commands to the walking program, to the servo program, or to both.
The nodes of the lidar, the camera and the motion sensor pass readings on and command nothing. The bridge for web clients
(`/rosbridge_websocket`) and the camera page (`/web_video_server`) serve programs without ROS 2.

This has three consequences:

- **A node is not always a program of its own.** The 44 nodes live in
  [26 processes](../rebuild/ros-setup-processes.md#how-a-program-serves-its-nodes), and when a process ends, all its nodes end.
- **Helpers bring the same name several times.** Every program that uses such a helper has its own copy, so
  [some names do not single out a node](#nodes-that-share-a-name).
- **All servo commands meet in the board driver.** It is the node [to be careful with](#when-a-node-ends).

How this is known: the nodes, topics and connections are measured
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json), 2026-12-29). What each node does with a message is Hiwonder's
code; no stick was pushed to follow it.

## Nodes that run after a normal start

To see which nodes run on your robot, type this on [the robot's computer](../software/network.md#connect-to-the-robot). It only reads, and it was run on the examined robot:

```sh
docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; ros2 node list'
```

Expect about forty names and a warning that some nodes share a name, which is normal here. Compare the list with the tables below, one
for each job. If a node is missing, the column "If it stops" tells what you will notice. The tables go up the path of the drawing: first the
servos, because everything that moves the robot ends there, then walking, then the programs that give the commands. Sensors and the way out to
other programs follow.

All of these nodes run in the [container](../software/container.md), the closed-off second Linux system on the computer. Launch file, source
file and origin of each are in the [reference](#programs-that-run-after-a-normal-start).

### Servos and arm

The path to the servos ends with the first three of these nodes, so every other part that moves something depends on them. The fourth
tells other programs which joint angles were commanded. How to command single servos is on [servo control](servo-control.md).

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,if_it_stops where=starts_at_boot:yes,page:api/servo-control.md notes=no -->
| Node | Purpose | If it stops |
|---|---|---|
| /ros_robot_controller | Talks to the control board: passes servo, buzzer, light and display commands on, and publishes what the board reports (battery, motion sensor, buttons, gamepad). | No servo can be commanded any more, and battery, motion sensor, button and gamepad messages end. The servos keep their last position and their holding force. (inferred) |
| /controller_manager | Receives joint and servo positions, converts angles to servo counts, limits them and hands them to /servo_manager; publishes the commanded positions as joint states and offers the three trajectory actions. | Walking, stored motions and every command on /servo_controller stop having an effect, and the joint states end. The servos keep their last position and their holding force. (inferred) |
| /servo_manager | Limits each position to 0 to 1000 and each move time to 0.02 to 30 s, remembers what was sent, and passes it to /ros_robot_controller. | The same as for /controller_manager, with which it shares a process. (inferred) |
| /joint_state_publisher | Repeats the commanded joint positions of /controller_manager on /joint_states, with further joints of the robot model added. | The frames of legs and arm on /tf stop moving. (inferred) |
<!-- END GENERATED -->

A fifth node, `/arm_kinematics`, works beside them. It calculates arm servo positions from a gripper position, and the other way round, but
moves nothing itself. If it ends, the gamepad control and the applications that wait for its answer hang (inferred). Its services are on
[manipulator](manipulator.md).

### Walking and stance

One step up the path, these nodes turn "walk ahead" into positions for the servo program. How to use them is on [walking](walking.md).

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,if_it_stops where=starts_at_boot:yes,page:api/walking.md notes=no -->
| Node | Purpose | If it stops |
|---|---|---|
| /controller | Turns walking, velocity, body pose, single leg and stored motion commands into positions of the 18 leg servos. | The robot no longer reacts to walking or body commands. A walk under way ends where it is, possibly in the middle of a step. The servos keep their last position and their holding force. (inferred) |
| /step_controller | Worker inside other programs that calculates each step and body pose and sends the leg servo positions; the one inside /controller does the walking. | It ends with the program that holds it. (inferred) |
| /joint_control | Helper of each /step_controller that converts leg angles to servo counts and publishes them. | It ends with the program that holds it. (inferred) |
| /controller_client | Helper inside the maker's applications that sends commands to /controller. | It ends with the program that holds it. (inferred) |
| /init_pose | Moves the robot into its start pose with the stored motion named init, once, then only answers that it is ready. | Nothing, once the start pose has been taken. (inferred) |
<!-- END GENERATED -->

`/step_controller` runs four times: in the walking program, in the dances, in the ball mode and in the balancing mode. Each copy keeps its own idea of the
stance, so one does not know what another has commanded. Leave a mode before you command a walk yourself; [control layers](control-layers.md#when-two-sources-command-at-once)
tells what happens otherwise.

### Phone app modes, dances and gamepad

These programs of the maker stand at the start of the path and use the nodes above. All of them run from power-on and wait: the modes and dances for a request,
the gamepad program for a touch of the pad. How to start and leave a mode is on [maker applications](maker-applications.md#start-and-leave-a-mode).

<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,if_it_stops where=starts_at_boot:yes,page:api/maker-applications.md notes=no -->
| Node | Purpose | If it stops |
|---|---|---|
| /perform_actions | Runs the three dances (dance_1, dance_2, dance_3) on request. | The dances cannot be started; one under way stops where it is. (inferred) |
| /lidar_app | Phone app modes that use the lidar: avoid obstacles, follow the nearest thing, or turn toward it (guard). | Only this mode. If the robot was walking on a velocity from it, it walks on. (inferred) |
| /line_following | Phone app mode in which the robot walks along a line of a chosen color seen by the camera. | Only this mode. If the robot was walking on a velocity from it, it walks on. (inferred) |
| /hand_gesture | Phone app mode in which hand signs start stored motions and a hand movement makes the robot walk that way. | Only this mode. If the robot was walking on a velocity from it, it walks on. (inferred) |
| /hand_trajectory | Recognizes hand signs and follows a hand in the camera pictures, for /hand_gesture. | Only this mode and /hand_gesture, which uses it. (inferred) |
| /intelligent_kick | Phone app mode in which the robot looks for a ball of a chosen color, walks to it and kicks it. | Only this mode. If the robot was walking on a velocity from it, it walks on. (inferred) |
| /self_balancing | Phone app mode that tilts the body against the tilt measured by the motion sensor. | Only this mode. (inferred) |
| /joystick_control | Turns the sticks and buttons of the gamepad into walking, body pose and arm commands. | The gamepad has no effect. A robot that was walking on it walks on. (inferred) |
<!-- END GENERATED -->

The words "it walks on" are the ones to keep in mind. The walk happens in the walking program, so it does not end with the program that asked for
it. Send the [stop](walking.md#stop-the-robot) before you end one of these programs. The dances differ: they hold their own copy of
`/step_controller`, so a dance stops where it is when its program ends (inferred).

### Sensors and position

Beside the path to the servos stand the nodes that turn readings into topics. None of them moves the robot. The table begins with the lidar and the camera, goes on
with the motion sensor, and ends with the nodes that publish coordinate frames (where each body part is and how it is turned). The topics are on [sensor interfaces](sensor-interfaces.md).

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,if_it_stops where=starts_at_boot:yes,page:api/sensor-interfaces.md notes=no -->
| Node | Purpose | If it stops |
|---|---|---|
| /LD19 | Driver of the lidar; publishes every scan on /scan_raw. | Scans end; the lidar modes and mapping get no data. (inferred) |
| /scan_to_scan_filter_chain | Copies /scan_raw to /scan with readings nearer than 0.2 m or farther than 15 m replaced by minus or plus infinity. | /scan ends; /scan_raw goes on. (inferred) |
| /aurora/aurora | Driver of the depth camera; publishes its color and depth pictures, points and lens values. | All camera topics end; the camera modes stand still or keep their last command. (inferred) |
| /imu_calib | Applies the stored correction of the maker's file imu_calib.yaml to the motion sensor's readings. | /imu_corrected, /imu and /odom end. (inferred) |
| /imu_filter | Works out an orientation from the turning rates and accelerations and publishes it with them on /imu. | /imu and /odom end. (inferred) |
| /ekf_filter_node | Position filter; publishes /odom and the frame odom on /tf, on this robot from the motion sensor alone. | /odom and the frame odom end. (inferred) |
| /robot_state_publisher | Publishes the robot model, and from it and the joint positions the coordinate frames of all body parts. | The frames of the body parts end. (inferred) |
| /static_transform_publisher_&lt;random> | Publishes the fixed frame depth_camera_link or rgb_camera_link of the camera, relative to depth_cam_link. | Programs started later do not learn the fixed frame. (inferred) |
<!-- END GENERATED -->

If a sensor's topics are missing right after the start, look whether its driver is still in the list. Both drivers end by themselves when their device does not
answer: `/LD19` after 3 seconds without valid data, `/aurora/aurora` after about 30 seconds without a camera. Keep the robot still during the start, because
`/imu_calib` takes its first 100 readings as the resting value of the motion sensor.

The list also shows `/transform_listener_impl_<random>`, a helper that a program creates to follow the coordinate frames. Here it most likely belongs to the
position filter, `/ekf_filter_node` (inferred).

### Bridge for web clients and camera page

The last group carries topics and pictures out to programs without ROS 2, such as a web page. How to connect is on [network services](network-services.md).

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,if_it_stops where=starts_at_boot:yes,page:api/network-services.md notes=no -->
| Node | Purpose | If it stops |
|---|---|---|
| /rosbridge_websocket | Bridge that lets web pages and programs without ROS 2 use topics and services. | Clients of the bridge lose their connection. A robot that walks on a velocity from such a client walks on. (inferred) |
| /rosapi | Answers questions of bridge clients about the running system, such as which topics exist. | Clients of the bridge can no longer ask which topics and services exist. (inferred) |
| /rosapi_params | Helper of /rosapi for reading and setting parameters; it offers nothing itself. | It ends with /rosapi, whose process it shares. (inferred) |
| /web_video_server | Shows the picture topics in a web browser. | The pictures in the browser end. (inferred) |
| /_web_video_server | Second node of the program web_video_server, which holds the program's settings; the plain list of nodes hides it because of its leading underscore. | It ends with /web_video_server, whose process it shares. (part maker's document) |
<!-- END GENERATED -->

`ros2 node list` leaves out `/_web_video_server`, because its name begins with an underscore. That is why the list shows 43 nodes, not 44.

### Two nodes that end by themselves

If `/oled_show` and `/startup` are not in your list, nothing is wrong. Each does one job during the start and then ends. `/oled_show` waits for
the servo program and writes two lines on the [display](using-display-and-controls.md). `/startup` waits 100 seconds, beeps once and
writes two lines there. Before it waits, it looks for the maker's voice device, and that can make the robot walk:

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

How this is known, for all six groups: that a node runs is measured
([ros-nodes.txt](../evidence/2026-12-29-computer-and-container/ros-nodes.txt), 2026-12-29); both nodes of the last group had ended by then. What the maker's
nodes do is Hiwonder's code. The ready-made nodes were seen at work; when the two drivers end is from their published source code.

## Which nodes can move the robot

After a normal start your program is not alone: 18 of the names above can make a joint move or let one go limp. They are

- all nodes of "Walking and stance", and of "Servos and arm" all in the table except `/joint_state_publisher`;
- all eight nodes of "Phone app modes, dances and gamepad";
- `/rosbridge_websocket`, when a program that uses the bridge, such as the phone app, sends a motion command;
- `/startup`, through the voice control that it starts if a voice device is plugged in (inferred).

The sensor nodes, `/arm_kinematics` and the camera page cannot. How to find out who is sending, and how to be the only one, is on
[control layers](control-layers.md#taking-control-and-giving-it-back).

How this is known: Hiwonder's code; for the bridge, measured.

## When a node ends

Read this before you stop or replace a node, because nothing brings it back: none of the maker's launch files, the files that start sets of nodes,
asks for a new start. What to do depends on the node.

The board driver, `/ros_robot_controller`, is the node to be careful with. It alone holds the port of the control board (`/dev/rrc`), and an error in one of its services
ends it:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

The servos then keep their last command, because by [Hiwonder's firmware file](../overview/references.md#maker-control-board-firmware) the board watches no time
limit (inferred, since the examined board probably runs another version). So a standing robot should go on standing, but it obeys nobody. What the
driver does step by step is on [board driver program](../rebuild/board-driver-program.md).

Do not start the board driver, the servo program or the walking program alone. [Stop and start all of the robot's programs](../software/operations.md#start-the-robots-programs-again) instead.
Rest the body and the arm on a support first, not in your hands, because legs and arm move to the start pose. If you switch the robot off and on instead, you need
the support for a second reason:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](servo-control.md#holding-force))
<!-- END GENERATED -->

Any other program can often be [restarted alone](../software/operations.md#restart-one-program) with its launch file, which the
[reference](#programs-that-run-after-a-normal-start) names. Read on [launch files](ros2-launch-files.md) what else that file starts before you use it, because some start
the servo programs a second time or move the joints.

Make sure that the old copy has ended, because two programs cannot share most devices. Besides the board driver, two nodes hold one: `/LD19` holds
`/dev/lidar`, and `/aurora/aurora` holds the camera over USB. How much processor time and memory the programs take is on [operations](../software/operations.md).

How this is known: Hiwonder's code (the launch files and the board driver); for the bridge, its published launch file.

## Nodes that share a name

A command that takes the name of a node, such as `ros2 param` or `ros2 node info`, cannot tell nodes with the same name apart. After a normal start this concerns three names:

- `/controller_client`, six times: once in each program that sends walking commands through this helper;
- `/step_controller`, four times: in the programs `move_controller`, `perform_actions`, `intelligent_kick` and `self_balancing`;
- `/joint_control`, four times: beside each `/step_controller`.

Asking a helper for its [parameters](ros2-parameters.md), the settings that a node keeps while it runs, mostly leads nowhere. `/controller_client` and `/joint_control` gave no
answer on the examined robot, because the [programs around them](../rebuild/ros-setup-processes.md#how-a-program-serves-its-nodes) do not handle requests to them.
`/servo_manager` is silent for the same reason, although only one node has that name. Ask the main node of the program instead, for example `/controller_manager`.

The names of the two `/static_transform_publisher_<random>` are new at every start, so do not write one into a program.

Among the nodes that you start by hand, seven names belong to two or three programs, for example `/automatic_pick` to three. The example `/hand_gesture` has the same name as the phone app mode
that already runs.

How this is known: measured ([ros-nodes.txt](../evidence/2026-12-29-computer-and-container/ros-nodes.txt), 2026-12-29), also that the three helpers give no answer. Why they
give none, and the names of the nodes started by hand, are from Hiwonder's code.

## Nodes that you start by hand

The maker's examples, voice programs and navigation bring 83 more nodes, which run only when somebody starts them, nearly always with a launch file. Of these, 51 can move the robot, and many do so without being asked:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

Find the family of your task here and read its page before you start anything. A launch file often starts more than the node it is named after, so the node's own row does not tell
all that will move; [launch files](ros2-launch-files.md) does.

| Family | What the nodes do | Nodes, and how many can move the robot | Read on |
|---|---|---|---|
| Examples and lessons | walk patterns, follow colors, faces and tags, pick things up | 40, of which 32 | [examples](maker-applications.md#examples) |
| Voice and language models | listen, speak, and act on a spoken order | 20, of which 13 | [voice and AI programs](maker-applications.md#voice-and-ai-programs) |
| Mapping and navigation | make a map, find the robot on it, walk to a goal | 19, of which 4 | [mapping and navigation](../rebuild/mapping-and-navigation-setup.md) |
| Others | walk from the keyboard, follow a colored object, show the orientation, add up velocities | 4, of which 2 | [maker applications](maker-applications.md) |

The complete list names the launch file of each node in the column "Started by". Search it for the name of a node or a package.

<details>
<summary>All 83 nodes started by hand: purpose, package, launch file, and whether they can move the robot</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,purpose,package,started_by,moves_robot,page where=starts_at_boot:no sort=package -->
| Node | Purpose | Package | Started by | Can move the robot | Page |
|---|---|---|---|---|---|
| /object_tracking | Walks after an object of a chosen color. | app | app/object_tracking_node.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /odom_publisher | Adds up the commanded velocities to a position and publishes it on odom_raw. | controller | controller/odom_publisher.launch.py | no | [api/ros2-nodes.md](ros2-nodes.md) |
| /body_circle | Moves the body in a circle over standing feet. | example | example/body_circle.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /body_ik | Sends the foot of leg 2 in and out three times, then ends. | example | example/body_ik.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /body_wave | Tilts the body round in a wave. | example | example/body_wave.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /broken_line_walk | Walks a zigzag line without end, until the program is stopped with Ctrl-C. | example | example/broken_line_walk.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /diagonally | Walks in a direction given as a parameter, 45 degrees unless changed. | example | example/diagonally.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /forward_and_rorate | Walks ahead, then turns, then stops. | example | example/forward_and_rorate.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /height_adjustment | Walks while raising and lowering the body. | example | example/height_adjustment.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /left_and_right | Walks sideways to the left, then to the right. | example | example/left_and_right.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /oled | Writes two lines of text on the display. | example | example/oled.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /posture_adjustment | Tilts and shifts the body over standing feet. | example | example/posture_adjustment.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /ripple_gait | Walks ahead with the ripple gait, then stops. | example | example/ripple_gait.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /speed_control | Walks ahead with the step length and step time given as parameters. | example | example/speed_control.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /square_walk | Walks along a square without turning. | example | example/square_walk.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /tripod_gait | Walks ahead with the tripod gait, then stops. | example | example/tripod_gait.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /color_track | Moves the arm so that an object of a chosen color stays in the middle of the picture. | example | example/color_track_node.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /garbage_classification | Recognizes waste items with a trained model, picks each up and puts it at the place for its kind. | example | example/garbage_classification.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /automatic_pick | Walks to a red block, picks it up and puts it down on a blue patch; a tag number chooses the place. | example | example/intelligent_pick.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /automatic_pick | Finds an object, walks to it, picks it up and puts it down again. | example | example/automatic_pick.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /navigation_transport | Sends the robot to a place on the map and has the object picked up or placed there. | example | example/intelligent_transport.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /navigation_transport | Sends the robot to a place on the map and has the object picked up or placed there. | example | example/navigation_transport.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /face_tracking | Moves the arm so that a face stays in the middle of the picture. | example | example/face_track.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /finger_trajectory | Draws the path of a fingertip in the camera picture. | example | example/finger_trajectory.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /hand_detect | Marks the joints of hands in the camera picture. | example | example/hand_detect.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /hand_gesture | Runs a stored motion for each recognized hand sign. | example | example/hand_gesture.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /pose_control_node | Moves the front legs after the arms of a person seen by the camera. | example | example/pose_control.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /apriltag_position | Puts the arm in a pose and shows where a printed tag is. | example | example/apriltag_position.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /apriltag_detect | Finds printed tags in the color picture and publishes their number and place. | example | example/apriltag_recognition.launch.py; example/intelligent_transport.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /object_tracking | Walks after a printed tag. | example | example/apriltag_track.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /ar | Draws a model on a printed tag in the camera picture. | example | example/ar.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /color_detect | Finds areas of chosen colors in the color picture and publishes them. | example | example/color_detect_node.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /color_position | Puts the arm in a pose and shows where a colored block is. | example | example/color_position.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /color_recognition | Moves an arm joint back and forth in answer to a recognized color. | example | example/color_recognition_node.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /kcf_track | Turns the robot after an object that the user marks in the picture; it never walks ahead. | example | example/kcf.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /cross_bridge | Walks along a narrow bridge, steering by the depth picture. | example | example/cross_bridge.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /object_classification | Sorts objects by shape and color with the arm. | example | example/object_classification.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /object_classification | Puts the arm in a pose and measures the volume of objects in the depth picture. | example | example/object_volume_measurement.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /prevent_falling | Walks ahead and turns where the depth picture shows that the floor ends. | example | example/prevent_falling.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /track_and_grab | Takes an object of a chosen color out of the air in front of the robot and puts it aside. | example | example/track_and_grab.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /yolo | Recognizes objects in the color picture with a trained model and publishes them. | example | example/yolo_detect.launch.py; example/garbage_classification.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /yolo_detect_demo | Demonstration of object recognition with a trained model. | example | example/yolo_detect_demo.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /agent_process | Sends recognized speech or a picture to a language model and publishes the answer. | large_models | large_models/agent_process.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /tts_node | Speaks the text it receives. | large_models | large_models/tts_node.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /vocal_detect | Listens for the wake word and publishes the recognized speech. | large_models | large_models/vocal_detect.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /automatic_pick | Picks up and places an object that a language model has pointed out. | large_models_examples | large_models_examples/automatic_pick.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /llm_control_move | Lets a language model choose among the robot's abilities: walking, navigation, line following, picking up. | large_models_examples | large_models_examples/llm_agent_progress.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /llm_control_move | Walks as a language model understood a spoken command. | large_models_examples | large_models_examples/llm_control_move.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /llm_color_track | Starts color tracking from a spoken command. | large_models_examples | large_models_examples/llm_color_track.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /llm_line_following | Starts line following from a spoken command. | large_models_examples | large_models_examples/llm_visual_patrol.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /navigation_controller | Sends the robot to a place on the map and says when it has arrived. | large_models_examples | large_models_examples/vllm_navigation.launch.py; large_models_examples/transport_dietitianl.launch.py; large_models_examples/llm_control_progress.launch.py; large_models_examples/navigation_transport.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /vllm_navigation | Walks to places on the map that a language model picked from a spoken command. | large_models_examples | large_models_examples/vllm_navigation.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /vllm_navigation | Fetches and carries objects as a language model understood a spoken command. | large_models_examples | large_models_examples/vllm_navigation_transport.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /automatic_transport | Walks to an object that a language model has pointed out, picks it up and places it. | large_models_examples | large_models_examples/automatic_transport.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /vllm_transport_dietitianl | Has an object fetched and placed as a language model understood a spoken command. | large_models_examples | large_models_examples/vllm_transport_dietitianl.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /vllm_track | Walks after an object that a language model found in the picture. | large_models_examples | large_models_examples/vllm_track.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /vllm_with_camera | Puts the arm in a pose and lets a language model describe what the camera sees. | large_models_examples | large_models_examples/vllm_with_camera.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /amcl | Finds the robot's place on the stored map from the scans and sends the transform from map to odom. | nav2_amcl | navigation/localization.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /behavior_server | Turns on the spot, walks back or waits when the robot is stuck; sends velocities to the walking program. | nav2_behaviors | navigation/navigation_base.launch.py | yes | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /bt_navigator | Takes a goal and runs planner, follower and recovery in the order of a behavior tree until it is reached or given up. | nav2_bt_navigator | navigation/navigation_base.launch.py | yes | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /controller_server | Follows the planned path: sends velocities to the walking program. Holds the local map. | nav2_controller | navigation/navigation_base.launch.py | yes | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /local_costmap/local_costmap | The obstacle map around the robot, 3 by 3 m; it lives inside /controller_server. | nav2_costmap_2d | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /global_costmap/global_costmap | The obstacle map of the whole stored map; it lives inside /planner_server. | nav2_costmap_2d | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /lifecycle_manager_localization | Switches /map_server and then /amcl on, and off again when one of them fails. | nav2_lifecycle_manager | navigation/localization.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /lifecycle_manager_navigation | Switches the other seven navigation programs on in a fixed order, and off again when one of them fails. | nav2_lifecycle_manager | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /map_server | Reads the stored map file and publishes it on /map. | nav2_map_server | navigation/localization.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /planner_server | Plans the path to the goal on the global map, which it holds. | nav2_planner | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /smoother_server | Would smooth paths; the behavior tree in use never asks it. | nav2_smoother | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /velocity_smoother | Would smooth velocities; on this robot nothing sends it any and nothing listens to it. | nav2_velocity_smoother | navigation/navigation_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /waypoint_follower | Sends the robot to several goals one after another. | nav2_waypoint_follower | navigation/navigation_base.launch.py | yes | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /teleop_key_control | Walks the robot from the keyboard: w and s forward and back, a and d turn. | peripherals | peripherals/teleop_key_control.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /tf_broadcaster_imu | Publishes the orientation of /imu as a coordinate frame, for viewing. | peripherals | peripherals/imu_view.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /nav2_container | The one process into which all Nav2 programs are loaded; without them it does nothing. | rclcpp_components | navigation/bringup.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /rf2o_laser_odometry | Works out how the robot moved from one lidar scan to the next and publishes it on /odom_rf2o, for the position filter. | rf2o_laser_odometry | controller/rf2o_laser_odometry.launch.py | no | [api/sensor-interfaces.md](sensor-interfaces.md) |
| /rtabmap | Makes the 3-D map, or finds the robot's place in a stored one, and sends the transform from map to odom. | rtabmap_slam | slam/rtabmap.launch.py; navigation/rtabmap.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /rgbd_sync | Joins each color picture with the depth picture of the same moment into one message for /rtabmap. | rtabmap_sync | slam/rtabmap.launch.py; navigation/rtabmap.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /map_save_node | Saves the map that is being made as map_01 when the service /slam_toolbox/save_map is called. | slam | the script /home/ubuntu/software/slam.sh of the desktop icon SLAM | no | [api/maker-applications.md](maker-applications.md) |
| /slam_toolbox | Makes the 2-D map from the lidar scans and sends the transform from map to odom while mapping. | slam_toolbox | slam/slam_base.launch.py | no | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| /asr_node | Publishes the words recognized after the wake word, with the microphone array. | xf_mic_asr_offline | xf_mic_asr_offline/mic_init.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /asr_node | Publishes the words recognized by the separate voice module WonderEcho Pro. | xf_mic_asr_offline | xf_mic_asr_offline/mic_init.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /awake_node | Reports the wake word and the direction it came from, with the microphone array. | xf_mic_asr_offline | xf_mic_asr_offline/mic_init.launch.py | no | [api/maker-applications.md](maker-applications.md) |
| /voice_control_move | Walks and moves as spoken words say. | xf_mic_asr_offline | xf_mic_asr_offline/voice_control_move.launch.py; xf_mic_asr_offline/startup_test.launch.py | yes | [api/maker-applications.md](maker-applications.md) |
| /voice_control | Records one spoken order from the microphone array and has it recognized by a library on the robot, when /asr_node asks. | xf_mic_asr_offline | xf_mic_asr_offline/mic_init.launch.py | no | [rebuild/voice-programs.md](../rebuild/voice-programs.md) |

- **/object_tracking:** The example apriltag_track uses the same node name.
- **/odom_publisher:** The launch file defines it, but the line that would start it is commented out.
- **/body_ik:** On the robot's copy each command to go out is followed at once by the next one to go in; only the last has time to run (read in the code; the public copy waits 2.5 s between them).
- **/forward_and_rorate, /vllm_transport_dietitianl:** The maker spells the name this way.
- **/oled:** By its launch file it also starts the walking and servo programs, and with them /oled_show, which writes a text of its own on the same two lines of the display.
- **/automatic_pick:** Three programs of the maker use this node name.
- **/navigation_transport:** Two programs of the maker use this node name.
- **/finger_trajectory:** It can publish on /servo_controller, but the line that would is commented out.
- **/hand_gesture:** Not the phone app program of the same name, which runs after a normal start.
- **/object_tracking:** The program object_tracking of the package app uses the same node name.
- **/object_classification:** The example object_volume_measurement uses the same node name.
- **/object_classification:** The example object_classification uses the same node name.
- **/yolo_detect_demo:** Started without its launch file the node is named /yolo_node.
- **/llm_control_move:** The program llm_control_move uses the same node name.
- **/llm_control_move:** The program llm_control uses the same node name.
- **/vllm_navigation:** The program vllm_navigation_transport uses the same node name.
- **/vllm_navigation:** The program vllm_navigation uses the same node name.
- **/teleop_key_control:** Started without its launch file the node is named /teleop_control.
- **/tf_broadcaster_imu:** Parent frame imu_link, child imu_frame, no offset; the rotation is the inverse of the reported orientation (rebuild/launch-tree.md).
- **/rf2o_laser_odometry:** Public software, started with the mapping programs. The robot's copy is changed in this one file: the signs of the x and y positions and of the forward speed are turned around.
- **/map_save_node:** No launch file starts it. The maker's edition of the script for a robot without a container, bringup/scripts/slam.sh, starts it too. It offers a service that /slam_toolbox offers as well; see rebuild/mapping-and-navigation-setup.md.
- **/asr_node:** The program wonder_echo_pro_node.py uses the same node name.
- **/asr_node:** The program asr_node.py uses the same node name.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

How this is known: Hiwonder's code, read; none of these nodes ran when the examined robot was read.

## Reference

These tables serve the reader who looks for the program behind a node, to restart, change or replace it. Every node of this page, the 83 started by hand included, runs in the container.

### Programs that run after a normal start

Use the first table to find the launch file that starts a node and the source file that holds it. Its notes add what is special about single nodes. The whole chain from power-on is on
[start-up](../software/startup.md#what-starts-what). Which program waits for which is on [processes and start order](../rebuild/ros-setup-processes.md#who-waits-for-whom-at-the-start).

<details>
<summary>Package, program, launch file, number and source file of the nodes that run after a normal start</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,package,executable,started_by,instances,source_file,known_by where=starts_at_boot:yes sort=name -->
| Node | Package | Executable | Started by | Instances | Source file | Known by |
|---|---|---|---|---|---|---|
| /LD19 | ldlidar_stl_ros2 | ldlidar_stl_ros2_node | peripherals/ld19.launch.py | 1 | src/demo.cpp | measured |
| /_web_video_server | web_video_server | web_video_server | bringup/bringup.launch.py | 1 | src/web_video_server.cpp | measured |
| /arm_kinematics | arm_kinematics | search_kinematics_solutions | arm_kinematics/arm_kinematics_node.launch.py | 1 | src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py | Hiwonder's code |
| /aurora/aurora | deptrum-ros-driver-aurora930 | aurora930_node | peripherals/aurora930_launch.py | 1 | src/ros2_node.cc, src/ros2_device.cc and src/aurora900_ros2_device.cc | measured |
| /controller | controller | move_controller | controller/move_controller.launch.py | 1 | src/driver/controller/controller/move_controller.py | Hiwonder's code |
| /controller_client | controller | joystick_control | app/start_app.launch.py; app/lidar_node.launch.py; app/line_following_node.launch.py; app/hand_gesture.launch.py; app/intelligent_kick_node.launch.py; peripherals/joystick_control.launch.py | 6 | src/driver/controller/controller/controller_client.py | Hiwonder's code |
| /controller_manager | servo_controller | servo_controller | servo_controller/servo_controller.launch.py | 1 | src/driver/servo_controller/servo_controller/controller_manager.py | Hiwonder's code |
| /ekf_filter_node | robot_localization | ekf_node | controller/controller.launch.py | 1 | does not apply | measured |
| /hand_gesture | app | hand_gesture | app/hand_gesture.launch.py | 1 | src/app/app/hand_gesture.py | Hiwonder's code |
| /hand_trajectory | app | hand_trajectory | app/hand_gesture.launch.py | 1 | src/app/app/hand_trajectory.py | Hiwonder's code |
| /imu_calib | imu_calib | apply_calib | peripherals/imu_filter.launch.py | 1 | src/apply_calib.cpp | measured |
| /imu_filter | imu_filter_madgwick | imu_filter_madgwick_node | peripherals/imu_filter.launch.py | 1 | does not apply | measured |
| /init_pose | controller | init_pose | controller/init_pose.launch.py | 1 | src/driver/controller/controller/init_pose.py | Hiwonder's code |
| /intelligent_kick | app | intelligent_kick | app/intelligent_kick_node.launch.py | 1 | src/app/app/intelligent_kick.py | Hiwonder's code |
| /joint_control | kinematics | move_controller | controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | 4 | src/driver/kinematics/kinematics/x_joint_control.py | Hiwonder's code |
| /joint_state_publisher | joint_state_publisher | joint_state_publisher | rospider_description/robot_description.launch.py | 1 | does not apply | measured |
| /joystick_control | peripherals | joystick_control | peripherals/joystick_control.launch.py | 1 | src/peripherals/peripherals/joystick_control.py | Hiwonder's code |
| /lidar_app | app | lidar_controller | app/lidar_node.launch.py | 1 | src/app/app/lidar_controller.py | Hiwonder's code |
| /line_following | app | line_following | app/line_following_node.launch.py; large_models_examples/llm_control_progress.launch.py | 1 | src/app/app/line_following.py | Hiwonder's code |
| /oled_show | controller | oled_show | controller/controller.launch.py | 1 | src/driver/controller/controller/oled_show.py | Hiwonder's code |
| /perform_actions | app | perform_actions | app/start_app.launch.py | 1 | src/app/app/perform_actions.py | Hiwonder's code |
| /robot_state_publisher | robot_state_publisher | robot_state_publisher | rospider_description/robot_description.launch.py | 1 | does not apply | measured |
| /ros_robot_controller | ros_robot_controller | ros_robot_controller | ros_robot_controller/ros_robot_controller.launch.py | 1 | src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py | Hiwonder's code |
| /rosapi | rosapi | rosapi_node | rosbridge_server/rosbridge_websocket_launch.xml | 1 | does not apply | measured |
| /rosapi_params | rosapi | rosapi_node | rosbridge_server/rosbridge_websocket_launch.xml | 1 | does not apply | measured |
| /rosbridge_websocket | rosbridge_server | rosbridge_websocket | rosbridge_server/rosbridge_websocket_launch.xml | 1 | does not apply | measured |
| /scan_to_scan_filter_chain | laser_filters | scan_to_scan_filter_chain | peripherals/lidar.launch.py | 1 | does not apply | measured |
| /self_balancing | app | self_balancing | app/self_balancing_node.launch.py | 1 | src/app/app/self_balancing.py | Hiwonder's code |
| /servo_manager | servo_controller | servo_controller | servo_controller/servo_controller.launch.py | 1 | src/driver/servo_controller/servo_controller/servo_controller.py | Hiwonder's code |
| /startup | bringup | startup_check | bringup/bringup.launch.py | 1 | src/bringup/bringup/startup_check.py | Hiwonder's code |
| /static_transform_publisher_&lt;random> | tf2_ros | static_transform_publisher | peripherals/aurora930_launch.py | 2 | does not apply | measured |
| /step_controller | controller | move_controller | controller/move_controller.launch.py; app/start_app.launch.py; app/intelligent_kick_node.launch.py; app/self_balancing_node.launch.py | 4 | src/driver/controller/controller/step_controller.py | Hiwonder's code |
| /transform_listener_impl_&lt;random> | tf2_ros | ekf_node (inferred) | controller/controller.launch.py | 1 | does not apply | measured |
| /web_video_server | web_video_server | web_video_server | bringup/bringup.launch.py | 1 | src/web_video_server.cpp | measured |

- **/LD19:** The lidar manufacturer's driver; its source files on the robot equal the public ones. If no valid data come within 3 seconds of its start, it ends.
- **/_web_video_server:** It has no topics of its own.
- **/aurora/aurora:** The camera manufacturer's driver, version 0.2.11; these source files on the robot equal those of the public version 0.2.1001. The library under it is closed. If it finds no camera within about 30 seconds of its start, it ends.
- **/controller_client:** One each inside the programs perform_actions, lidar_controller, line_following, hand_gesture, intelligent_kick and joystick_control; the field above names one of them. The program object_tracking holds one too when it is started.
- **/controller_manager:** Runs in the same process as /servo_manager.
- **/imu_calib:** A version for ROS 2 of the public ROS 1 package of the same name; who wrote it is not established. Keep the robot still when it starts: it averages the first 100 readings as the resting value of the turning rates and publishes nothing until then.
- **/intelligent_kick:** It listens to the camera and publishes its result picture from the start, before anybody enters the mode (measured).
- **/joint_control:** One for each /step_controller, inside the same four programs: move_controller, perform_actions, intelligent_kick and self_balancing. The field for the program names only the first; the code is in the package kinematics.
- **/joystick_control:** It starts in the body mode, in which sticks and buttons walk the robot and tilt the body; SELECT held and then START switches to the arm mode, in which the buttons move the arm and the sticks still walk. After a stick is let go the robot goes on stepping in place until START is pressed. Read from the code and the maker's manual; not tried.
- **/line_following:** llm_control_progress.launch.py starts it unless its argument function is navigation.
- **/oled_show:** It had ended when the nodes were read on 2026-12-29.
- **/rosbridge_websocket:** It moves nothing by itself; the robot moves when a program that uses the bridge sends a motion command.
- **/servo_manager:** Runs in the same process as /controller_manager; it is a client of the service that reads servos, but by the code nothing makes it ask. The program never handles requests to this node, so asking it for a parameter gets no answer.
- **/startup:** It had ended when the nodes were read on 2026-12-29. The public version of the file waits 50 seconds.
- **/static_transform_publisher_&lt;random>:** Two nodes run, one for each frame. Each has 16 random characters at the end of its name, different at every start, so the count here is of names that begin alike.
- **/step_controller:** One each inside the programs move_controller, perform_actions, intelligent_kick and self_balancing; the field for the program names only the first. Each keeps its own idea of the stance, so one does not know what another has commanded.
- **/transform_listener_impl_&lt;random>:** The end of the name is random and differs at every start.
- **/web_video_server:** Public software; the robot's copy is unchanged.
<!-- END GENERATED -->

</details>

The second table gives the devices that a node holds open and where the node comes from. In the open tables above these columns would be nearly empty.

<details>
<summary>Motion, devices, restart, page and origin of the nodes that run after a normal start</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,moves_robot,devices,restarts_itself,page,origin,known_by where=starts_at_boot:yes sort=name notes=no -->
| Node | Can move the robot | Devices and files opened | Restarts itself | Page | Origin | Known by |
|---|---|---|---|---|---|---|
| /LD19 | no | /dev/lidar | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /_web_video_server | no | does not apply | no | [api/network-services.md](network-services.md) | off the shelf | measured |
| /arm_kinematics | no | does not apply | no | [api/manipulator.md](manipulator.md) | custom (Hiwonder) | Hiwonder's code |
| /aurora/aurora | no | the camera, directly over USB | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /controller | yes | does not apply | no | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_client | yes | does not apply | no | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /controller_manager | yes | does not apply | no | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /ekf_filter_node | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /hand_gesture | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /hand_trajectory | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /imu_calib | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | unknown | measured |
| /imu_filter | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /init_pose | yes | does not apply | no | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /intelligent_kick | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /joint_control | yes | does not apply | no | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /joint_state_publisher | no | does not apply | no | [api/servo-control.md](servo-control.md) | off the shelf | measured |
| /joystick_control | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /lidar_app | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /line_following | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /oled_show | no | does not apply | no | [api/using-display-and-controls.md](using-display-and-controls.md) | custom (Hiwonder) | Hiwonder's code |
| /perform_actions | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /robot_state_publisher | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /ros_robot_controller | yes | /dev/rrc | no | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /rosapi | no | does not apply | no (part maker's document) | [api/network-services.md](network-services.md) | off the shelf | measured |
| /rosapi_params | no | does not apply | no (part maker's document) | [api/network-services.md](network-services.md) | off the shelf | measured |
| /rosbridge_websocket | yes | does not apply | no (part maker's document) | [api/network-services.md](network-services.md) | off the shelf | measured |
| /scan_to_scan_filter_chain | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /self_balancing | yes | does not apply | no | [api/maker-applications.md](maker-applications.md) | custom (Hiwonder) | Hiwonder's code |
| /servo_manager | yes | does not apply | no | [api/servo-control.md](servo-control.md) | custom (Hiwonder) | Hiwonder's code |
| /startup | yes (inferred) | does not apply | no | [api/ros2-nodes.md](ros2-nodes.md) | custom (Hiwonder) | Hiwonder's code |
| /static_transform_publisher_&lt;random> | no | does not apply | no | [api/sensor-interfaces.md](sensor-interfaces.md) | off the shelf | measured |
| /step_controller | yes | does not apply | no | [api/walking.md](walking.md) | custom (Hiwonder) | Hiwonder's code |
| /transform_listener_impl_&lt;random> | no | does not apply | no | [api/ros2-nodes.md](ros2-nodes.md) | off the shelf | measured |
| /web_video_server | no | does not apply | no | [api/network-services.md](network-services.md) | off the shelf | measured |
<!-- END GENERATED -->

</details>

### Programs started by hand

If you want to read or change one of these programs, look up its file here. Programs that share a node name are told apart by the package and the executable, the name that `ros2 run` takes.
For the ready-made programs of mapping and navigation, except `/rf2o_laser_odometry`, no source file is recorded, and for most of them no executable either.

<details>
<summary>Package, program, source file and origin of the 83 nodes started by hand</summary>

<!-- BEGIN GENERATED table file=data/api/nodes.yaml columns=name,package,executable,source_file,origin where=starts_at_boot:no sort=name notes=no -->
| Node | Package | Executable | Source file | Origin |
|---|---|---|---|---|
| /agent_process | large_models | agent_process | src/large_models/large_models/large_models/agent_process.py | custom (Hiwonder) |
| /amcl | nav2_amcl | not recorded | not recorded | off the shelf |
| /apriltag_detect | example | apriltag_recognition | src/example/example/opencv_example/include/apriltag_recognition.py | custom (Hiwonder) |
| /apriltag_position | example | apriltag_position | src/example/example/opencv_example/include/apriltag_position.py | custom (Hiwonder) |
| /ar | example | ar | src/example/example/opencv_example/include/ar.py | custom (Hiwonder) |
| /asr_node | xf_mic_asr_offline | asr_node.py | src/xf_mic_asr_offline/scripts/asr_node.py | custom (Hiwonder) |
| /asr_node | xf_mic_asr_offline | wonder_echo_pro_node.py | src/xf_mic_asr_offline/scripts/wonder_echo_pro_node.py | custom (Hiwonder) |
| /automatic_pick | example | intelligent_pick | src/example/example/intelligent_transport/intelligent_pick.py | custom (Hiwonder) |
| /automatic_pick | example | automatic_pick | src/example/example/navigation_transport/automatic_pick.py | custom (Hiwonder) |
| /automatic_pick | large_models_examples | automatic_pick | src/large_models_examples/large_models_examples/navigation_transport/automatic_pick.py | custom (Hiwonder) |
| /automatic_transport | large_models_examples | automatic_transport | src/large_models_examples/large_models_examples/transport_dietitianl/automatic_transport.py | custom (Hiwonder) |
| /awake_node | xf_mic_asr_offline | awake_node.py | src/xf_mic_asr_offline/scripts/awake_node.py | custom (Hiwonder) |
| /behavior_server | nav2_behaviors | not recorded | not recorded | off the shelf |
| /body_circle | example | body_circle | src/example/example/body_control/include/body_circle.py | custom (Hiwonder) |
| /body_ik | example | body_ik | src/example/example/body_control/include/body_ik.py | custom (Hiwonder) |
| /body_wave | example | body_wave | src/example/example/body_control/include/body_wave.py | custom (Hiwonder) |
| /broken_line_walk | example | broken_line_walk | src/example/example/body_control/include/broken_line_walk.py | custom (Hiwonder) |
| /bt_navigator | nav2_bt_navigator | not recorded | not recorded | off the shelf |
| /color_detect | example | color_detect | src/example/example/opencv_example/include/color_detect_node.py | custom (Hiwonder) |
| /color_position | example | color_position | src/example/example/opencv_example/include/color_position.py | custom (Hiwonder) |
| /color_recognition | example | color_recognition | src/example/example/opencv_example/include/color_recognition_node.py | custom (Hiwonder) |
| /color_track | example | color_track | src/example/example/color_track/color_track_node.py | custom (Hiwonder) |
| /controller_server | nav2_controller | not recorded | not recorded | off the shelf |
| /cross_bridge | example | cross_bridge | src/example/example/rgbd_example/include/cross_bridge_node.py | custom (Hiwonder) |
| /diagonally | example | diagonally | src/example/example/body_control/include/diagonally.py | custom (Hiwonder) |
| /face_tracking | example | face_track | src/example/example/mediapipe_example/include/face_track.py | custom (Hiwonder) |
| /finger_trajectory | example | finger_trajectory | src/example/example/mediapipe_example/include/finger_trajectory.py | custom (Hiwonder) |
| /forward_and_rorate | example | forward_and_rorate | src/example/example/body_control/include/forward_and_rorate.py | custom (Hiwonder) |
| /garbage_classification | example | garbage_classification | src/example/example/garbage_classification/garbage_classification.py | custom (Hiwonder) |
| /global_costmap/global_costmap | nav2_costmap_2d | not recorded | not recorded | off the shelf |
| /hand_detect | example | hand_detect | src/example/example/mediapipe_example/include/hand_detect.py | custom (Hiwonder) |
| /hand_gesture | example | hand_gesture | src/example/example/mediapipe_example/include/hand_gesture.py | custom (Hiwonder) |
| /height_adjustment | example | height_adjustment | src/example/example/body_control/include/height_adjustment.py | custom (Hiwonder) |
| /kcf_track | example | kcf | src/example/example/opencv_example/include/kcf.py | custom (Hiwonder) |
| /left_and_right | example | left_and_right | src/example/example/body_control/include/left_and_right.py | custom (Hiwonder) |
| /lifecycle_manager_localization | nav2_lifecycle_manager | not recorded | not recorded | off the shelf |
| /lifecycle_manager_navigation | nav2_lifecycle_manager | not recorded | not recorded | off the shelf |
| /llm_color_track | large_models_examples | llm_color_track | src/large_models_examples/large_models_examples/llm_color_track.py | custom (Hiwonder) |
| /llm_control_move | large_models_examples | llm_control | src/large_models_examples/large_models_examples/function_calling/llm_control.py | custom (Hiwonder) |
| /llm_control_move | large_models_examples | llm_control_move | src/large_models_examples/large_models_examples/llm_control_move.py | custom (Hiwonder) |
| /llm_line_following | large_models_examples | llm_visual_patrol | src/large_models_examples/large_models_examples/llm_visual_patrol.py | custom (Hiwonder) |
| /local_costmap/local_costmap | nav2_costmap_2d | not recorded | not recorded | off the shelf |
| /map_save_node | slam | map_save | src/slam/slam/map_save.py | custom (Hiwonder) |
| /map_server | nav2_map_server | not recorded | not recorded | off the shelf |
| /nav2_container | rclcpp_components | component_container_isolated | not recorded | off the shelf |
| /navigation_controller | large_models_examples | navigation_controller | src/large_models_examples/large_models_examples/navigation_controller.py | custom (Hiwonder) |
| /navigation_transport | example | intelligent_transport | src/example/example/intelligent_transport/intelligent_transport.py | custom (Hiwonder) |
| /navigation_transport | example | navigation_transport | src/example/example/navigation_transport/navigation_transport.py | custom (Hiwonder) |
| /object_classification | example | object_classification | src/example/example/rgbd_example/include/object_classification.py | custom (Hiwonder) |
| /object_classification | example | object_volume_measurement | src/example/example/rgbd_example/include/object_volume_measurement.py | custom (Hiwonder) |
| /object_tracking | app | object_tracking | src/app/app/object_tracking.py | custom (Hiwonder) |
| /object_tracking | example | apriltag_track | src/example/example/opencv_example/include/apriltag_track.py | custom (Hiwonder) |
| /odom_publisher | controller | odom_publisher | src/driver/controller/controller/odom_publisher_node.py | custom (Hiwonder) |
| /oled | example | oled | src/example/example/body_control/include/oled.py | custom (Hiwonder) |
| /planner_server | nav2_planner | not recorded | not recorded | off the shelf |
| /pose_control_node | example | pose_control | src/example/example/mediapipe_example/include/pose_control.py | custom (Hiwonder) |
| /posture_adjustment | example | posture_adjustment | src/example/example/body_control/include/posture_adjustment.py | custom (Hiwonder) |
| /prevent_falling | example | prevent_falling | src/example/example/rgbd_example/include/prevent_falling_node.py | custom (Hiwonder) |
| /rf2o_laser_odometry | rf2o_laser_odometry | rf2o_laser_odometry_node | src/CLaserOdometry2DNode.cpp | off the shelf, modified |
| /rgbd_sync | rtabmap_sync | rgbd_sync | not recorded | off the shelf |
| /ripple_gait | example | ripple_gait | src/example/example/body_control/include/ripple_gait.py | custom (Hiwonder) |
| /rtabmap | rtabmap_slam | rtabmap | not recorded | off the shelf |
| /slam_toolbox | slam_toolbox | sync_slam_toolbox_node | not recorded | off the shelf |
| /smoother_server | nav2_smoother | not recorded | not recorded | off the shelf |
| /speed_control | example | speed_control | src/example/example/body_control/include/speed_control.py | custom (Hiwonder) |
| /square_walk | example | square_walk | src/example/example/body_control/include/square_walk.py | custom (Hiwonder) |
| /teleop_key_control | peripherals | teleop_key_control | src/peripherals/peripherals/teleop_key_control.py | custom (Hiwonder) |
| /tf_broadcaster_imu | peripherals | tf_broadcaster_imu | src/peripherals/peripherals/tf_broadcaster_imu.py | custom (Hiwonder) |
| /track_and_grab | example | track_and_grab | src/example/example/rgbd_example/include/track_and_grab.py | custom (Hiwonder) |
| /tripod_gait | example | tripod_gait | src/example/example/body_control/include/tripod_gait.py | custom (Hiwonder) |
| /tts_node | large_models | tts_node | src/large_models/large_models/large_models/tts_node.py | custom (Hiwonder) |
| /velocity_smoother | nav2_velocity_smoother | not recorded | not recorded | off the shelf |
| /vllm_navigation | large_models_examples | vllm_navigation | src/large_models_examples/large_models_examples/vllm_navigation.py | custom (Hiwonder) |
| /vllm_navigation | large_models_examples | vllm_navigation_transport | src/large_models_examples/large_models_examples/navigation_transport/vllm_navigation_transport.py | custom (Hiwonder) |
| /vllm_track | large_models_examples | vllm_track | src/large_models_examples/large_models_examples/vllm_track.py | custom (Hiwonder) |
| /vllm_transport_dietitianl | large_models_examples | vllm_transport_dietitianl | src/large_models_examples/large_models_examples/transport_dietitianl/vllm_transport_dietitianl.py | custom (Hiwonder) |
| /vllm_with_camera | large_models_examples | vllm_with_camera | src/large_models_examples/large_models_examples/vllm_with_camera.py | custom (Hiwonder) |
| /vocal_detect | large_models | vocal_detect | src/large_models/large_models/large_models/vocal_detect.py | custom (Hiwonder) |
| /voice_control | xf_mic_asr_offline | voice_control | src/xf_mic_asr_offline/src/voice_control.cpp | custom (Hiwonder) |
| /voice_control_move | xf_mic_asr_offline | voice_control_move.py | src/xf_mic_asr_offline/scripts/voice_control_move.py | custom (Hiwonder) |
| /waypoint_follower | nav2_waypoint_follower | not recorded | not recorded | off the shelf |
| /yolo | example | yolo_node | src/example/example/yolo_detect/yolo_node.py | custom (Hiwonder) |
| /yolo_detect_demo | example | yolo_detect_demo | src/example/example/yolo_detect/yolo_detect_demo.py | custom (Hiwonder) |
<!-- END GENERATED -->

</details>

### Documentation of the ready-made programs

Several nodes are public programs that the maker only starts with settings of his own. Their authors describe them better than this spec can, so follow the link for the node:

| Node | Program | Where it is described |
|---|---|---|
| `/LD19` | the lidar manufacturer's driver, `ldlidar_stl_ros2` | [LDROBOT lidar driver](../overview/references.md#ldrobot-ldlidar-ros2-source) |
| `/scan_to_scan_filter_chain` | `laser_filters` | [laser_filters](../overview/references.md#ros-laser-filters-source) |
| `/aurora/aurora` | the depth camera's driver | [Hiwonder's guide to the camera driver](../overview/references.md#maker-aurora-930-ros-guide) |
| `/imu_filter` | `imu_filter_madgwick` | [imu_tools](../overview/references.md#ccny-imu-tools-source) |
| `/ekf_filter_node` | `robot_localization` | [robot_localization](../overview/references.md#cra-robot-localization-source) |
| `/rosbridge_websocket`, `/rosapi`, `/rosapi_params` | `rosbridge_suite` | [rosbridge_suite](../overview/references.md#robotwebtools-rosbridge-source) |
| `/web_video_server` | `web_video_server` | [web_video_server](../overview/references.md#robotwebtools-web-video-server-source) |

How this is known: Hiwonder's code (the launch files that start them, compared with the nodes seen running).

### The list as the robot printed it

Two readings of 2026-12-29 show the nodes as the examined robot reported them, for comparison with yours:

- [ros-nodes.txt](../evidence/2026-12-29-computer-and-container/ros-nodes.txt): the 43 nodes that
  `ros2 node list` printed.
- [ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json): what each node
  publishes, listens to, answers and calls. Three more entries are in it: the two of the reading
  itself, whose names begin `/_ros2cli_daemon` and `/spec_graph_reader`, and `/_web_video_server`.

The control board had only USB power at the time, so the battery fed neither the board nor the servos. The maker's programs were running as started at power-on.

**Next:** [parameters](ros2-parameters.md), for the settings of these nodes, or [launch files](ros2-launch-files.md), to start a set of nodes yourself.

## Open questions

The nodes that keep running after a normal start were all seen on the examined robot, but the list of those started by hand may lack some. What is missing is a trial: nobody has
ended the nodes one by one. The column "If it stops" is therefore only worked out, so support the robot before you rely on it.

Time alone does not change the list on an idle robot: it held the same names about 3 and almost 20 hours after one start ([start-up](../software/startup.md#changing-what-starts)). Whether that holds
while the robot is in use was not seen.

<!-- BEGIN GENERATED unknowns files=data/api/nodes.yaml -->
_No value in the records entered so far is marked unknown._
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **When a node ends:** with the robot on a stand, the arm supported and no walk under way, end each of the maker's nodes in turn and enter what stops working, what the servos do, and whether the node comes back.
- TODO(saved-files): describe each node that commands motion (walking program, servo program, board driver, arm calculation): the states it can be in and what changes them, the files it reads and writes, and what it does on a lost device or a bad input.
- TODO(saved-files): describe in the same way each node that reads a sensor or combines sensors: IMU, lidar, depth camera, position filter.
- TODO(saved-files): describe in the same way each node that a person uses to command the robot: gamepad, phone app modes, voice.
- TODO(saved-files): say for each of the maker's nodes which of its functions are in a compiled library without source.
- TODO(robot-on): whether the set of nodes changes with the accessories plugged in, such as a microphone or a gamepad receiver.
- TODO(ask-maker): which nodes differ on robots sold with another computer.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>20 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>64 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, class RosRobotController
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/driver/servo_controller/servo_controller/controller_manager.py, class ControllerManager
  - src/driver/servo_controller/servo_controller/servo_controller.py, class ServoManager
  - src/simulations/rospider_description/launch/robot_description.launch.py
  - src/driver/controller/controller/move_controller.py, class MoveController
  - src/driver/controller/controller/step_controller.py, class StepController
  - src/driver/kinematics/kinematics/x_joint_control.py, class JointControl
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/controller/controller/controller_client.py, class ControllerClient
  - src/driver/controller/controller/init_pose.py, class InitPose
  - src/bringup/launch/bringup.launch.py, action_name of init_pose_launch
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/large_models_examples/large_models_examples/function_calling/llm_control_progress.launch.py, function launch_setup
  - src/peripherals/launch/imu_filter.launch.py
  - src/driver/controller/launch/controller.launch.py, ekf_filter_node
  - src/driver/controller/config/ekf.yaml
  - src/bringup/launch/bringup.launch.py, rosbridge_websocket_launch
  - src/bringup/launch/bringup.launch.py, web_video_server_node
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/odom_publisher_node.py
  - src/peripherals/peripherals/tf_broadcaster_imu.py
  - src/slam/slam/map_save.py
  - src/example/example/body_control/include/height_adjustment.py
  - src/example/example/body_control/include/oled.py
  - src/example/example/body_control/include/posture_adjustment.py
  - src/example/example/body_control/include/square_walk.py
  - src/example/example/color_track/color_track_node.py
  - src/example/example/intelligent_transport/intelligent_pick.py
  - src/example/example/intelligent_transport/intelligent_transport.py
  - src/example/example/navigation_transport/navigation_transport.py
  - src/example/example/mediapipe_example/include/face_track.py
  - src/example/example/mediapipe_example/include/finger_trajectory.py
  - src/example/example/mediapipe_example/include/hand_detect.py
  - src/example/example/mediapipe_example/include/pose_control.py
  - src/example/example/opencv_example/include/apriltag_position.py
  - src/example/example/opencv_example/include/apriltag_recognition.py
  - src/example/example/opencv_example/include/apriltag_track.py
  - src/example/example/opencv_example/include/ar.py
  - src/example/example/opencv_example/include/color_recognition_node.py
  - src/large_models_examples/large_models_examples/navigation_controller.py
  - src/large_models_examples/large_models_examples/vllm_with_camera.py
  - src/xf_mic_asr_offline/scripts/asr_node.py
  - src/xf_mic_asr_offline/scripts/awake_node.py
  - src/driver/controller/launch/rf2o_laser_odometry.launch.py
  - src/slam/launch/include/robot.launch.py, rf2o_laser_odometry
  - src/slam/launch/include/slam_base.launch.py
  - src/navigation/launch/include/bringup.launch.py
  - src/navigation/launch/include/localization.launch.py
  - src/navigation/launch/include/navigation_base.launch.py
  - src/navigation/launch/include/rtabmap.launch.py
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode
  - src/bringup/launch/bringup.launch.py, startup_check_node
  - src/driver/controller/controller/oled_show.py, function main
  - src/driver/controller/launch/controller.launch.py, oled_show_node
  - src/xf_mic_asr_offline/launch/startup_test.launch.py

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): page 57
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware))
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [Hiwonder's guide to the camera driver](https://wiki.hiwonder.com/projects/Aurora930-Pro/en/latest/docs/2.Configuration_and_Usage_in_ROS.html) ([details](../overview/references.md#maker-aurora-930-ros-guide))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source)): file src/demo.cpp, function main
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source)): file src/aurora900_ros2_device.cc, function InitDevice
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](../overview/references.md#ros2-geometry2-source)): file tf2_ros/src/transform_listener.cpp, constructor without a node
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))
  - rosapi/src/rosapi/params.py, function init
  - rosbridge_server/launch/rosbridge_websocket_launch.xml: no respawn setting
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))
  - file src/web_video_server.cpp, function main
  - file src/web_video_server.cpp, constructor of WebVideoServer
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source)): file src/ros_filter.cpp at tag 3.5.3, constructor
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([details](../overview/references.md#introlab-rtabmap-ros-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source)): file src/CLaserOdometry2DNode.cpp
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source))
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source))
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source)): file src/apply_calib.cpp

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
