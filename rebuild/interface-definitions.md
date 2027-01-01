<!--
title: Interface definitions
description: "Every message and service type the maker defines -- each field with its place, exact data type and unit, how to build the seven packages, and bytes to check a copy against."
part: rebuild
status: draft
order: 34
group: The computer and its software base
-->
# Interface definitions

The interface definitions fix the form of every command and report that the maker's programs exchange over ROS 2, the
software that connects them. A walking command, a servo position and a line for the display each travel in one of
these 88 forms, called types. Every program that uses the maker's types depends on them, so you build them first. You do
not write them: the definition files lie ready in this repository, and public software turns them into code. Two
programs understand each other only if both have the same data types in the same order. If one field is out of place, the
receiver can read wrong numbers without a clear error.

This page rests on the definition files on the examined robot, compared by checksum with the maker's public code, and
on the maker's programs that fill and read the fields. The build steps were not run for this spec. The definitions are
complete; what is open is what some unused fields were meant for.

Read first: [ROS 2 set-up](ros-setup.md), for the ROS version and the workspace, the folder in which packages are built.
The words topic, service and node are explained on [ROS 2 basics](../api/ros2-basics.md).

The drawing follows one definition file. The build turns it into classes, and the bytes at the bottom are read
correctly only because both programs have classes made from the same file.

```mermaid
flowchart TB
  D["Definition file, for example<br/>Traveling.msg: nine fields"]
  D -- "read by the build" --> G["Generators of ROS 2<br/>(rosidl)"]
  G --> P["Python class"]
  G --> C["C++ class"]
  P --> S["Sending program,<br/>for example yours"]
  P --> R["Receiving program:<br/>the walking program"]
  C --> V["The maker's voice program<br/>in C++"]
  S -- "bytes in the order of the file,<br/>over Fast DDS" --> R
```

## How a definition becomes a message

Follow a walking command. Its definition is the file `Traveling.msg`, which holds one field on each line: a data type, then
a name. It lists nine fields, from `int8 gait` to `bool interrupt`. When the workspace is built, the generators of ROS 2
(`rosidl`) make a Python class and a C++ class from the file.

Your program fills an object of that class, field by field, by name. ROS 2 then writes the values one after the other into
bytes, in the order of the file. This byte form is called CDR, and the messaging library Fast DDS carries it to the walking program
(`/controller`). The names do not travel with the message. The walking program takes the bytes apart by its own copy of
the definition.

This has three consequences:

- **The order of the fields is part of the interface**, as much as their data types.
- **A field that you do not set still arrives.** It holds 0, `false`, an empty text or an empty list, because no definition of the
  maker's holds a default value.
- **In Python a field refuses a value of the wrong kind.** The whole number 1 in a `float32` or `float64` field stops the
  program with an error, so write 1.0.

A service, a question with an answer, has a file with two parts: the request above a line `---`, the reply below it. The maker
defines no type for an action, the third kind of exchange in ROS 2. The trajectory actions of the arm and the legs
use the public type `control_msgs/action/FollowJointTrajectory`.

