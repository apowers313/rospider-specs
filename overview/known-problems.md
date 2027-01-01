<!--
title: Known problems
description: "What is broken, surprising or wrongly documented -- defects, behavior that surprises a programmer, errors in the maker's documents and points on which sources disagree, each with its cause and what to do."
part: overview
status: draft
order: 5
-->
# Known problems

Known problems are the places where the robot does something other than its names, its replies or the maker's documents
lead you to expect. Every program that you write for the robot meets some of them, because all commands pass through the same few
programs of the maker. Three matter to nearly everyone: ROS 2, the software that joins the robot's programs, runs only
inside a container; the reported joint positions repeat your commands; and the camera pictures stop after some minutes.
If you remember one thing, let it be this: one bad message can end a program that the legs depend on, and a reply of
"success" does not prove that anything moved.

What this page rests on: most entries were found by reading the maker's code or its firmware file and were not provoked on the robot. Only a few were
measured, and each entry says which it is. What can hurt somebody or damage the robot is on [hazards](hazards.md), and how to
protect the robot is on [accounts and security](../software/accounts-and-security.md).

Some remedies on this page have you read servos, start programs again or stop a walk. Each of these has a hazard:

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=velocity-command-never-ends form=short -->
- HAZARD: A velocity command (`/controller/cmd_vel`) makes the robot walk until it is told to stop; a velocity of zero does not stop it. ([full text](../api/walking.md#walk-at-a-velocity))
<!-- END GENERATED -->

## How a command runs into them

What each program does with a walking command is told on the [system overview](system-overview.md#how-a-walking-command-reaches-the-feet).
The drawing goes the same way once more, and names in each box the problem that waits there. Notice the dashed arrow: what comes back to you is
the servo program's own command, not a reading of the legs.

```mermaid
flowchart TB
  yours["Your program<br/>finds ROS 2 only inside the container"]
  walk["Walking program<br/>a foot position out of reach ends it"]
  servo["Servo program<br/>a position that is not a number ends it"]
  driver["Board driver<br/>one odd report ends all of its messages"]
  board["Control board<br/>does not notice when the computer goes silent"]
  legs["Servos of legs and arm"]
  yours -- walking command --> walk
  walk -- joint positions --> servo
  servo -- servo positions --> driver
  driver -- packets over USB --> board
  board -- commands and power --> legs
  servo -. "commanded positions, not measured ones" .-> yours
```

Your program must run in the container (the Docker environment that holds ROS 2), because the computer's own system has no
ROS 2. From there it sends the command to the walking program (`/controller`), which turns it into foot positions and
then into joint positions. The walking program also accepts a position for a single foot. If the leg cannot reach that position, an
error that nothing catches ends the program, and the robot stands but no longer answers walking commands.

The servo program (`/controller_manager`) receives the joint positions. All walking and arm commands pass through it, so one
position that is not a number ends the control of legs and arm together. It is also the program that reports the joint positions, but it
reports what it sent, whether or not a servo got there.

The board driver (`/ros_robot_controller`) sends the positions on to the control board. One thread in it, a part that runs beside the
rest, publishes everything that the board reports. A report that it does not understand ends this thread. The servos still
obey after that, but the messages about battery, motion sensor and buttons stop. The control board, the last part of the chain, watches no
time limit: if the computer falls silent, the servos keep their last position under power.

This has three consequences:

- Check every number, name and list length before you send it, because in many places the maker's programs do not.
- Judge a motion by looking, by the lidar or by [reading the servos](../api/servo-control.md#ask-a-servo-where-it-really-is),
  because joint states, `/odom` (the robot's estimate of its own movement) and many replies do not show what happened.
- If the robot ignores commands, look whether one of these programs is missing from `ros2 node list`. If it is, rest the body and the arm on a
  support, not in your hands, and [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).
  The support is needed because legs and arm then move to the start pose.

How this is known: Hiwonder's code, not provoked on the robot. Two points differ: the missing ROS 2 was measured, and the silence of the
control board comes from Hiwonder's firmware file. The examined board probably runs another version than that file (inferred), but
its servos still reported their holding force on after the programs were stopped.

## The ones that most programs meet

Which of these problems will change the code that you write? The chain above shows some of them, and this table holds all that are
likely to lead a programmer or an AI agent to wrong code. If you read only one table here, read this one. The rows are sorted by the page that
explains them, so entries about one part stand together.

<!-- BEGIN GENERATED table file=data/problems.yaml columns=title,workaround,known_by,page where=agent_trap:yes sort=page notes=no -->
| Title | Workaround | Known by | Page |
|---|---|---|---|
| Reports from the control board can end for good after five quiet seconds | Start the robot's programs again. A corrected version was offered to the maker. | Hiwonder's code | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) |
| The control board library hands out old reports and drops new ones | Read often, or read once and throw the first value away. | Hiwonder's code | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) |
| The object detection example shows nothing until it is switched on | Call `ros2 service call /yolo/start std_srvs/srv/Trigger` in the container. The launch file for your own models, `yolo_detect_demo.launch.py`, starts switched on. | Hiwonder's code | [api/maker-applications.md](../api/maker-applications.md) |
| The arm trajectory action does not move joint5 | Move servo 23 through `/servo_controller`. | Hiwonder's code | [api/manipulator.md](../api/manipulator.md) |
| The arm position service replies success even without a solution | Test whether `pulse` is empty, then send the positions yourself on `/servo_controller`. | Hiwonder's code | [api/manipulator.md](../api/manipulator.md) |
| The odometry topic does not follow the walking | Do not use `/odom` for distance walked; count steps or use the lidar. | Hiwonder's code | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| Depth pictures are labeled mono16 | Take the picture without conversion (for example `passthrough` in `cv_bridge`) and treat the numbers as millimeters. | measured | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| Joint and servo state topics report commands, not measurements | Read the servos through the control board with the robot's programs stopped, or ask the service `/ros_robot_controller/bus_servo/get_state` for the position only; read the hazard on servo state requests first. | Hiwonder's code | [api/servo-control.md](../api/servo-control.md) |
| A message on /joint_controller breaks the servo program | Do not publish there. Use `/servo_controller`. The joint slider window that `robot_description.launch.py` can start sends to this topic too. | Hiwonder's code | [api/servo-control.md](../api/servo-control.md) |
| Button messages seldom report the click | Build on state 1. | inferred | [api/using-display-and-controls.md](../api/using-display-and-controls.md) |
| A wrong pose name ends the walking program | Send only names that the page on walking lists, and do not take the reply as a sign that the pose is reached. | Hiwonder's code | [api/walking.md](../api/walking.md) |
| A foot position out of reach ends the walking program | Check the leg number, and change a foot position in small steps from a known stance. If it happened, support the robot and start its programs again. | Hiwonder's code | [api/walking.md](../api/walking.md) |
| The driver offers motors, hobby servos and a radio receiver that the board does not have | Do not use them; only the 24 bus servos exist. | Hiwonder's schematic | [hardware/control-board.md](../hardware/control-board.md) |
| Camera pictures stop arriving after some minutes | Start the camera program again with a Fast DDS settings file that asks for a 64 MB block (software/operations.md, section "Restart the camera program with larger shared memory"). | measured | [hardware/depth-camera.md](../hardware/depth-camera.md) |
| The lens values published for the depth picture belong to another lens | Use the values of `/depth_cam/rgb/camera_info` for the depth picture too, without lens distortion. | measured | [hardware/depth-camera.md](../hardware/depth-camera.md) |
| The motion sensor sent nothing while the board ran from the USB cable | Check that `/ros_robot_controller/imu_raw` sends before you rely on it. If it does not, support the robot, switch it on and start it from the battery; the examined sensor sent again after such a start. Whether the button RST brings it back has not been tried. | measured | [hardware/imu.md](../hardware/imu.md) |
| The raw turning rate is not zero at rest | Use `/imu_corrected` or `/imu`, or subtract the mean of a few seconds at rest. Take that mean anew at every start and whenever the robot rests, because the offset moves by up to 0.4 degrees per second. | measured | [hardware/imu.md](../hardware/imu.md) |
| The lidar reports nothing behind the robot | Test every reading with a function such as `isfinite`. Do not walk backward on the strength of the lidar. | Hiwonder's code | [hardware/lidar.md](../hardware/lidar.md) |
| With the power switch off the control board can send nothing at all | Do not take the board or its cable for broken. Support the body and the arm, switch the robot on, start the computer, and look again; the examined board answered after each start with the switch on. | measured | [hardware/power.md](../hardware/power.md) |
| After a goal the legs probably go on stepping | After every goal, cancel or end of navigation send a `Traveling` message with `gait` 0. | inferred | [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) |
| ROS 2 does not run on the computer's own system | Run every ROS command inside the container (software/container.md gives the exact command). | measured | [software/container.md](../software/container.md) |
| Python in the container reports one OpenCV version and loads another | Print `cv2.__version__` in your own program, and do not judge by `pip list`. | measured | [software/container.md](../software/container.md) |
| The maker's stop script ends every program with "ros" in its command line | Keep those letters out of the path and arguments of anything that must survive the stop. | Hiwonder's code | [software/operations.md](../software/operations.md) |
| The maker's public code differs from the code on the robot | Do not copy the public code over the robot's: the public object detection needs `tensorrt`, which the container lacks, and calibration files would be overwritten. Look at the robot's own file before you rely on a detail. | measured | [software/ros2-workspace.md](../software/ros2-workspace.md) |
<!-- END GENERATED -->

A program that respects these rows runs in the container and tests every lidar reading. It watches whether the topics (the named
channels on which ROS programs publish) of the camera and the motion sensor still send. It treats the reported joint positions as an echo of its own commands.

## Where to look for your task

Nearly every entry also stands on the page of the part that it concerns. If you know what you are working on, go there directly:

- **Walking and body posture:** [walking](../api/walking.md) and, for navigation,
  [mapping and navigation set-up](../rebuild/mapping-and-navigation-setup.md).
- **Servos and the arm:** [servo control](../api/servo-control.md), [manipulator](../api/manipulator.md) and
  [servo program](../rebuild/servo-program.md).
- **Camera, lidar and motion sensor:** [depth camera](../hardware/depth-camera.md), [lidar](../hardware/lidar.md),
  [motion sensor](../hardware/imu.md) and [sensor interfaces](../api/sensor-interfaces.md).
- **Control board, display, buttons and gamepad:** [control board serial protocol](../api/control-board-serial-protocol.md),
  [display and controls](../api/using-display-and-controls.md) and [gamepad and keyboard programs](../rebuild/gamepad-and-keyboard-programs.md).
- **The maker's app modes and examples:** [maker applications](../api/maker-applications.md); the page of each program is in
  [the rebuild part](../rebuild/README.md).
- **Voice:** [sound](../hardware/sound.md) and [voice programs](../rebuild/voice-programs.md).
- **Start, settings and the container:** [start-up](../software/startup.md), [configuration](../software/configuration.md),
  [scripts](../software/scripts.md), [container](../software/container.md) and [operations](../software/operations.md).
- **Power, computer and spare parts:** [power](../hardware/power.md), [computer](../hardware/computer.md),
  [expansion board](../hardware/expansion-board.md) and [servos](../hardware/servos.md).

If you do not know which part is to blame, go by the kind of problem instead. The next four sections take one kind each: what is broken, what
only surprises, where the maker's documents are wrong, and what is still in dispute. The complete entries, with what you see and
why, are folded under [Reference](#reference) in the same four kinds.

## Defects

A defect is something that does not work as the maker intends. Three were seen on the examined robot, and all three concern
sensors:

- The camera pictures stop after some minutes. Programs that use them then wait for pictures that no longer come, while small messages of the
  camera keep arriving.
- The motion sensor sent nothing while the control board had power only from the USB cable. Without it `/imu` and `/odom` are silent
  too, so check that `/ros_robot_controller/imu_raw` sends before you rely on it.
- The place of the color camera is published twice with different values, so two programs can disagree by about 10 mm about where the camera sits.

The loss of pictures has a remedy that was run on the examined robot: start the camera program again with more
[shared memory](references.md#eprosima-fast-dds-shared-memory-documentation), the block in which Fast DDS, the library that carries
ROS 2 messages, hands over pictures. By default the block is smaller than one color picture, so pieces are discarded (inferred).
[Operations](../software/operations.md#restart-the-camera-program-with-larger-shared-memory) gives the steps, and the
[ROS 2 Fast DDS tutorial](references.md#ros2-fast-dds-tutorial) explains the settings file.

Nearly all other defects were found by reading, and three causes come back among them. The first is an error that nothing catches. It ends the
whole program, or only one thread of it. In the second case the program itself runs on, but a part of its work has stopped.

The second cause is a velocity of zero that is taken for a stop. The walking program treats zero as a walk like any other. After
navigation, in object following and in several other programs the feet therefore go on stepping on the spot, until a `Traveling` message (a walking
order) [ends the walk](../api/walking.md#walk-at-a-velocity).

The third cause is a mode that listens once more each time it is entered. The lidar mode and the hand mode of the phone app never
remove the old subscription to their input, so after several entries they handle each message several times.

Many defects sit in single app modes, examples and tools, so they concern you only if you use that program. To see whether yours is
among them, open the table and look for its page or its name under Affects. The remedy is in the
[complete entry](#reference) of the same title.

<details>
<summary>All 83 defects in short: page, what each affects, how it is known</summary>

<!-- BEGIN GENERATED table file=data/problems.yaml columns=page,title,affects,known_by where=kind:defect sort=page notes=no -->
| Page | Title | Affects | Known by |
|---|---|---|---|
| [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) | Reports from the control board can end for good after five quiet seconds | `/ros_robot_controller` and the control board library | Hiwonder's code |
| [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) | Reading a servo has no time limit | the control board library's servo reads | Hiwonder's code |
| [api/maker-applications.md](../api/maker-applications.md) | Setting the lidar mode parameters reports failure and can end the mode | `/lidar_app/set_param` | Hiwonder's code |
| [api/maker-applications.md](../api/maker-applications.md) | The local map of the navigation may show no obstacles | navigation | inferred |
| [api/maker-applications.md](../api/maker-applications.md) | Three depth camera examples do not use the calibration they save | examples `prevent_falling`, `cross_bridge` and `object_volume_measurement` | Hiwonder's code |
| [api/maker-applications.md](../api/maker-applications.md) | The sorting example fails when asked to sort by color | example `object_classification` with `category:=color` | inferred |
| [api/maker-applications.md](../api/maker-applications.md) | Object detection calls a plate a plastic bottle and a plastic bottle a plate | `garbage_classification`, `yolo_detect` and `yolo_detect_demo` with the waste models | inferred |
| [api/maker-applications.md](../api/maker-applications.md) | The shape sorting example uses its new calibration only at the next start | example `object_classification` with `debug:=true` | Hiwonder's code |
| [api/maker-applications.md](../api/maker-applications.md) | The shape sorting example stops for good after a box that it cannot reach | example `object_classification` | inferred |
| [api/maker-applications.md](../api/maker-applications.md) | The face tracking example cannot be stopped by its service | `/face_tracking/stop` | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | The arm trajectory action does not move joint5 | `/arm_controller/follow_joint_trajectory` | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | The arm position service turns the wrist by the value of resolution | `/arm_kinematics/set_pose_target` | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | The arm calculation is wrong when the wrist stands over the turning axis | `/arm_kinematics/set_pose_target` | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | For a few exact places the arm calculation answers 0 for servo 20 | `/arm_kinematics/set_pose_target` | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | A request with too few numbers ends the arm calculation | `/arm_kinematics/set_pose_target`, `/arm_kinematics/set_joint_value_target`, `/arm_kinematics/get_current_pose` | Hiwonder's code |
| [api/ros2-launch-files.md](../api/ros2-launch-files.md) | Two launch files name programs that are not there | `kinematics_node.launch.py`, `rtabmapviz.launch.py` | inferred |
| [api/ros2-services.md](../api/ros2-services.md) | The trajectory actions refuse to be canceled | the three `follow_joint_trajectory` actions | Hiwonder's code |
| [api/servo-control.md](../api/servo-control.md) | A message on /joint_controller breaks the servo program | `/joint_controller` | Hiwonder's code |
| [api/servo-control.md](../api/servo-control.md) | The reported angle of the right middle hip has the wrong sign | `coxa_RM_joint` (servo 12) in the joint state topics and in `/tf` | inferred |
| [api/using-display-and-controls.md](../api/using-display-and-controls.md) | Button messages seldom report the click | `/ros_robot_controller/button` | inferred |
| [api/walking.md](../api/walking.md) | A wrong pose name ends the walking program | `/controller/set_pose_1`, `/step_controller/cmd_param` | Hiwonder's code |
| [api/walking.md](../api/walking.md) | A foot position out of reach ends the walking program | `/controller/set_leg_absolute`, `/controller/set_leg_relatively` | Hiwonder's code |
| [api/walking.md](../api/walking.md) | Relative posture messages cannot shift the body sideways | `/controller/pose_transform_euler` | Hiwonder's code |
| [api/walking.md](../api/walking.md) | Turning while walking does not follow the numbers | `/controller/traveling`, `rotation` together with `stride` or `direction` | Hiwonder's code |
| [api/walking.md](../api/walking.md) | A counted ripple walk ends with one foot in the air | `/controller/traveling`, `gait` 1 | Hiwonder's code |
| [api/walking.md](../api/walking.md) | The setting odom_enable ends the walking program | `/controller`, parameter `odom_enable` | Hiwonder's code |
| [hardware/depth-camera.md](../hardware/depth-camera.md) | Camera pictures stop arriving after some minutes | depth camera topics | measured |
| [hardware/depth-camera.md](../hardware/depth-camera.md) | The camera drops off USB and comes back | all pictures of the depth camera | measured |
| [hardware/depth-camera.md](../hardware/depth-camera.md) | The color camera frame is published with two different places | frame `rgb_camera_link` | measured |
| [hardware/depth-camera.md](../hardware/depth-camera.md) | The lens values published for the depth picture belong to another lens | `/depth_cam/depth/camera_info` | measured |
| [hardware/imu.md](../hardware/imu.md) | The motion sensor sent nothing while the board ran from the USB cable | `/ros_robot_controller/imu_raw` and everything made from it | measured |
| [hardware/lidar.md](../hardware/lidar.md) | Inside a smooth closed wall the lidar driver can lose whole scans | `/scan_raw`, `/scan` | inferred |
| [hardware/mechanical.md](../hardware/mechanical.md) | The foot frame of the right middle leg is misplaced in the robot model | frame of the foot `end_RM` | Hiwonder's code |
| [hardware/power.md](../hardware/power.md) | With the power switch off the control board can send nothing at all | `/ros_robot_controller` and every program that reads the control board | measured |
| [hardware/sound.md](../hardware/sound.md) | A program for Braille displays can take the voice device's serial port | `/dev/ring_mic`, voice device | Hiwonder's document |
| [rebuild/app-programs-dances.md](../rebuild/app-programs-dances.md) | The second dance forgets a stop that comes while it turns the body | `dance_2` of `/perform_actions` | Hiwonder's code |
| [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md) | Each entry of the hand mode makes hand signs act sooner | `/hand_gesture`, topic `/hand_trajectory/gesture` | Hiwonder's code |
| [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md) | A second hand path during a walk leaves the robot walking and later paths without effect | `/hand_gesture`, topic `/hand_trajectory/points` | Hiwonder's code |
| [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md) | The kick mode can walk on after it was ended | `/intelligent_kick` | Hiwonder's code |
| [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md) | A kick that has begun cannot be stopped | `/intelligent_kick` | Hiwonder's code |
| [rebuild/app-programs-lidar-line-tracking.md](../rebuild/app-programs-lidar-line-tracking.md) | Balancing can stop for good after the motion sensor was silent | `/self_balancing` | Hiwonder's code |
| [rebuild/app-programs-lidar-line-tracking.md](../rebuild/app-programs-lidar-line-tracking.md) | Each entry into the lidar mode adds one more listener | `/lidar_app/enter` | Hiwonder's code |
| [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md) | Line following turns left when it sees only part of the line | `/line_following` | Hiwonder's code |
| [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md) | A color chosen by name disturbs the next use of the mode | `/line_following`, `/object_tracking` | Hiwonder's code |
| [rebuild/app-programs-line-and-object.md](../rebuild/app-programs-line-and-object.md) | The answer for a named color has red and blue exchanged | `get_target_color` of `/line_following` and `/object_tracking` | Hiwonder's code |
| [rebuild/board-driver-program.md](../rebuild/board-driver-program.md) | One report that the board driver does not understand ends all of its messages | `/ros_robot_controller`: the topics battery, imu_raw, joy, button and sbus | Hiwonder's code |
| [rebuild/board-driver-program.md](../rebuild/board-driver-program.md) | A message that changes a servo's ID sends its other settings to the old ID | `/ros_robot_controller/bus_servo/set_state` | Hiwonder's code |
| [rebuild/desktop-tools.md](../rebuild/desktop-tools.md) | The maker's settings program saves the same switch only once | the maker's settings program (Tool), `.typerc` | Hiwonder's code |
| [rebuild/desktop-tools.md](../rebuild/desktop-tools.md) | The motion editor waits wrongly when a run begins in the middle of the table | the motion editor (actionset_editor), button Run | Hiwonder's code |
| [rebuild/desktop-tools.md](../rebuild/desktop-tools.md) | The motion editor does not replace a motion whose name is typed without its ending | the motion editor (actionset_editor), stored motion files | Hiwonder's code |
| [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md) | Six walking examples do not stop the robot when interrupted | `tripod_gait`, `ripple_gait`, `forward_and_rorate`, `left_and_right`, `diagonally`, `speed_control` | inferred |
| [rebuild/example-programs-body-and-vision.md](../rebuild/example-programs-body-and-vision.md) | The package example works only from its source folder | the package `example` | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | The color finder stops working after some calls | `/color_detect/set_param`, `/color_detect/stop` | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | The example color_recognition does not end when asked | `color_recognition` | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | The stop service of the example color_track ends the program | `/color_track/stop` | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | The tag to follow cannot be changed while the program runs | `/object_tracking/set_target_tag` of the example apriltag_track | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | With two printed tags in the picture the second is misplaced | `/apriltag_detect/apriltag_info` | inferred |
| [rebuild/example-programs-camera-pictures.md](../rebuild/example-programs-camera-pictures.md) | The example kcf goes on turning when its object has left the picture | `kcf` | inferred |
| [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md) | The picking examples stop looking after one second without depth | examples `automatic_pick` and `intelligent_pick` of the package example | inferred |
| [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md) | Without a valid distance the picking examples grip at an old place or inside the robot | examples `automatic_pick` and `intelligent_pick` of the package example | inferred |
| [rebuild/example-programs-transport-picking.md](../rebuild/example-programs-transport-picking.md) | The example automatic_pick cannot store the put-down pixel | `automatic_pick.launch.py` of the package example with `debug:=place` | Hiwonder's code |
| [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md) | After START a later button on the gamepad can start the legs | `/joystick_control` | Hiwonder's code |
| [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md) | The keyboard program goes on running after Ctrl-C, and the robot goes on stepping | `teleop_key_control` | Hiwonder's code |
| [rebuild/gamepad-and-keyboard-programs.md](../rebuild/gamepad-and-keyboard-programs.md) | After an arrow key the keyboard program swallows the next two keys, Ctrl-C included | `teleop_key_control` | Hiwonder's code |
| [rebuild/large-model-programs-walking-and-seeing.md](../rebuild/large-model-programs-walking-and-seeing.md) | A spoken walk with several parts is cut short | `llm_control_move` | inferred |
| [rebuild/large-model-programs-walking-and-seeing.md](../rebuild/large-model-programs-walking-and-seeing.md) | vllm_track goes on stepping when it has lost its object | `vllm_track` | inferred |
| [rebuild/large-model-programs.md](../rebuild/large-model-programs.md) | A spoken program can stop listening for good | all programs of `large_models_examples` that take spoken orders | inferred |
| [rebuild/maker-libraries-picture-helpers.md](../rebuild/maker-libraries-picture-helpers.md) | The hand point finder mixes up two hands | the class HandLandmark of `app.model.hand_landmark` | Hiwonder's code |
| [rebuild/maker-libraries.md](../rebuild/maker-libraries.md) | Some shared helper functions do not do what they promise | `loginfo`, `plot_one_box`, `bgr8_to_jpeg`, `show_faces` and `warp_affine` of `sdk.common` | Hiwonder's code |
| [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Mapping takes only scans that are as long as its first one | `slam_toolbox`, 2-D mapping | inferred |
| [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Two programs answer the button Save Map | the desktop icon SLAM, service `/slam_toolbox/save_map` | inferred |
| [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | After a goal the legs probably go on stepping | navigation | inferred |
| [rebuild/mapping-and-navigation-setup.md](../rebuild/mapping-and-navigation-setup.md) | Mapping and navigation do not work under a robot's name | `HOST` in `.typerc` other than `/` | inferred |
| [rebuild/servo-program.md](../rebuild/servo-program.md) | An angle sent back unchanged can move a servo by one count | `/servo_controller` with the units `rad` and `deg` | Hiwonder's code |
| [rebuild/servo-program.md](../rebuild/servo-program.md) | A position that is not a number ends the servo program | `/servo_controller` | Hiwonder's code |
| [rebuild/servo-program.md](../rebuild/servo-program.md) | The servo program's launch file fails when need_compile is True | `servo_controller.launch.py`, and with it the normal start | Hiwonder's code |
| [rebuild/stored-motion-files.md](../rebuild/stored-motion-files.md) | A broken motion file blocks all later stored motions | `/controller/run_actionset` and every program that plays stored motions | Hiwonder's code |
| [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Every spoken order needs the wake word, although the program says otherwise | `/asr_node` with the six-microphone array | Hiwonder's code |
| [rebuild/voice-programs.md](../rebuild/voice-programs.md) | Every wake word and every unknown word sends a velocity of zero | `/voice_control_move`, `/controller/cmd_vel` | Hiwonder's code |
| [software/configuration.md](../software/configuration.md) | Several settings are never read | `LIDAR_TYPE`, the launch arguments `lidar_frame` and `init`, and `goal_time` and `min_velocity` of the trajectory controllers | Hiwonder's code |
| [software/configuration.md](../software/configuration.md) | The Apply button of the maker's settings program probably does nothing | the maker's settings program (Tool) | inferred |
| [software/configuration.md](../software/configuration.md) | The rule that should keep ModemManager off the control board has a typing error | `/etc/udev/rules.d/99-ttyACM0.rules` | inferred |
| [software/ros2-workspace.md](../software/ros2-workspace.md) | Some supplied programs cannot start in the container | `llm_control.py`, `tracker.py`, and `led.py` and `button.py` of the package sdk | inferred |
| [software/scripts.md](../software/scripts.md) | The first tab of the Navigation icon holds a broken command | `/home/ubuntu/software/navigation.sh` | inferred |
| [software/scripts.md](../software/scripts.md) | The SLAM and Navigation icons can stop their own programs | `slam.sh` and `navigation.sh` in `/home/ubuntu/software` | inferred |
<!-- END GENERATED -->

</details>

How this is known: the three sensor defects were measured. The uncaught errors and the listening twice were read in Hiwonder's code and not
provoked on the robot. The stepping after navigation and in object following is inferred. In the table "inferred" marks an entry that was reasoned and still needs a check.

## Works as built, but not as you would expect

The entries of the second kind are not broken. They follow from how the robot is built, so a program of your own has to allow for them,
and the Workaround column says how. Two of them matter on every walk:

- The lidar reports nothing from a third of the circle, behind the robot, because the maker's launch file (the file that starts the lidar's
  program) tells it to leave this part out. So do not walk backward on the strength of the lidar.
- The control board holds the last position when the computer stops, so a halted robot still stands under power. Bring it onto a support before
  you halt the computer, and switch it off at the power switch afterwards.

How this is known: Hiwonder's code for the lidar, Hiwonder's firmware file for the control board.

Look through the rest once, and come back when a value or a reply makes no sense:

<!-- BEGIN GENERATED table file=data/problems.yaml columns=page,title,workaround,known_by where=kind:by-design sort=page notes=no -->
| Page | Title | Workaround | Known by |
|---|---|---|---|
| [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) | The control board library hands out old reports and drops new ones | Read often, or read once and throw the first value away. | Hiwonder's code |
| [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) | The control board does not notice when the computer goes silent | Bring the robot onto a support before you end the programs or halt the computer; switch it off at the power switch afterwards. | Hiwonder's firmware file |
| [api/maker-applications.md](../api/maker-applications.md) | The object detection example shows nothing until it is switched on | Call `ros2 service call /yolo/start std_srvs/srv/Trigger` in the container. The launch file for your own models, `yolo_detect_demo.launch.py`, starts switched on. | Hiwonder's code |
| [api/manipulator.md](../api/manipulator.md) | The arm position service replies success even without a solution | Test whether `pulse` is empty, then send the positions yourself on `/servo_controller`. | Hiwonder's code |
| [api/sensor-interfaces.md](../api/sensor-interfaces.md) | The odometry topic does not follow the walking | Do not use `/odom` for distance walked; count steps or use the lidar. | Hiwonder's code |
| [api/sensor-interfaces.md](../api/sensor-interfaces.md) | Depth pictures are labeled mono16 | Take the picture without conversion (for example `passthrough` in `cv_bridge`) and treat the numbers as millimeters. | measured |
| [api/servo-control.md](../api/servo-control.md) | Joint and servo state topics report commands, not measurements | Read the servos through the control board with the robot's programs stopped, or ask the service `/ros_robot_controller/bus_servo/get_state` for the position only; read the hazard on servo state requests first. | Hiwonder's code |
| [api/using-display-and-controls.md](../api/using-display-and-controls.md) | A text on the display stays, or is overwritten once | Write after the start beep. To clear a line, send an empty text to it. | Hiwonder's code |
| [api/walking.md](../api/walking.md) | One step carries the robot further than the stride | Measure the distance for the stride you use and on the floor you use, or check it with the lidar. | measured |
| [hardware/computer-supply.md](../hardware/computer-supply.md) | A supply that is too weak for the computer shows only in the kernel log | Count the lines with `dmesg \| grep -c 'OC ALARM'`. If they go on, take a stronger supply or a shorter cable, or lighten the load, before you write much to the memory card. | measured |
| [hardware/control-board.md](../hardware/control-board.md) | The driver offers motors, hobby servos and a radio receiver that the board does not have | Do not use them; only the 24 bus servos exist. | Hiwonder's schematic |
| [hardware/depth-camera.md](../hardware/depth-camera.md) | One slow reader can slow every camera stream | Do not subscribe to the full pictures or the points from a second computer. Shrink or compress them in a program on the robot, and send that. If all camera topics are slow at once, end the readers one by one and watch the rate with `ros2 topic hz`. | inferred |
| [hardware/imu.md](../hardware/imu.md) | The raw turning rate is not zero at rest | Use `/imu_corrected` or `/imu`, or subtract the mean of a few seconds at rest. Take that mean anew at every start and whenever the robot rests, because the offset moves by up to 0.4 degrees per second. | measured |
| [hardware/imu.md](../hardware/imu.md) | Turns faster than 64 degrees per second are cut off | Do not add up turning rates over a quick turn. Walking stays below the limit: the largest rate recorded in it was about 45 degrees per second. After the robot was picked up or knocked, take the heading anew, for example from the lidar. | Hiwonder's firmware file |
| [hardware/lidar.md](../hardware/lidar.md) | The lidar reports nothing behind the robot | Test every reading with a function such as `isfinite`. Do not walk backward on the strength of the lidar. | Hiwonder's code |
| [hardware/lidar.md](../hardware/lidar.md) | The lidar driver can drop thin or dark objects nearer than 5 m | Do not rely on the lidar alone to avoid thin objects. No parameter switches the filter off. | inferred |
| [hardware/sound.md](../hardware/sound.md) | The setting on the examined robot names another voice unit than its kit holds | Choose the WonderEcho Pro in the maker's settings program, or set `MIC_TYPE` to `WonderEchoPro`, and start the robot's programs again. From then on the robot walks on spoken words. | Hiwonder's code |
| [rebuild/app-programs-kick-gestures-actions.md](../rebuild/app-programs-kick-gestures-actions.md) | While it searches for the ball the robot steps on the spot | Call `/intelligent_kick/set_running` with false when the ball has been kicked. In a rebuild send no velocity in a search but one standard stance at its beginning, also in the first search. During a kick, hold it back until the kick is over; it would pull the leg back. | Hiwonder's code |
| [rebuild/file-formats.md](../rebuild/file-formats.md) | A stored map comes back without its unknown places | Set `free_thresh` in the map's text file to 0.19. | inferred |
| [software/configuration.md](../software/configuration.md) | Another USB serial device can take over the name /dev/rrc | Do not plug in a second device of this kind, or make the rule match the USB identity of the control board. | inferred |
| [software/container.md](../software/container.md) | ROS 2 does not run on the computer's own system | Run every ROS command inside the container (software/container.md gives the exact command). | measured |
| [software/container.md](../software/container.md) | Python in the container reports one OpenCV version and loads another | Print `cv2.__version__` in your own program, and do not judge by `pip list`. | measured |
| [software/container.md](../software/container.md) | As shipped, no program in the container can use the graphics processor | Give the program the computer's own library files of the folder of the same name, and start it with group 44 (software/container.md, section "No graphics processor as shipped"). PyTorch and OpenCV in the container are built without CUDA and stay on the main processor. | measured |
| [software/operations.md](../software/operations.md) | The maker's stop script ends every program with "ros" in its command line | Keep those letters out of the path and arguments of anything that must survive the stop. | Hiwonder's code |
| [software/startup.md](../software/startup.md) | The clock is wrong for a while after the start | Wait for the network before you start a recording, and measure durations with a clock that does not jump (`time.monotonic()` in Python). | inferred |
| [software/storage-and-boot.md](../software/storage-and-boot.md) | Replacing the kernel file on the memory card may change nothing | After a kernel update compare `uname -v` with what you installed. Another kernel can be started from a card without a change to the built-in memory, by a handover with `kexec` (software/storage-and-boot.md, section "Start another system from a second card"). | measured |
<!-- END GENERATED -->

## Errors in the maker's documents

Sometimes the robot is right and the text about it is wrong. In these places the maker's manual, a protocol document or a comment in the code says something
that the robot, or another of the maker's own sources, contradicts. Look here before you follow a step of the manual, and
do what the Workaround column says instead.

<!-- BEGIN GENERATED table file=data/problems.yaml columns=page,title,workaround,known_by where=kind:maker-document-error sort=page notes=no -->
| Page | Title | Workaround | Known by |
|---|---|---|---|
| [api/servo-bus-protocol.md](../api/servo-bus-protocol.md) | The servo protocol document gives two numbers for reading the offset | Use 19, the number that the control board's published firmware sends. | Hiwonder's document |
| [api/walking.md](../api/walking.md) | Program listings in the manual swap the gait numbers | Use 1 for ripple and 2 for tripod. | Hiwonder's document |
| [hardware/expansion-board.md](../hardware/expansion-board.md) | The button test in the manual changes the network | Press KEY1 only when you want the hotspot back, and set up the Wi-Fi again afterwards. | Hiwonder's document |
| [hardware/power.md](../hardware/power.md) | A comment in the maker's library gives the battery value a wrong unit | Read it as millivolts; 11031 means 11.031 V. | measured |
| [hardware/sound.md](../hardware/sound.md) | The microphone lesson prints a misspelled argument | Write `enable_setting:=true`. | Hiwonder's document |
| [software/operating-system.md](../software/operating-system.md) | The manual gives the wrong operating system for the Jetson Nano version | Trust the robot. See software/software-stack.md. | measured |
| [software/startup.md](../software/startup.md) | The beep at the start is only a timer | Judge the start by the topics and services that are there, not by the beep. | Hiwonder's code |
<!-- END GENERATED -->

Two rows change what the robot does. Comments in several listings of the manual swap the two gaits (the patterns in which the legs step), so a program that trusts
them walks in the other one: 1 is ripple and 2 is tripod. And the button test is more than a test, because it
sets up the network anew.

How this is known: the gait numbers stand right in the manual's own text and in Hiwonder's code; the effect of the button was read in Hiwonder's code.

## Sources that disagree

On these last points two sources say different things, and it is not settled which holds for your robot. They matter mostly when you buy a
spare or a cable, or copy the maker's public code. Where to find the maker's documents, and which of them are about another board, is
on [the maker's material](maker-material.md).

<!-- BEGIN GENERATED table file=data/problems.yaml columns=page,title,workaround,known_by where=kind:sources-disagree sort=page notes=no -->
| Page | Title | Workaround | Known by |
|---|---|---|---|
| [api/using-display-and-controls.md](../api/using-display-and-controls.md) | The light may blink with other times than you ask for | Do not use the light as the only sign for something that matters until you have seen it blink as asked. Test: 0.1 seconds on, 0.9 seconds off, 3 times. | inferred |
| [hardware/computer.md](../hardware/computer.md) | The manual leaves open which small USB socket the computer has | Look at the socket before you buy a cable. | Hiwonder's document |
| [hardware/computer.md](../hardware/computer.md) | The computer calls its carrier board NVIDIA's, but the card slot speaks against it | Do not rely on NVIDIA's drawings of its carrier board until the board has been looked at. | measured |
| [hardware/lidar.md](../hardware/lidar.md) | The maker's sources name two different lidar models | None needed for software; count the readings of each scan instead of assuming a number. The label on the examined unit will settle the model. | Hiwonder's document |
| [hardware/servos.md](../hardware/servos.md) | The maker states two supply voltages for the HX-12H servo | Ask the seller for the 9 to 12.6 V version when you buy a spare. | Hiwonder's document |
| [software/ros2-workspace.md](../software/ros2-workspace.md) | The maker's public code differs from the code on the robot | Do not copy the public code over the robot's: the public object detection needs `tensorrt`, which the container lacks, and calibration files would be overwritten. Look at the robot's own file before you rely on a detail. | measured |
<!-- END GENERATED -->

The servo row can cost you a part. The servo sockets of this robot carry battery voltage, so the version for 6 to 8.4 V
is the wrong one for it.

How this is known: Hiwonder's schematic for the servo sockets, Hiwonder's documents for the two voltages.

## Reference

When a title above matches what you see, its complete entry is here, under the same title. It says what is affected, what you see, why it happens if that is known, what to
do, and what the entry rests on.

<details>
<summary>Defects: the 83 complete entries</summary>

<!-- BEGIN GENERATED problems kind=defect -->
### Camera pictures stop arriving after some minutes

- **Affects:** depth camera topics
- **What you see:** Programs receive fewer and fewer color and depth pictures and, after some minutes, none; small messages such as the camera's calibration keep arriving.
- **Why:** A color picture (0.77 MB) is larger than, and a depth picture (0.51 MB) about as large as, the shared-memory block of about 0.5 MB that the camera program's messaging library (Fast DDS) uses by default, so pieces are discarded. Why the loss grows to total is not explained. (inferred)
- **What to do:** Start the camera program again with a Fast DDS settings file that asks for a 64 MB block (software/operations.md, section "Restart the camera program with larger shared memory").
- **Known by:** measured
- **Evidence:** pending: recordings and notes of 2026-12-28

### The camera drops off USB and comes back

- **Affects:** all pictures of the depth camera
- **What you see:** No picture comes for about 2 seconds. The maker's driver prints `DeviceConnectedCallback type:2` and once `Get frames error,139280`, and then goes on.
- **Why:** Not known. It happened under the maker's system and under another one with another kernel, so the maker's system alone is not the cause. Most losses fell into times when somebody was handling the robot, three while the arm moved or the robot turned on the spot. So a loose plug or a strained cable at the camera is suspected (inferred); nobody has looked. The camera itself probably kept running, because the counter of its starts read the same before and after the two losses under the maker's system (inferred).
- **What to do:** Look at both plugs of the camera's cable, with the robot switched off, and see that the arm does not pull at it. With the maker's driver there is nothing to restart: pictures came again 2.0 and 2.3 seconds after the two losses seen. Let your program bear such a gap. A program of your own on the camera's library must ask for this recovery, or close the camera and open it again (rebuild/lidar-and-camera-camera-driver.md, section "When the camera drops off USB").
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-camera-lost-on-usb/driver-output.txt](../evidence/2026-12-28-camera-lost-on-usb/driver-output.txt); [evidence/2026-12-28-camera-start/driver-output.txt](../evidence/2026-12-28-camera-start/driver-output.txt); [evidence/2026-12-31-camera-lost-on-usb/kernel-all-losses.txt](../evidence/2026-12-31-camera-lost-on-usb/kernel-all-losses.txt); [evidence/2026-12-31-camera-lost-on-usb/robot-at-the-losses.csv](../evidence/2026-12-31-camera-lost-on-usb/robot-at-the-losses.csv)

### A message on /joint_controller breaks the servo program

- **Affects:** `/joint_controller`
- **What you see:** By the code a message with a known joint name moves nothing and ends `/controller_manager`, the program that all walking and arm commands pass through.
- **Why:** The program calls its own function with a servo ID and a position where that function expects a time and a list. The error is not caught.
- **What to do:** Do not publish there. Use `/servo_controller`. The joint slider window that `robot_description.launch.py` can start sends to this topic too.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/controller_manager.py, functions joint_controller_callback and main; [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor; [maker-code](references.md#maker-code) src/simulations/rospider_description/launch/robot_description.launch.py, remappings

### A wrong pose name ends the walking program

- **Affects:** `/controller/set_pose_1`, `/step_controller/cmd_param`
- **What you see:** By the code a request on `/controller/set_pose_1` with an unknown pose name gets no error reply but ends the program `/controller`. A valid name gets its reply before the robot has moved. A message on `/step_controller/cmd_param` with an unknown name ends `/controller` and `/perform_actions`.
- **Why:** The error branch of the service writes to a reply field `msg`, which does not exist (the field is `message`), and that raises a second error that nothing catches. The topic's program looks the name up without catching the error at all.
- **What to do:** Send only names that the page on walking lists, and do not take the reply as a sign that the pose is reached.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, functions set_pose1_callback and main; [maker-code](references.md#maker-code) src/driver/kinematics_msgs/srv/SetPose1.srv; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, functions set_build_in_pose and cmd_param_callback; robot:/home/ubuntu/ros2_ws/src/app/app/perform_actions.py, function main; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### A foot position out of reach ends the walking program

- **Affects:** `/controller/set_leg_absolute`, `/controller/set_leg_relatively`
- **What you see:** By the code a point that the leg cannot reach, or a leg number outside 1 to 6, ends the program `/controller`. The robot then stands but no longer answers walking or body commands.
- **Why:** The leg calculation raises an error, and nothing in these two functions catches it.
- **What to do:** Check the leg number, and change a foot position in small steps from a known stance. If it happened, support the robot and start its programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, functions set_leg_absolute_callback, set_leg_relatively_callback and main; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function set_leg_position; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### The arm trajectory action does not move joint5

- **Affects:** `/arm_controller/follow_joint_trajectory`
- **What you see:** By the code a trajectory for the arm moves joints 1 to 4 only; positions given for `joint5` (servo 23) are dropped without a message.
- **Why:** The settings file of the servo program lists `joint4` twice and `joint5` not at all.
- **What to do:** Move servo 23 through `/servo_controller`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/config/servo_controller.yaml, arm_controller; [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback

### The trajectory actions refuse to be canceled

- **Affects:** the three `follow_joint_trajectory` actions
- **What you see:** By the code a cancel request is refused, no progress is sent, and success is reported when the time is over, whether or not the servos got there.
- **Why:** The maker's program does not tell the ROS library to accept cancel requests, and the library's default is to refuse them.
- **What to do:** Send short trajectories, and read the servos if you need to know where they are.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, class JointTrajectoryActionController; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/action/server.py, function default_cancel_callback

### An angle sent back unchanged can move a servo by one count

- **Affects:** `/servo_controller` with the units `rad` and `deg`
- **What you see:** By the code, if you read a joint angle from `/controller_manager/joint_states` and send it back in `rad`, 499 of the 1001 positions come out one count lower.
- **Why:** The servo program cuts off the fraction of a count instead of rounding, and the angle in the message has only 32 bits.
- **What to do:** Send whole counts with the unit `pulse` when a position must be kept exactly.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/joint_position_controller.py, function pos_rad_to_pulse; [maker-code](references.md#maker-code) src/driver/servo_controller_msgs/msg/ServoPosition.msg

### A position that is not a number ends the servo program

- **Affects:** `/servo_controller`
- **What you see:** By the code a position of NaN (not a number) on `/servo_controller`, or an infinite one in counts, ends `/controller_manager`, and with it all control of legs and arm. A `duration` of NaN passes the servo program and ends the board driver `/ros_robot_controller` instead.
- **Why:** Turning such a value into a whole number raises an error that nothing catches; the limits of `duration` are two comparisons, and NaN is neither below nor above them.
- **What to do:** Test every computed position and time with a function such as `isfinite` before you publish it.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class MultiThreadedExecutor

### A broken motion file blocks all later stored motions

- **Affects:** `/controller/run_actionset` and every program that plays stored motions
- **What you see:** By the code, after an attempt to play a file with the ending `.d6a` that is no database or lacks the table `ActionGroup`, the same program plays no stored motion any more, and the name `stop` does not help.
- **Why:** The player marks itself as busy before it opens the file, and an error on opening leaves the mark in place. It has also said false on `/action_complete` by then and never says true, and the walking program starts no motion while the last word is false.
- **What to do:** Check a new file with the reader on the page about stored motion files before you play it. To recover, start the robot's programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action

### The servo program's launch file fails when need_compile is True

- **Affects:** `servo_controller.launch.py`, and with it the normal start
- **What you see:** By the code, with `need_compile` set to `True` the launch file stops with an error, so the servo program does not start. The robot is shipped with `False`.
- **Why:** The file calls a function that it does not import.
- **What to do:** Leave `need_compile` at `False`, or import `get_package_share_directory` from `ament_index_python.packages` in the file.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/launch/servo_controller.launch.py

### The arm position service turns the wrist by the value of resolution

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code a request with `resolution` 1.0 gives 504 instead of 500 for servo 23 and an `rpy` that begins with 1.0. The step of the search stays 1 degree, whatever you send.
- **Why:** The service hands the value over as the fourth argument of the maker's calculation, which is the roll of the gripper; the step is the fifth.
- **What to do:** Send `resolution` 0.0, or set servo 23 yourself.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target; [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik

### The arm calculation is wrong when the wrist stands over the turning axis

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code, for a place about 0.167 m from the axis of servo 19 with a level gripper, the answer can hold 500 for servo 19 although the place lies to the side, or the search takes another pitch. Example: 0.16686, 0.01, 0.33 gives 500 instead of 514, so the gripper ends 1 cm beside the place.
- **Why:** If servo 22 comes within 1 mm of that axis, the calculation sets the turning angle to 0 or drops the solution.
- **What to do:** Check the answer with `/arm_kinematics/set_joint_value_target`, or ask for a place 1 cm nearer or farther.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, functions getTheta1 and getTheta2

### For a few exact places the arm calculation answers 0 for servo 20

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** By the code, a place that needs the lower part of the arm exactly level and pointing back can get 0 for servo 20 although 875 is right. Example: 0.08686, 0, 0.275 with pitch 0. Sent to the servos, the lower part of the arm would point ahead and down instead of back.
- **Why:** The calculation takes a turn of +180 degrees for servo 20, which is outside its range, instead of the equal one of -180 degrees, and the service then limits the position -625 to 0.
- **What to do:** Before you send positions, hand them to `/arm_kinematics/set_joint_value_target` and compare the place with the one you asked for. Otherwise ask for a place 1 mm higher or lower.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function getTheta2; [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target

### A request with too few numbers ends the arm calculation

- **Affects:** `/arm_kinematics/set_pose_target`, `/arm_kinematics/set_joint_value_target`, `/arm_kinematics/get_current_pose`
- **What you see:** By the code fewer than three numbers in `position`, two in `pitch_range` or five in `joint_value` end the program `/arm_kinematics`, and so does `get_current_pose` before the first servo state. The dances and the examples then wait for answers without end.
- **Why:** The error is not caught in the service, and ROS 2 passes it on to the main program.
- **What to do:** Check the length of every list before you send it. If it happened, start the robot's programs again.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode; [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/executors.py, class SingleThreadedExecutor

### Relative posture messages cannot shift the body sideways

- **Affects:** `/controller/pose_transform_euler`
- **What you see:** By the code a shift ahead of 0.6 mm or more, or sideways of 0.14 mm or more, is set to zero. Only height and tilt can be changed.
- **Why:** The limits 0.60 and 0.14 look like meters, but the shifts are in millimeters. (inferred)
- **What to do:** Use `/controller/set_pose_euler`, whose shifts are not limited; read the hazard on its height first.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback

### Turning while walking does not follow the numbers

- **Affects:** `/controller/traveling`, `rotation` together with `stride` or `direction`
- **What you see:** By the code a walk with a `rotation` other than 0 keeps only the part of its `direction` that points ahead or back: with pi/2 the feet rise and fall and the robot stays where it is. A turn on the spot with `direction` pi goes the other way. And with a stride, `rotation` is not an angle: 0.2 turns by about 3.5 degrees a step and 1.0 by about 17.
- **Why:** The maker's compiled leg library multiplies the way of each foot by the cosine of the direction as soon as there is a turn, and mixes the turn in as a share.
- **What to do:** Walk straight and turn on the spot in separate commands, and leave `direction` at 0 when you turn.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so, function set_step_mode at 0xA7B4

### A counted ripple walk ends with one foot in the air

- **Affects:** `/controller/traveling`, `gait` 1
- **What you see:** By the code the rear right foot (for directions from pi on the front left one) stays lifted by the step height after the last step of a walk with `gait` 1.
- **Why:** The cycle of the ripple gait begins and ends with that foot at the top of its way, and the walking program sends nothing after the last position.
- **What to do:** After a ripple walk send a `Traveling` message with `gait` 0 or -2 and a `time` above 0; it puts the foot down.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/controller/move.py, function MovingGenerator; [maker-code](references.md#maker-code) src/driver/kinematics/kinematics/kinematics.so, step table at 0x48E4C

### The setting odom_enable ends the walking program

- **Affects:** `/controller`, parameter `odom_enable`
- **What you see:** By the code `/controller` ends within a moment of its start when `odom_enable` is true. The robot then answers no walking command.
- **Why:** The position begins as whole numbers, and the message field takes only floating-point numbers. The error is not caught.
- **What to do:** Leave the setting at false, as the maker does.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/controller/move_controller.py, function odometry_publish; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function __init__; [ros2-rosidl-python-source](references.md#ros2-rosidl-python-source) rosidl_generator_py/resource/_msg.py.em, the check of a floating-point field

### The reported angle of the right middle hip has the wrong sign

- **Affects:** `coxa_RM_joint` (servo 12) in the joint state topics and in `/tf`
- **What you see:** When the right middle hip turns, its reported angle and the drawn leg should turn the other way than the real leg.
- **Why:** The settings of the servo program give this hip the opposite direction from the other five, while the walking code gives all six the same.
- **What to do:** Reverse the sign of this joint in your own program after you have checked it on the robot.
- **Known by:** inferred
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/config/servo_controller.yaml, coxa_RM_joint; [maker-code](references.md#maker-code) src/driver/kinematics/kinematics/config.py, coxa_joint_RM; robot:/home/ubuntu/software/actionset_editor/ActionGroups/go_forward_high.d6a; [cosmo0511-rospider-measurements](references.md#cosmo0511-rospider-measurements) section 2; [maker-code](references.md#maker-code) src/simulations/rospider_description/meshes/body/base_link.STL; [evidence/2026-12-31-hip-joint-signs/ordered-and-by-lidar.csv](../evidence/2026-12-31-hip-joint-signs/ordered-and-by-lidar.csv)

### The foot frame of the right middle leg is misplaced in the robot model

- **Affects:** frame of the foot `end_RM`
- **What you see:** In the robot model the foot point of the right middle leg lies about 16 mm to one side and 4.5 mm nearer to the knee than those of the other right legs.
- **What to do:** Use the values of the right front or right rear leg for it.
- **Reported to Hiwonder:** https://github.com/Hiwonder/ROSpider/issues/1
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/simulations/rospider_description/urdf/rospider_description.csv, rows end_RM and end_RR; [maker-code-issue-1](references.md#maker-code-issue-1)

### Reports from the control board can end for good after five quiet seconds

- **Affects:** `/ros_robot_controller` and the control board library
- **What you see:** If the control board sends nothing for 5 seconds, battery, motion sensor, button and gamepad messages stop and do not come back, even when the board sends again. Commands to the servos still go out.
- **Why:** After an empty read the receiving thread tries to start itself again, which Python refuses, and so it ends.
- **What to do:** Start the robot's programs again. A corrected version was offered to the maker.
- **Reported to Hiwonder:** https://github.com/Hiwonder/ROSpider/pull/2
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task; [maker-code-pull-request-2](references.md#maker-code-pull-request-2)

### One report that the board driver does not understand ends all of its messages

- **Affects:** `/ros_robot_controller`: the topics battery, imu_raw, joy, button and sbus
- **What you see:** After a button report with an event number that is not one of the eight known ones, a report with a wrong number of bytes, or a radio report with the signal lost, all five topics stop. Commands to the servos still go out.
- **Why:** All five topics are published by one thread. Such a report raises an error that nothing catches, and the thread ends.
- **What to do:** Start the robot's programs again. In a program of your own drop a report that does not fit and go on; for a lost radio signal publish the library's stand-in values as numbers with a decimal point (0.0, not 0), which the message accepts.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions get_button, get_battery and get_sbus; [ros2-rosidl-python-source](references.md#ros2-rosidl-python-source) rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers

### A message that changes a servo's ID sends its other settings to the old ID

- **Affects:** `/ros_robot_controller/bus_servo/set_state`
- **What you see:** If one entry holds a new ID and also an offset, a limit, a position or a stop, only the ID changes. The rest reaches no servo, or another servo that has the old ID.
- **Why:** The driver sends the new ID first and addresses every other command of the entry to the ID that the servo had before.
- **What to do:** Send the new ID in a message of its own, and everything else in a second message with the new ID.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state

### Reading a servo has no time limit

- **Affects:** the control board library's servo reads
- **What you see:** If the reply to a servo read is lost, or reception is switched off, the call never returns, and every later servo read waits behind it.
- **Why:** The library waits for the reply without a time limit while it holds a lock.
- **What to do:** Do the reads in a separate process that you can end.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack

### Button messages seldom report the click

- **Affects:** `/ros_robot_controller/button`
- **What you see:** A press of K1 or K2 gives state 1. State 0, the click, should reach the topic only now and then.
- **Why:** The board sends the release and the click right after each other; the library keeps only the first and passes on only the second. (inferred)
- **What to do:** Build on state 1.
- **Known by:** inferred
- **Evidence:** [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x0800F5A8; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_key and get_button

### The motion sensor sent nothing while the board ran from the USB cable

- **Affects:** `/ros_robot_controller/imu_raw` and everything made from it
- **What you see:** On 2026-12-29, with the control board fed only by the USB cable, no motion message came in 8 seconds while battery and gamepad messages did. On battery the sensor worked, both on 2026-12-28 and again from 2026-12-30 on. Without it `/imu` and `/odom` are silent too.
- **Why:** The firmware may have failed to set up the sensor at the start. (inferred)
- **What to do:** Check that `/ros_robot_controller/imu_raw` sends before you rely on it. If it does not, support the robot, switch it on and start it from the battery; the examined sensor sent again after such a start. Whether the button RST brings it back has not been tried.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topics /ros_robot_controller/imu_raw, /imu, /odom, /ros_robot_controller/battery; pending: reading of 2026-12-28, control-board.json, packets per second; [evidence/2026-12-30-motion-sensor-at-rest/after-two-starts.txt](../evidence/2026-12-30-motion-sensor-at-rest/after-two-starts.txt); [evidence/2026-12-30-motion-sensor-rate/packets.csv](../evidence/2026-12-30-motion-sensor-rate/packets.csv)

### With the power switch off the control board can send nothing at all

- **Affects:** `/ros_robot_controller` and every program that reads the control board
- **What you see:** With the switch off and the computer on a supply of its own, `/dev/rrc` is there, but the control board sends not one byte: no battery, motion sensor or gamepad message, and no servo answers. It is not always so: earlier on 2026-12-29 the board still reported 3410 to 3484 mV in this state. A reset through RTS and DTR, switching the board's USB device off and on, and taking the computer's supply away until the board's lights went out did not help. The button RST was not tried.
- **Why:** unknown (read it from the robot while it is switched on)
- **What to do:** Do not take the board or its cable for broken. Support the body and the arm, switch the robot on, start the computer, and look again; the examined board answered after each start with the switch on.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-control-board-on-usb-power/readings.txt](../evidence/2026-12-29-control-board-on-usb-power/readings.txt)

### Inside a smooth closed wall the lidar driver can lose whole scans

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** Every other scan is missing, and the ones that come hold about 100 readings in place of 500. With a lidar of 450 readings a turn no scan comes at all. If single points are 5 m away or more, scans come that hold only these.
- **Why:** When the points nearer than 5 m lie close to their neighbors all the way round, the driver's filter takes them for one group, joins the group with itself and then removes it.
- **What to do:** None needed so far: the robot's own parts break the ring, and in 4443 recorded scans it did not happen. Check the number of readings in each scan. For a driver of your own see rebuild/lidar-and-camera-lidar-driver.md.
- **Known by:** inferred
- **Evidence:** [ldrobot-ldlidar-ros2-source](references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/filter/tofbf.cpp, NearFilter; [ldrobot-ldlidar-ros2-source](references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/dataprocess/lipkg.cpp, AssemblePacket; pending: reading of 2026-12-28, the recordings of the three walks, topic /scan_raw, number of readings

### The color camera frame is published with two different places

- **Affects:** frame `rgb_camera_link`
- **What you see:** Two programs can disagree by about 10 mm about where the color camera sits.
- **Why:** The camera driver publishes the frame relative to `depth_camera_link` with the camera's own calibration, and the maker's launch file publishes it again relative to `depth_cam_link` with no offset. Each listening program keeps the message that reached it last.
- **What to do:** Do not look this frame up. Do not use the driver's offset as it stands either: by the camera's drawing the color lens lies 10 mm to the right of the infrared lens in the picture's direction, and the driver publishes 10 mm to the left (inferred). In a rebuild publish one frame for both (rebuild/lidar-and-camera-integration.md).
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /tf_static, publishers; pending: reading of 2026-12-28, camera-restarted.log, Ir to Rgb Extrinsic; robot:/home/ubuntu/ros2_ws/src/peripherals/launch/include/aurora930_launch.py; [ros2-geometry2-source](references.md#ros2-geometry2-source) tf2/src/static_cache.cpp, insertData

### The lens values published for the depth picture belong to another lens

- **Affects:** `/depth_cam/depth/camera_info`
- **What you see:** Points worked out from the depth picture with the values of `/depth_cam/depth/camera_info` are off by about 13 rows, about 1.8 degrees up or down on the examined camera.
- **Why:** The camera lines the depth picture up with the color picture (`align_mode`), but the driver goes on publishing the infrared lens's values beside it. The first points of three stored messages of `/depth_cam/points2` fall on whole pixels only with the color lens's values, and in the recordings of two walks the edges of both pictures lie on each other, not 13 rows apart.
- **What to do:** Use the values of `/depth_cam/rgb/camera_info` for the depth picture too, without lens distortion.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-camera-pictures/color-against-depth.csv](../evidence/2026-12-28-camera-pictures/color-against-depth.csv); [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topics /depth_cam/points2, /depth_cam/rgb/camera_info and /depth_cam/depth/camera_info; pending: reading of 2026-12-28, topics.json and topics-first.json, topic /depth_cam/points2; [deptrum-aurora-930-ros2-driver-source](references.md#deptrum-aurora-930-ros2-driver-source) src/ros2_device.cc function FramePublisherThread

### Setting the lidar mode parameters reports failure and can end the mode

- **Affects:** `/lidar_app/set_param`
- **What you see:** The service replies `success: false` also when it has taken the values. By the code a list that does not hold exactly three numbers ends the node.
- **Why:** The program never sets `success` to true, and unpacks the list without checking its length.
- **What to do:** Send three numbers (threshold, scan angle, speed), and judge the reply by its message: it is empty when the values were taken.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/lidar_controller.py, function set_parameters_srv_callback

### Line following turns left when it sees only part of the line

- **Affects:** `/line_following`
- **What you see:** When the line shows only in the nearest or only in the far part of the picture, the robot turns to the left although the line is straight ahead.
- **Why:** The places of the line in three bands of the picture are weighted and added, but the sum is not divided by the weights of the bands in which the line was found.
- **What to do:** In your own copy divide by the weights that were found. On the original keep the line visible in all three bands.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, class LineFollower

### Balancing can stop for good after the motion sensor was silent

- **Affects:** `/self_balancing`
- **What you see:** After balancing was switched off while the motion sensor sent nothing, switching it on again does nothing.
- **Why:** The working thread ends if no message comes for 1 second and the mode was switched off in that second. Nothing starts it again.
- **What to do:** Start the program again. In your own copy go back to waiting instead of ending the thread.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/self_balancing.py, function main

### A color chosen by name disturbs the next use of the mode

- **Affects:** `/line_following`, `/object_tracking`
- **What you see:** After `set_color` was used once, a later `enter` does not go back to picking. Until a color is chosen, line following tells the robot to take the standard stance for every picture, and object tracking does nothing.
- **Why:** `enter` empties the name of the color but not the note that a name is in use.
- **What to do:** Choose a color directly after `enter`, or call `set_target_color` with -1 and -1.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, functions enter_srv_callback and image_callback; robot:/home/ubuntu/ros2_ws/src/app/app/object_tracking.py, functions enter_srv_callback and image_callback

### Each entry into the lidar mode adds one more listener

- **Affects:** `/lidar_app/enter`
- **What you see:** After the mode was entered several times each scan is handled several times, so commands repeat and the computer works more. Leaving the mode does not end it.
- **Why:** `enter` subscribes to the scan each time, and `exit` never unsubscribes.
- **What to do:** Start the program again after many entries. In your own copy subscribe once.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/lidar_controller.py, functions enter_srv_callback and exit_srv_callback

### The answer for a named color has red and blue exchanged

- **Affects:** `get_target_color` of `/line_following` and `/object_tracking`
- **What you see:** After red was chosen by name the answer is `0,50,255`, and object tracking draws a blue ring.
- **Why:** The table of names holds blue, green, red, and the programs use it as red, green, blue.
- **What to do:** Turn the order round for a color that you chose by name. In your own copy do it in the program.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/line_following.py, function get_target_color_srv_callback; [maker-code](references.md#maker-code) src/driver/sdk/sdk/common.py, range_rgb

### Some supplied programs cannot start in the container

- **Affects:** `llm_control.py`, `tracker.py`, and `led.py` and `button.py` of the package sdk
- **What you see:** They should fail with an import error.
- **Why:** The first two import `pycuda` or `tensorrt`, the other two `Jetson.GPIO`; none of the three is installed in the container. `llm_control.py` also needs message types that the robot's workspace lacks.
- **What to do:** Use `Jetson.GPIO` on the computer itself, where it is installed. For tracking use the example `vllm_track`, which does not import these modules.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/tracker.py, imports; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/function_calling/llm_control.py, imports; [maker-code](references.md#maker-code) src/driver/sdk/sdk/led.py, imports; [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) tensorrt; pycuda and Jetson.GPIO are not in the list

### The local map of the navigation may show no obstacles

- **Affects:** navigation
- **What you see:** While the robot follows a path, obstacles that are not on the stored map may be missing from the local map.
- **Why:** In the robot's settings file the block `scan` stands beside `obstacle_layer` instead of inside it, so Nav2 uses its defaults: it listens on `/local_costmap/scan`, where nothing publishes, and even there it would keep only obstacles up to a height of 0 and clear none.
- **What to do:** Replace it by the whole `scan` block that stands inside `obstacle_layer` of the global map in the same file, indented the same way. Moving the present block is not enough: it holds only the topic and the type, so the greatest height would stay 0 and clearing off. Then look at `/local_costmap/costmap` with an object in front of the robot before you let it walk.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/navigation/config/nav2_params.yaml, local_costmap and global_costmap; [nav2-source](references.md#nav2-source) nav2_costmap_2d/plugins/obstacle_layer.cpp, max_obstacle_height

### Three depth camera examples do not use the calibration they save

- **Affects:** examples `prevent_falling`, `cross_bridge` and `object_volume_measurement`
- **What you see:** After a calibration with `debug:=true` the next start uses the old floor distance again. Two of them are meant to keep the robot from falling off an edge.
- **Why:** Each program saves its value in one file while its launch file loads another.
- **What to do:** Copy the saved number by hand: for `prevent_falling` from `example/example/config/plane_distance.yaml` to `example/config/plane_distance.yaml`, for `cross_bridge` the file `bridge_plane_distance.yaml` between the same two folders, for the volume example from `object_volume_measurement_plane_distance.yaml` to `object_classification_plane_distance.yaml`. The last file is also used by another example. Compare the loaded number with the real floor distance before you let the robot near an edge.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/prevent_falling_node.py, plane_distance; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/prevent_falling.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/cross_bridge_node.py, plane_distance; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/cross_bridge.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_volume_measurement.py; robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/object_volume_measurement.launch.py; [evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-sizes.txt) plane_distance.yaml, twice

### Several settings are never read

- **Affects:** `LIDAR_TYPE`, the launch arguments `lidar_frame` and `init`, and `goal_time` and `min_velocity` of the trajectory controllers
- **What you see:** Changing them changes nothing.
- **Why:** The maker's programs declare or export them but use fixed values or no value. The lidar launch file always starts the LD19 driver with the frame `lidar_frame`.
- **What to do:** Edit the launch file or program instead.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/.typerc, LIDAR_TYPE; [maker-code](references.md#maker-code) src/peripherals/launch/lidar.launch.py; [maker-code](references.md#maker-code) src/peripherals/launch/include/ld19.launch.py; [maker-code](references.md#maker-code) src/peripherals/launch/joystick_control.launch.py, init; [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py

### The Apply button of the maker's settings program probably does nothing

- **Affects:** the maker's settings program (Tool)
- **What you see:** After Apply the robot goes on with the old settings.
- **Why:** The program runs in the container but asks the service manager of the computer, which it cannot reach from there, to start the services again.
- **What to do:** Save, then restart the robot, or run `sudo systemctl restart start_app_node.service` on the computer with the robot supported.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/tool/main.py, class ResetServiceThread

### Two launch files name programs that are not there

- **Affects:** `kinematics_node.launch.py`, `rtabmapviz.launch.py`
- **What you see:** Each should end with the error that the program was not found.
- **Why:** The package `kinematics` has no program of its own, and the program for RTAB-Map's window is `rtabmap_viz` of the package `rtabmap_viz` in the installed version, not `rtabmapviz` of `rtabmap_ros`.
- **What to do:** The arm's position service runs from the package `arm_kinematics`, which starts with the robot. For RTAB-Map's window put the right package and program name into the launch file.
- **Known by:** inferred
- **Evidence:** [maker-code](references.md#maker-code) src/driver/kinematics/launch/kinematics_node.launch.py; [maker-code](references.md#maker-code) src/driver/kinematics/setup.py, console_scripts (empty); robot:/home/ubuntu/ros2_ws/src/navigation/launch/rtabmapviz.launch.py; [evidence/2026-12-29-computer-and-container/ros-executables.txt](../evidence/2026-12-29-computer-and-container/ros-executables.txt)

### Some shared helper functions do not do what they promise

- **Affects:** `loginfo`, `plot_one_box`, `bgr8_to_jpeg`, `show_faces` and `warp_affine` of `sdk.common`
- **What you see:** `loginfo` raises TypeError. `plot_one_box` raises NameError if no color is given. `bgr8_to_jpeg` ignores its argument `quality`. `show_faces` misplaces boxes if the two pictures differ in proportions, and `warp_affine` turns a picture that is not square about a point beside its middle.
- **Why:** A method called without its object, a module that is not imported, an argument that is not passed on, and width and height taken for each other.
- **What to do:** Always give `plot_one_box` a color, call `show_faces` only with two pictures of the same proportions, and do without the others. None of the maker's programs calls `loginfo`, `plot_one_box`, `bgr8_to_jpeg` or `warp_affine`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/sdk/sdk/common.py functions loginfo, plot_one_box, bgr8_to_jpeg, show_faces and warp_affine

### The second dance forgets a stop that comes while it turns the body

- **Affects:** `dance_2` of `/perform_actions`
- **What you see:** By the code a `stop` that arrives during the body turn, about 5 to 9 seconds after the start, ends only that turn. All servos jump to the stored pose `init_pose`, and then the dance goes on with its walks. From then on another dance can be started beside it, and both move the legs.
- **Why:** The turn is a small dance of its own inside the second one. At its end it notes that no dance runs and clears the request to stop, although the outer dance has not looked at it yet. The pose played after the stop reports true on `/action_complete`, so `/controller` passes on the next dance as well.
- **What to do:** Send `stop` a second time on `/controller/run_actionset`, about a second after the first. In a rebuild let only the outermost dance clear the request and the note.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state (inside the container); [maker-code](references.md#maker-code) src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state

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

### The kick mode can walk on after it was ended

- **Affects:** `/intelligent_kick`
- **What you see:** By the code the robot can walk on after `set_running` with false, `exit` or a missed heartbeat, although the reply says success. In a trial on a PC a velocity followed the stance in 344 of 600 tries, up to 22 ms later.
- **Why:** The thread that works on the pictures asks whether the mode is running, then waits up to 0.02 s, and then sends its velocity without asking again. If the mode is ended in between, the velocity goes out after the stance, and by the walking code it starts a walk again. A velocity that comes before the walking program has taken up the stance, within 0.02 s, is dropped.
- **What to do:** Call `/intelligent_kick/set_running` with false and, at least 0.1 s later, `/intelligent_kick/exit`: the thread is idle by then, so the second stance is the last word. In a rebuild ask again directly before sending, and let one lock cover this question with the sending, and the ending of the mode with its stance.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions main, set_running_srv_callback and exit_srv_callback (inside the container); [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, functions loop and cmd_vel

### A kick that has begun cannot be stopped

- **Affects:** `/intelligent_kick`
- **What you see:** By the code leg 1 goes through all three places of the kick, about 1.5 seconds, also after `set_running` with false, `exit` or a missed heartbeat. After `set_running` with false the robot can then still walk two steps back.
- **Why:** The kick runs in a thread of its own that never looks whether the mode is still running.
- **What to do:** Keep hands away from the left front leg for two seconds after ending the mode. Use `/intelligent_kick/exit`: it forgets the ball, so the steps back are left out. In a rebuild look at the running flag before each of the kick's steps. If the mode has ended, leave out the rest and send the stance.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions kick_ball, set_running_srv_callback and exit_srv_callback (inside the container)

### The hand point finder mixes up two hands

- **Affects:** the class HandLandmark of `app.model.hand_landmark`
- **What you see:** If one of several palms is judged not to be a hand, the points of the others are placed with the wrong box and scale. Every hand also gets the left or right mark of the first.
- **Why:** The maker's copy sorts out the rejected hands in some of its lists only, and reads the mark of the first hand for all. The public project it comes from does neither.
- **What to do:** Take the file from the public project, or hand over one palm at a time. None of the maker's programs uses the class.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/app/app/model/hand_landmark.py; [pinto0309-hand-gesture-source](references.md#pinto0309-hand-gesture-source) section "model/hand_landmark/hand_landmark.py"

### A program for Braille displays can take the voice device's serial port

- **Affects:** `/dev/ring_mic`, voice device
- **What you see:** After the voice device is plugged in, its port /dev/ttyUSB0 appears and is gone again, `/dev/ring_mic` is missing, and voice control does not start.
- **Why:** The Ubuntu package brltty takes serial chips of the kind that the voice devices use (CH340) for a Braille display. It is installed on the examined robot. (inferred)
- **What to do:** Remove the package brltty from a new system, because Ubuntu's desktop brings it. On a robot that shows this, remove the package, load the device rules again and plug the device in once more. Not tried on the examined robot.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-ring-microphone-lesson](references.md#maker-ring-microphone-lesson) page 56

### The rule that should keep ModemManager off the control board has a typing error

- **Affects:** `/etc/udev/rules.d/99-ttyACM0.rules`
- **What you see:** Nothing was noticed. ModemManager may try the control board's port when the board is found.
- **Why:** The line that sets ID_MM_PORT_IGNORE ends in a stray digit and quotation mark, so udev should refuse it. The copy in the driver's folder of the workspace is correct.
- **What to do:** Correct the end of the line to one quoted 1, then run `sudo udevadm control --reload` on the computer.
- **Known by:** inferred
- **Evidence:** robot:/etc/udev/rules.d/99-ttyACM0.rules; robot:/home/ubuntu/ros2_ws/src/driver/ros_robot_controller/scripts/99-ttyACM0.rules

### The first tab of the Navigation icon holds a broken command

- **Affects:** `/home/ubuntu/software/navigation.sh`
- **What you see:** One of the four tabs should end at once with a message about an unmatched quotation mark.
- **Why:** The closing quotation mark of its inner command is missing. The other three tabs are written correctly and do not depend on it.
- **What to do:** Ignore the tab, or add the mark.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/navigation.sh

### The SLAM and Navigation icons can stop their own programs

- **Affects:** `slam.sh` and `navigation.sh` in `/home/ubuntu/software`
- **What you see:** Sometimes mapping, the view or another program does not start, and its tab ends.
- **Why:** All tabs open side by side. One runs the stop script, which kills every program of the container with the letters ros in its command line; the shells of the waiting tabs have them too.
- **What to do:** Run the stop script first, then start the programs by hand, or start the icon again.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/slam.sh; robot:/home/ubuntu/software/navigation.sh; robot:/home/ubuntu/.stop_ros.sh inside the container

### Mapping takes only scans that are as long as its first one

- **Affects:** `slam_toolbox`, 2-D mapping
- **What you see:** The terminal of the mapping program prints again and again how many range readings a scan contains and how many it expected. The map grows slowly or in jumps, and one start of the program is much worse than the next.
- **Why:** The lidar's scans have 501 to 506 readings, a little different from turn to turn. slam_toolbox 2.6.8 fixes the number at its first scan and drops every scan with another number. In the recorded walks that keeps 61 of 100 scans if the first had 504 readings, 22 if it had 503, 15 if it had 505, and almost none if it had 501, 502 or 506.
- **What to do:** Start mapping again when that line is printed for most scans. In a rebuild, bring every scan to one fixed number of readings before it reaches the program.
- **Known by:** inferred
- **Evidence:** pending: recordings of 2026-12-28, the topic /scan of three walks; [slam-toolbox-source](references.md#slam-toolbox-source) lib/karto_sdk/src/Karto.cpp, Validate; [slam-toolbox-source](references.md#slam-toolbox-source) src/laser_utils.cpp, makeLaser

### Two programs answer the button Save Map

- **Affects:** the desktop icon SLAM, service `/slam_toolbox/save_map`
- **What you see:** A map saved with the button of the view lies under the name `map_01` in `slam/maps`, and possibly a second time under the typed name in the folder in which the mapping program was started.
- **Why:** Both `slam_toolbox` and the maker's `map_save` offer the service. The launch file prepares another name for the first of them when `enable_save` is false, but does not hand it over.
- **What to do:** Save the map with the command in the applications page instead of the button.
- **Known by:** inferred
- **Evidence:** [maker-code](references.md#maker-code) src/slam/launch/include/slam_base.launch.py; [maker-code](references.md#maker-code) src/slam/slam/map_save.py; [slam-toolbox-source](references.md#slam-toolbox-source) src/map_saver.cpp

### After a goal the legs probably go on stepping

- **Affects:** navigation
- **What you see:** The robot has reached its goal, or the goal was canceled, and it still lifts its feet on the spot.
- **Why:** Nav2 ends every goal with a velocity of zero, and the walking program treats zero as a command to step on the spot. Nothing in the maker's navigation files sends the stop.
- **What to do:** After every goal, cancel or end of navigation send a `Traveling` message with `gait` 0.
- **Known by:** inferred
- **Evidence:** [nav2-source](references.md#nav2-source) nav2_controller/src/controller_server.cpp, publishZeroVelocity; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function cmd_vel; [maker-code](references.md#maker-code) src/navigation/launch/include/navigation_base.launch.py

### Mapping and navigation do not work under a robot's name

- **Affects:** `HOST` in `.typerc` other than `/`
- **What you see:** With `HOST` set to a name such as `robot_1`, navigation never starts, and mapping cannot place its scans.
- **Why:** The launch files join the names wrongly: the camera programs get the name twice, the programs that start after a wait get none, the process for Nav2 is looked for under a name that lacks a slash, the settings files hold fixed names, and the lidar's frame never gets the name.
- **What to do:** Leave both at `/`, and give each robot its own ROS domain number instead.
- **Known by:** inferred
- **Evidence:** [ros2-launch-source](references.md#ros2-launch-source) launch/launch/actions/group_action.py; [maker-code](references.md#maker-code) src/slam/launch/slam.launch.py; [maker-code](references.md#maker-code) src/slam/launch/include/robot.launch.py; [maker-code](references.md#maker-code) src/navigation/launch/include/navigation_base.launch.py, container_name_full; [ros2-launch-ros-source](references.md#ros2-launch-ros-source) launch_ros/launch_ros/actions/push_ros_namespace.py

### The sorting example fails when asked to sort by color

- **Affects:** example `object_classification` with `category:=color`
- **What you see:** After the start pose the program stops with an error or stands still; no window opens. Sorting by shape is not affected.
- **Why:** At the place where it sets the colors it uses a message type under a misspelled name. Beyond that it takes the picture for red, green, blue, while the examined robot's camera sends blue, green, red, so red and blue change places.
- **What to do:** Start it with `start:=false category:=shape`, then call `/object_classification/set_color` with the names `red` and `blue`, and expect the two to be exchanged. Better correct both faults in the program.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, functions init_process, color_comparison and main; [maker-code](references.md#maker-code) src/example/example/rgbd_example/include/object_classification.py; pending: reading of 2026-12-28, the encoding of /depth_cam/rgb/image_raw

### Object detection calls a plate a plastic bottle and a plastic bottle a plate

- **Affects:** `garbage_classification`, `yolo_detect` and `yolo_detect_demo` with the waste models
- **What you see:** On the topic, and in the sorting, the cards Plate and PlasticBottle change names, so each goes to the place for the other's kind. In the picture of `yolo_node` the names are right.
- **Why:** The maker's launch files list Plate before PlasticBottle. The models say in their own `metadata.yaml` that class 7 is PlasticBottle and class 8 is Plate. `yolo_node` publishes the name from the list, but draws the one from the model.
- **What to do:** Exchange the two names in the list `garbage_names` of `garbage_classification.launch.py` and `yolo_detect.launch.py`, and in the list of `yolo_detect_demo.py`.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/garbage_classification/garbage_classification.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect_demo.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/26/320_size/best_garbage_26_openvino_model/metadata.yaml; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/v11/320_size/best_garbage_11_openvino_model/metadata.yaml

### The shape sorting example uses its new calibration only at the next start

- **Affects:** example `object_classification` with `debug:=true`
- **What you see:** After the beep it sorts with the old floor distance.
- **Why:** The program saves the distance it measured but goes on with the one it loaded.
- **What to do:** Wait for the beep, end the example, and start it again without `debug:=true`.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, function main

### The shape sorting example stops for good after a box that it cannot reach

- **Affects:** example `object_classification`
- **What you see:** It beeps, the arm moves at most to the place above the box, and then nothing more is sorted, although the window goes on.
- **Why:** For a turned box the program works out the turn of the gripper from the reply of the arm calculation before it looks whether there was a solution. Without one the list in the reply is empty, the thread of the grip ends with an error, and the mark that the arm is busy stays set.
- **What to do:** Move the box, then call `/object_classification/stop`, which clears the mark, and `/object_classification/set_shape` with the shapes you want.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/rgbd_example/include/object_classification.py, functions move and stop_srv_callback; robot:/home/ubuntu/ros2_ws/src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target

### The face tracking example cannot be stopped by its service

- **Affects:** `/face_tracking/stop`
- **What you see:** By the code the call gets no answer, and the arm goes on following.
- **Why:** The function behind it uses a name that the file does not define, and nothing reads the switch that it sets.
- **What to do:** End the example with Ctrl+C.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/mediapipe_example/include/face_track.py, functions stop_srv_callback and main

### The color finder stops working after some calls

- **Affects:** `/color_detect/set_param`, `/color_detect/stop`
- **What you see:** After some calls no more pictures and results come, and the reply has said success or never came.
- **Why:** A color name without limits in lab_config.yaml, or yellow, which has limits but no drawing color, raises an error in the thread that works on the pictures. So does the kind line before /color_detect/set_line_roi was called, and after it if one of the strips holds no pixel, as roi_down of the settings file with the camera's 400 rows. The service stop calls a function that ROS 2 does not have, which ends the whole program.
- **What to do:** Use red, green, blue, black and white only; set the strips, all above row 400, before the kind line; end the program instead of calling stop.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/color_detect_node.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/config/roi.yaml (inside the container); [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/node.py, function get_parameters_by_prefix; [ros2-rclpy-source](references.md#ros2-rclpy-source) rclpy/rclpy/subscription.py, class Subscription

### The example color_recognition does not end when asked

- **Affects:** `color_recognition`
- **What you see:** After q or Esc the window stands still but the program goes on; after Ctrl+C it ends only when the launch program ends it by force.
- **Why:** At its end the program asks its walking object for a stored motion, a function that object does not have; the error comes before ROS is shut down.
- **What to do:** End the launch with Ctrl+C and wait. In a rebuild leave the call out.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/color_recognition_node.py (inside the container); [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, class StepController

### The stop service of the example color_track ends the program

- **Affects:** `/color_track/stop`
- **What you see:** The arm stops, but the call gets no reply and the program ends with an error.
- **Why:** The service hands one argument too few to its own function for requests and uses a message type as if it were a service.
- **What to do:** Call `/color_track/set_color` with a color that is not in the picture, or end the program.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/color_track/color_track_node.py (inside the container)

### The tag to follow cannot be changed while the program runs

- **Affects:** `/object_tracking/set_target_tag` of the example apriltag_track
- **What you see:** After the call the robot follows no tag any more and, by the walking code, steps on the spot; the reply says success.
- **Why:** The program stores the whole request in place of a number, so no tag number is equal to it.
- **What to do:** Start the launch file again with target_tag.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/apriltag_track.py (inside the container)

### With two printed tags in the picture the second is misplaced

- **Affects:** `/apriltag_detect/apriltag_info`
- **What you see:** Place, width and distance of the second and later tags are a few percent wrong; if the tag before it is turned by about 90 degrees, no result at all is published for the picture.
- **Why:** The program keeps the width of the tag just found under the name of the width of the picture and scales the next tag with it.
- **What to do:** Show one tag at a time. In a rebuild keep the two widths apart.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/apriltag_recognition.py (inside the container)

### The example kcf goes on turning when its object has left the picture

- **Affects:** `kcf`
- **What you see:** The box stays in the picture on something else, and the robot turns after it.
- **Why:** OpenCV's Nano tracker always answers that it still follows; how sure it is can be asked for, but the program does not ask.
- **What to do:** Watch the window; press s to stop and choose again. In a rebuild ask getTrackingScore() and stop the legs when it is low; it never falls below about 0.45, so the limit must lie above that.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/include/kcf.py (inside the container); [opencv-source](references.md#opencv-source) modules/video/src/tracking/tracker_nano.cpp, function update

### Six walking examples do not stop the robot when interrupted

- **Affects:** `tripod_gait`, `ripple_gait`, `forward_and_rorate`, `left_and_right`, `diagonally`, `speed_control`
- **What you see:** If one of them is started alone with `ros2 run` and interrupted, the robot walks on without end.
- **Why:** They send a walk without a number of steps and send the stop only after their waiting time; nothing sends it on Ctrl+C.
- **What to do:** Have the stop message ready (api/walking.md). Started by its launch file the walking program ends with them.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/body_control/include/tripod_gait.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/example/body_control/include/speed_control.py (inside the container); [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function set_step_mode_base

### The package example works only from its source folder

- **Affects:** the package `example`
- **What you see:** Built in the usual way, or with `need_compile` at True, its programs or launch files are not found.
- **Why:** Its setup file installs only the top folder of Python code, not the folders with the programs, and puts all launch files in one folder, while launch files that include others look for them under their source path.
- **What to do:** Build with `--symlink-install` and leave `need_compile` at False, as the robot does.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/setup.py (inside the container); robot:/home/ubuntu/ros2_ws/src/example/example/opencv_example/color_position.launch.py (inside the container)

### After START a later button on the gamepad can start the legs

- **Affects:** `/joystick_control`
- **What you see:** By the code, if L1, L2, R1 or R2 is pressed after START, nothing happens at first. The next press of Y or A, or push of the right stick up or down, which should only move the body, also makes the robot step on the spot. If a stick was still pushed when START was pressed and was let go within the next 50 ms, the robot walks at the old speed instead and goes on until another stick or arrow key is used.
- **Why:** START blocks walking commands but does not delete one that is waiting, nor the last direction and speed. The next control that lifts the block lets it out.
- **What to do:** Press START again. In a program of your own, delete the waiting command and the speed when START is pressed.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/joystick_control.py, functions start_callback, l1_callback, triangle_callback and joy_callback (inside the container)

### The keyboard program goes on running after Ctrl-C, and the robot goes on stepping

- **Affects:** `teleop_key_control`
- **What you see:** By the code the first Ctrl-C ends only the reading of keys: the keys no longer work, the window stays open, and the robot steps on the spot if it was walking.
- **Why:** The keys are read before the node starts its normal waiting, and leaving the first leads into the second. The last command sent is a velocity of zero, which does not end a walk.
- **What to do:** Press Ctrl-C a second time or close the window, then send the stop message (api/walking.md).
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/teleop_key_control.py, class TeleopControl and function main (inside the container)

### After an arrow key the keyboard program swallows the next two keys, Ctrl-C included

- **Affects:** `teleop_key_control`
- **What you see:** After a press of an arrow key, or of another key that sends several characters, the next keys do nothing. Pasted or very fast text makes the robot do an older key's motion when a new key is pressed.
- **Why:** The program takes all waiting characters into a store but looks only at the terminal for new ones. Each later key hands out one stored character and is itself thrown away.
- **What to do:** Use only w, s, a and d. If a key does not work, press it again, up to three times.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/peripherals/peripherals/teleop_key_control.py, function getKey (inside the container)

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

### A spoken walk with several parts is cut short

- **Affects:** `llm_control_move`
- **What you see:** Of a sentence such as "two steps ahead, then turn right" each part but the last does about one step.
- **Why:** The program waits 1 s after each part, whatever its number of steps, and a new walk replaces the running one at the end of the step in progress.
- **What to do:** Name one movement in each sentence, or change the wait to the number of steps times the time of a step.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/llm_control_move.py, function process; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function loop

### vllm_track goes on stepping when it has lost its object

- **Affects:** `vllm_track`
- **What you see:** After the wake word, or when the object is lost, the robot should step on the spot instead of standing. It should do so from the start on, too.
- **Why:** The program sends a velocity of zero to stop, which on this robot is a walk without progress.
- **What to do:** Send a `Traveling` message with `gait` -2 on `/controller/traveling` after the program has ended.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/vllm_track.py, functions init_process and process; [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, function cmd_vel

### A spoken program can stop listening for good

- **Affects:** all programs of `large_models_examples` that take spoken orders
- **What you see:** After an empty or unreadable answer of the model, or a place that was not reached, the wake word has no effect any more.
- **Why:** `vocal_detect` switches itself off after each sentence, and only the example switches it on again, after its work. An error in the answer ends the example's working thread, and a failed walk is never reported.
- **What to do:** Call `/vocal_detect/enable_wakeup` with `data: true`, or start the example again.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models/large_models/large_models/vocal_detect.py, function record; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/llm_visual_patrol.py, function process; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/navigation_controller.py, function goal_callback

### Every spoken order needs the wake word, although the program says otherwise

- **Affects:** `/asr_node` with the six-microphone array
- **What you see:** The program `voice_control_move.py` prints that no new wake word is needed for 15 seconds. By the code the array's program stops listening after each understood order.
- **Why:** The printed text does not fit the program that listens.
- **What to do:** Say the wake word before each order.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py (inside the container); robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/asr_node.py, function main (inside the container); [maker-manual-chapter-9](references.md#maker-manual-chapter-9) page 11

### Every wake word and every unknown word sends a velocity of zero

- **Affects:** `/voice_control_move`, `/controller/cmd_vel`
- **What you see:** By the code the robot takes its standard stance anew at each wake word, and at each word that the program does not know. Said during a walk, such a word makes the robot step in place until the 4 s are over.
- **Why:** The program publishes its velocity after every text, also when the text gave none, and then the stance. The two travel on different topics. If the walking program is busy and finds both waiting, it may take the stance first, and then the robot goes on stepping in place.
- **What to do:** In a rebuild ignore texts that are no order. On the robot, publish a `Traveling` message with `gait` -2 if it goes on stepping.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/voice_control_move.py, function main (inside the container); robot:/home/ubuntu/ros2_ws/src/driver/controller/controller/move_controller.py, order of the subscriptions (inside the container)

### The maker's settings program saves the same switch only once

- **Affects:** the maker's settings program (Tool), `.typerc`
- **What you see:** By the code a second change of the same switch in one session is not written, although the window says that it was saved.
- **Why:** The program replaces the value that it read at its start. After the first Save that value is no longer in the file, so nothing is found to replace.
- **What to do:** Close the program and open it again after each Save, or check the file with `grep export ~/ros2_ws/.typerc` in the container.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/tool/main.py, functions get_typerc and set_typerc

### The motion editor waits wrongly when a run begins in the middle of the table

- **Affects:** the motion editor (actionset_editor), button Run
- **What you see:** By the code a run that begins at a later row uses the times of the first rows as its pauses. The next step can begin before the servos have finished the last one, or too late.
- **Why:** The list of pauses is always read from the first row on.
- **What to do:** Select the first row before you press Run, or save the motion and play it with Run action.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/actionset_editor/main.py, functions button_run and runOline

### The motion editor does not replace a motion whose name is typed without its ending

- **Affects:** the motion editor (actionset_editor), stored motion files
- **What you see:** By the code the old motion stays as it was, and no message says so.
- **Why:** The program looks for a file of exactly the typed name, adds the ending afterwards, and then fails to make a table that is already there.
- **What to do:** Type the ending `.d6a`, or choose the old file in the list. Open the file again to see that the change is in it.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/software/actionset_editor/main.py, function button_flie_operate
<!-- END GENERATED -->

</details>

<details>
<summary>Works as built, but surprising: the 23 complete entries</summary>

<!-- BEGIN GENERATED problems kind=by-design -->
### ROS 2 does not run on the computer's own system

- **Affects:** every ROS command
- **What you see:** Over SSH the computer is Ubuntu 18.04. It has ROS 1 Melodic installed under `/opt/ros/melodic`, which the robot's programs do not use, and no ROS 2.
- **Why:** The maker runs ROS 2 Humble inside a Docker container named `rospider`; only the container holds the workspace.
- **What to do:** Run every ROS command inside the container (software/container.md gives the exact command).
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/operating-system.txt](../evidence/2026-12-29-computer-and-container/operating-system.txt) VERSION; [evidence/2026-12-29-computer-and-container/packages.txt](../evidence/2026-12-29-computer-and-container/packages.txt) the packages that begin with ros-melodic; none begins with ros-humble; [evidence/2026-12-29-computer-and-container/container-system.txt](../evidence/2026-12-29-computer-and-container/container-system.txt) VERSION

### One slow reader can slow every camera stream

- **Affects:** all topics of the depth camera
- **What you see:** While a second computer received the camera pictures over USB, every camera topic fell to 1.2 messages a second, the small lens values and the points included. A student team saw this on its own ROSpider, with a faster computer, for 30 seconds. It was not tried on the examined robot.
- **Why:** The driver publishes all streams one after another from one thread, reliably and with a queue of 1, and ROS 2's messaging library by default sends inside the thread that publishes. So while it is busy with one slow reader, everybody waits. (inferred)
- **What to do:** Do not subscribe to the full pictures or the points from a second computer. Shrink or compress them in a program on the robot, and send that. If all camera topics are slow at once, end the readers one by one and watch the rate with `ros2 topic hz`.
- **Known by:** inferred
- **Evidence:** [rospider-2nd-robot-measurements](references.md#rospider-2nd-robot-measurements) section 13; [deptrum-aurora-930-ros2-driver-source](references.md#deptrum-aurora-930-ros2-driver-source) src/ros2_device.cc function FramePublisherThread

### Joint and servo state topics report commands, not measurements

- **Affects:** `/controller_manager/joint_states`, `/joint_states`, `/controller_manager/servo_states`
- **What you see:** The reported joint positions follow what was commanded even if a servo did not get there.
- **Why:** The maker's servo program publishes the positions it sent.
- **What to do:** Read the servos through the control board with the robot's programs stopped, or ask the service `/ros_robot_controller/bus_servo/get_state` for the position only; read the hazard on servo state requests first.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/servo_controller.py, function set_position; [maker-code](references.md#maker-code) src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states

### The odometry topic does not follow the walking

- **Affects:** `/odom`
- **What you see:** `/odom` is published about 30 times a second but does not track how far the robot walked.
- **Why:** The position filter expects a second input, odometry from the lidar on `/odom_rf2o`, which nothing publishes after a normal start; it then runs on the IMU alone. The maker's own walking odometry program is commented out in its launch file.
- **What to do:** Do not use `/odom` for distance walked; count steps or use the lidar.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/controller/config/ekf.yaml; [maker-code](references.md#maker-code) src/driver/controller/launch/odom_publisher.launch.py (the node is commented out in the list it returns); [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /odom_rf2o: one subscriber and no publisher; pending: topic snapshot of 2026-12-28, the rate of /odom

### The maker's stop script ends every program with "ros" in its command line

- **Affects:** any program that runs beside the robot's programs
- **What you see:** A program of your own that runs in the container beside the robot's programs is ended too when they are stopped. Programs on the computer itself are not touched, so `button_scan.service` goes on holding the control board's port.
- **Why:** The script lists the processes of the container and kills every one whose line holds the three letters anywhere, including a folder name.
- **What to do:** Keep those letters out of the path and arguments of anything that must survive the stop.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/.stop_ros.sh inside the container; robot:/home/ubuntu/wifi_manager/button_scan.py

### The arm position service replies success even without a solution

- **Affects:** `/arm_kinematics/set_pose_target`
- **What you see:** The service moves nothing, although its name says "set"; it only returns servo positions. `success` is always true. If the position cannot be reached, the list `pulse` is empty.
- **Why:** The program writes true into the reply in every case.
- **What to do:** Test whether `pulse` is empty, then send the positions yourself on `/servo_controller`.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, functions set_pose_target and set_pose_target_srv

### One step carries the robot further than the stride

- **Affects:** `/controller/traveling`, `stride`
- **What you see:** With gait 2 and a stride of 40 mm the examined robot moved 56 to 57 mm for each counted step.
- **Why:** A counted step commands one and a half times the stride, 60 mm here; the rest is lost to slip. (inferred)
- **What to do:** Measure the distance for the stride you use and on the floor you use, or check it with the lidar.
- **Known by:** measured
- **Evidence:** pending: reading of 2026-12-28, the recordings of the three walks (runs/walk-1 to walk-3), lidar scans matched against each other

### The driver offers motors, hobby servos and a radio receiver that the board does not have

- **Affects:** `/ros_robot_controller/set_motor`, `/ros_robot_controller/pwm_servo/set_state`, `/ros_robot_controller/sbus`
- **What you see:** Commands to motors and hobby (PWM) servos move nothing, and nothing ever comes from the radio receiver topic. The board that was examined answered requests for hobby servos 1 to 4 with position 1500 and offset 0, although it has no such servos. The published firmware does not answer them; with it such a call of the maker's library never returns and also blocks every later read of a bus servo. The manual names PWM servo drivers on the board.
- **Why:** The library is shared with the maker's other robots. The schematic shows no circuit for these parts, and the published firmware ignores the commands for motors and hobby servos. The examined board probably runs another version than the published file (inferred).
- **What to do:** Do not use them; only the 24 bus servos exist.
- **Known by:** Hiwonder's schematic
- **Evidence:** [maker-schematic](references.md#maker-schematic) sheets 1 and 2 (no such circuit); [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x080113C0 (only functions 1, 2, 5 and 10 are handled); [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_and_unpack; [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.8.2.2; pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, pwm_servo_outputs

### The control board library hands out old reports and drops new ones

- **Affects:** motion sensor and button messages
- **What you see:** A program that asks rarely gets a stale value first. The robot published 36 to 45 motion readings a second on 2026-12-28 although about 114 a second arrive from the board.
- **Why:** The library keeps one unread report of each kind and throws newer ones away until it is read. The ROS node asks about every 20 ms.
- **What to do:** Read often, or read once and throw the first value away.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_imu and get_imu; [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback; pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, packets per second; topics.json and the recordings of the three walks, topic /ros_robot_controller/imu_raw

### The control board does not notice when the computer goes silent

- **Affects:** control board and servos
- **What you see:** When the computer halts, its programs end or the cable is pulled, the servos keep their last position and stay under power. A text on the display and an endless beep stay too.
- **Why:** The published firmware watches no time limit for commands, and none was found that lowers or releases the servos by itself.
- **What to do:** Bring the robot onto a support before you end the programs or halt the computer; switch it off at the power switch afterwards.
- **Known by:** Hiwonder's firmware file
- **Evidence:** [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x0801152C (the receiving task)

### The raw turning rate is not zero at rest

- **Affects:** `/ros_robot_controller/imu_raw`
- **What you see:** With the robot at rest the raw values showed turning rates of about -5.2, 3.3 and -0.3 degrees per second.
- **Why:** The control board sends the values of the sensor without correction. (inferred)
- **What to do:** Use `/imu_corrected` or `/imu`, or subtract the mean of a few seconds at rest. Take that mean anew at every start and whenever the robot rests, because the offset moves by up to 0.4 degrees per second.
- **Known by:** measured
- **Evidence:** pending: reading of 2026-12-28, control-board.json and control-board-after-walk-2.json, imu_at_rest; [evidence/2026-12-30-motion-sensor-at-rest/rest-10-seconds.csv](../evidence/2026-12-30-motion-sensor-at-rest/rest-10-seconds.csv)

### Turns faster than 64 degrees per second are cut off

- **Affects:** motion sensor
- **What you see:** When the robot is turned by hand, falls or is bumped, the turning rate can stop at 64 degrees per second.
- **Why:** The published firmware sets the sensor to a range of 64 degrees per second either way.
- **What to do:** Do not add up turning rates over a quick turn. Walking stays below the limit: the largest rate recorded in it was about 45 degrees per second. After the robot was picked up or knocked, take the heading anew, for example from the lidar.
- **Known by:** Hiwonder's firmware file
- **Evidence:** [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x0800FAB8; pending: reading of 2026-12-28, the recordings of the three walks, topic /ros_robot_controller/imu_raw; [evidence/2026-12-31-motion-sensor-fastest-turning/largest.csv](../evidence/2026-12-31-motion-sensor-fastest-turning/largest.csv)

### Another USB serial device can take over the name /dev/rrc

- **Affects:** `/dev/rrc`
- **What you see:** With a second device of the kind ttyACM plugged in, `/dev/rrc` may point at that device, and the robot loses its control board.
- **Why:** The rule that makes the name fits every ttyACM device, not only the control board.
- **What to do:** Do not plug in a second device of this kind, or make the rule match the USB identity of the control board.
- **Known by:** inferred
- **Evidence:** robot:/etc/udev/rules.d/99-ttyACM0.rules

### A text on the display stays, or is overwritten once

- **Affects:** display, `/ros_robot_controller/set_oled`
- **What you see:** A text written in the first 100 seconds after the start is overwritten with the network name and address. A text written later stays until it is replaced or the control board restarts, also when your program has ended.
- **Why:** Two of the maker's programs write both lines, one when the servo program is ready and one after 100 seconds. The published firmware keeps the last text.
- **What to do:** Write after the start beep. To clear a line, send an empty text to it.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py, function main; [maker-code](references.md#maker-code) src/driver/controller/controller/oled_show.py; [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x080114B0

### The lidar reports nothing behind the robot

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** Readings from 120 to 240 degrees are never valid (NaN), so a third of the circle, behind the robot, is missing. On `/scan`, readings below 0.2 m and above 15 m are minus and plus infinity.
- **Why:** The maker's launch file tells the lidar driver to leave this sector out.
- **What to do:** Test every reading with a function such as `isfinite`. Do not walk backward on the strength of the lidar.
- **Known by:** Hiwonder's code
- **Evidence:** [maker-code](references.md#maker-code) src/peripherals/launch/include/ld19.launch.py, angle_crop_min and angle_crop_max; [maker-code](references.md#maker-code) src/peripherals/config/lidar_filters_config.yaml

### The lidar driver can drop thin or dark objects nearer than 5 m

- **Affects:** `/scan_raw`, `/scan`
- **What you see:** A chair leg or a cable may be missing from the scan although it is within range.
- **Why:** A filter in the driver removes small groups of readings with weak returned light.
- **What to do:** Do not rely on the lidar alone to avoid thin objects. No parameter switches the filter off.
- **Known by:** inferred
- **Evidence:** [ldrobot-ldlidar-ros2-source](references.md#ldrobot-ldlidar-ros2-source) ldlidar_driver/src/filter/tofbf.cpp, NearFilter

### Depth pictures are labeled mono16

- **Affects:** `/depth_cam/depth/image_raw`
- **What you see:** Programs that expect the usual label 16UC1 for depth refuse the pictures or treat them as gray pictures.
- **Why:** The camera driver writes this label. The values are distances in millimeters all the same.
- **What to do:** Take the picture without conversion (for example `passthrough` in `cv_bridge`) and treat the numbers as millimeters.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /depth_cam/depth/image_raw, encoding

### Python in the container reports one OpenCV version and loads another

- **Affects:** OpenCV in the container
- **What you see:** `pip list` shows `opencv-contrib-python` version 4.9.0.80, but `cv2` loads as 4.12.0.
- **Why:** The files of version 4.9.0.80 in the folder of the account `ubuntu` were deleted, but its entry in the list of `pip` was left. Python therefore goes on to the next place, `/usr/local`, and loads 4.12.0 from there.
- **What to do:** Print `cv2.__version__` in your own program, and do not judge by `pip list`.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) cv2 and opencv-contrib-python; [evidence/2026-12-29-computer-and-container/container-python-added.txt](../evidence/2026-12-29-computer-and-container/container-python-added.txt) opencv-contrib-python, twice; robot:docker diff rospider, on the computer

### As shipped, no program in the container can use the graphics processor

- **Affects:** CUDA in the container
- **What you see:** A program that loads `libcuda.so.1` stops with "cannot open shared object file", although files of NVIDIA's driver are in `/usr/lib/aarch64-linux-gnu/tegra`.
- **Why:** NVIDIA's driver libraries in that folder of the container are empty files of 0 bytes. The account `ubuntu` also lacks the group 44 (`video`) there, to which the devices of the graphics processor belong.
- **What to do:** Give the program the computer's own library files of the folder of the same name, and start it with group 44 (software/container.md, section "No graphics processor as shipped"). PyTorch and OpenCV in the container are built without CUDA and stay on the main processor.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-system-load-and-graphics/graphics-processor-in-containers.txt](../evidence/2026-12-29-system-load-and-graphics/graphics-processor-in-containers.txt)

### The clock is wrong for a while after the start

- **Affects:** time stamps of files and messages
- **What you see:** On 2026-12-29 the clock jumped ahead by about two and a half hours after the start, when the network was up.
- **Why:** The computer takes up the time it last knew until it can ask a time server. (inferred)
- **What to do:** Wait for the network before you start a recording, and measure durations with a clock that does not jump (`time.monotonic()` in Python).
- **Known by:** inferred
- **Evidence:** [evidence/2026-12-29-computer-and-container/service-timers.txt](../evidence/2026-12-29-computer-and-container/service-timers.txt) motd-news.timer and systemd-tmpfiles-clean.timer

### Replacing the kernel file on the memory card may change nothing

- **Affects:** kernel of the computer
- **What you see:** The running kernel was built on 2024-06-11, while the kernel file in `/boot` on the memory card is dated 2024-11-05.
- **Why:** The start-up code takes the kernel and its options from the built-in memory, and only then does the kernel change over to the card. A card whose first partition holds no kernel, no device tree and no extlinux.conf starts the computer. (measured)
- **What to do:** After a kernel update compare `uname -v` with what you installed. Another kernel can be started from a card without a change to the built-in memory, by a handover with `kexec` (software/storage-and-boot.md, section "Start another system from a second card").
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/kernel.txt](../evidence/2026-12-29-computer-and-container/kernel.txt); robot:/boot/Image, file date

### While it searches for the ball the robot steps on the spot

- **Affects:** `/intelligent_kick`
- **What you see:** By the code the legs step in place as long as no ball is found, also during a kick if the ball has gone out of sight. After a kick the search begins again, so the mode does not end by itself.
- **Why:** Without a ball the program sends a velocity of zero with every picture, and by the walking code a zero velocity is a walk like any other.
- **What to do:** Call `/intelligent_kick/set_running` with false when the ball has been kicked. In a rebuild send no velocity in a search but one standard stance at its beginning, also in the first search. During a kick, hold it back until the kick is over; it would pull the leg back.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/app/app/intelligent_kick.py functions main and kick_ball (inside the container); [maker-code](references.md#maker-code) src/driver/controller/controller/move.py, function CmdVelGenerator

### The object detection example shows nothing until it is switched on

- **Affects:** `yolo_detect.launch.py`
- **What you see:** After the start no window opens, and nothing comes on `/yolo/object_detect`.
- **Why:** The program begins switched off unless its parameter `start` is true, and the launch file does not set it.
- **What to do:** Call `ros2 service call /yolo/start std_srvs/srv/Trigger` in the container. The launch file for your own models, `yolo_detect_demo.launch.py`, starts switched on.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect.launch.py; robot:/home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_node.py, functions __init__ and image_proc

### The setting on the examined robot names another voice unit than its kit holds

- **Affects:** WonderEcho Pro, `MIC_TYPE`
- **What you see:** By the code nothing is obeyed after the WonderEcho Pro is plugged in and the robot started again: no spoken answer, no walk, no error message. The programs for the six-microphone array wait without end for an answer that the box does not give.
- **Why:** The robot's settings name the array (`MIC_TYPE` is `xf`), while the Advanced kit holds the WonderEcho Pro. The maker's manual leaves the choice to the owner.
- **What to do:** Choose the WonderEcho Pro in the maker's settings program, or set `MIC_TYPE` to `WonderEchoPro`, and start the robot's programs again. From then on the robot walks on spoken words.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/mic_init.launch.py (inside the container); robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/scripts/awake_node.py, function send (inside the container); robot:/home/ubuntu/ros2_ws/.typerc inside the container; [maker-manual-chapter-11](references.md#maker-manual-chapter-11) pages 50 and 51

### A stored map comes back without its unknown places

- **Affects:** navigation on a stored map
- **What you see:** Places that the lidar never saw count as free floor when a stored map is loaded, so a path may lead through them.
- **Why:** Nav2 1.1.14 stores an unknown cell as the gray value 205. Read back, that is an occupied share of 0.196, which lies below the limit of 0.25 for free floor that stands beside the picture.
- **What to do:** Set `free_thresh` in the map's text file to 0.19.
- **Known by:** inferred
- **Evidence:** [nav2-source](references.md#nav2-source) nav2_map_server/src/map_io.cpp; robot:/home/ubuntu/ros2_ws/src/slam/maps/map_01.yaml

### A supply that is too weak for the computer shows only in the kernel log

- **Affects:** the computer, mostly when it runs from a supply of its own
- **What you see:** The kernel log holds the line `soctherm: OC ALARM 0x00000001` again and again: about once a second with the maker's programs on one weak supply, and thousands of times in a few seconds under full load with another system than the maker's. The computer runs on as if nothing were wrong.
- **Why:** The supply cannot hold 5 V at the current that the computer takes. (inferred)
- **What to do:** Count the lines with `dmesg | grep -c 'OC ALARM'`. If they go on, take a stronger supply or a shorter cable, or lighten the load, before you write much to the memory card.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-28-power-over-current-alarms/alarm-counts.txt](../evidence/2026-12-28-power-over-current-alarms/alarm-counts.txt); [evidence/2026-12-29-power-computer-input/maker-system.txt](../evidence/2026-12-29-power-computer-input/maker-system.txt); [evidence/2026-12-29-power-computer-input/another-system.txt](../evidence/2026-12-29-power-computer-input/another-system.txt); [evidence/2026-12-30-power-on-battery/alarm-counts.txt](../evidence/2026-12-30-power-on-battery/alarm-counts.txt)
<!-- END GENERATED -->

</details>

<details>
<summary>Errors in the maker's documents: the seven complete entries</summary>

<!-- BEGIN GENERATED problems kind=maker-document-error -->
### The manual gives the wrong operating system for the Jetson Nano version

- **Affects:** operating system of the computer
- **What you see:** The manual and product page say Ubuntu 22.04; the examined Jetson Nano runs Ubuntu 18.04, and 22.04 exists only inside the container.
- **What to do:** Trust the robot. See software/software-stack.md.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/operating-system.txt](../evidence/2026-12-29-computer-and-container/operating-system.txt) VERSION; [evidence/2026-12-29-computer-and-container/container-system.txt](../evidence/2026-12-29-computer-and-container/container-system.txt) VERSION; [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.8.2.1; [maker-product-page](references.md#maker-product-page) section "Specifications"

### Program listings in the manual swap the gait numbers

- **Affects:** `/controller/traveling`, `gait`
- **What you see:** Comments in several listings of the manual's motion course call gait 1 tripod and gait 2 ripple. The manual's own text and the code say 1 is ripple and 2 is tripod.
- **What to do:** Use 1 for ripple and 2 for tripod.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-2](references.md#maker-manual-chapter-2) sections 2.4.4 and 2.5.4 (swapped) and 2.2, 2.3 (right); [maker-code](references.md#maker-code) src/driver/controller/controller/step_controller.py, RIPPLE_GAIT and TRIPOD_GAIT

### A comment in the maker's library gives the battery value a wrong unit

- **Affects:** `/ros_robot_controller/battery`
- **What you see:** The comment says mAh, a unit of charge. The value is the voltage in millivolts.
- **What to do:** Read it as millivolts; 11031 means 11.031 V.
- **Known by:** measured
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery (the comment); pending: reading of 2026-12-28, control-board.json, battery_mv beside the voltages that the servos report

### The servo protocol document gives two numbers for reading the offset

- **Affects:** servo bus command that reads the offset
- **What you see:** The table of commands says 19, the description says 9.
- **What to do:** Use 19, the number that the control board's published firmware sends.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-servo-bus-protocol](references.md#maker-servo-bus-protocol) section 4, paragraph 11 (command 9) and the table of commands (command 19); [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x08013954 (command 19)

### The beep at the start is only a timer

- **Affects:** start of the robot
- **What you see:** The manual says that the beep and then the start pose end the start, and that a missing beep points to a fault of the motion sensor, buzzer or buttons. On the examined robot the start pose comes well before the beep.
- **Why:** The program `startup_check` waits 100 seconds (50 in the public code), then beeps and writes to the display. It tests nothing.
- **What to do:** Judge the start by the topics and services that are there, not by the beep.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py, function main; [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.2.2; pending: reading of 2026-12-28, maker-programs-restarted.log, the start pose

### The button test in the manual changes the network

- **Affects:** button KEY1 of the expansion board
- **What you see:** The manual lists holding KEY1 as a check of the hardware. By the code it ends the network choice made in the phone app and sets the network up anew. The robot then opens its own hotspot, unless `WIFI_MODE` was set to 2 in `wifi_conf.py`, the way the manual describes in section 1.4.2.2.
- **What to do:** Press KEY1 only when you want the hotspot back, and set up the Wi-Fi again afterwards.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.2.2; robot:/home/ubuntu/wifi_manager/button_scan.py; robot:/home/ubuntu/wifi_manager/wifi.py

### The microphone lesson prints a misspelled argument

- **Affects:** ring microphone, `mic_init.launch.py`
- **What you see:** The command for changing the wake word has no effect as printed: the lesson writes `enable_seting`.
- **What to do:** Write `enable_setting:=true`.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-ring-microphone-lesson](references.md#maker-ring-microphone-lesson) page 53; robot:/home/ubuntu/ros2_ws/src/xf_mic_asr_offline/launch/mic_init.launch.py, enable_setting
<!-- END GENERATED -->

</details>

<details>
<summary>Sources that disagree: the six complete entries</summary>

<!-- BEGIN GENERATED problems kind=sources-disagree -->
### The maker's sources name two different lidar models

- **Affects:** lidar
- **What you see:** The manual and the driver's setting say LD19; the product page says STL-19P. The examined lidar gives about 504 readings a turn, about 5000 a second. The LD19 data sheet states 4500 a second, so the measurement speaks against the LD19.
- **What to do:** None needed for software; count the readings of each scan instead of assuming a number. The label on the examined unit will settle the model.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.8.2.4; [maker-product-page](references.md#maker-product-page) section "Specifications"; [evidence/2026-12-29-computer-and-container/ros-nodes.txt](../evidence/2026-12-29-computer-and-container/ros-nodes.txt) the lidar program's node is named /LD19; [evidence/2026-12-29-computer-and-container/ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) topic /scan_raw, angle_increment and scan_time; [evidence/2026-12-30-lidar-raw-bytes/counts.csv](../evidence/2026-12-30-lidar-raw-bytes/counts.csv) readings in a second; [ldrobot-ld19-data-sheet](references.md#ldrobot-ld19-data-sheet)

### The maker's public code differs from the code on the robot

- **Affects:** the ROS 2 workspace
- **What you see:** More than 100 files differ between the public code and the examined robot's workspace, among them object detection, navigation settings and the language model programs. The packages for the servos, walking, arm and control board are the same.
- **What to do:** Do not copy the public code over the robot's: the public object detection needs `tensorrt`, which the container lacks, and calibration files would be overwritten. Look at the robot's own file before you rely on a detail.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) compared with the public code at commit 0df6245; [maker-code](references.md#maker-code) src/example/example/yolo_detect/yolo_node.py; [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) tensorrt

### The manual leaves open which small USB socket the computer has

- **Affects:** USB device socket of the Jetson Nano
- **What you see:** The manual's figure of the Jetson Nano draws a Micro-USB socket, and labels it as the Ethernet port; its text tells you to use the Type-C port of the Jetson board.
- **What to do:** Look at the socket before you buy a cable.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.2.2.1 (figure); [maker-manual-chapter-1](references.md#maker-manual-chapter-1) section 1.3.2.2 and section 1.4.2.3

### The computer calls its carrier board NVIDIA's, but the card slot speaks against it

- **Affects:** carrier board under the Jetson Nano module
- **What you see:** The system describes the board as NVIDIA's P3449, revision B00. But the module is the kind with built-in memory (P3448-0002), and the robot runs from a memory card, for which NVIDIA's board has no slot of its own.
- **What to do:** Do not rely on NVIDIA's drawings of its carrier board until the board has been looked at.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/board-device-tree.txt](../evidence/2026-12-29-computer-and-container/board-device-tree.txt) compatible; [evidence/2026-12-29-computer-and-container/storage.txt](../evidence/2026-12-29-computer-and-container/storage.txt) mmcblk0 and mmcblk1

### The maker states two supply voltages for the HX-12H servo

- **Affects:** servos 21 to 24
- **What you see:** The servo's manual says 9 to 12.6 V, the table on its shop page 6 to 8.4 V. On this robot the servo sockets carry battery voltage, so only the first can be right for it.
- **What to do:** Ask the seller for the 9 to 12.6 V version when you buy a spare.
- **Known by:** Hiwonder's document
- **Evidence:** [maker-hx-12h-user-manual](references.md#maker-hx-12h-user-manual) section 2.1; [maker-hx-12h-product-page](references.md#maker-hx-12h-product-page); [maker-schematic](references.md#maker-schematic) sheet 2, servo sockets

### The light may blink with other times than you ask for

- **Affects:** `/ros_robot_controller/set_led`
- **What you see:** The maker's library writes the three numbers of a light command one byte earlier than the published firmware reads them, so with that firmware the times and the count would come out wrong. The examined board probably runs another version than the published file (inferred), so which of the two holds for it is open.
- **What to do:** Do not use the light as the only sign for something that matters until you have seen it blink as asked. Test: 0.1 seconds on, 0.9 seconds off, 3 times.
- **Known by:** inferred
- **Evidence:** [maker-code](references.md#maker-code) src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led; [maker-control-board-firmware](references.md#maker-control-board-firmware) address 0x0801146C
<!-- END GENERATED -->

</details>

### What the losing source says

Other disagreements are settled: two sources differed and one of them has won. The value that won stands in the spec's tables, and this list keeps
what the other source says, so that you recognize it when you meet it in a manual or a data sheet.

<details>
<summary>All 36 statements that lost, by data file and record</summary>

<!-- BEGIN GENERATED conflicts -->
- `data/api/control-board-commands.yaml` pwm-servo-read-position: The published firmware file has no code that answers this function; the examined board answered it, so its program is not exactly that file.
- `data/api/control-board-commands.yaml` pwm-servo-read-offset: The published firmware file has no code that answers this function; the examined board answered it, so its program is not exactly that file.
- `data/api/control-board-commands.yaml` bus-servo-set-position: The maker's published firmware file reads this packet with a different layout. The examined robot walks on the library's packets, so its board does not run exactly that file.
- `data/api/message-fields.yaml` traveling-direction: The maker's manual (chapter 2, section 2.3.4) gives degrees, 0 to 360; the maker's own examples convert degrees to radians before they send the value.
- `data/api/message-fields.yaml` traveling-rotation: The maker's manual (chapter 2, section 2.3.4) calls it a rate in radians per second; the code spreads it over one step whatever the step time. The help text of the maker's examples says once that positive turns left and once that it turns right.
- `data/api/message-fields.yaml` traveling-relative-height: The maker's manual (chapter 2, section 2.3.4) says that False means a relative height; by the code it is true.
- `data/api/message-fields.yaml` controller-run-actionset-action-path: The maker's manual (chapter 2, section 2.13.2) has the user of the phone program enter the file name with its ending, clap.d6a; by the code the node adds the ending .d6a itself, so the name without it is right.
- `data/api/message-fields.yaml` ros-robot-controller-bus-servo-set-state-state-enable-torque: The name of the field, and of the library's function bus_servo_enable_torque, say that 1 switches the holding force on. The maker's description of its sister control board (chapter 3, section 3.14.2) agrees with the firmware: 0x0B power off, 0x0C power on.
- `data/api/packet-fields.yaml` servo-bus-servo-vin-limit-write-voltage-high: The maker's document ends the range at 12000 mV; the servos of the examined robot hold 14000.
- `data/api/parameters.yaml` aurora-ir-enable: the maker's public code (aurora930.launch.py) sets it to true; the launch file on the examined robot sets false
- `data/api/parameters.yaml` aurora-rgb-fps: The driver's document says that this sets the rate of the color pictures, up to that of ir_fps; in the driver's code the lines that would do so are switched off.
- `data/api/servo-bus-commands.yaml` servo-angle-offset-read: One place in the maker's document gives this command the number 9 and the length 7. Its two tables say 19, the published firmware file sends 19, and the examined robot's servos answered the read.
- `data/api/topics.yaml` ros-robot-controller-button: A comment in the maker's code says that state 0 means pressed and 1 released; the code sends 1 when the board reports pressed and 0 when it reports a click.
- `data/components.yaml` battery: The pack that is put into a robot in the maker's wiring video is labeled 11.1 V, 3500 mAh, 5C, so two packs seem to exist. Which one the examined robot has is not known; read the label before you buy a spare or work out a run time.
- `data/hardware/connections.yaml` control-board-data-cable: The manual's figure and video 3 (1:11 to 1:45) lay this cable the other way, from UART to the rear and through the gap between the computer and the plate under it; the USB-C plug is then turned round. The robot in the video has a Jetson Orin computer.
- `data/hardware/connections.yaml` arm-servo-cable: This row follows the manual's figure. On the examined robot servo 20 is fed from servo 19 instead: two loose cables come from under the turntable, one with a PH2.0 plug for the board and one with a 5264 plug for servo 20. Joined in this way the robot works. So board, servo 19, servo 20 and the rest of the arm are one chain there, and the first cable carries the current of six servos.
- `data/hardware/connectors.yaml` computer-carrier-sd-slot: Hiwonder's installation guide for the control board (page 1) shows the slot on the computer module, under the heat sink. That is the other module type; the examined module has built-in storage instead.
- `data/hardware/part-dimensions.yaml` hx-35h: The length 45.2 is that of the maker's 3-D model, to which the leg parts are drawn; the product page rounds it to 45.0. The user manual prints 15.2 x 24.7 x 35 mm, where 15.2 is a misprint for 45.2.
- `data/hardware/part-dimensions.yaml` microphone-ring: The table on page 10 of the maker's microphone lesson gives 115 x 12 x 1.2 mm, which fits a straight bar; the drawing in the same lesson shows a ring of 79.5 mm.
- `data/hardware/sensor-settings.yaml` lidar-stated-range: The data sheet of the LD19 states 0.02 to 12 m.
- `data/hardware/sensor-specifications.yaml` lidar-measured-angle-step: The LD19 data sheet states 0.8 degrees at 10 turns per second.
- `data/hardware/sensor-specifications.yaml` lidar-measured-readings-per-second: The LD19 data sheet states a fixed 4500 readings per second, so the lidar behaves like another model than the LD19 of the manual; its label has not been read. A student team measured about 5000 on its own ROSpider as well and takes that for the figure of the STL-19P, the model on the maker's product page.
- `data/hardware/sensor-specifications.yaml` camera-measured-sizes: Hiwonder's page on the camera and its manual name 320 x 240 as the second size.
- `data/hardware/sensor-specifications.yaml` camera-measured-fov-color: The table in the manufacturer's data sheet states 70 across and 48 up and down, each +-3 degrees; the drawing in section 4 of the same data sheet shows 74 and 51.
- `data/hardware/sensor-specifications.yaml` camera-measured-fov-depth: The table in the manufacturer's data sheet states 70 across and 48 up and down, each +-3 degrees; the drawing in section 4 of the same data sheet shows 74 and 51.
- `data/hardware/sensor-streams.yaml` camera-infrared: The public version of the launch file (src/peripherals/launch/include/aurora930.launch.py) switches the infrared stream on.
- `data/hardware/servo-models.yaml` hx-12h: The table on the maker's product page describes this servo with a supply of 6 to 8.4 V and 6 kgf cm at 7.4 V. The four servos of this kind on the examined robot reported a supply of 11.0 to 11.3 V while they worked, so the manual's figures are the ones that fit the robot.
- `data/hardware/specifications.yaml` battery-capacity: The label of the pack in the maker's wiring video of March 2026 (2:38 to 2:44) says 3500 mAh and 5C. 5C of 3500 mAh is 17.5 A.
- `data/software/device-names.yaml` lidar: The rule file in Hiwonder's public code (src/peripherals/scripts/lidar.rules) looks for a USB serial adapter in one of two sockets instead. With that file the name would not appear on this robot.
- `data/software/device-names.yaml` ring-mic: The rule file in Hiwonder's public code (src/peripherals/scripts/xf_mic.rules) names two exact places on the USB tree instead of two sockets.
- `data/software/scripts.yaml` button-scan-py: Hiwonder's manual says to press and hold KEY1 until the blue light flashes; by the code a press of about 0.1 s is enough.
- `data/software/scripts.yaml` startup-check-py: In Hiwonder's public code the same program waits 50 s, not 100 s.
- `data/software/scripts.yaml` slam-sh: Hiwonder's public code has a script of the same name (src/bringup/scripts/slam.sh) that stops start_app_node.service instead and uses no container.
- `data/software/scripts.yaml` navigation-sh: Hiwonder's public code has a script of the same name (src/bringup/scripts/navigation.sh) that stops start_app_node.service instead and uses no container.
- `data/software/settings.yaml` plane-distance: Hiwonder's manual says that later starts at the same place, without debug:=true, keep the calibration.
- `data/software/settings.yaml` bridge-plane-distance: Hiwonder's manual says that later starts at the same place, without debug:=true, use the stored calibration.
- `data/software/startup-steps.yaml` ready-beep: Hiwonder's manual says that the start is over with the beep and then the start pose; on 2026-12-28 the start pose came 43 s after the launch, before the beep. Hiwonder's public code waits 50 s instead of 100 s.
- `data/software/systemd-units.yaml` start-app-node: Hiwonder's public code has a unit of the same name (src/bringup/scripts/start_app_node.service) that starts the launch file directly and restarts it always. It is made for a robot without a container, so do not use it on this one.
<!-- END GENERATED -->

</details>

**Next:** the [programming interfaces](../api/README.md), to write a program that allows for all this, and
[operations](../software/operations.md), for stopping the robot's programs and starting them again. The rest of this part is for looking things
up; it begins with [conventions](conventions.md), which explains the marks beside each fact.

## Open questions

Because most entries were read and not provoked, one of them may show itself differently on your robot, or not at all. The
examined control board probably runs another firmware version than the file that the maker publishes (inferred), so an entry that rests
on that file may not hold for your board.
How the open points of the whole spec can be settled is on [open questions](open-questions.md).

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>32 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](references.md#maker-code))

  <details>
  <summary>85 places cited</summary>

  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
  - src/driver/ros_robot_controller_msgs/msg/BusServoState.msg
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/driver/controller/controller/step_controller.py, function cmd_vel
  - src/driver/controller/controller/move_controller.py, function set_traveling_callback
  - src/driver/controller/controller/move.py, function CmdVelGenerator (an endless loop without a test for zero)
  - src/driver/servo_controller/servo_controller/servo_controller.py, function set_position
  - src/driver/servo_controller/servo_controller/controller_manager.py, function publish_joint_states
  - src/driver/controller/config/ekf.yaml
  - src/driver/controller/launch/odom_publisher.launch.py (the node is commented out in the list it returns)
  - src/driver/servo_controller/servo_controller/controller_manager.py, functions joint_controller_callback and main
  - src/simulations/rospider_description/launch/robot_description.launch.py, remappings
  - src/driver/controller/controller/move_controller.py, functions set_pose1_callback and main
  - src/driver/kinematics_msgs/srv/SetPose1.srv
  - src/driver/controller/controller/step_controller.py, functions set_build_in_pose and cmd_param_callback
  - src/driver/controller/controller/move_controller.py, functions set_leg_absolute_callback, set_leg_relatively_callback and main
  - src/driver/controller/controller/step_controller.py, function set_leg_position
  - src/driver/servo_controller/config/servo_controller.yaml, arm_controller
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function follow_trajectory_callback
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, functions set_pose_target and set_pose_target_srv
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function pwm_servo_read_and_unpack
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function recv_task
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_imu and get_imu
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function pub_callback
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions packet_report_key and get_button
  - src/peripherals/launch/include/ld19.launch.py, angle_crop_min and angle_crop_max
  - src/peripherals/config/lidar_filters_config.yaml
  - src/example/example/yolo_detect/yolo_node.py
  - src/navigation/launch/include/navigation_base.launch.py
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, class JointTrajectoryActionController
  - src/driver/servo_controller/servo_controller/joint_position_controller.py, function pos_rad_to_pulse
  - src/driver/servo_controller_msgs/msg/ServoPosition.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_set_position
  - src/driver/servo_controller/servo_controller/action_group_controller.py, function run_action
  - src/driver/servo_controller/launch/servo_controller.launch.py
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, function set_pose_target
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function get_ik
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, functions getTheta1 and getTheta2
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so, function getTheta2
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, class SearchKinematicsSolutionsNode
  - src/driver/controller/controller/move_controller.py, function pose_transform_euler_callback
  - src/driver/kinematics/kinematics/kinematics.so, function set_step_mode at 0xA7B4
  - src/driver/controller/controller/move.py, function MovingGenerator
  - src/driver/kinematics/kinematics/kinematics.so, step table at 0x48E4C
  - src/driver/controller/controller/move_controller.py, function odometry_publish
  - src/driver/controller/controller/step_controller.py, function __init__
  - src/driver/servo_controller/config/servo_controller.yaml, coxa_RM_joint
  - src/driver/kinematics/kinematics/config.py, coxa_joint_RM
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/urdf/rospider_description.csv, rows end_RM and end_RR
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions get_button, get_battery and get_sbus
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, function set_bus_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_read_and_unpack
  - src/driver/sdk/sdk/common.py, range_rgb
  - src/driver/sdk/sdk/led.py, imports
  - src/peripherals/launch/lidar.launch.py
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/joystick_control.launch.py, init
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py
  - src/driver/kinematics/launch/kinematics_node.launch.py
  - src/driver/kinematics/setup.py, console_scripts (empty)
  - src/driver/sdk/sdk/common.py functions loginfo, plot_one_box, bgr8_to_jpeg, show_faces and warp_affine
  - src/app/app/perform_actions.py functions turn_round, dance_routine and _set_running_state
  - src/driver/controller/controller/step_controller.py, functions loop and cmd_vel
  - src/app/app/model/hand_landmark.py
  - src/slam/launch/include/slam_base.launch.py
  - src/slam/slam/map_save.py
  - src/slam/launch/slam.launch.py
  - src/slam/launch/include/robot.launch.py
  - src/navigation/launch/include/navigation_base.launch.py, container_name_full
  - src/example/example/rgbd_example/include/object_classification.py
  - src/driver/controller/controller/step_controller.py, class StepController
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/controller/controller/step_controller.py, function loop
  - src/driver/controller/controller/oled_show.py
  - src/driver/controller/controller/move.py, function CmdVelGenerator
  - src/driver/controller/controller/step_controller.py, RIPPLE_GAIT and TRIPOD_GAIT
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function get_battery (the comment)
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function set_led
  - src/driver/controller/controller/move_controller.py, translation_limits
  - src/driver/kinematics/kinematics/kinematics.so

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](references.md#maker-schematic))
  - sheets 1 and 2 (no such circuit)
  - sheet 2, servo sockets
- [Hiwonder's product page](https://www.hiwonder.com/products/rospider) ([details](references.md#maker-product-page)): section "Specifications"
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](references.md#maker-manual-chapter-1))

  <details>
  <summary>6 places cited</summary>

  - section 1.8.2.2
  - section 1.8.2.1
  - section 1.3.2.2
  - section 1.8.2.4
  - section 1.2.2.1 (figure)
  - section 1.3.2.2 and section 1.4.2.3

  </details>

- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](references.md#maker-manual-chapter-2)): sections 2.4.4 and 2.5.4 (swapped) and 2.2, 2.3 (right)
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](references.md#maker-manual-chapter-9)): page 11
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](references.md#maker-manual-chapter-11)): pages 50 and 51
- [Issue 1 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/issues/1) ([details](references.md#maker-code-issue-1))
- [Pull request 2 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/2) ([details](references.md#maker-code-pull-request-2))
- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](references.md#maker-control-board-firmware))

  <details>
  <summary>7 places cited</summary>

  - address 0x080113C0 (only functions 1, 2, 5 and 10 are handled)
  - address 0x0800F5A8
  - address 0x0801152C (the receiving task)
  - address 0x0800FAB8
  - address 0x080114B0
  - address 0x08013954 (command 19)
  - address 0x0801146C

  </details>

- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](references.md#maker-ring-microphone-lesson))
  - page 56
  - page 53
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](references.md#maker-servo-bus-protocol)): section 4, paragraph 11 (command 9) and the table of commands (command 19)
- [HX-12H manual](https://drive.google.com/file/d/1r_L8-aj1H0S94IMv0RAg3v7i0OkexT0r/view) ([details](references.md#maker-hx-12h-user-manual)): section 2.1
- [HX-12H product page](https://www.hiwonder.com/products/hx-12h) ([details](references.md#maker-hx-12h-product-page))
- [LD19 data sheet](https://ws.dfrobot.com.cn/Fi2C_5ICX6v1yCkN1mJls6WYbLvt) ([details](references.md#ldrobot-ld19-data-sheet))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](references.md#ldrobot-ldlidar-ros2-source))
  - ldlidar_driver/src/filter/tofbf.cpp, NearFilter
  - ldlidar_driver/src/dataprocess/lipkg.cpp, AssemblePacket
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](references.md#deptrum-aurora-930-ros2-driver-source)): src/ros2_device.cc function FramePublisherThread
- [ROS 2 Fast DDS tutorial](https://github.com/ros2/ros2_documentation/blob/humble/source/Tutorials/Advanced/FastDDS-Configuration.rst) ([details](references.md#ros2-fast-dds-tutorial))
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](references.md#eprosima-fast-dds-shared-memory-documentation)): section "Shared Memory Transport", default of segment_size
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([details](references.md#ros2-rmw-fastrtps-source)): section "Change publication mode"
- [launch](https://github.com/ros2/launch/tree/1.0.6) ([details](references.md#ros2-launch-source)): launch/launch/actions/group_action.py
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](references.md#ros2-launch-ros-source)): launch_ros/launch_ros/actions/push_ros_namespace.py
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](references.md#ros2-rclpy-source))

  <details>
  <summary>6 places cited</summary>

  - rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
  - rclpy/rclpy/executors.py, class MultiThreadedExecutor
  - rclpy/rclpy/action/server.py, function default_cancel_callback
  - rclpy/rclpy/executors.py, class SingleThreadedExecutor
  - rclpy/rclpy/node.py, function get_parameters_by_prefix
  - rclpy/rclpy/subscription.py, class Subscription

  </details>

- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](references.md#ros2-rosidl-python-source))
  - rosidl_generator_py/resource/_msg.py.em, the check of a floating-point field
  - rosidl_generator_py/resource/_msg.py.em, the check of a list of numbers
- [tf2](https://github.com/ros2/geometry2/tree/0.25.6) ([details](references.md#ros2-geometry2-source)): tf2/src/static_cache.cpp, insertData
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](references.md#slam-toolbox-source))
  - lib/karto_sdk/src/Karto.cpp, Validate
  - src/laser_utils.cpp, makeLaser
  - src/map_saver.cpp
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](references.md#nav2-source))
  - nav2_controller/src/controller_server.cpp, publishZeroVelocity
  - nav2_costmap_2d/plugins/obstacle_layer.cpp, max_obstacle_height
  - nav2_map_server/src/map_io.cpp
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([details](references.md#opencv-source)): modules/video/src/tracking/tracker_nano.cpp, function update
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([details](references.md#pinto0309-hand-gesture-source)): section "model/hand_landmark/hand_landmark.py"
- [Student project: measurements](https://github.com/rospider/rospider-2nd/blob/main/docs/experiments/2026-11-17-robot-readonly-measurement.md) ([details](references.md#rospider-2nd-robot-measurements)): section 13
- [Second team's measurements](https://github.com/cosmo0511/hiwonder-rospider/blob/main/tasks/obstacle_rl/real/MEASURE.md) ([details](references.md#cosmo0511-rospider-measurements)): section 2

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
