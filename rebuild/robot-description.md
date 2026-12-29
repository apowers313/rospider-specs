<!--
title: Robot description
description: "How to write the robot's model file again -- all 51 links and 50 joints with exact numbers, shapes, masses, the programs that turn joint angles into frames, the whole tree of frames, and tests with expected places."
part: rebuild
status: draft
order: 64
group: The robot programs
-->
# Robot description

The robot description tells every program where the parts of the robot are. It is a model of 51 links (rigid parts, or mere points with axes) and of the 50 joints that hang them together. Two ready-made programs
join the model with the angles of the 24 servos and publish where each part stands. The readings of the camera and the lidar can be placed in the room only in this way, so mapping and the views on a screen
depend on it. The walking program and the arm calculation do not read the model; they carry their own lengths. You write only the model. A copy must have the same names and numbers, or readings land in the wrong place.

This page rests on the maker's model files and on the finished model that the examined robot held while it ran on 2026-12-29, which has the same numbers. The numbers describe a drawing, not a measured robot. With this page
you can write the file equal to the original, but how well it fits a real robot is not known; [mechanical](../hardware/mechanical.md#why-the-model-is-most-likely-right) says what speaks for it.

Read first: [launch tree](launch-tree.md#the-robot-model-robot_descriptionlaunchpy) for how the two programs are started.

The drawing shows how the parts hang on each other. A frame is a set of axes with a name, fixed to a part, and every link has one. Each box is a frame or a group of frames, and each arrow leads from a parent to what it carries.
Thin arrows are fixed; thick ones turn with a servo.

```mermaid
flowchart TD
  O[odom] -->|position filter| BF[base_footprint]
  BF --> BL["base_link<br/>body"]
  BL --> LC["six leg_center<br/>hip places"]
  LC ==>|hip, upper leg, knee| T["six tibla<br/>lower legs"]
  T --> EN["six end<br/>feet"]
  BL --> LI[lidar_link, lidar_frame]
  BL --> IM[imu_link]
  BL ==>|joint1 to joint4| L4[link4]
  L4 --> CC[camera_connect_link]
  CC --> DC[depth_cam_link]
  DC -->|launch file| DL[depth_camera_link, rgb_camera_link]
  L4 ==>|joint5| L5[link5]
  L5 --> EE[end_effector_link]
  L5 --> GR[gripper_link]
  GR ==>|servo 24| FI[six finger links]
```

The model itself begins at `base_footprint`; the arrows marked "position filter" and "launch file" come from [other programs](#frames-that-are-not-in-the-model). The drawing leaves out `depth_cam_frame`, which also hangs on `depth_cam_link` and
which nothing on the robot uses. The spelling `tibla` is the maker's and must stay.

## How a servo position becomes a place

Take servo 20, the shoulder of the arm, at count 720. A count is the servo's own unit of position: one count is 0.24 degrees, and 500 is angle zero. The servo program (`/controller_manager`) turns the count into the angle 0.9215 rad. It sends the
angle under the name `joint2` on the topic, a named channel for messages, `/controller_manager/joint_states`.

The program `joint_state_publisher` takes that message in. Twenty times a second it sends one message on `/joint_states` with the last angle of every joint that turns. It adds the five finger joints that have no servo of their own,
because it can work out their angles from `r_joint`, the finger joint that servo 24 turns.

The program `robot_state_publisher` looks up `joint2` in the model and turns the frame `link2` against its parent `link1` by the angle. It publishes the result, a transform (place and turn of one frame in another), on the topic `/tf`. The
fixed joints it publishes once, on `/tf_static`. A program that wants to know where the camera is multiplies the transforms from `base_link`, the reference point in the body, up to `depth_cam_link`.

This has two consequences:

- The frames follow the commands, not the servos, because the servo program [reports what it was told](servo-program.md#reported-states). So they do not show an arm that is blocked or still on its way (inferred).
- A joint whose name is spelled differently in the messages and in the model stays at angle 0 without an error. So the names must match the [servo settings](servo-program.md#settings-file) letter by letter.

How this is known: Hiwonder's code for the servo program, and the published source of the [two other programs](#the-two-programs-that-publish-the-frames).

## What you need

To make this path again you write only the model, because all the programs in it are ready-made. The table gives the versions to install. `xacro` joins a model that is split over several files into one file in URDF, the format in which ROS
programs read a robot model. The program with the ending `_gui` shows sliders for the joints and serves only for looking at the model.

| Part | Version on the examined robot | Where from |
|---|---|---|
| `xacro` | 2.0.8 | Ubuntu package `ros-humble-xacro` |
| `robot_state_publisher` | 3.0.3 | `ros-humble-robot-state-publisher` |
| `joint_state_publisher`, `joint_state_publisher_gui` | 2.4.0 | packages of these names |
| 41 shape files, one for each part that is drawn | -- | [Hiwonder's code](../overview/references.md#maker-code), folder `src/simulations/rospider_description/meshes` |

The shape files are the one part of the model that this page cannot replace: it gives the box round each, not the surface. They are public and under the MIT license, so you may download and use them. This spec does not hold them. You can also draw your own or put boxes in their place; the sizes are under [shapes](#shapes).

How this is known: versions measured ([container-packages.txt](../evidence/2026-12-29-computer-and-container/container-packages.txt)); the shape files from Hiwonder's code.

## The package and its files

The model lives in the ROS package `rospider_description`, whose folders and other files are on [launch tree](launch-tree.md#package-files). Other programs know only one file in it, `urdf/rospider.xacro`. The launch file, a script that starts ROS programs,
turns it into the finished model with the command `xacro`. The robot's name in the model is `rospider`.

The maker splits the model into eight more files in the folder `urdf`. The first file includes them in this order:

| File | What it holds |
|---|---|
| `materials.xacro` | eight named colors |
| `inertial_matrix.xacro` | helpers for inertias, unused |
| `base.urdf.xacro` | body and legs |
| `lidar.urdf.xacro` | lidar |
| `imu.urdf.xacro` | motion sensor |
| `depth_camera.urdf.xacro` | camera |
| `arm.urdf.xacro` | arm |
| `gripper.urdf.xacro` | fingers |

A copy may be one plain file, because only the result counts. A ninth file, `rospider_description.csv`, is left from the drawing program and is read by nothing.

**In the original, an edit of an included file works only after a build of the package.** The first file comes from the source folder if the switch [`need_compile`](../software/configuration.md#the-makers-switches) is `False`, as delivered. But it names its included files and the shapes by
`$(find rospider_description)`, that is, in the *installed* package. In yours, name the files relative to the first one.

How this is known: Hiwonder's code.

## The two programs that publish the frames

The finished model goes to two programs: one collects the angles, the other turns them into frames. You need not write either, but they must get these inputs and settings. A setting that you leave out keeps its default.

| | `joint_state_publisher` | `robot_state_publisher` |
|---|---|---|
| Takes in | the model from `/robot_description`; `/controller_manager/joint_states` | the model as its parameter `robot_description`; `/joint_states` (best effort) |
| Sends | `/joint_states`, `sensor_msgs/msg/JointState`: names and `position`; `velocity` and `effort` empty; `frame_id` empty | `/tf`, `/tf_static`, and the model as text on `/robot_description`, once, kept for late listeners |
| Set by the launch file | `source_list` `['/controller_manager/joint_states']`, `rate` 20.0 | `frame_prefix` empty, `use_sim_time` false |
| Left at its default | `use_mimic_tags` true, `publish_default_positions` true, `delta` 0.0 | `publish_frequency` 20.0, `ignore_timestamp` false |

The row "Set by the launch file" matters most. Without `source_list` the angles of the servo program never arrive, and with `use_mimic_tags` left true the five finger joints move along with `r_joint`. Until the servo program speaks, all angles are 0.

A program of your own should look angles up in `/joint_states` by name, not by place. The 24 servo joints come first, in the order of the servo program from `coxa_LF_joint` to `r_joint`. Behind them stand the five joints that follow
`r_joint`, in the order in which the joints stand in the model: `l_joint`, `l_in_joint`, `l_out_joint`, `r_in_joint`, `r_out_joint` (inferred). So write the joints of your model in the order of the tables on this page.

How this is known: the programs' settings, topics and the message measured on 2026-12-29, but that reading was cut off after 24 names, so the order of the last five is inferred. Why each program sends what it does is from their source
([joint_state_publisher](../overview/references.md#ros-joint-state-publisher-source), [robot_state_publisher](../overview/references.md#ros-robot-state-publisher-source)).

## Reading the numbers

Before you copy the tables of joints, learn to read a row, so that you can test what you wrote. Lengths are in meters, angles in radians and masses in kilograms. The axes of `base_link` point ahead (x), to the left (y) and up (z). A row says
where the child's frame lies in its parent's frame, by this rule:

`T = [ Rz(y) Ry(p) Rx(r) Rot(u, q) | p ]`

T is the transform. Its left part, before the bar, is the turn; its right part, behind the bar, is the place. Mind the letter p, which has two meanings.

| Symbol | Meaning | Unit |
|---|---|---|
| p behind the bar | the place (x, y, z) from the row | m |
| r, p, y in round brackets | the three numbers of the turn from the row: roll, pitch, yaw | rad |
| Rx, Ry, Rz | the turns about the parent's fixed axes x, y and z | -- |
| u | the axis from the row, given in the child's frame; bring it to length 1 first, because a few axes in the tables are off by some millionths | -- |
| q | the angle of the joint; for a joint that follows another, the other's angle times the factor | rad |
| Rot(u, q) | the turn by q about u, right-handed; left out for a fixed joint | -- |

So a point c, given in the child's frame, lies at `p + Rz Ry Rx Rot c` in the parent's frame. To get the place of a foot in `base_link`, multiply the T of every joint on the way, beginning at the body.

The angle of a servo joint is `(count - 500) x 0.24 degrees`. Whether it counts as plus or minus stands with each joint on [servo program](servo-program.md#settings-file), and the exact conversion [below it](servo-program.md#angles-and-counts).

How this is known: the URDF format; that the rule is right was checked against 24 transforms that the robot published, see [check your copy](#check-your-copy).

## Joints

These tables hold every joint with the numbers of the model; the longer ones are rounded to nine digits. A fixed joint never moves, and a revolute joint turns about its axis. The tables go from the body outward, and each joint hangs on
a link that came before. [Mechanical](../hardware/mechanical.md#reference) has the movable joints again with rounded numbers and other sources beside them.

### Body, lidar and motion sensor

Four fixed joints begin the tree. Its root is `base_footprint`, a frame without shape and mass straight under `base_link`; in spite of its name it does [not lie at the floor](../hardware/mechanical.md#axes-and-reference-point).

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,parent,child,xyz_m,rpy_rad where=group:body -->
| Joint | Parent | Child | Place x, y, z (m) | Turn r, p, y (rad) |
|---|---|---|---|---|
| base_joint | base_footprint | base_link | 0, 0, 0.116091082 | 0, 0, 0 |
| lidar_link_joint | base_link | lidar_link | 0.10163, 0.00022075, 0.035152 | 0, -0.001086, 0.00072249 |
| lidar_frame_joint | lidar_link | lidar_frame | 0, 0, 0 | 0, 0, 0 |
| imu_joint | base_link | imu_link | 0.0048416, 0.011168, -0.0057398 | 0, 0, -1.57079633 |
<!-- END GENERATED -->

The first three rows place the lidar, so a mistake in them shifts every scan. The turn in the row `imu_joint` is right, but its place is not that of the real motion sensor, because [it lies below the body](frame-and-legs.md#the-joint-tree).

### Legs

Six legs hang on the body. The names put the part first: `coxa` is the hip, `femur` the upper leg, `tibla` the lower leg. Then comes the leg: `L` left or `R` right, and `F` front, `M` middle or `R` rear. Each leg is a chain of five joints:

1. `leg_center_..._joint`, fixed, holds the place of the hip on the body.
2. `coxa_..._joint` sits at the same place, adds the direction of the leg and turns with the hip servo.
3. `femur_..._joint` turns the upper leg, 45 mm further out.
4. `tibla_..._joint` is the knee, [77 mm from there](../hardware/mechanical.md#legs).
5. `end_..._joint`, fixed, holds the frame of the foot.

Upper leg and knee turn about -z of their frames on the left legs and about +z on the right legs. The small angles of about 0.001 come from the drawing and mean nothing; they are kept so that a copy equals the original. One row is
wrong in the original: `end_RM_joint` puts the foot of the right middle leg [16 mm beside its place](#what-a-rebuild-should-not-copy).

<details>
<summary>Place, turn and axis of the 30 joints of the legs</summary>

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,joint_type,parent,child,xyz_m,rpy_rad,axis where=group:leg -->
| Joint | Type | Parent | Child | Place x, y, z (m) | Turn r, p, y (rad) | Axis x, y, z |
|---|---|---|---|---|---|---|
| leg_center_LF_joint | fixed | base_link | leg_center_LF | 0.10463, 0.050629, 0.016552 | 0, 0, 0 | does not apply |
| coxa_LF_joint | revolute | leg_center_LF | coxa_LF | 0, 0, 0 | -0.0010803, -0.0010787, 0.78612 | 0.0010787, -0.0010802, 1 |
| femur_LF_joint | revolute | coxa_LF | femur_LF | 0.045042, -0.00052682, 0.0011277 | -1.5708, 0, 0 | 0, 0, -1 |
| tibla_LF_joint | revolute | femur_LF | tibla_LF | 0.071317, 0.029326, 0.00086661 | 0.00046199, -0.0012097, 1.5707 | 0, 0, -1 |
| end_LF_joint | fixed | tibla_LF | end_LF | 0.11519, -0.0097341, 0.001174 | 0, 0, 0 | does not apply |
| leg_center_LM_joint | fixed | base_link | leg_center_LM | 0.011327, 0.073537, 0.016552 | 0, -0.001086, 0.00072249 | does not apply |
| coxa_LM_joint | revolute | leg_center_LM | coxa_LM | 0, 0, 0 | 0.001086, 0, 1.5701 | 0, 0, 1 |
| femur_LM_joint | revolute | coxa_LM | femur_LM | 0.045042, -0.00039312, 0.0011769 | -1.5719, 0, 0.00072249 | 0, 0, -1 |
| tibla_LM_joint | revolute | femur_LM | tibla_LM | 0.07132, 0.02932, 0.0040547 | 0.00039899, -0.0010859, 1.5707 | 0, 0, -1 |
| end_LM_joint | fixed | tibla_LM | end_LM | 0.11519, -0.0097478, -0.0020999 | 0, 0, 0 | does not apply |
| leg_center_LR_joint | fixed | base_link | leg_center_LR | -0.082126, 0.050982, 0.016552 | 0, -0.001086, 0.00072249 | does not apply |
| coxa_LR_joint | revolute | leg_center_LR | coxa_LR | 0, 0, 0 | 0.00076805, -0.00076775, 2.356 | 0, 0, 1 |
| femur_LR_joint | revolute | coxa_LR | femur_LR | 0.045039, 0.00014539, 0.0011769 | -1.5718, 0.0010443, 0 | 0, 0, -1 |
| tibla_LR_joint | revolute | femur_LR | tibla_LR | 0.071353, 0.029246, 0.0031441 | 0.00020896, -0.0010431, 1.5707 | 0, 0, -1 |
| end_LR_joint | fixed | tibla_LR | end_LR | 0.11519, -0.0097478, -0.00039987 | -0.00020896, 0, 0 | does not apply |
| leg_center_RF_joint | fixed | base_link | leg_center_RF | 0.10463, -0.050623, 0.016552 | 0, 0, 0 | does not apply |
| coxa_RF_joint | revolute | leg_center_RF | coxa_RF | 0, 0, 0 | 0, 0, -0.78612 | 0, 0, 1 |
| femur_RF_joint | revolute | coxa_RF | femur_RF | 0.045041, 0.0005255, 0.0011769 | 1.5719, 0, 0 | 0, 0, 1 |
| tibla_RF_joint | revolute | femur_RF | tibla_RF | 0.071317, -0.029326, 0.00096668 | -0.00046096, -0.0010802, -1.5707 | 0, 0, 1 |
| end_RF_joint | fixed | tibla_RF | end_RF | 0.11519, 0.009749, 0.0010888 | 0, 0, 0 | does not apply |
| leg_center_RM_joint | fixed | base_link | leg_center_RM | 0.011327, -0.073531, 0.016552 | 0, -0.0010946, -0.00072621 | does not apply |
| coxa_RM_joint | revolute | leg_center_RM | coxa_RM | 0, 0, 0 | -0.0010945, 0, -1.5708 | 0, 0, 1 |
| femur_RM_joint | revolute | coxa_RM | femur_RM | 0.045041, 0.00027583, 0.0011769 | 1.5719, 0, 0 | 0, 0, 1 |
| tibla_RM_joint | revolute | femur_RM | tibla_RM | 0.071317, -0.029326, 0.00061658 | -0.00046804, -0.0010945, -1.5707 | 0, 0, 1 |
| end_RM_joint | fixed | tibla_RM | end_RM | 0.1107, 0.011377, 0.016938 | 0, 0, 0 | does not apply |
| leg_center_RR_joint | fixed | base_link | leg_center_RR | -0.082126, -0.050977, 0.016552 | 0, -0.0010946, -0.00072621 | does not apply |
| coxa_RR_joint | revolute | leg_center_RR | coxa_RR | 0, 0, 0 | -0.00077413, -0.00077383, -2.356 | 0, 0, 1 |
| femur_RR_joint | revolute | coxa_RR | femur_RR | 0.045039, -0.00024527, 0.0011769 | 1.5718, 0, 0 | 0, 0, 1 |
| tibla_RR_joint | revolute | femur_RR | tibla_RR | 0.071321, -0.029325, 0.0017059 | -0.00027645, -0.0010484, -1.5707 | 0, 0, 1 |
| end_RR_joint | fixed | tibla_RR | end_RR | 0.11519, 0.009749, 0.00093881 | 0, 0, 0 | does not apply |
<!-- END GENERATED -->

</details>

### Arm and gripper base

The arm stands on the body like a seventh chain. Servos 19 to 23 turn `joint1` to `joint5`: the first turns the whole arm, the next three tilt it, and the last rolls the wrist. `gripper_link` is the servo housing that carries the fingers.
`end_effector_link` is a point in front of the wrist.

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,joint_type,parent,child,xyz_m,rpy_rad,axis where=group:arm -->
| Joint | Type | Parent | Child | Place x, y, z (m) | Turn r, p, y (rad) | Axis x, y, z |
|---|---|---|---|---|---|---|
| joint1 | revolute | base_link | link1 | 0.065006, 0, 0.082583 | 0, 0, 0 | 0.00040398, 0, 1 |
| joint2 | revolute | link1 | link2 | -2.7885e-05, 0.00045188, 0.043027 | 0, 0, 0 | 0, -1, 0 |
| joint3 | revolute | link2 | link3 | 0, -0.00015386, 0.08 | 0, 0, 1.2291e-05 | 0, -1, 0 |
| joint4 | revolute | link3 | link4 | 0.00035733, 0.0010042, 0.080556 | 0, -0.014429, 0 | 0, -1, 0 |
| joint5 | revolute | link4 | link5 | -0.0010511, 0.0027762, 0.049547 | 0, 0, 0 | 0, 0, 1 |
| gripper_joint | fixed | link5 | gripper_link | -5.1766e-05, 0, 0.0034996 | 0, 0, 0 | does not apply |
| end_effector_joint | fixed | link5 | end_effector_link | 0, 0, 0.08 | 0, 0, 0 | does not apply |
<!-- END GENERATED -->

The arm calculation (`/arm_kinematics`) reckons differently. It [leaves out the small sideways offsets](manipulator-kinematics-program.md#the-arm-in-the-calculation) and counts from [another origin](manipulator-kinematics-program.md#origin-axes-and-lengths). The point it calls the end of the arm lies
[about 37 mm beyond `end_effector_link`](../hardware/mechanical.md#where-the-arm-ends). So convert a place taken from these frames before you hand it to that program.

### Camera

The camera hangs on `link4`, before the joint that turns the gripper, so it does not turn with it. Follow the chain from the body to the camera: four servo joints carry `link1` to `link4`, the camera hangs fixed on `link4`, and in the pose after a start it looks 29.2 degrees below level.

![The coordinate frames from base_link over link1 to link4 to the depth camera, seen from the right side, with the axes of each frame](../images/depth-camera/frames-from-body-to-camera.svg)

Three fixed joints make the last piece of this chain. The numbers -1.57079633 and 3.14159265 stand for quarter and half turns.

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,parent,child,xyz_m,rpy_rad where=group:camera -->
| Joint | Parent | Child | Place x, y, z (m) | Turn r, p, y (rad) |
|---|---|---|---|---|
| camera_connect_joint | link4 | camera_connect_link | -0.0417060267, 0, 0.0448484119 | 0, 0, -1.57079633 |
| depth_cam_joint | camera_connect_link | depth_cam_link | 0, 0, 0.014475 | 3.14159265, -1.57079633, -1.57079633 |
| depth_cam_joint_sim | depth_cam_link | depth_cam_frame | 0, 0, 0 | -1.57079633, 0, -1.57079633 |
<!-- END GENERATED -->

Pictures and depth points do not use `depth_cam_link` itself but two more frames at the same point, which [other programs add](#frames-that-are-not-in-the-model).

### Fingers

Two fingers of three links each close the tree. Servo 24 turns `r_joint`, and the five other joints follow it; all six are revolute. The column "Follows" gives the factor for the angle.

The axis and turn of `r_out_joint` look unlike those of its mirror image `l_out_joint`, but they are meant so, because the shape `r_out_link` was drawn in a frame that lies differently. With these numbers both finger tips keep their
direction while the gripper closes, to within 0.3 degrees.

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,parent,child,xyz_m,rpy_rad,axis,follows where=group:gripper -->
| Joint | Parent | Child | Place x, y, z (m) | Turn r, p, y (rad) | Axis x, y, z | Follows |
|---|---|---|---|---|---|---|
| r_joint | gripper_link | r_link | -0.0066673, -0.013997, 0.033624 | 0.69807, -0.013488, 0.00018494 | 0.99996, -0.004699, -0.0070434 | does not apply |
| l_joint | gripper_link | l_link | -0.0066671, 0.014011, 0.033624 | -0.69813, -0.013488, 0.00018494 | 0.99997, 0.0055811, -0.0058397 | r_joint x -1 |
| l_in_joint | gripper_link | l_in_link | -0.0069227, 0.0050038, 0.052592 | -0.70347, -0.013488, 0.00018494 | 0.99996, 0.0046983, -0.0070439 | r_joint x -1 |
| l_out_joint | l_in_link | l_out_link | 0.0030045, -0.00016649, 0.030005 | 0.70347, -0.00059773, -0.00074951 | -1, 0.00021123, 0 | r_joint x -1 |
| r_in_joint | gripper_link | r_in_link | -0.0069226, -0.0049819, 0.052575 | 0.70163, -0.013488, 0.00018494 | -0.99996, 0.0046987, 0.0070436 | r_joint x -1 |
| r_out_joint | r_in_link | r_out_link | 0.0029971, 0.00014485, 0.030071 | -1.5721, -0.86916, 1.5723 | 0.0091248, -0.00051139, 0.99996 | r_joint x 1 |
<!-- END GENERATED -->

### Limits

A joint that turns is not complete without limits: URDF wants four of them for each. The two angles limit only sliders and motion planning; nothing on the robot cuts a command to them. Effort and velocity are placeholders.
The pattern is simple: most joints of one kind share their limits, in radians. Upper legs turn from -1.75 to 1.75 and lower legs from -1.75 to 1.35 or 1.375. `joint1` may make a half turn each way, `joint2` to `joint5` go from -2.09 to 2.09, and the finger joints from -0.66 to 0.75.

<details>
<summary>Lower and upper angle, effort and velocity of the 29 joints that turn</summary>

<!-- BEGIN GENERATED table file=data/hardware/model-joints.yaml columns=joint,limit_low_rad,limit_high_rad,effort,velocity where=joint_type:revolute -->
| Joint | Lower limit (rad) | Upper limit (rad) | Effort (N m) | Velocity (rad/s) |
|---|---|---|---|---|
| coxa_LF_joint | -1 | 1.5 | 1 | 1 |
| femur_LF_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_LF_joint | -1.75 | 1.35 | 1 | 1 |
| coxa_LM_joint | -1 | 1.5 | 1 | 1 |
| femur_LM_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_LM_joint | -1.75 | 1.35 | 1 | 1 |
| coxa_LR_joint | -1 | 1.5 | 1 | 1 |
| femur_LR_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_LR_joint | -1.75 | 1.375 | 1 | 1 |
| coxa_RF_joint | -1.5 | 1 | 1 | 1 |
| femur_RF_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_RF_joint | -1.75 | 1.375 | 1 | 1 |
| coxa_RM_joint | -1 | 1.5 | 1 | 1 |
| femur_RM_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_RM_joint | -1.75 | 1.375 | 1 | 1 |
| coxa_RR_joint | -1 | 1.5 | 1 | 1 |
| femur_RR_joint | -1.75 | 1.75 | 1 | 1 |
| tibla_RR_joint | -1.75 | 1.375 | 1 | 1 |
| joint1 | -3.14159265 | 3.14159265 | 1000 | 10 |
| joint2 | -2.09 | 2.09 | 1000 | 10 |
| joint3 | -2.09 | 2.09 | 1000 | 10 |
| joint4 | -2.09 | 2.09 | 1000 | 10 |
| joint5 | -2.09 | 2.09 | 1000 | 10 |
| r_joint | -0.66 | 0.75 | 1000 | 10 |
| l_joint | -0.66 | 0.75 | 1000 | 10 |
| l_in_joint | -0.66 | 0.75 | 1000 | 10 |
| l_out_joint | -0.66 | 0.75 | 1000 | 10 |
| r_in_joint | -0.66 | 0.75 | 1000 | 10 |
| r_out_joint | -0.66 | 0.75 | 1000 | 10 |
<!-- END GENERATED -->

</details>

The hips differ: -1 to 1.5 on the left, -1.5 to 1 on the right front leg. The right middle and right rear hip carry the limits of a left leg, which is a [fault of the original](../hardware/mechanical.md#faults-in-the-model).

How this is known: the model files, read by a program from the finished model; rounding only as said. The names of the leg parts, the servo numbers of the arm and the 37 mm are explained on the pages linked beside them.

## Links

The joints alone give every frame of the model. A link needs more only for two uses: a shape to be drawn, and a mass, a center of mass and an inertia to be simulated.

In this model [the masses are not weights](../hardware/mechanical.md#masses), so copy them only if you want an equal file. They add up to 1.6616 kg, while the maker states 3.2 kg for the robot with the Ultimate kit. The axes of all inertias are
parallel to the link's frame. The table rounds inertias to six digits and the rest to nine. The four links without a mass are pure frames.

<details>
<summary>Mass, center of mass and inertia of all 51 links</summary>

<!-- BEGIN GENERATED table file=data/hardware/model-links.yaml columns=link,mass_kg,center_m,inertia -->
| Link | Mass (kg) | Center of mass (m) | Inertia ixx, ixy, ixz, iyy, iyz, izz (kg m2) |
|---|---|---|---|
| base_footprint | does not apply | does not apply | does not apply |
| base_link | 0.42711 | 0.0092226, -0.00011073, 0.031938 | 0.00016369, -1.1862e-09, 7.6942e-07, 0.00032482, -5.9479e-08, 0.00046238 |
| leg_center_LF | 0.070703 | 0.062709, 0.062661, -0.028897 | 1.7308e-05, -1.2638e-06, 6.0336e-07, 1.7297e-05, 5.989e-07, 1.2747e-05 |
| coxa_LF | 0.008009 | 0.020827, -0.00060216, 0.00091868 | 1.7808e-06, -5.4871e-12, 3.0202e-10, 2.056e-06, 2.821e-11, 1.9917e-06 |
| femur_LF | 0.030408 | 0.027409, 0.0020759, -0.00032968 | 4.5672e-06, -7.3482e-07, -2.4696e-09, 6.7055e-06, 3.7044e-09, 6.8684e-06 |
| tibla_LF | 0.032286 | 0.0345205991, -0.0043677392, 0.000431221314 | 4.05019e-06, 1.14496e-07, 5.12975e-10, 9.69066e-06, 1.81844e-09, 9.6419e-06 |
| end_LF | 0.032286 | -0.080668, 0.0053663, -0.00074274 | 4.0502e-06, 1.145e-07, 5.1297e-10, 9.6907e-06, 1.8184e-09, 9.6419e-06 |
| leg_center_LM | 0.070702 | 6.6527e-05, 0.08865, -0.028898 | 1.8566e-05, 4.0491e-09, -2.5423e-09, 1.6039e-05, 8.5011e-07, 1.2747e-05 |
| coxa_LM | 0.008008 | 0.020823, -0.000587, 0.000942 | 1.7807e-06, 1.9716e-10, 6.1589e-11, 2.0554e-06, -5.3241e-11, 1.9909e-06 |
| femur_LM | 0.030408 | 0.027409, 0.002076, -0.00043 | 4.5672e-06, -7.3482e-07, -2.4653e-09, 6.7055e-06, 3.7056e-09, 6.8684e-06 |
| tibla_LM | 0.032286 | 0.034523, -0.004371, -0.002853 | 4.0502e-06, 1.1523e-07, -2.0521e-10, 9.6906e-06, 1.8348e-09, 9.6419e-06 |
| end_LM | 0.032286 | -0.080667, 0.005377, -0.000753 | 4.0502e-06, 1.1523e-07, -2.0521e-10, 9.6906e-06, 1.8348e-09, 9.6419e-06 |
| leg_center_LR | 0.070703 | -0.063487, 0.061915, -0.028829 | 1.7298e-05, 1.2645e-06, -6.0341e-07, 1.7306e-05, 6.0242e-07, 1.2749e-05 |
| coxa_LR | 0.008009 | 0.020826, -0.000604, 0.000942 | 1.7808e-06, 3.1957e-11, 7.4205e-11, 2.056e-06, -4.1277e-11, 1.9917e-06 |
| femur_LR | 0.030408 | 0.027415, 0.002047, 0.000352 | 4.5657e-06, -7.3259e-07, -2.8659e-09, 6.707e-06, 3.5772e-09, 6.8684e-06 |
| tibla_LR | 0.032286 | 0.034523, -0.004371, -0.001153 | 4.0502e-06, 1.1523e-07, -2.0369e-10, 9.6906e-06, 1.8364e-09, 9.6419e-06 |
| end_LR | 0.032286 | -0.080667, 0.005377, -0.000752 | 4.0502e-06, 1.1523e-07, -1.7961e-10, 9.6906e-06, 1.8466e-09, 9.6419e-06 |
| leg_center_RF | 0.070702 | 0.062711, -0.062663, -0.028899 | 1.7306e-05, 1.2623e-06, 6.0381e-07, 1.7296e-05, -5.991e-07, 1.2744e-05 |
| coxa_RF | 0.008006 | 0.02083, 0.000602, 0.000943 | 1.7807e-06, -7.2336e-12, 4.7237e-10, 2.0527e-06, 5.5505e-11, 1.9882e-06 |
| femur_RF | 0.030409 | 0.027409, -0.002076, -0.00033 | 4.5673e-06, 7.3496e-07, -2.0725e-09, 6.7057e-06, -3.8473e-09, 6.8686e-06 |
| tibla_RF | 0.032287 | 0.03452, 0.004372, 0.000335 | 4.0502e-06, -1.1515e-07, -1.9195e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| end_RF | 0.032287 | -0.080667, -0.005377, -0.000753 | 4.0502e-06, -1.1515e-07, -1.9195e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| leg_center_RM | 0.070702 | 6.7173e-05, -0.088653, -0.028898 | 1.8564e-05, -3.7009e-09, -2.4223e-09, 1.6039e-05, -8.5062e-07, 1.2745e-05 |
| coxa_RM | 0.008007 | 0.020833, 0.000603, 0.000943 | 1.7808e-06, -3.493e-10, 5.1199e-10, 2.0534e-06, 5.66e-11, 1.9892e-06 |
| femur_RM | 0.030409 | 0.027409, -0.002076, -0.000581 | 4.5673e-06, 7.3496e-07, -2.0688e-09, 6.7057e-06, -3.8481e-09, 6.8687e-06 |
| tibla_RM | 0.032287 | 0.03452, 0.004372, 0.000435 | 4.0502e-06, -1.1514e-07, -1.8999e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| end_RM | 0.032287 | -0.076178, -0.007005, -0.016503 | 4.0502e-06, -1.1514e-07, -1.8999e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| leg_center_RR | 0.070702 | -0.063489, -0.061918, -0.028829 | 1.7297e-05, -1.263e-06, -6.0364e-07, 1.7304e-05, -6.0286e-07, 1.2745e-05 |
| coxa_RR | 0.008006 | 0.02083, 0.000605, 0.000943 | 1.7807e-06, -4.47e-11, 4.7242e-10, 2.0527e-06, 5.5553e-11, 1.9882e-06 |
| femur_RR | 0.030409 | 0.027413, -0.002075, 0.000252 | 4.5673e-06, 7.3496e-07, -2.4736e-09, 6.7057e-06, -3.7185e-09, 6.8686e-06 |
| tibla_RR | 0.032287 | 0.03452, 0.004372, 0.000185 | 4.0502e-06, -1.1514e-07, -1.9159e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| end_RR | 0.032287 | -0.080667, -0.005377, -0.000753 | 4.0502e-06, -1.1514e-07, -1.9159e-10, 9.6909e-06, -1.832e-09, 9.6421e-06 |
| lidar_link | 0.0385601104 | -8.56383964e-05, -0.000153320671, 0.0152497445 | 4.66228e-06, -1.60676e-07, 5.26423e-09, 4.71625e-06, 1.11791e-08, 7.61233e-06 |
| lidar_frame | does not apply | does not apply | does not apply |
| imu_link | 0.00900725792 | -0.0159929564, -0.0186967364, 0.008 | 6.06215e-06, 8.20095e-10, 1.00079e-16, 2.95826e-06, 4.74614e-17, 9.01656e-06 |
| camera_connect_link | 0.0029007 | -0.00050566, 0.010186, 0.0012735 | 4.5276e-07, -3.2151e-10, -8.627e-12, 5.4068e-07, -1.2081e-08, 9.9085e-07 |
| depth_cam_link | 0.015428 | 0.00232981323, 0.000387137406, -2.84059741e-05 | 1.3945e-06, -1.5684e-08, -2.3104e-07, 1.2848e-05, 1.3156e-09, 1.361e-05 |
| depth_cam_frame | does not apply | does not apply | does not apply |
| link1 | 0.0189962908 | -0.000115601001, -0.000761364096, 0.0238385326 | 3.52402e-06, -9.57767e-11, 1.77834e-11, 2.9248e-06, 2.27264e-08, 2.43232e-06 |
| link2 | 0.0329250075 | 4.10101572e-05, -0.000694057244, 0.0514181828 | 3.91621e-05, -5.45462e-11, -1.84994e-07, 3.08454e-05, 3.58814e-09, 1.15082e-05 |
| link3 | 0.0329250074 | 4.05419618e-05, -0.000586002759, -0.0510182741 | 3.91622e-05, -5.40098e-11, -1.73787e-07, 3.08452e-05, 3.63874e-09, 1.15078e-05 |
| link4 | 0.00959141779 | 0.0041154, 0.00090347, 0.029224 | 7.94977e-06, -8.29446e-10, 5.68809e-08, 4.29063e-06, -1.84622e-10, 5.33833e-06 |
| link5 | 0.00101775299 | -2.24666296e-05, 3.5445723e-09, 0.00151538744 | 2.35834e-08, -1.92178e-12, -3.88573e-12, 2.3574e-08, -1.12284e-13, 4.40224e-08 |
| gripper_link | 0.017498849 | 0.00965509359, 0.004302389, 0.0291009876 | 4.12616e-06, -2.75103e-08, -7.61181e-09, 1.57023e-06, 2.25631e-08, 3.26121e-06 |
| end_effector_link | does not apply | does not apply | does not apply |
| r_link | 0.00206265648 | 0.00149476094, 0.000447162364, 0.00592213372 | 3.97216e-07, -2.75699e-10, -2.19901e-09, 3.22473e-07, 1.07304e-08, 7.78708e-08 |
| l_link | 0.00218924933 | 0.0014957, -0.00057138, 0.0064437 | 4.05342e-07, 3.60078e-10, -1.99676e-09, 3.31222e-07, -8.79338e-09, 7.7432e-08 |
| l_in_link | 0.000776872871 | 0.0017483, -7.3491e-05, 0.013616 | 9.87456e-08, 5.06341e-12, -6.79686e-10, 9.76635e-08, -6.12116e-12, 2.25695e-09 |
| l_out_link | 0.00384735908 | 0.0030024, 0.0023219, 0.0029375 | 2.8323e-07, -6.2446e-12, 1.1309e-11, 2.5422e-07, 6.0402e-08, 5.0204e-08 |
| r_in_link | 0.000776872871 | 0.00174497159, 4.83723237e-05, 0.0136380601 | 9.87466e-08, -5.11174e-12, -6.79692e-10, 9.76643e-08, -5.14019e-13, 2.25718e-09 |
| r_out_link | 0.0038474 | 0.0028811, -0.0023201, -0.0030022 | 5.0201e-08, -6.0409e-08, -1.1659e-11, 2.5422e-07, -4.9052e-12, 2.8323e-07 |
<!-- END GENERATED -->

</details>

### Shapes

You can postpone the shapes. Frames, `/tf` and all programs that start at power-on work without any shape file, because `robot_state_publisher` does not open them; only viewers and motion planning do (inferred).

41 links have a shape, one STL file (a surface made of triangles) each, in meters and without a scale. The same file serves for drawing and for collisions. The six `leg_center` links have no drawing but a ball of 5 mm radius for collisions, with its center at the link's origin. The other four links have nothing.

The table gives the box round each shape in the link's own frame, so that you can put a box or your own drawing in its place. Such a box has the size high corner minus low corner, its middle lies halfway between them, and it needs no turn. In the model write `<box size="..."/>` with the three sizes in meters where the `<mesh>` would stand, and the middle as the `xyz` of the shape's `<origin>`. Then viewers and motion planning have shapes without any file. The number of triangles and the size tell whether you have the maker's file.

<details>
<summary>Shape file and box of all links</summary>

<!-- BEGIN GENERATED table file=data/hardware/model-links.yaml columns=link,shape,box_low_mm,box_high_mm,triangles,file_size notes=no -->
| Link | Shape file | Box, low corner (mm) | Box, high corner (mm) | Triangles | File size (bytes) |
|---|---|---|---|---|---|
| base_footprint | does not apply | does not apply | does not apply | does not apply | does not apply |
| base_link | body/base_link.STL | -100.57, -83.64, -1.50 | 122.27, 83.65, 117.06 | 180021 | 9001134 |
| leg_center_LF | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_LF | body/coxa_LF.STL | -10.55, -20.59, -20.58 | 55.59, 20.55, 22.97 | 14556 | 727884 |
| femur_LF | body/femur_LF.STL | -10.12, -13.82, -21.17 | 81.19, 39.22, 22.45 | 48332 | 2416684 |
| tibla_LF | body/tibla_LF.STL | -10.11, -22.40, -16.69 | 124.19, 15.12, 19.74 | 23146 | 1157384 |
| end_LF | body/end_LF.STL | -125.30, -12.67, -17.86 | 9.00, 24.85, 18.56 | 23146 | 1157384 |
| leg_center_LM | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_LM | body/coxa_LM.STL | -10.52, -20.55, -20.56 | 55.58, 20.57, 22.95 | 15138 | 756984 |
| femur_LM | body/femur_LM.STL | -10.12, -13.82, -21.27 | 81.21, 39.22, 22.35 | 50220 | 2511084 |
| tibla_LM | body/tibla_LM.STL | -10.11, -22.40, -19.97 | 124.19, 15.11, 16.45 | 23436 | 1171884 |
| end_LM | body/end_LM.STL | -125.30, -12.66, -17.87 | 9.00, 24.86, 18.55 | 23436 | 1171884 |
| leg_center_LR | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_LR | body/coxa_LR.STL | -10.52, -20.59, -20.56 | 55.59, 20.53, 22.95 | 14596 | 729884 |
| femur_LR | body/femur_LR.STL | -10.12, -13.88, -20.48 | 81.22, 39.14, 23.14 | 48478 | 2423984 |
| tibla_LR | body/tibla_LR.STL | -10.11, -22.40, -18.27 | 124.19, 15.11, 18.15 | 23182 | 1159184 |
| end_LR | body/end_LR.STL | -125.30, -12.66, -17.87 | 9.00, 24.86, 18.55 | 23182 | 1159184 |
| leg_center_RF | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_RF | body/coxa_RF.STL | -10.52, -20.54, -20.56 | 55.59, 20.58, 22.95 | 14430 | 721584 |
| femur_RF | body/femur_RF.STL | -10.12, -39.22, -21.17 | 81.19, 13.82, 22.45 | 47876 | 2393884 |
| tibla_RF | body/tibla_RF.STL | -10.11, -15.11, -16.78 | 124.19, 22.40, 19.64 | 23058 | 1152984 |
| end_RF | body/end_RF.STL | -125.30, -24.86, -17.87 | 9.00, 12.66, 18.55 | 23058 | 1152984 |
| leg_center_RM | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_RM | body/coxa_RM.STL | -10.52, -20.54, -20.56 | 55.59, 20.58, 22.95 | 14922 | 746184 |
| femur_RM | body/femur_RM.STL | -10.12, -39.21, -21.42 | 81.21, 13.82, 22.20 | 49620 | 2481084 |
| tibla_RM | body/tibla_RM.STL | -10.11, -15.11, -16.68 | 124.19, 22.40, 19.74 | 23284 | 1164284 |
| end_RM | body/end_RM.STL | -120.81, -26.49, -33.62 | 13.49, 11.03, 2.80 | 23284 | 1164284 |
| leg_center_RR | does not apply | does not apply | does not apply | does not apply | does not apply |
| coxa_RR | body/coxa_RR.STL | -10.52, -20.53, -20.56 | 55.59, 20.59, 22.95 | 14446 | 722384 |
| femur_RR | body/femur_RR.STL | -10.11, -39.22, -20.58 | 81.19, 13.82, 23.04 | 47930 | 2396584 |
| tibla_RR | body/tibla_RR.STL | -10.11, -15.11, -16.93 | 124.19, 22.40, 19.49 | 23098 | 1154984 |
| end_RR | body/end_RR.STL | -125.30, -24.86, -17.87 | 9.00, 12.66, 18.55 | 23098 | 1154984 |
| lidar_link | body/lidar_link.STL | -18.99, -18.98, -0.22 | 18.73, 18.54, 32.82 | 16144 | 807284 |
| lidar_frame | does not apply | does not apply | does not apply | does not apply | does not apply |
| imu_link | body/imu_link.STL | -17.45, -33.66, 20.00 | 45.50, 56.35, 21.60 | 280 | 14084 |
| camera_connect_link | arm/camera_connect_link.STL | -28.04, -8.26, 0.00 | 27.47, 25.53, 2.00 | 772 | 38684 |
| depth_cam_link | arm/depth_cam_link.STL | -14.20, -38.28, -10.90 | 5.83, 38.26, 10.90 | 26360 | 1318084 |
| depth_cam_frame | does not apply | does not apply | does not apply | does not apply | does not apply |
| link1 | arm/link1.STL | -24.00, -24.00, 0.00 | 24.00, 24.00, 53.14 | 21412 | 1070684 |
| link2 | arm/link2.STL | -14.18, -21.95, -10.00 | 14.18, 21.05, 92.00 | 32284 | 1614284 |
| link3 | arm/link3.STL | -14.18, -19.83, -9.70 | 14.18, 21.13, 92.00 | 33866 | 1693384 |
| link4 | arm/link4.STL | -22.69, -19.85, -9.70 | 25.67, 21.15, 51.58 | 29104 | 1455284 |
| link5 | arm/link5.STL | -9.55, -9.50, -2.06 | 9.49, 9.50, 3.64 | 1620 | 81084 |
| gripper_link | arm/gripper_link.STL | -5.22, -26.45, -0.04 | 28.66, 26.46, 56.19 | 28472 | 1423684 |
| end_effector_link | does not apply | does not apply | does not apply | does not apply | does not apply |
| r_link | gripper/r_link.STL | -0.03, -12.50, -15.50 | 3.02, 15.29, 34.99 | 768 | 38484 |
| l_link | gripper/l_link.STL | -0.02, -15.50, -15.27 | 3.01, 12.47, 35.00 | 924 | 46284 |
| l_in_link | gripper/l_in_link.STL | -0.01, -3.66, -3.50 | 5.16, 3.50, 33.50 | 712 | 35684 |
| l_out_link | gripper/l_out_link.STL | -1.50, -6.30, -23.97 | 7.50, 13.97, 25.58 | 4760 | 238084 |
| r_in_link | gripper/r_in_link.STL | -0.01, -3.50, -3.48 | 5.16, 3.61, 33.52 | 708 | 35484 |
| r_out_link | gripper/r_out_link.STL | -24.03, -13.97, -7.50 | 25.53, 6.30, 1.50 | 5266 | 263384 |
<!-- END GENERATED -->

</details>

If you use the maker's files, mind where they sit and how they are named:

- Every shape sits at its link's origin without a turn, except two: `link3` is turned by 3.1416 about x, and `imu_link` is moved by 0.03, 0.03, 0.02 m. The boxes above already contain this.
- The file of `end_...` is the same shape as that of `tibla_...`, moved to the foot. It lies on top of the lower leg.
- The file names carry the ending `.STL` in capitals. The link names a file as `file://<installed package>/meshes/<shape file>`.
- Twelve more files lie in the folder `meshes` and are used by nothing: six `body/leg_center_...STL` and six in `common`.

What the parts look like, with drawings that you can make them from, is on [frame and legs](frame-and-legs.md#the-parts-and-their-drawings).

How this is known: the model files; boxes, triangles and sizes worked out from the 41 files of the public code. All but `base_link.STL` were compared with the robot's by checksum; of that one only the size was.

### Colors

The colors matter only for an equal picture, because no program looks at their names. Colors are given as red, green, blue from 0 to 1, all without transparency. A link names a material, and some links add a color of their own to the name:

| Links | Name of the material | Color written in the link |
|---|---|---|
| `base_link`, `coxa_...`, `femur_...`, `tibla_...`, `end_...` | `gray` | 0.79216, 0.81961, 0.93333 (light blue) |
| `lidar_link` | `black` | 0.792156862745098, 0.819607843137255, 0.933333333333333 |
| `depth_cam_link` | empty text | 0.753, 0.753, 0.753 |
| `link1` to `link4` | `gray` | none |
| `imu_link`, `camera_connect_link`, `link5`, `gripper_link`, the six finger links | `black` | none |

Eight named colors stand at the top of the finished model. Only the first two are used:

| Name | Color |
|---|---|
| `black` | 0.1, 0.1, 0.1 |
| `gray` | 0.451, 0.451, 0.455 |
| `blue` | 0, 0, 0.8 |
| `green` | 0.4, 0.9, 0.4 |
| `darkgray` | 0.3, 0.3, 0.3 |
| `red` | 0.8, 0, 0 |
| `white` | 1, 1, 1 |
| `yellow` | 0.8, 0.8, 0 |

The body, the legs and the lidar therefore carry a name that is already taken and a second color for it. A viewer that goes by the name draws the body gray and the lidar black, not light blue (inferred). In a copy give the light blue a name of its own, if you want to see it.

How this is known: the model files.

## Frames that are not in the model

The model ends at the body on one side and at the camera's housing on the other. Four more connections come from other programs. A program that asks where in the room something in a picture is needs them, so a copy of the model alone is not enough. `odom` is the frame in which the position filter tells where the robot is and which way it faces. The two camera frames are those that the pictures and the depth points name.

| Parent | Child | Place (m) | Turn | Sent by |
|---|---|---|---|---|
| `odom` | `base_footprint` | x, y; stays 0 after a normal start | heading only | the [position filter](launch-tree.md#the-position-filter), 30 times a second, once the motion sensor's topic `/imu` comes |
| `depth_cam_link` | `depth_camera_link` | 0, 0, 0 | roll -1.57, pitch 0, yaw -1.57; x, y, z, w = -0.5000, 0.4996, -0.5000, 0.5004 | a `static_transform_publisher` |
| `depth_cam_link` | `rgb_camera_link` | 0, 0, 0 | the same | another one |
| `depth_camera_link` | `rgb_camera_link` | about -0.010, 0, 0 on the examined camera | less than 0.3 degrees | the camera driver, from the camera's calibration |

The numbers x, y, z, w in the second row are the same turn as a quaternion, the four numbers in which a transform carries it. The turn brings the axes into the order that pictures use: z along the view, x to the right, y down.

**In a copy keep the second and third row and get rid of the fourth,** the driver's, because its 10 mm point to the wrong side (inferred). With both, `rgb_camera_link` has two parents, so its place depends on which message
arrives last. On 2026-12-29 a program started late got the third row, 0. How to silence the driver, and a better place for both frames, is on [lidar and camera integration](lidar-and-camera-integration.md#one-frame-two-places-both-wrong).

How this is known: Hiwonder's code (`aurora930_launch.py`); the camera's own transform measured on 2026-12-28.

## Check your copy

A wrong number shows only as a frame in the wrong place. So test in three steps: the file by itself, then the places it gives, then the running robot. The first two need no robot.

### Is the file complete?

In the folder of your model run these two commands. The first comes with the package `ros-humble-xacro`, the second with `ros-humble-urdfdom` (3.0.2 in the container):

- `xacro rospider.xacro > robot.urdf`
- `check_urdf robot.urdf`

The second must accept the file and name the root `base_footprint`. A count in `robot.urdf` must give 51 links and 50 joints. Of the joints 21 are fixed and 29 revolute, and 5 of the revolute ones follow another joint. The masses add up to 1.661609 kg. If you wrote the model as one plain file, any XML reader can count these on a computer without ROS.

### Are the places right?

Work out where the frames lie for two sets of angles, with the rule of [reading the numbers](#reading-the-numbers) or with the two programs, and compare. The first set has all angles at 0. The second has the angles that the examined robot published on 2026-12-29:

| Joints | Angle in the second set (rad) |
|---|---|
| hips LF, LM, LR | 0.12566371, 0, -0.12566371 |
| hips RF, RM, RR | -0.12566371, 0, 0.12566371 |
| every upper leg | 0.75398224 |
| every lower leg | -0.67020643 |
| `joint1`, `joint2` | 0, 0.92153385 |
| `joint3`, `joint4` | -1.54985238, -1.46607657 |
| `joint5`, `r_joint` | 0, 0 |

These are the places to expect, as x, y, z in `base_link`, in millimeters. If only one leg or the arm is off, look for the mistake in its joints. Add 116.09 mm to z for the height above `base_footprint`.

| Frame | All angles 0 | Angles of 2026-12-29 |
|---|---|---|
| `end_LF` | 192.79, 141.03, -126.70 | 187.00, 159.54, -68.70 |
| `end_LM` | 9.74, 199.66, -126.78 | 9.66, 210.00, -68.80 |
| `end_LR` | -173.29, 138.00, -126.79 | -168.05, 156.88, -68.81 |
| `end_RF` | 192.69, -140.92, -126.79 | 186.95, -159.47, -68.80 |
| `end_RM` | -6.01, -201.27, -122.30 | -6.09, -211.23, -64.19 |
| `end_RR` | -173.38, -138.08, -126.79 | -168.13, -156.97, -68.80 |
| `link5` | 63.57, 4.08, 335.69 | 92.67, 4.08, 215.70 |
| `gripper_link` | 63.47, 4.08, 339.19 | 95.75, 4.08, 214.04 |
| `end_effector_link` | 62.42, 4.08, 415.68 | 162.52, 4.08, 176.71 |
| `depth_cam_link` | 22.78, 1.30, 344.88 | 121.02, 1.30, 246.44 |
| `lidar_frame` | 101.63, 0.22, 35.15 | the same |
| `imu_link` | 4.84, 11.17, -5.74 | the same |

A place can be right while a turn is wrong. These tests catch that, and they check that the fingers follow `r_joint`. Turns are given as x, y, z, w. Like the places, they are calculated; no servo has to move.

| Test of turns and fingers | Expected result |
|---|---|
| Direction of view: the x axis of `depth_cam_link` at the second set of angles | in the plane of x and z, 29.2 degrees below level (pitch 0.5092 rad) |
| Transform `leg_center_LF` to `coxa_LF` at the second set, as x, y, z, w | -0.00024753, -0.00072207, 0.44026287, 0.89786860, place 0 |
| Transform `coxa_LF` to `femur_LF` at the second set | place 0.045042, -0.00052682, 0.0011277 m; turn -0.65745247, -0.26030385, -0.26030289, 0.65745005 |
| Places of `r_out_link` and `l_out_link` in `gripper_link` (mm) at `r_joint` 0 | -4.23, -24.28, 75.67 and -4.23, 24.29, 75.62 |
| the same at `r_joint` 0.5 (opening) | -4.16, -32.99, 63.60 and -4.16, 32.96, 63.56 |
| the same at `r_joint` -0.5 (closing) | -4.28, -10.85, 82.10 and -4.28, 10.89, 82.05 |

### Do the programs publish it?

Last, see whether the finished model reaches other programs. Both commands only listen; they move nothing.

| Command on the running robot | Expected result |
|---|---|
| `ros2 topic hz /joint_states` | about 21 a second |
| `ros2 run tf2_ros tf2_echo base_link lidar_frame` | 0.102, 0.000, 0.035, no turn worth naming |

If you want to look at the model, use the [views on a screen](launch-tree-views.md#views-of-the-model) without the robot's programs. Beside them sliders do harm. Those of `display.launch.py` are a second source of angles on `/joint_states`. Those of `robot_description.launch.py` are worse: by the code their first message [ends the servo program](servo-program.md#the-topic-joint_controller).

How this is known: the places and turns are worked out from the numbers of this page with the rule of [reading the numbers](#reading-the-numbers). At the second set of angles that calculation gives the 24 transforms that the robot published
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)) with no difference in the first 14 digits. The rate of `/joint_states` was measured on 2026-12-28.

## What a rebuild should not copy

A copy that passes these tests also has the original's faults. You can correct them freely, because no original program reads masses, limits or foot frames from the model; only your own programs notice. The sum of the masses and the places of `end_RM` then
differ from those above.

- **Masses counted twice.** `leg_center_...` repeats the mass of a whole leg, and `end_...` that of the lower leg. Leave the repeated ones out, and take [weights that fit better](frame-and-legs.md#masses).
- **The center of mass of `link3`.** It was not turned over with its shape and lies outside the part.
- **The place of `end_RM`,** [16 mm beside the foot](../hardware/mechanical.md#the-foot-frame-of-the-right-middle-leg-is-misplaced-in-the-robot-model). `0.11519, 0.009749, 0.001` puts it where the other right legs have it.
- **The [limits](#limits) of the right middle and right rear hip.** They are those of a left leg.
- **Axes and a limit on fixed joints.** They mean nothing, because a fixed joint does not turn. If you want an equal file all the same, 18 of the 21 fixed joints carry an axis:
  - 0, 0, 1 for the six `leg_center_..._joint`, the six `end_..._joint`, `gripper_joint` and `end_effector_joint`;
  - 0, 0, 0 for `imu_joint`, `camera_connect_joint` and `depth_cam_joint`;
  - -0.00068199, 0, -1 for `lidar_link_joint`, which alone also has a limit, with effort 1, velocity 1 and no angles.

## What it must copy to stay compatible

Names are what other programs hold on to. Keep these to the letter:

- every link and joint name, because the servo program sends its angles under the joint names;
- the frames `base_footprint`, `base_link`, `lidar_frame`, `imu_link`, `depth_cam_link`, `depth_camera_link` and `rgb_camera_link`;
- the file name `urdf/rospider.xacro`, which the launch file asks for;
- the topic names.

The maker's settings for motion planning also use the joint names and `end_effector_link`. They are a package `robot_moveit_config` that is in the public code and not on the robot.

How this is known: Hiwonder's code.

**Next:** [views on a screen](launch-tree-views.md), to look at your model, then [mapping and navigation set-up](mapping-and-navigation-setup.md), which needs its frames. The parts themselves are on [frame and legs](frame-and-legs.md).

## Open questions

The file can be written equal to the original from this page. What is not known is how well it fits a real robot. Two smaller gaps, the order of the finger joints in a message and the place of one camera frame, matter only to a program that relies on them.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The two programs that publish the frames:** run `ros2 topic echo --once /joint_states` and write down the names after `r_joint`, to confirm the order of the five finger joints.
- TODO(robot-on): **Frames that are not in the model:** after three separate starts run `ros2 run tf2_ros tf2_echo depth_camera_link rgb_camera_link` and note each time whether the offset is 0 or 10 mm.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>142 places cited</summary>

  - src/simulations/rospider_description/urdf/base.urdf.xacro joint base_joint
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_link_joint
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro joint lidar_frame_joint
  - src/simulations/rospider_description/urdf/imu.urdf.xacro joint imu_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_LR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RF_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RM_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint leg_center_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint coxa_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint femur_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint tibla_RR_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro joint end_RR_joint
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint1
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint2
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint3
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint4
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint joint5
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint gripper_joint
  - src/simulations/rospider_description/urdf/arm.urdf.xacro joint end_effector_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint camera_connect_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro joint depth_cam_joint_sim
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_in_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint l_out_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_in_joint
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro joint r_out_joint
  - src/simulations/rospider_description/urdf/base.urdf.xacro link base_footprint
  - src/simulations/rospider_description/urdf/base.urdf.xacro link base_link
  - src/simulations/rospider_description/meshes/body/base_link.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_LF
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_LF
  - src/simulations/rospider_description/meshes/body/coxa_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_LF
  - src/simulations/rospider_description/meshes/body/femur_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_LF
  - src/simulations/rospider_description/meshes/body/tibla_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_LF
  - src/simulations/rospider_description/meshes/body/end_LF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_LM
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_LM
  - src/simulations/rospider_description/meshes/body/coxa_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_LM
  - src/simulations/rospider_description/meshes/body/femur_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_LM
  - src/simulations/rospider_description/meshes/body/tibla_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_LM
  - src/simulations/rospider_description/meshes/body/end_LM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_LR
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_LR
  - src/simulations/rospider_description/meshes/body/coxa_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_LR
  - src/simulations/rospider_description/meshes/body/femur_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_LR
  - src/simulations/rospider_description/meshes/body/tibla_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_LR
  - src/simulations/rospider_description/meshes/body/end_LR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_RF
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_RF
  - src/simulations/rospider_description/meshes/body/coxa_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_RF
  - src/simulations/rospider_description/meshes/body/femur_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_RF
  - src/simulations/rospider_description/meshes/body/tibla_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_RF
  - src/simulations/rospider_description/meshes/body/end_RF.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_RM
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_RM
  - src/simulations/rospider_description/meshes/body/coxa_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_RM
  - src/simulations/rospider_description/meshes/body/femur_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_RM
  - src/simulations/rospider_description/meshes/body/tibla_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_RM
  - src/simulations/rospider_description/meshes/body/end_RM.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link leg_center_RR
  - src/simulations/rospider_description/urdf/base.urdf.xacro link coxa_RR
  - src/simulations/rospider_description/meshes/body/coxa_RR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link femur_RR
  - src/simulations/rospider_description/meshes/body/femur_RR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link tibla_RR
  - src/simulations/rospider_description/meshes/body/tibla_RR.STL
  - src/simulations/rospider_description/urdf/base.urdf.xacro link end_RR
  - src/simulations/rospider_description/meshes/body/end_RR.STL
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro link lidar_link
  - src/simulations/rospider_description/meshes/body/lidar_link.STL
  - src/simulations/rospider_description/urdf/lidar.urdf.xacro link lidar_frame
  - src/simulations/rospider_description/urdf/imu.urdf.xacro link imu_link
  - src/simulations/rospider_description/meshes/body/imu_link.STL
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro link camera_connect_link
  - src/simulations/rospider_description/meshes/arm/camera_connect_link.STL
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro link depth_cam_link
  - src/simulations/rospider_description/meshes/arm/depth_cam_link.STL
  - src/simulations/rospider_description/urdf/depth_camera.urdf.xacro link depth_cam_frame
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link link1
  - src/simulations/rospider_description/meshes/arm/link1.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link link2
  - src/simulations/rospider_description/meshes/arm/link2.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link link3
  - src/simulations/rospider_description/meshes/arm/link3.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link link4
  - src/simulations/rospider_description/meshes/arm/link4.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link link5
  - src/simulations/rospider_description/meshes/arm/link5.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link gripper_link
  - src/simulations/rospider_description/meshes/arm/gripper_link.STL
  - src/simulations/rospider_description/urdf/arm.urdf.xacro link end_effector_link
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link r_link
  - src/simulations/rospider_description/meshes/gripper/r_link.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link l_link
  - src/simulations/rospider_description/meshes/gripper/l_link.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link l_in_link
  - src/simulations/rospider_description/meshes/gripper/l_in_link.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link l_out_link
  - src/simulations/rospider_description/meshes/gripper/l_out_link.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link r_in_link
  - src/simulations/rospider_description/meshes/gripper/r_in_link.STL
  - src/simulations/rospider_description/urdf/gripper.urdf.xacro link r_out_link
  - src/simulations/rospider_description/meshes/gripper/r_out_link.STL

  </details>

- [joint_state_publisher](https://github.com/ros/joint_state_publisher/tree/2.4.0) ([details](../overview/references.md#ros-joint-state-publisher-source))
- [robot_state_publisher](https://github.com/ros/robot_state_publisher/tree/3.0.3) ([details](../overview/references.md#ros-robot-state-publisher-source))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