How this is known: the maker's definition files, read; the rule for Python fields from the
[rosidl_python source](../overview/references.md#ros2-rosidl-python-source) topic "field setters in the message template".

## What you need

To make the classes yourself you need the definition files and the tools that read them. The files are here;
everything else is public software, and the robot's container has all of it.

| What | Which | From |
|---|---|---|
| Definition files | the folders in [upstream](../upstream/README.md), with the three changes of the next section | this repository |
| ROS 2 Humble with `ament_cmake`, `rosidl_default_generators`, `rosidl_default_runtime` | versions as on [ROS 2 set-up](ros-setup.md#what-you-need) | the ROS package archive |
| Public message packages `std_msgs`, `std_srvs`, `geometry_msgs`, `sensor_msgs`, `builtin_interfaces` | version 4.2.3; `builtin_interfaces` 1.2.1 | the ROS package archive |
| `colcon`, the program that builds a workspace | core 0.16.1, ROS part 0.4.1 | the ROS package archive, [snapshot of 2024-05-23](ros-setup.md#where-the-old-versions-can-still-be-had) |

## Where the robot differs from the public files

The files in `upstream/` are not quite the robot's. They come from the maker's public code of 2026-12-14. Of the 90 files there, 87 equal those on the examined
robot, byte for byte. To get the robot's set of 88 types, change three things in `large_models_msgs`, the package for the language models:

1. In `SetModel.srv` delete the last two fields of the request, `enable_search` and `enable_think`.
2. Leave out `Tools.msg`.
3. Leave out `SetTools.srv`.

The first change matters most. A program built with the public `SetModel`, which has twelve request fields, cannot call the robot's
language model node, whose `SetModel` has ten. Keep the newer files only if you also build the maker's newer language model programs.

One program on the robot is itself newer than the robot's types: `llm_control` imports `Tools` and `SetTools`, so by the code it stops at its start there. If you want it to run, keep these two files, and add
[what else it needs](large-model-programs-functions-and-demonstrations.md#what-you-need).

How this is known: measured (SHA-256 of every file in
[workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) against the public
files). What `llm_control` imports is from the robot's copy of the program, read and not run.

## Build the packages

With the robot's set of files in hand, you add two build files to each package and run one command. Each package is an ordinary
ROS 2 interface package, so its build files need only the content below. The maker's own files hold nothing beyond this
that another program depends on.

### Folders

Give each package a folder of its own, with the definition files in its subfolders `msg` and `srv`. The table shows where the packages lie in
the maker's workspace, below `/home/ubuntu/ros2_ws/src`, how many types each defines, and which public packages your build files must name.

| Package | Folder | Types | Public packages its types use |
|---|---|---|---|
| `kinematics_msgs` | `driver/kinematics_msgs` | 18 | `geometry_msgs` |
| `servo_controller_msgs` | `driver/servo_controller_msgs` | 4 | `std_msgs` |
| `ros_robot_controller_msgs` | `driver/ros_robot_controller_msgs` | 17 | `std_msgs` |
| `arm_kinematics_msgs` | `driver/arm_kinematics_msgs` | 10 | `geometry_msgs` |
| `interfaces` | `interfaces` | 29 | `std_msgs`, `geometry_msgs` |
| `large_models_msgs` | `large_models/large_models_msgs` | 8 | `sensor_msgs` |
| `xf_mic_asr_offline_msgs` | `xf_mic_asr_offline_msgs` | 2 | none |

Another place works too, because the launch files, which start the programs, name folders of programs and never of interface packages. No package uses a
type of another of the maker's packages, so they can be built in any order.

### Build files

Beside `msg` and `srv` each folder needs two files. The first, `package.xml`, tells ROS 2 what the package is and what it depends on. Write it in format 3 with
these tags. The one to watch is `member_of_group`: without it ROS 2 refuses to generate the types.

| Tag | What to write | What it is for |
|---|---|---|
| `name`, `version` | the package's name; 0.0.0 | the identity of the package |
| `description`, `maintainer` with the attribute `email` | your own text and address | the format demands them; no program reads them |
| `license` | `MIT`, that of the maker's public code; `Apache-2.0` for `large_models_msgs`, which names it for itself | the format demands it; no program reads it |
| `buildtool_depend` | `ament_cmake` | the tool that builds |
| `build_depend` | `rosidl_default_generators` | needed for the build |
| `exec_depend` | `rosidl_default_runtime` | needed for running |
| `depend` | one tag for each public package of the table above | the types that yours use |
| `member_of_group` | `rosidl_interface_packages` | makes it an interface package |
| `build_type`, inside `export` | `ament_cmake` | the build type |

The second file, `CMakeLists.txt`, says what to generate. It asks for CMake 3.8 or later and does three things:

1. It finds `ament_cmake`, `rosidl_default_generators` and the public packages.
2. It calls `rosidl_generate_interfaces` with the project's name, the path of every definition file (`msg/...`, `srv/...`) and, after the
   word `DEPENDENCIES`, the public packages.
3. It ends with `ament_package()`.

The maker's own files hold a little more, none of which changes anything for users of the types.

<details>
<summary>What else stands in the maker's build files, and why you can leave it out</summary>

- **Empty lines of the template.** The description in all seven `package.xml` files and the license in all but that of `large_models_msgs` were never filled in.
- **Further dependencies.** `kinematics_msgs` and `arm_kinematics_msgs` name `rclcpp` in `package.xml` and find `rclpy` and `ament_cmake_python` in `CMakeLists.txt`.
  `xf_mic_asr_offline_msgs` names and finds `rclcpp`. `interfaces` and `large_models_msgs` also find `std_srvs` and `builtin_interfaces` and
  list them after `DEPENDENCIES`; `large_models_msgs` does the same with `std_msgs`. Their `package.xml` names `builtin_interfaces`, and that of `large_models_msgs` also `std_msgs`, but neither names `std_srvs`.
- **Settings of the compiler and of CMake.** All seven ask GCC or Clang for the warnings `-Wall -Wextra -Wpedantic`. All but `large_models_msgs` set the CMake policy `CMP0148` to `OLD`, if CMake knows it, which
  silences a warning of newer CMake versions about how Python is found.
- **One tag missing.** `large_models_msgs` leaves out `rosidl_default_generators` in `package.xml`.
- **Style checks.** All seven name ROS 2's two packages for them, `ament_lint_auto` and `ament_lint_common`, as `test_depend`, and run them if tests are built. `large_models_msgs` switches two of them off there, those for copyright lines and for the C++ style.
- **Rules for a bridge to ROS 1.** `interfaces` installs a file `mapping_rules.yaml` into `share/interfaces` and names it in `package.xml` as the rules for
  `ros1_bridge`, with the tag `<ros1_bridge mapping_rules="mapping_rules.yaml"/>` inside `export`. The bridge is not installed on the robot, so nothing reads the file ([what stands in it](settings-and-calibration.md#files-that-nothing-uses)).
  If you want the original's file byte for byte, write the dash of each entry on a line of its own, indent the four keys by two blanks, put each value in single quotes, and leave no empty line.

None of the packages exports a dependency by itself.

</details>

### The command

Once the folders are complete, put them into the `src` folder of a workspace. Open a `zsh` that has read ROS 2, because the last line reads
a set-up file for that shell, and build only these packages (not tried for this spec; the options are the maker's):

```sh
cd ~/ros2_ws
colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install --packages-select kinematics_msgs servo_controller_msgs ros_robot_controller_msgs arm_kinematics_msgs interfaces large_models_msgs xf_mic_asr_offline_msgs
source install/local_setup.zsh
```

You should see seven packages finished. To undo, delete their seven folders under `build` and `install`.

Keep the option `--symlink-install`. The [whole workspace](../software/ros2-workspace.md#building-the-workspace) is built with it, so a later build
of everything then finds the folders as it left them. When you change a definition file, build again, then start every
program that uses it again.

How this is known: the maker's `package.xml` and `CMakeLists.txt` of all seven packages, read on the robot and in the public
code; the two copies are the same except for the list of types in `large_models_msgs`.

## Every type, field by field

This is what the seven packages contain. The tables give the robot's definitions in full, one section for each package, in the order in which
a command passes them: walking, servos, control board, then the arm, the pictures, the language models and the voice. Long tables are folded.

To read a row, start with **Place**, the position of the field within its part, because the bytes follow in this order. A data type without a slash is one
of ROS 2's own or, if it begins with a capital letter, a type of the same package. `[]` marks a list of any length and `[6]` a list of
exactly six. Servo counts are the servo's own unit of position, from 0 to 1000. Limits and special values for each topic and service are on
[ROS 2 message types](../api/ros2-message-types.md#units-and-allowed-values-of-the-fields).

Of the 88 types, 20 are used by nothing on the robot. The first row of each says so. A meaning that begins "By its name" is a reading of the
name only, because no program uses the field.

Eight names occur in more than one package, and each time they are different types. Always give the package with the name:

| Name | Packages that have it |
|---|---|
| `ServosPosition`, `ServoPosition` | `servo_controller_msgs`, `ros_robot_controller_msgs` |
| `RunActionSet`, `SetInt64`, `SetFloat64`, `SetFloat64List` | `kinematics_msgs`, `interfaces` |
| `SetBox` | `interfaces`, `large_models_msgs` |
| `SetString` | `interfaces`, `large_models_msgs`, `xf_mic_asr_offline_msgs` |

Take care with `ServosPosition`, because both versions move servos. That of `servo_controller_msgs` has a unit and positions with decimals; that of
`ros_robot_controller_msgs` has neither.

### Walking and body: `kinematics_msgs`

These types carry the commands to the walking program (`/controller`). The one most programs need is `Traveling`, the walking command
from the start of this page. Its nine fields:

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=place,field,data_type,unit,meaning where=type:kinematics_msgs/msg/Traveling notes=no -->
| Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|
| 1 | gait | int8 | does not apply | Which gait, or another action: 1, 2, 0, -1, -2, 11, 12, 13. |
| 2 | stride | float32 | mm | Length of one step. |
| 3 | height | float32 | mm, or percent if relative_height is true | How high a foot is lifted. |
| 4 | direction | float32 | rad | Direction of travel: 0 ahead, pi/2 left. |
| 5 | rotation | float32 | rad for each step | Turn of the body. |
| 6 | time | float32 | s | Time for one step, or for taking the stance. |
| 7 | steps | uint32 | count | Number of steps; 0 walks without end. |
| 8 | relative_height | bool | does not apply | True: height is a share of the body height. |
| 9 | interrupt | bool | does not apply | Not used by the walking program. |
<!-- END GENERATED -->

A field left out arrives as 0, and in `steps` that has a meaning of its own, so fill every field:

<!-- BEGIN GENERATED hazards id=zero-steps-means-forever form=short -->
- HAZARD: A walking command with 0 steps also walks without end. ([full text](../api/walking.md#choose-the-values-of-a-counted-walk))
<!-- END GENERATED -->

Five more types are in use: `LegPosition` for one foot, `Pose` with its part `Euler`, `TransformEuler` for a change of the body's posture, and the service
`SetPose1` for a stance. The other twelve are among the unused.

<details>
<summary>All 18 types of `kinematics_msgs`, 62 fields</summary>

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,unit,meaning where=package:kinematics_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|---|---|
| kinematics_msgs/msg/Euler | message | 1 | roll | float64 | rad | Turn about x, ahead: roll. |
| kinematics_msgs/msg/Euler | message | 2 | pitch | float64 | rad | Turn about y, left: pitch. |
| kinematics_msgs/msg/Euler | message | 3 | yaw | float64 | rad | Turn about z, up: yaw. |
| kinematics_msgs/msg/FeetPositions | message | 1 | foot | Pose[6] | does not apply | By its name the pose of each of the six feet. Nothing on the robot uses this type. |
| kinematics_msgs/msg/LegJoints | message | 1 | coxa | float64 | rad (inferred) | By its name the angle of the hip joint, the first of the leg. Nothing on the robot uses this type. |
| kinematics_msgs/msg/LegJoints | message | 2 | femur | float64 | rad (inferred) | By its name the angle of the second joint. |
| kinematics_msgs/msg/LegJoints | message | 3 | tibia | float64 | rad (inferred) | By its name the angle of the third joint. |
| kinematics_msgs/msg/LegJoints | message | 4 | tarsus | float64 | rad (inferred) | By its name the angle of a fourth joint; the robot's legs have three. |
| kinematics_msgs/msg/LegPosition | message | 1 | leg_id | uint8 | does not apply | Number of the leg, 1 to 6. |
| kinematics_msgs/msg/LegPosition | message | 2 | duration | float32 | s | Time for the move. |
| kinematics_msgs/msg/LegPosition | message | 3 | position | geometry_msgs/Point | mm | Point for the foot, or the distance to move it, as the topic says. |
| kinematics_msgs/msg/LegsJoints | message | 1 | leg | LegJoints[6] | does not apply | By its name the joint angles of all six legs. Nothing on the robot uses this type. |
| kinematics_msgs/msg/Pose | message | 1 | position | geometry_msgs/Point | mm | Shift of the body: x ahead, y left, z height. |
| kinematics_msgs/msg/Pose | message | 2 | orientation | Euler | rad | Tilt and turn of the body. |
| kinematics_msgs/msg/RunActionSet | message | 1 | action_path | string | does not apply | Name of a stored motion. Nothing on the robot uses this type. Topic `/controller/run_actionset` carries the type of the same name in `interfaces`. |
| kinematics_msgs/msg/RunActionSet | message | 2 | repeat | int32 | count | By its name how often to run it. |
| kinematics_msgs/msg/RunActionSet | message | 3 | interrupt | bool | does not apply | By its name whether to break off the motion under way. |
| kinematics_msgs/msg/RunActionSet | message | 4 | default_path | bool | does not apply | By its name whether the file is looked for in the usual folder. |
| kinematics_msgs/msg/SetHead | message | 1 | rpy | Euler | rad (inferred) | By its name the direction of a head. Nothing on the robot uses this type. |
| kinematics_msgs/msg/SetHead | message | 2 | duration | float64 | s (inferred) | Time for the move. |
| kinematics_msgs/msg/State | message | 1 | vin | float32 | V (inferred) | By its name the supply voltage. Nothing on the robot uses this type. |
| kinematics_msgs/msg/TransformEuler | message | 1 | translation | geometry_msgs/Vector3 | mm | Shift of the body from where it is. |
| kinematics_msgs/msg/TransformEuler | message | 2 | rotation | geometry_msgs/Vector3 | rad | Turn of the body from where it is, about x, y and z. |
| kinematics_msgs/msg/TransformEuler | message | 3 | duration | float64 | s | Time for the change. |
| kinematics_msgs/msg/Traveling | message | 1 | gait | int8 | does not apply | Which gait, or another action: 1, 2, 0, -1, -2, 11, 12, 13. |
| kinematics_msgs/msg/Traveling | message | 2 | stride | float32 | mm | Length of one step. |
| kinematics_msgs/msg/Traveling | message | 3 | height | float32 | mm, or percent if relative_height is true | How high a foot is lifted. |
| kinematics_msgs/msg/Traveling | message | 4 | direction | float32 | rad | Direction of travel: 0 ahead, pi/2 left. |
| kinematics_msgs/msg/Traveling | message | 5 | rotation | float32 | rad for each step | Turn of the body. |
| kinematics_msgs/msg/Traveling | message | 6 | time | float32 | s | Time for one step, or for taking the stance. |
| kinematics_msgs/msg/Traveling | message | 7 | steps | uint32 | count | Number of steps; 0 walks without end. |
| kinematics_msgs/msg/Traveling | message | 8 | relative_height | bool | does not apply | True: height is a share of the body height. |
| kinematics_msgs/msg/Traveling | message | 9 | interrupt | bool | does not apply | Not used by the walking program. |
| kinematics_msgs/srv/PoseTransform | request | 1 | transform | geometry_msgs/Transform | does not apply | By its name a shift and turn of the body. Nothing on the robot uses this type. |
| kinematics_msgs/srv/PoseTransform | request | 2 | duration | float32 | s (inferred) | Time for the change. |
| kinematics_msgs/srv/PoseTransform | request | 3 | interrupt | bool | does not apply | By its name whether to break off what is under way. |
| kinematics_msgs/srv/PoseTransform | reply | 1 | result | int32 | does not apply | By its name a result number. |
| kinematics_msgs/srv/PoseTransform | reply | 2 | message | string | does not apply | A short text for a person. |
| kinematics_msgs/srv/SetFloat64 | request | 1 | data | float64 | does not apply | One number. Nothing on the robot uses this type. |
| kinematics_msgs/srv/SetFloat64 | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| kinematics_msgs/srv/SetFloat64 | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| kinematics_msgs/srv/SetFloat64List | request | 1 | data | float64[] | does not apply | A list of numbers. Nothing on the robot uses this type. |
| kinematics_msgs/srv/SetFloat64List | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| kinematics_msgs/srv/SetFloat64List | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| kinematics_msgs/srv/SetInt64 | request | 1 | data | int64 | does not apply | One whole number. Nothing on the robot uses this type. |
| kinematics_msgs/srv/SetInt64 | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| kinematics_msgs/srv/SetInt64 | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| kinematics_msgs/srv/SetPose1 | request | 1 | pose | string | does not apply | Name of a built-in stance. |
| kinematics_msgs/srv/SetPose1 | request | 2 | duration | float32 | s | Time for taking the stance. |
| kinematics_msgs/srv/SetPose1 | request | 3 | interrupt | bool | does not apply | Not used by the walking program. |
| kinematics_msgs/srv/SetPose1 | reply | 1 | result | int32 | does not apply | 0 once the request has been taken over. |
| kinematics_msgs/srv/SetPose1 | reply | 2 | message | string | does not apply | Always empty. |
| kinematics_msgs/srv/SetPose2 | request | 1 | pose | geometry_msgs/Point32[] | mm (inferred) | By its name one point for each foot. Nothing on the robot uses this type. |
| kinematics_msgs/srv/SetPose2 | request | 2 | duration | float32 | s (inferred) | Time for the move. |
| kinematics_msgs/srv/SetPose2 | request | 3 | interrupt | bool | does not apply | By its name whether to break off what is under way. |
| kinematics_msgs/srv/SetPose2 | reply | 1 | result | int32 | does not apply | By its name a result number. |
| kinematics_msgs/srv/SetPose2 | reply | 2 | message | string | does not apply | A short text for a person. |
| kinematics_msgs/srv/SimpleMoving | request | 1 | moving | int8 | does not apply | By its name the number of a movement; which numbers there are is recorded nowhere. Nothing on the robot uses this type. |
| kinematics_msgs/srv/SimpleMoving | request | 2 | repeat | int32 | count | By its name how often. |
| kinematics_msgs/srv/SimpleMoving | request | 3 | interrupt | bool | does not apply | By its name whether to break off what is under way. |
| kinematics_msgs/srv/SimpleMoving | reply | 1 | result | int32 | does not apply | By its name a result number. |
| kinematics_msgs/srv/SimpleMoving | reply | 2 | message | string | does not apply | A short text for a person. |
<!-- END GENERATED -->

</details>

### Servo positions and states: `servo_controller_msgs`

The walking program passes its result on in these types: `ServosPosition` carries positions to the servo program (`/controller_manager`), and
`ServoStateList` carries the servo program's report. The report repeats the last command. It is not a reading of the servos.

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,unit,meaning where=package:servo_controller_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|---|---|
| servo_controller_msgs/msg/ServoPosition | message | 1 | id | uint16 | does not apply | Servo number, 1 to 24. |
| servo_controller_msgs/msg/ServoPosition | message | 2 | position | float32 | as position_unit says | Where the servo goes. |
| servo_controller_msgs/msg/ServoState | message | 1 | id | int32 | does not apply | Servo number. |
| servo_controller_msgs/msg/ServoState | message | 2 | goal | int32 | servo counts | Meant for the commanded position; always 0 on this robot. |
| servo_controller_msgs/msg/ServoState | message | 3 | position | int32 | servo counts | The last commanded position, not a reading. |
| servo_controller_msgs/msg/ServoState | message | 4 | error | int32 | servo counts | Meant for the difference of the two; always 0. |
| servo_controller_msgs/msg/ServoState | message | 5 | voltage | int32 | mV | Meant for the supply voltage; always 0. |
| servo_controller_msgs/msg/ServoStateList | message | 1 | header | std_msgs/Header | does not apply | Time of publishing; the frame is `base_footprint` after a normal start. |
| servo_controller_msgs/msg/ServoStateList | message | 2 | servo_state | servo_controller_msgs/ServoState[] | does not apply | One entry for each of the 24 servos. |
| servo_controller_msgs/msg/ServosPosition | message | 1 | duration | float64 | s | Time for the move, the same for all servos. |
| servo_controller_msgs/msg/ServosPosition | message | 2 | position_unit | string | does not apply | Unit of the positions: `pulse`, `rad` or `deg`. |
| servo_controller_msgs/msg/ServosPosition | message | 3 | position | servo_controller_msgs/ServoPosition[] | does not apply | One entry for each servo to move. |
<!-- END GENERATED -->

Of the fields of `ServoState`, only `id` and `position` are filled on this robot. What the author meant the others for stands in a comment on each line
of the definition file.

### The control board: `ros_robot_controller_msgs`

From the servo program the positions go on to the board driver (`/ros_robot_controller`), the program that talks to the control board. These types
carry commands to it and its reports: servos, buzzer, light, display and buttons. `ServosPosition` moves servos, now in counts and without a unit. The types for motors, hobby
servos and a radio receiver have a place here too, but the robot has none of these parts.

In `BusServoState` every field is a list, because the same type serves to set a value and to report one. To set, the list holds a switch and then the
value; in a report it holds the value alone.

Three fields can do harm if you go by their names. The field `enable_torque` does the opposite, and by the code `get_voltage` and `get_torque_state` in
`GetBusServoCmd` end the driver at any value but 0:

<!-- BEGIN GENERATED hazards id=enable-torque-releases-servo form=short -->
- HAZARD: Setting `enable_torque` to 1 makes the servo go limp; the name is the wrong way round. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servo-state-request-ends-driver form=short -->
- HAZARD: Asking through ROS for a servo's voltage or torque state ends the program that drives all 24 servos. ([full text](../api/servo-control.md#ask-a-servo-where-it-really-is))
<!-- END GENERATED -->

<details>
<summary>All 17 types of `ros_robot_controller_msgs`, 59 fields</summary>

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,unit,meaning where=package:ros_robot_controller_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|---|---|
| ros_robot_controller_msgs/msg/BusServoState | message | 1 | present_id | uint16[] | does not apply | Servo that the entry is for. |
| ros_robot_controller_msgs/msg/BusServoState | message | 2 | target_id | uint16[] | does not apply | New number for the servo. |
| ros_robot_controller_msgs/msg/BusServoState | message | 3 | position | uint16[] | servo counts | Position. |
| ros_robot_controller_msgs/msg/BusServoState | message | 4 | offset | int16[] | servo counts | Correction of the zero; the only signed list. |
| ros_robot_controller_msgs/msg/BusServoState | message | 5 | voltage | uint16[] | mV | Supply voltage; read only. |
| ros_robot_controller_msgs/msg/BusServoState | message | 6 | temperature | uint16[] | degrees Celsius | Temperature; read only. |
| ros_robot_controller_msgs/msg/BusServoState | message | 7 | position_limit | uint16[] | servo counts | Lowest and highest position. |
| ros_robot_controller_msgs/msg/BusServoState | message | 8 | voltage_limit | uint16[] | mV | Lowest and highest supply voltage. |
| ros_robot_controller_msgs/msg/BusServoState | message | 9 | max_temperature_limit | uint16[] | degrees Celsius | Highest temperature. |
| ros_robot_controller_msgs/msg/BusServoState | message | 10 | enable_torque | uint16[] | does not apply | Holding force, but the opposite of its name: 1 releases, 0 holds. |
| ros_robot_controller_msgs/msg/BusServoState | message | 11 | save_offset | uint16[] | does not apply | Keep the offset. |
| ros_robot_controller_msgs/msg/BusServoState | message | 12 | stop | uint16[] | does not apply | Stop the move under way. |
| ros_robot_controller_msgs/msg/ButtonState | message | 1 | id | uint8 | does not apply | 1: button K1. 2: button K2. |
| ros_robot_controller_msgs/msg/ButtonState | message | 2 | state | uint8 | does not apply | 1: pressed. 0: clicked. |
| ros_robot_controller_msgs/msg/BuzzerState | message | 1 | freq | uint16 | Hz | Pitch. |
| ros_robot_controller_msgs/msg/BuzzerState | message | 2 | on_time | float32 | s | Length of each sound. |
| ros_robot_controller_msgs/msg/BuzzerState | message | 3 | off_time | float32 | s | Pause after each sound. |
| ros_robot_controller_msgs/msg/BuzzerState | message | 4 | repeat | uint16 | count | Number of sounds; 0 goes on without end. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 1 | id | uint8 | does not apply | Servo to ask. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 2 | get_id | uint8 | does not apply | Not 0: ask for the servo's number. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 3 | get_position | uint8 | does not apply | Not 0: ask for the position. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 4 | get_offset | uint8 | does not apply | Not 0: ask for the offset. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 5 | get_voltage | uint8 | does not apply | Leave at 0: by the code any other value ends the driver. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 6 | get_temperature | uint8 | does not apply | Not 0: ask for the temperature. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 7 | get_position_limit | uint8 | does not apply | Not 0: ask for the position limits. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 8 | get_voltage_limit | uint8 | does not apply | Not 0: ask for the voltage limits. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 9 | get_max_temperature_limit | uint8 | does not apply | Not 0: ask for the highest temperature. |
| ros_robot_controller_msgs/msg/GetBusServoCmd | message | 10 | get_torque_state | uint8 | does not apply | Leave at 0: by the code any other value ends the driver. |
| ros_robot_controller_msgs/msg/GetPWMServoCmd | message | 1 | id | uint8 | does not apply | Hobby servo to ask; the robot has none. |
| ros_robot_controller_msgs/msg/GetPWMServoCmd | message | 2 | get_position | uint8 | does not apply | Not 0: ask for the position. |
| ros_robot_controller_msgs/msg/GetPWMServoCmd | message | 3 | get_offset | uint8 | does not apply | Not 0: ask for the offset. |
| ros_robot_controller_msgs/msg/LedState | message | 1 | id | uint8 | does not apply | Number of the light; 1 is the only one. |
| ros_robot_controller_msgs/msg/LedState | message | 2 | on_time | float32 | s | Time lit in each blink. |
| ros_robot_controller_msgs/msg/LedState | message | 3 | off_time | float32 | s | Time dark in each blink. |
| ros_robot_controller_msgs/msg/LedState | message | 4 | repeat | uint16 | count | Number of blinks; 0 goes on without end. |
| ros_robot_controller_msgs/msg/MotorState | message | 1 | id | uint16 | does not apply | Motor number, counted from 1. |
| ros_robot_controller_msgs/msg/MotorState | message | 2 | rps | float64 | turns per second | Speed. |
| ros_robot_controller_msgs/msg/MotorsState | message | 1 | data | ros_robot_controller_msgs/MotorState[] | does not apply | One entry for each motor; the robot has none. |
| ros_robot_controller_msgs/msg/OLEDState | message | 1 | index | uint8 | does not apply | Line of the display, 1 or 2. |
| ros_robot_controller_msgs/msg/OLEDState | message | 2 | text | string | does not apply | What the line shows. |
| ros_robot_controller_msgs/msg/PWMServoState | message | 1 | id | uint16[] | does not apply | Hobby servo; the first number of the list counts. |
| ros_robot_controller_msgs/msg/PWMServoState | message | 2 | position | uint16[] | microseconds (inferred) | Position; the first number counts. |
| ros_robot_controller_msgs/msg/PWMServoState | message | 3 | offset | int16[] | microseconds (inferred) | Correction of the zero; the first number counts. |
| ros_robot_controller_msgs/msg/Sbus | message | 1 | header | std_msgs/Header | does not apply | Time of publishing. |
| ros_robot_controller_msgs/msg/Sbus | message | 2 | channel | float32[] | does not apply | 16 numbers, one for each channel of a radio receiver; the robot has none. |
| ros_robot_controller_msgs/msg/ServoPosition | message | 1 | id | uint16 | does not apply | Servo number, 1 to 24. |
| ros_robot_controller_msgs/msg/ServoPosition | message | 2 | position | uint16 | servo counts | Where the servo goes, 0 to 1000. |
| ros_robot_controller_msgs/msg/ServosPosition | message | 1 | duration | float64 | s | Time for the move. |
| ros_robot_controller_msgs/msg/ServosPosition | message | 2 | position | ros_robot_controller_msgs/ServoPosition[] | does not apply | One entry for each servo to move. |
| ros_robot_controller_msgs/msg/SetBusServoState | message | 1 | state | ros_robot_controller_msgs/BusServoState[] | does not apply | One entry for each servo. |
| ros_robot_controller_msgs/msg/SetBusServoState | message | 2 | duration | float64 | s | Time for the move, if an entry holds a position. |
| ros_robot_controller_msgs/msg/SetPWMServoState | message | 1 | state | ros_robot_controller_msgs/PWMServoState[] | does not apply | One entry for each hobby servo. |
| ros_robot_controller_msgs/msg/SetPWMServoState | message | 2 | duration | float64 | s | Time for the move. |
| ros_robot_controller_msgs/srv/GetBusServoState | request | 1 | cmd | ros_robot_controller_msgs/GetBusServoCmd[] | does not apply | One entry for each servo to ask. |
| ros_robot_controller_msgs/srv/GetBusServoState | reply | 1 | success | bool | does not apply | Always true. |
| ros_robot_controller_msgs/srv/GetBusServoState | reply | 2 | state | ros_robot_controller_msgs/BusServoState[] | does not apply | One entry for each entry of the request, in the same order. |
| ros_robot_controller_msgs/srv/GetPWMServoState | request | 1 | cmd | ros_robot_controller_msgs/GetPWMServoCmd[] | does not apply | One entry for each hobby servo to ask. |
| ros_robot_controller_msgs/srv/GetPWMServoState | reply | 1 | success | bool | does not apply | Always true. |
| ros_robot_controller_msgs/srv/GetPWMServoState | reply | 2 | state | ros_robot_controller_msgs/PWMServoState[] | does not apply | One entry for each entry of the request, in the same order. |
<!-- END GENERATED -->

</details>

### The arm calculation: `arm_kinematics_msgs`

The arm has a program of its own that calculates and moves nothing, the [arm program](manipulator-kinematics-program.md) (`/arm_kinematics`). These types carry questions to it. The main one is
`SetRobotPose`: you give a place for the gripper, and the reply holds the positions of servos 19 to 23.

Do not judge a reply by `success`, which is always true for the services that calculate or report. Look at `solution`, or in `SetRobotPose` at whether `pulse` is empty.
Mind also the three number types for alike values: `float32` for the positions handed in, `uint16` for those that come back, `float64` for lengths and angles.

<details>
<summary>All 10 types of `arm_kinematics_msgs`, 39 fields</summary>

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,unit,meaning where=package:arm_kinematics_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|---|---|
| arm_kinematics_msgs/msg/JointRange | message | 1 | min | float64 | degrees | Smallest angle. |
| arm_kinematics_msgs/msg/JointRange | message | 2 | max | float64 | degrees | Largest angle. |
| arm_kinematics_msgs/msg/JointsRange | message | 1 | joint1 | arm_kinematics_msgs/JointRange | does not apply | Range of joint 1, servo 19. |
| arm_kinematics_msgs/msg/JointsRange | message | 2 | joint2 | arm_kinematics_msgs/JointRange | does not apply | Range of joint 2, servo 20. |
| arm_kinematics_msgs/msg/JointsRange | message | 3 | joint3 | arm_kinematics_msgs/JointRange | does not apply | Range of joint 3, servo 21. |
| arm_kinematics_msgs/msg/JointsRange | message | 4 | joint4 | arm_kinematics_msgs/JointRange | does not apply | Range of joint 4, servo 22. |
| arm_kinematics_msgs/msg/JointsRange | message | 5 | joint5 | arm_kinematics_msgs/JointRange | does not apply | Range of joint 5, servo 23. |
| arm_kinematics_msgs/msg/Link | message | 1 | base_link | float64 | m | Height of the base. |
| arm_kinematics_msgs/msg/Link | message | 2 | link1 | float64 | m | First part of the arm. |
| arm_kinematics_msgs/msg/Link | message | 3 | link2 | float64 | m | Second part. |
| arm_kinematics_msgs/msg/Link | message | 4 | link3 | float64 | m | Third part. |
| arm_kinematics_msgs/msg/Link | message | 5 | end_effector_link | float64 | m | The gripper. |
| arm_kinematics_msgs/srv/GetJointRange | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/GetJointRange | reply | 2 | data | arm_kinematics_msgs/JointsRange | does not apply | The five ranges. |
| arm_kinematics_msgs/srv/GetLink | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/GetLink | reply | 2 | data | arm_kinematics_msgs/Link | does not apply | The five lengths. |
| arm_kinematics_msgs/srv/GetRobotPose | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/GetRobotPose | reply | 2 | solution | bool | does not apply | Whether a pose was found. |
| arm_kinematics_msgs/srv/GetRobotPose | reply | 3 | pose | geometry_msgs/Pose | m; orientation as a quaternion | Where the gripper is. |
| arm_kinematics_msgs/srv/SetJointRange | request | 1 | data | arm_kinematics_msgs/JointsRange | does not apply | The five ranges. |
| arm_kinematics_msgs/srv/SetJointRange | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/SetJointRange | reply | 2 | message | string | does not apply | Always `set_joint_range`. |
| arm_kinematics_msgs/srv/SetJointValue | request | 1 | joint_value | float32[] | servo counts | Five positions, for servos 19 to 23. |
| arm_kinematics_msgs/srv/SetJointValue | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/SetJointValue | reply | 2 | solution | bool | does not apply | Whether a pose was found. |
| arm_kinematics_msgs/srv/SetJointValue | reply | 3 | pose | geometry_msgs/Pose | m; orientation as a quaternion | Where the gripper is with these positions. |
| arm_kinematics_msgs/srv/SetLink | request | 1 | data | arm_kinematics_msgs/Link | does not apply | The five lengths. |
| arm_kinematics_msgs/srv/SetLink | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/SetLink | reply | 2 | message | string | does not apply | Always `set_link`. |
| arm_kinematics_msgs/srv/SetRobotPose | request | 1 | position | float64[] | m | Three numbers: x, y, z of the gripper. |
| arm_kinematics_msgs/srv/SetRobotPose | request | 2 | pitch | float64 | degrees | Pitch of the gripper that is tried first. |
| arm_kinematics_msgs/srv/SetRobotPose | request | 3 | pitch_range | float64[] | degrees | Two numbers: where another pitch is looked for. |
| arm_kinematics_msgs/srv/SetRobotPose | request | 4 | resolution | float64 | degrees | Meant as the step of that search; taken as the roll of the gripper. |
| arm_kinematics_msgs/srv/SetRobotPose | request | 5 | duration | float64 | does not apply | Not used. |
| arm_kinematics_msgs/srv/SetRobotPose | reply | 1 | success | bool | does not apply | Always true. |
| arm_kinematics_msgs/srv/SetRobotPose | reply | 2 | pulse | uint16[] | servo counts | Five positions for servos 19 to 23; empty without a solution. |
| arm_kinematics_msgs/srv/SetRobotPose | reply | 3 | current_pulse | uint16[] | servo counts | The last commanded positions of these servos; empty without a solution. |
| arm_kinematics_msgs/srv/SetRobotPose | reply | 4 | rpy | float64[] | degrees | Roll, pitch and yaw of the gripper; empty without a solution. |
| arm_kinematics_msgs/srv/SetRobotPose | reply | 5 | min_variation | float64 | servo counts | Sum of the moves of the five servos; 0 without a solution. |
<!-- END GENERATED -->

</details>

### App modes, examples and picture results: `interfaces`

This package serves the programs that find things in the camera picture, and the modes of the maker's phone app. It falls into three groups:

- **What was found in the picture:** `ColorsInfo`, `ObjectsInfo`, `ApriltagsInfo` and `Points`, each a list of smaller types. Places are in pixels.
- **Settings of the picture programs and modes:** nearly all the services. Each takes a value and answers with `success` and a short text. `ROI`, `LineROI`, `ColorDetect`
  and `Pose2D` are the values that some of them take.
- **Two types for the walking program:** `RunActionSet` starts a stored motion, and `CmdParam` sets the gait for velocity commands.

Four of the 29 types are unused: `Point2D`, `GetPose`, `SetColorRGBA` and `SetPose`.

<details>
<summary>All 29 types of `interfaces`, 99 fields</summary>

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,unit,meaning where=package:interfaces notes=no -->
| Type | Part of | Place | Field | Data type | Unit | Meaning |
|---|---|---|---|---|---|---|
| interfaces/msg/ApriltagInfo | message | 1 | id | int32 | does not apply | Number of the marker. |
| interfaces/msg/ApriltagInfo | message | 2 | x | int32 | pixels | Left end of the number written into the picture, not the center of the marker. |
| interfaces/msg/ApriltagInfo | message | 3 | y | int32 | pixels | Base line of that text, below the center. |
| interfaces/msg/ApriltagInfo | message | 4 | w | int32 | pixels | Width of the marker along its lower edge. |
| interfaces/msg/ApriltagInfo | message | 5 | d | int32 | half widths of the marker | Third part (z) of the marker's position as seen from the camera, its distance along the line of sight, cut to a whole number. |
| interfaces/msg/ApriltagsInfo | message | 1 | data | interfaces/ApriltagInfo[] | does not apply | One entry for each marker in the picture; empty if none. |
| interfaces/msg/CmdParam | message | 1 | pose | string | does not apply | Name of a built-in stance. |
| interfaces/msg/CmdParam | message | 2 | gait | int32 | does not apply | Gait for velocity commands: 1 or 2. |
| interfaces/msg/CmdParam | message | 3 | height | int32 | mm | Step height; a whole number. |
| interfaces/msg/CmdParam | message | 4 | period | float64 | s | Time for one step. |
| interfaces/msg/ColorDetect | message | 1 | color_name | string | does not apply | Name of a color in the color settings file. |
| interfaces/msg/ColorDetect | message | 2 | detect_type | string | does not apply | `line`, `rect`, or any other word (the programs write `circle`) for the circle search. |
| interfaces/msg/ColorInfo | message | 1 | color | string | does not apply | Name of the color found. |
| interfaces/msg/ColorInfo | message | 2 | width | int32 | pixels | Width of the whole picture. |
| interfaces/msg/ColorInfo | message | 3 | height | int32 | pixels | Height of the whole picture. |
| interfaces/msg/ColorInfo | message | 4 | x | int32 | pixels | Center of the object, from the left. |
| interfaces/msg/ColorInfo | message | 5 | y | int32 | pixels | Center, from the top; for a line always the picture height less 50. |
| interfaces/msg/ColorInfo | message | 6 | radius | int32 | pixels | Radius, for a circle; otherwise 0. |
| interfaces/msg/ColorInfo | message | 7 | angle | int32 | degrees | Angle of the smallest rectangle around it, for a rectangle; otherwise 0. |
| interfaces/msg/ColorsInfo | message | 1 | data | interfaces/ColorInfo[] | does not apply | At most three entries in this order: line, rectangle, circle; empty if nothing was found. |
| interfaces/msg/LineROI | message | 1 | roi_up | interfaces/ROI | does not apply | Upper strip of the picture. |
| interfaces/msg/LineROI | message | 2 | roi_center | interfaces/ROI | does not apply | Middle strip. |
| interfaces/msg/LineROI | message | 3 | roi_down | interfaces/ROI | does not apply | Lower strip. |
| interfaces/msg/ObjectInfo | message | 1 | class_name | string | does not apply | Name of the class. |
| interfaces/msg/ObjectInfo | message | 2 | box | int32[] | pixels | Four numbers: left, top, right, bottom. For turned boxes yolo_node gives the center twice: x, y, x, y; yolo_detect_demo gives center x, center y, width, height. |
| interfaces/msg/ObjectInfo | message | 3 | score | float32 | does not apply | How sure the network is, 0 to 1. |
| interfaces/msg/ObjectInfo | message | 4 | width | int32 | pixels | Width of the box from yolo_node, but of the whole picture from yolo_detect_demo. |
| interfaces/msg/ObjectInfo | message | 5 | height | int32 | pixels | Height, of the box or of the whole picture as for width. |
| interfaces/msg/ObjectInfo | message | 6 | angle | int32 | degrees | Turn of a turned box, from the picture's level axis to the side width, clockwise in the picture; its range depends on the model. Otherwise 0. |
| interfaces/msg/ObjectsInfo | message | 1 | objects | interfaces/ObjectInfo[] | does not apply | One entry for each object; empty if none. |
| interfaces/msg/PixelPosition | message | 1 | x | int32 | pixels | From the left of the picture. |
| interfaces/msg/PixelPosition | message | 2 | y | int32 | pixels | From the top. |
| interfaces/msg/Point2D | message | 1 | width | int32 | pixels (inferred) | By its name the width of a picture. Nothing on the robot uses this type. |
| interfaces/msg/Point2D | message | 2 | height | int32 | pixels (inferred) | The height. |
| interfaces/msg/Point2D | message | 3 | x | int32 | pixels (inferred) | A point, from the left. |
| interfaces/msg/Point2D | message | 4 | y | int32 | pixels (inferred) | From the top. |
| interfaces/msg/Points | message | 1 | points | interfaces/PixelPosition[] | does not apply | The path of the finger tip, oldest point first. |
| interfaces/msg/Pose2D | message | 1 | x | float64 | m | Place on the map. |
| interfaces/msg/Pose2D | message | 2 | y | float64 | m | Place on the map. |
| interfaces/msg/Pose2D | message | 3 | roll | float64 | degrees | Roll. |
| interfaces/msg/Pose2D | message | 4 | pitch | float64 | degrees | Pitch. |
| interfaces/msg/Pose2D | message | 5 | yaw | float64 | degrees | Yaw; the only angle that matters on a floor. |
| interfaces/msg/ROI | message | 1 | y_min | int16 | pixels | First row. |
| interfaces/msg/ROI | message | 2 | y_max | int16 | pixels | Row after the last one. |
| interfaces/msg/ROI | message | 3 | x_min | int16 | pixels | First column. |
| interfaces/msg/ROI | message | 4 | x_max | int16 | pixels | Column after the last one. |
| interfaces/msg/ROI | message | 5 | scale | float32 | does not apply | Weight of the strip in the mean of a line; not read for a circle or rectangle. |
| interfaces/msg/RunActionSet | message | 1 | action_path | string | does not apply | Name of a stored motion or dance, or `stop`. |
| interfaces/msg/RunActionSet | message | 2 | interrupt | bool | does not apply | Not used. |
| interfaces/srv/GetPose | reply | 1 | success | bool | does not apply | Whether a pose was found. Nothing on the robot uses this type. |
| interfaces/srv/GetPose | reply | 2 | position | float32[] | m (inferred) | By its name x, y, z. |
| interfaces/srv/GetPose | reply | 3 | orientation | float32[] | does not apply | By its name the orientation. |
| interfaces/srv/SetBox | request | 1 | x_min | int32 | pixels | Left edge of a box in the picture. |
| interfaces/srv/SetBox | request | 2 | y_min | int32 | pixels | Upper edge. |
| interfaces/srv/SetBox | request | 3 | x_max | int32 | pixels | Right edge. |
| interfaces/srv/SetBox | request | 4 | y_max | int32 | pixels | Lower edge. |
| interfaces/srv/SetBox | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetBox | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetCircleROI | request | 1 | data | interfaces/ROI | does not apply | Part of the picture to search. |
| interfaces/srv/SetCircleROI | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetCircleROI | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetColorDetectParam | request | 1 | data | interfaces/ColorDetect[] | does not apply | One entry for each color to look for; the list replaces the earlier one. |
| interfaces/srv/SetColorDetectParam | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetColorDetectParam | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetColorRGBA | request | 1 | data | std_msgs/ColorRGBA | does not apply | A color. Nothing on the robot uses this type. |
| interfaces/srv/SetColorRGBA | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetColorRGBA | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetFloat64 | request | 1 | data | float64 | does not apply | For the `set_threshold` services: how far a color may differ, as a share. |
| interfaces/srv/SetFloat64 | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetFloat64 | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetFloat64List | request | 1 | data | float64[] | m, degrees, m/s | For `/lidar_app/set_param`: distance limit, scan angle, speed; exactly three numbers. |
| interfaces/srv/SetFloat64List | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetFloat64List | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetInt64 | request | 1 | data | int64 | does not apply | For `/lidar_app/set_running`: 0 off, 1 avoid, 2 follow, 3 guard. |
| interfaces/srv/SetInt64 | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetInt64 | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetLineROI | request | 1 | data | interfaces/LineROI | does not apply | Three strips of the picture to search for a line. |
| interfaces/srv/SetLineROI | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetLineROI | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetPoint | request | 1 | data | geometry_msgs/Point | share of the picture, 0 to 1 | A point of the picture: x from the left, y from the top; z is not used. By the code x and y both -1 end the picking of a color. |
| interfaces/srv/SetPoint | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetPoint | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetPose | request | 1 | position | float32[] | m (inferred) | By its name x, y, z. Nothing on the robot uses this type. |
| interfaces/srv/SetPose | request | 2 | orientation | float32[] | does not apply | By its name the orientation. |
| interfaces/srv/SetPose | request | 3 | tolerance | float32[] | does not apply | By its name how far the result may be off. |
| interfaces/srv/SetPose | request | 4 | resolution | float32 | does not apply | By its name the step of a search. |
| interfaces/srv/SetPose | reply | 1 | success | bool | does not apply | Whether a solution was found. |
| interfaces/srv/SetPose | reply | 2 | pulse | float32[] | servo counts (inferred) | The positions found. |
| interfaces/srv/SetPose | reply | 3 | min_variation | uint32 | servo counts (inferred) | How far the servos move. |
| interfaces/srv/SetPose | reply | 4 | current_pulse | float32[] | servo counts (inferred) | The present positions. |
| interfaces/srv/SetPose2D | request | 1 | data | interfaces/Pose2D | does not apply | A goal on the map. |
| interfaces/srv/SetPose2D | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetPose2D | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetString | request | 1 | data | string | does not apply | Mostly the name of a color. |
| interfaces/srv/SetString | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetString | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
| interfaces/srv/SetStringList | request | 1 | data | string[] | does not apply | Names of shapes or colors to look for. |
| interfaces/srv/SetStringList | reply | 1 | success | bool | does not apply | Whether the call worked, as the answering program judges it. |
| interfaces/srv/SetStringList | reply | 2 | message | string | does not apply | A short text for a person; may be empty. |
<!-- END GENERATED -->

</details>

### Language models: `large_models_msgs`

These types carry questions and settings to the programs that work with an online language model. `SetModel` chooses the model, and `SetContent` asks one question.
Most of their request fields are not read by the robot's copy of the programs, but they must stay in their places.

The table shows the robot's shorter `SetModel`. Half of the eight types are unused: `AgentResult`, `Transport`, `SetBox` and `SetTransportObject`. No field has a unit but
`position` in `Transport`, in m (inferred).

<details>
<summary>All 8 types of `large_models_msgs`, 45 fields</summary>

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,meaning where=package:large_models_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Meaning |
|---|---|---|---|---|---|
| large_models_msgs/msg/AgentResult | message | 1 | action | string[] | By its name the actions the language model chose. Nothing on the robot uses this type. |
| large_models_msgs/msg/AgentResult | message | 2 | response | string | By its name its answer in words. |
| large_models_msgs/msg/Transport | message | 1 | action | string | By its name what to do. Nothing on the robot uses this type. |
| large_models_msgs/msg/Transport | message | 2 | object_name | string | By its name with which object. |
| large_models_msgs/msg/Transport | message | 3 | position | float32[] | By its name where. |
| large_models_msgs/srv/SetBox | request | 1 | box | int32[] | By its name a box in the picture. Nothing on the robot uses this type, but `llm_control` imports it and does not start without it. The programs use the type of the same name in `interfaces`. |
| large_models_msgs/srv/SetBox | request | 2 | offset | float64[] | By its name a correction. |
| large_models_msgs/srv/SetBox | request | 3 | label | string | By its name what the box holds. |
| large_models_msgs/srv/SetBox | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| large_models_msgs/srv/SetBox | reply | 2 | message | string | A short text for a person; may be empty. |
| large_models_msgs/srv/SetContent | request | 1 | platform | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 2 | model | string | Name of the language model. |
| large_models_msgs/srv/SetContent | request | 3 | api_key | string | The user's own access key for the online service. |
| large_models_msgs/srv/SetContent | request | 4 | base_url | string | Web address of the online service. |
| large_models_msgs/srv/SetContent | request | 5 | app_id | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 6 | conversation_id | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 7 | token | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 8 | app_key | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 9 | secret_key | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetContent | request | 10 | prompt | string | Instructions for the model. |
| large_models_msgs/srv/SetContent | request | 11 | query | string | The question. |
| large_models_msgs/srv/SetContent | request | 12 | image | sensor_msgs/Image | A picture; without data the node takes the older of the two camera pictures it keeps, and waits for the next one only if it has none. |
| large_models_msgs/srv/SetContent | reply | 1 | success | bool | True after the model has answered. |
| large_models_msgs/srv/SetContent | reply | 2 | message | string | The answer of the model. |
| large_models_msgs/srv/SetInt32 | request | 1 | data | int32 | For `/vocal_detect/set_mode`: 1 waits for the wake word, 2 listens once at once, 3 listens without end. |
| large_models_msgs/srv/SetInt32 | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| large_models_msgs/srv/SetInt32 | reply | 2 | message | string | A short text for a person; may be empty. |
| large_models_msgs/srv/SetModel | request | 1 | platform | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | request | 2 | model | string | Name of the language model. |
| large_models_msgs/srv/SetModel | request | 3 | model_type | string | `llm` for text, `vllm` for text and pictures. |
| large_models_msgs/srv/SetModel | request | 4 | api_key | string | The user's own access key for the online service. |
| large_models_msgs/srv/SetModel | request | 5 | base_url | string | Web address of the online service. |
| large_models_msgs/srv/SetModel | request | 6 | app_id | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | request | 7 | conversation_id | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | request | 8 | token | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | request | 9 | app_key | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | request | 10 | secret_key | string | Not read by the robot's copy. |
| large_models_msgs/srv/SetModel | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| large_models_msgs/srv/SetModel | reply | 2 | message | string | A short text for a person; may be empty. |
| large_models_msgs/srv/SetString | request | 1 | data | string | Text, for example the instructions for the model. |
| large_models_msgs/srv/SetString | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| large_models_msgs/srv/SetString | reply | 2 | message | string | A short text for a person; may be empty. |
| large_models_msgs/srv/SetTransportObject | request | 1 | data | large_models_msgs/Transport[] | A list of transport orders. Nothing on the robot uses this type. |
| large_models_msgs/srv/SetTransportObject | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| large_models_msgs/srv/SetTransportObject | reply | 2 | message | string | A short text for a person; may be empty. |
<!-- END GENERATED -->

</details>

### Voice module: `xf_mic_asr_offline_msgs`

The last two types are services of the programs for the six-microphone ring, one of the robot's two [voice units](voice-programs.md). `GetOfflineResult` listens once and returns the words, and
`SetString` sets up the ring. The only field with a unit is `time_per_order`, in s.

<!-- BEGIN GENERATED table file=data/api/interface-fields.yaml columns=type,part,place,field,data_type,meaning where=package:xf_mic_asr_offline_msgs notes=no -->
| Type | Part of | Place | Field | Data type | Meaning |
|---|---|---|---|---|---|
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | request | 1 | offline_recognise_start | int8 | Not 0: listen once. |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | request | 2 | confidence_threshold | int8 | How sure the recognition must be, 0 to 100. |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | request | 3 | time_per_order | int8 | Longest time to listen. |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | reply | 1 | result | string | `ok` or `fail`. |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | reply | 2 | fail_reason | string | Why it failed; empty on success. |
| xf_mic_asr_offline_msgs/srv/GetOfflineResult | reply | 3 | text | string | The words recognized. |
| xf_mic_asr_offline_msgs/srv/SetString | request | 1 | data | string | Kind of microphone, or a wake word, as the service says. |
| xf_mic_asr_offline_msgs/srv/SetString | reply | 1 | success | bool | Whether the call worked, as the answering program judges it. |
| xf_mic_asr_offline_msgs/srv/SetString | reply | 2 | message | string | A short text for a person; may be empty. |
<!-- END GENERATED -->

How this is known: names, types and order from the definition files, equal on the robot and in the public code; meanings from the programs that
fill or read the fields (not tried on the robot).

## Check your copy

Four checks tell a wrong copy of these definitions from a right one: the text of the files, the number of types, the bytes of a message, and the length of a real one. The first
three need no robot. If you do only one, do the third, because equal bytes are what the other programs need.

### The files

If you copied the files, compare their checksums, because one changed letter shows at once. Print the SHA-256 value of each file:

```sh
cd ~/ros2_ws/src
find . -name '*.msg' -o -name '*.srv' | sort | xargs sha256sum
```

Compare with the list read from the robot, the lines of
[workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) that end in `.msg` or `.srv`. Expect 88 files, and each value in
the list.

This works only for files copied byte for byte from `upstream/`, not for files typed from the tables. Comments and empty lines count too, and so do
the blanks at the end of seven lines of the original, which many editors remove:

| File | Lines that end in a blank |
|---|---|
| `SetJointValue.srv` | `bool solution` |
| `SetRobotPose.srv` | `float64[] pitch_range`, `float64 duration` |
| `SetContent.srv` | `string platform` |
| `SetModel.srv` | `string platform` |
| `GetOfflineResult.srv` | `int8 confidence_threshold`, `string fail_reason` |

Thirteen files also end without a line end after the last field, for example `Traveling.msg` and `SetPose1.srv`. An editor that adds one changes the checksum too.

The same list holds the 14 build files, `package.xml` and `CMakeLists.txt` of each package. Yours will not match there, because you wrote them anew, and that is no fault. If you want them byte for byte, take them from the maker's public code. There 13 are the robot's, and the
fourteenth, `CMakeLists.txt` of `large_models_msgs`, becomes the robot's when you delete the two lines that name `Tools.msg` and `SetTools.srv`.

For ROS 2 none of this matters. A file whose data types, names and order are right gives the same message, so a wrong checksum alone does
not make your copy wrong.

### What ROS 2 shows

After the build, ask ROS 2 which types it knows from each package. `ros2 interface package kinematics_msgs` must list 18 types. For the other packages expect the numbers in the
table under [Folders](#folders). If a number is smaller, look first at the list of files in `CMakeLists.txt`.

### The bytes

The checks so far look at files and names; this one looks at what really travels. ROS 2 can show the bytes of a message without sending it, so nothing moves.
Type this in a shell with your build loaded (not tried for this spec):

```sh
python3 -c "
from rclpy.serialization import serialize_message
from kinematics_msgs.msg import Traveling
m = Traveling(gait=2, stride=40.0, height=20.0, time=1.0, steps=3, interrupt=True)
print(serialize_message(m).hex(' '))"
```

You should see the bytes of the first row below. To read them, take that row from the left:

- The first four bytes, `00 01 00 00`, say "low byte first". The fields follow in the order of the file.
- `02` is `gait`. The next field is a number of 4 bytes, and a number of 2, 4 or 8 bytes starts at a multiple of its own size, counted from the
  fifth byte. So three bytes `00` fill the gap.
- `00 00 20 42` is `stride`, the number 40.0, and `00 00 a0 41` is `height`, 20.0. The remaining fields follow in the same way.

A text is its length with the closing zero, then its letters, then a zero. Up to three more zero bytes may stand at the end.

For the other rows, change the type and the fields in the command. If a row differs, compare the data types and the order in your definition file with the
tables above.

| Message | Fields that are not 0 | Bytes |
|---|---|---|
| `kinematics_msgs/msg/Traveling` | as above | `00 01 00 00 02 00 00 00 00 00 20 42 00 00 a0 41 00 00 00 00 00 00 00 00 00 00 80 3f 03 00 00 00 00 01` |
| `kinematics_msgs/msg/LegPosition` | leg_id 2, duration 1.0, position.y 183.5, position.z -70.0 | `00 01 00 00 02 00 00 00 00 00 80 3f 00 00 00 00 00 00 00 00 00 00 00 00 00 f0 66 40 00 00 00 00 00 80 51 c0` |
| `servo_controller_msgs/msg/ServosPosition` | duration 1.0, position_unit `pulse`, one entry with id 24, position 500.0 | `00 01 00 00 00 00 00 00 00 00 f0 3f 06 00 00 00 70 75 6c 73 65 00 00 00 01 00 00 00 18 00 00 00 00 00 fa 43` |
| `ros_robot_controller_msgs/msg/ServosPosition` | duration 1.0, two entries: id 19, position 500; id 20, position 720 | `00 01 00 00 00 00 00 00 00 00 f0 3f 02 00 00 00 13 00 f4 01 14 00 d0 02` |
| `ros_robot_controller_msgs/msg/BuzzerState` | freq 1900, on_time 0.2, off_time 0.01, repeat 1 | `00 01 00 00 6c 07 00 00 cd cc 4c 3e 0a d7 23 3c 01 00` |
| `ros_robot_controller_msgs/msg/OLEDState` | index 2, text `Hello` | `00 01 00 00 02 00 00 00 06 00 00 00 48 65 6c 6c 6f 00` |
| `interfaces/msg/RunActionSet` | action_path `stop` | `00 01 00 00 05 00 00 00 73 74 6f 70 00 00` |
| `interfaces/msg/CmdParam` | pose `DEFAULT_POSE`, gait 2, height 20, period 1.0 | `00 01 00 00 0d 00 00 00 44 45 46 41 55 4c 54 5f 50 4f 53 45 00 00 00 00 02 00 00 00 14 00 00 00 00 00 00 00 00 00 00 00 00 00 f0 3f` |

### The bytes of lists and services

The rows above hold only plain fields and lists of small types. If you write a client without ROS 2's generators, you also need the rules for the other forms, and they are few:

- **A list of any length** (`[]`) is the number of its entries in 4 bytes, then the entries. An empty list is the number 0 alone.
- **A list of fixed length** (`[6]`) is its entries, without a number before them.
- **A field of another type** stands in place, field by field. It adds no bytes of its own and no alignment of its own.
- **The request and the reply of a service** are two messages of their own, each written like any other.
- **A request without fields** (`GetLink`, `GetJointRange`, `GetRobotPose`, `interfaces/srv/GetPose` and the public `Trigger`) still holds one byte, because ROS 2 puts a hidden field of type `uint8` into every definition without fields. It is 0.

To print a service's bytes, import the type from `srv` and take its part, for example `SetPose1.Request(pose='DEFAULT_POSE', duration=1.0)`. Nothing is sent, so nothing moves (not tried for this spec):

| Part of a service | Fields | Bytes |
|---|---|---|
| `arm_kinematics_msgs/srv/GetLink`, request | none | `00 01 00 00 00` |
| `kinematics_msgs/srv/SetPose1`, request | pose `DEFAULT_POSE`, duration 1.0, interrupt false | `00 01 00 00 0d 00 00 00 44 45 46 41 55 4c 54 5f 50 4f 53 45 00 00 00 00 00 00 80 3f 00` |
| `kinematics_msgs/srv/SetPose1`, reply | result 0, message empty | `00 01 00 00 00 00 00 00 01 00 00 00 00` |
| `arm_kinematics_msgs/srv/SetRobotPose`, request | position 0.25, 0.0, 0.125; pitch 0.0; pitch_range -90.0, 90.0; resolution 1.0; duration 0.0 | `00 01 00 00 03 00 00 00 00 00 00 00 00 00 00 00 00 00 d0 3f 00 00 00 00 00 00 00 00 00 00 00 00 00 00 c0 3f 00 00 00 00 00 00 00 00 02 00 00 00 00 00 00 00 00 00 00 00 00 80 56 c0 00 00 00 00 00 80 56 40 00 00 00 00 00 00 f0 3f 00 00 00 00 00 00 00 00` |
| `arm_kinematics_msgs/srv/SetRobotPose`, reply without a solution | success true, the rest empty or 0 | `00 01 00 00 01 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00` |

Such a client also has to use the names that ROS 2 gives to the messaging library. A topic gets `rt` in front, so `/controller/traveling` becomes `rt/controller/traveling` with the type `kinematics_msgs::msg::dds_::Traveling_`.
A service becomes two topics. For `/controller/set_pose_1` these are `rq/controller/set_pose_1Request` and `rr/controller/set_pose_1Reply`, with the types `kinematics_msgs::srv::dds_::SetPose1_Request_` and `SetPose1_Response_`. Which reply belongs to which
request does not stand in the bytes: Fast DDS carries it beside the message, in the entry it calls the related sample identity.

How this is known: the hidden field is from the [rosidl source](../overview/references.md#ros2-rosidl-source) topic "struct.idl.em", names and pairing from the [rmw_fastrtps source](../overview/references.md#ros2-rmw-fastrtps-source) topic "namespace_prefix.cpp, rmw_client.cpp and rmw_response.cpp at 6.2.6".
The bytes were calculated with a small program that also gives the first row of the table before. They were not read from a robot.

### The length of real messages

The last check is for later, when the rebuilt robot's programs run. On the examined robot four topics gave these lengths, which a rebuilt robot must give too.
A length is rounded up to a multiple of 4.

| Topic | Bytes | What the message holds |
|---|---|---|
| `/controller_manager/servo_states` | 516 | 24 servos, frame `base_footprint` |
| `/controller_manager/joint_states` | 676 | the names and positions of 24 joints, frame `base_footprint`, no velocities and no efforts |
| `/ros_robot_controller/joy` | 124 | 8 axes and 16 buttons, empty frame |
| `/ros_robot_controller/battery` | 8 | one number of 2 bytes |

How this is known: the lengths are measured
([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)). The bytes were calculated for this spec with a small program that writes ROS 2's
wire form from the definition files; the same program gives all four measured lengths exactly. They were not read from a robot.

## What a rebuild must copy, and what not

A copy that passes the checks can still go wrong in use, because some definitions say one thing and mean another. This section names what to keep, what you may drop, and
one fault to leave behind.

### Must copy to stay compatible

Keep all names as they are, and keep the fields that nothing reads, such as `platform` in `SetModel` or `interrupt` in `Traveling`. If you leave a field out,
all that follow it shift.

Keep the oddities of the meanings too, because the maker's programs fill and read the fields that way:

- `OLEDState` counts the lines of the display from 1.
- `ApriltagInfo.d` is a distance in half marker widths.
- `SetPoint` carries a share of the picture and not pixels.
- `enable_torque` works the opposite way of its name ([holding force](../api/servo-control.md#holding-force)).

### May leave out

You need 19 of the 20 types marked "Nothing on the robot uses this type" only if you want the packages to be equal. No program notices when they are missing. Keep the twentieth, `large_models_msgs/srv/SetBox`:
the maker's program `llm_control` names it among its imports, although it never uses it, and Python ends a program whose import fails.

### Should not copy

One helper of the maker's fills the wrong type, a result of two types with the same name. In `ControllerClient`, the maker's class for walking commands, the function `run_actionset`
sets the fields `repeat` and `default_path`. They exist in `kinematics_msgs/msg/RunActionSet`, but the class takes the type of that name from `interfaces`, which lacks them.
So by the code a call ends with an error. In your program, fill only `action_path` when you send `/controller/run_actionset`.

How this is known: the maker's code
([Hiwonder's code](../overview/references.md#maker-code) topic "src/driver/controller/controller/controller_client.py"), read and not run. What the two
packets behind `enable_torque` do is [measured](../evidence/2026-12-30-servo-holding/README.md); that the field sends them is read from the code, and the ROS message was
not tried.

**Next:** [third-party software](third-party-software.md), the programs of others that you fetch and build instead of writing. The first program of your own that is built on these types is
[the board driver](board-driver-program.md).

## Open questions

The definitions are complete. What is open is a trial of the build and of the byte check, and what the unused types were meant for. None of it keeps a rebuild from being compatible.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Build the packages:** build the seven packages from `upstream/` in a fresh ROS 2 Humble container with the command above, run the byte checks, and note the output.
- TODO(robot-on): **The bytes:** in the robot's container, with no program of the robot's stopped or started, run the `serialize_message` line for each row of both tables, messages and services, and compare.
- TODO(ask-maker): **Every type, field by field:** what the movement numbers of `kinematics_msgs/srv/SimpleMoving` were meant to be, and whether any version of the software used the unused types.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>92 places cited</summary>

  - topic "src/driver/controller/controller/controller_client.py"
  - src/driver/kinematics_msgs/msg/Traveling.msg
  - src/driver/controller/controller/step_controller.py, function set_step_mode_base
  - src/driver/kinematics_msgs/msg/Euler.msg
  - src/driver/kinematics_msgs/msg/FeetPositions.msg
  - src/driver/kinematics_msgs/msg/LegJoints.msg
  - src/driver/kinematics_msgs/msg/LegPosition.msg
  - src/driver/kinematics_msgs/msg/LegsJoints.msg
  - src/driver/kinematics_msgs/msg/Pose.msg
  - src/driver/kinematics_msgs/msg/RunActionSet.msg
  - src/driver/kinematics_msgs/msg/SetHead.msg
  - src/driver/kinematics_msgs/msg/State.msg
  - src/driver/kinematics_msgs/msg/TransformEuler.msg
  - src/driver/kinematics_msgs/srv/PoseTransform.srv
  - src/driver/kinematics_msgs/srv/SetFloat64.srv
  - src/driver/kinematics_msgs/srv/SetFloat64List.srv
  - src/driver/kinematics_msgs/srv/SetInt64.srv
  - src/driver/kinematics_msgs/srv/SetPose1.srv
  - src/driver/kinematics_msgs/srv/SetPose2.srv
  - src/driver/kinematics_msgs/srv/SimpleMoving.srv
  - src/driver/servo_controller_msgs/msg/ServoPosition.msg
  - src/driver/servo_controller_msgs/msg/ServoState.msg
  - src/driver/servo_controller_msgs/msg/ServoStateList.msg
  - src/driver/servo_controller_msgs/msg/ServosPosition.msg
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, function bus_servo_enable_torque
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, functions get_bus_servo_state and get_pwm_servo_state
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, functions bus_servo_read_position and bus_servo_read_and_unpack (and the two functions called that do not exist)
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
  - src/interfaces/msg/CmdParam.msg
  - src/interfaces/msg/ColorDetect.msg
  - src/interfaces/msg/ColorInfo.msg
  - src/interfaces/msg/ColorsInfo.msg
  - src/interfaces/msg/LineROI.msg
  - src/interfaces/msg/ObjectInfo.msg
  - src/interfaces/msg/ObjectsInfo.msg
  - src/interfaces/msg/PixelPosition.msg
  - src/interfaces/msg/Point2D.msg
  - src/interfaces/msg/Points.msg
  - src/interfaces/msg/Pose2D.msg
  - src/interfaces/msg/ROI.msg
  - src/interfaces/msg/RunActionSet.msg
  - src/interfaces/srv/GetPose.srv
  - src/interfaces/srv/SetBox.srv
  - src/interfaces/srv/SetCircleROI.srv
  - src/interfaces/srv/SetColorDetectParam.srv
  - src/interfaces/srv/SetColorRGBA.srv
  - src/interfaces/srv/SetFloat64.srv
  - src/interfaces/srv/SetFloat64List.srv
  - src/interfaces/srv/SetInt64.srv
  - src/interfaces/srv/SetLineROI.srv
  - src/interfaces/srv/SetPoint.srv
  - src/interfaces/srv/SetPose.srv
  - src/interfaces/srv/SetPose2D.srv
  - src/interfaces/srv/SetString.srv
  - src/interfaces/srv/SetStringList.srv
  - src/large_models/large_models_msgs/msg/AgentResult.msg
  - src/large_models/large_models_msgs/msg/Transport.msg
  - src/large_models/large_models_msgs/srv/SetBox.srv
  - src/large_models/large_models_msgs/srv/SetContent.srv
  - src/large_models/large_models_msgs/srv/SetInt32.srv
  - src/large_models/large_models_msgs/srv/SetString.srv
  - src/large_models/large_models_msgs/srv/SetTransportObject.srv
  - src/xf_mic_asr_offline_msgs/srv/GetOfflineResult.srv
  - src/xf_mic_asr_offline_msgs/srv/SetString.srv

  </details>

- [Pull request 3 on Hiwonder's code](https://github.com/Hiwonder/ROSpider/pull/3) ([details](../overview/references.md#maker-code-pull-request-3)): (open, not merged)
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080118F2 (command 0x0B, load 0) and address 0x08011904 (command 0x0C, load 1); jump table at address 0x0801175E
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 31
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol)): pages 14, 15 (sister board: 0x0B unload, 0x0C load)
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([details](../overview/references.md#ros2-rmw-fastrtps-source)): topic "namespace_prefix.cpp, rmw_client.cpp and rmw_response.cpp at 6.2.6"
- [rclpy](https://github.com/ros2/rclpy/tree/3.3.13) ([details](../overview/references.md#ros2-rclpy-source)): rclpy/rclpy/executors.py, class SingleThreadedExecutor (an error in a service's program is raised again and ends the node)
- [rosidl](https://github.com/ros2/rosidl/tree/3.1.5) ([details](../overview/references.md#ros2-rosidl-source)): topic "struct.idl.em"
- [rosidl_python](https://github.com/ros2/rosidl_python/tree/0.14.4) ([details](../overview/references.md#ros2-rosidl-python-source)): topic "field setters in the message template"

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
