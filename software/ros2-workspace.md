<!--
title: The maker's ROS 2 workspace
description: "The maker's ROS 2 packages and those from others -- what each does, how to build them, whether their source is public and under which license, and which libraries exist only compiled."
part: software
status: draft
order: 8
group: From power-on to the last program
-->
# The maker's ROS 2 workspace

The maker's ROS 2 workspace holds the programs that make the robot stand, walk, grip and answer the phone app. ROS 2 is the system through which these
programs exchange messages. A workspace is a folder with the source of such programs and what was built from it, sorted into packages. This one lies in the
Docker container, a closed-off second Linux system on the robot's computer. Beside it lie ROS 2 itself and drivers that other people wrote, and the
maker's programs need both. Remember one thing before you change the workspace: the maker also publishes this code, but in another version than the robot
runs. Copied over the robot's, it would replace calibrations and bring programs that cannot start.

This page rests on the files of the examined robot, compared by checksum with the public code. No package was built and no example was run for it.
Read first: [how to get a shell in the container](container.md#getting-a-shell-with-ros-ready), because every command below is typed there.

Read the drawing from the top down: the source of one package is built, a launch file finds the result, and in the end two programs run that move the legs. A thick
border marks the maker's own work.

```mermaid
flowchart TB
  source["Source of the package controller<br/>in the folder src"] -- "colcon build" --> built["Built packages<br/>in the folder install"]
  files["Launch and settings files<br/>in the folder src"] -- "read at every start" --> launch
  built -- "search path" --> launch["Launch file<br/>bringup.launch.py"]
  others["Work of others: ROS 2 and<br/>two workspaces with<br/>lidar, camera and more"] -- "search path" --> launch
  launch -- "starts" --> walk["Walking program<br/>/controller"]
  launch -- "starts" --> servo["Servo program<br/>/controller_manager"]
  closed["kinematics.so<br/>compiled, no source"] -- "calculates for it" ---> walk
  walk -- "leg joint angles" --> servo
  classDef own stroke-width:4px
  class source,built,files,launch,walk,closed,servo own
```

## How a package becomes a running program

Follow the package `controller`, which makes the robot walk. A package is a named folder of programs, settings or message types, and this one lies in
`/home/ubuntu/ros2_ws/src/driver/controller`. The build tool `colcon` goes through the folder `src`, builds every package in it, and puts the results into the folder `install`
beside it. The maker did this before delivery; a start of the robot builds nothing.

A built package is of no use until ROS 2 can find it. Each new shell in the container therefore puts the maker's workspace, and two workspaces with other people's packages, on
ROS 2's search path. At power-on such a shell runs `bringup.launch.py`, a launch file: a list of programs that ROS 2 starts together. It belongs to the package `bringup`, and through
[further launch files](../rebuild/launch-tree.md), among them `controller.launch.py`, it starts the walking program (`/controller`) and the servo program (`/controller_manager`).

The walking program does not work alone. It understands an order to walk because the package `kinematics_msgs` defines the form of such messages. For the joint angles of the legs
it calls the package `kinematics`, whose calculation is the compiled file `kinematics.so`. The maker does not give out the source of that file. The angles then go to the servo
program, which comes from the package `servo_controller`.

This has three consequences:

- **A change counts only when a program starts again.** A program that is running keeps the code that it started with.
- **Not every change needs a build.** Most launch files read settings from `src`, not from the built copy ([when a build is needed](#when-a-build-is-needed)).
- **Not everything can be changed.** The legs, the arm and the depth camera each depend on a [file without source](#compiled-libraries-without-source).

How this is known: measured (the packages, the search path and the running programs, 2026-12-29); the launch files and what the walking program uses, from Hiwonder's code.

## The maker's packages

The path above runs through five packages, but the workspace on the robot holds 23. They fall into three groups: those that run after power-on, those that you start yourself, and those that only
serve the others. All of them, with folder and license, are in the [Reference](#every-package-of-the-makers). What a program of yours can send to them is in the API part, beginning
with [control layers](../api/control-layers.md).

### Packages at work after power-on

These six are at work after every normal start. Standing, walking and gripping depend on them:

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,purpose,page where=group:maker,starts_at_boot:yes sort=package notes=no -->
| Package | Purpose | Described on |
|---|---|---|
| arm_kinematics | Works out arm positions from a place of the gripper and back. | [api/manipulator.md](../api/manipulator.md) |
| bringup | Starts all of the robot's programs, and beeps and writes on the display when the time for that is over. | [software/startup.md](startup.md) |
| controller | Walking, body poses, single legs and stored motions; the start pose; settings of the position filter. | [api/walking.md](../api/walking.md) |
| ros_robot_controller | Talks to the control board: servos, buzzer, light, display, battery, buttons, motion sensor, gamepad. | [api/servo-control.md](../api/servo-control.md) |
| rospider_description | The robot model: shape, joints and masses. | [hardware/mechanical.md](../hardware/mechanical.md) |
| servo_controller | Turns joint and servo commands into orders for the control board, and plays stored motions. | [api/servo-control.md](../api/servo-control.md) |
<!-- END GENERATED -->

Two more packages run in part. `app` holds the programs behind the phone app, and all of them start but the object tracking. `peripherals` holds the launch files of the lidar, the camera, the motion
sensor and the gamepad, which are used, and a keyboard control, which waits for you.

A command to walk passes three of these packages in turn: `controller` works out the steps, `servo_controller` turns them into servo orders, and `ros_robot_controller`, which holds the board driver
(`/ros_robot_controller`), sends them to the control board.

### Packages that you start yourself

The packages below do nothing until you start one of their programs. Most are lessons and demonstrations. `navigation` holds the settings of Nav2, the public ROS 2 software that walks a robot along a path,
and `robot_moveit_config` those of MoveIt 2, which plans the movements of an arm.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,purpose,page where=group:maker,starts_at_boot:no sort=package notes=no -->
| Package | Purpose | Described on |
|---|---|---|
| competition | Programs for a contest course: narrow gap, bridge, steps, picking up and putting down marked objects. | [api/maker-applications.md](../api/maker-applications.md) |
| example | The maker's lessons: gaits, camera, hands and faces, depth camera, object detection, carrying objects. | [api/maker-applications.md](../api/maker-applications.md) |
| large_models | Speech in, language model, and speech out. | [api/maker-applications.md](../api/maker-applications.md) |
| large_models_examples | Tasks by spoken command: walking, line following, tracking, navigation, carrying. | [api/maker-applications.md](../api/maker-applications.md) |
| navigation | Settings, start files and views for Nav2. | [api/maker-applications.md](../api/maker-applications.md) |
| robot_moveit_config | Settings of MoveIt 2 for the arm, for use on another computer. | [api/maker-applications.md](../api/maker-applications.md) |
| slam | Settings, start files, views and stored maps for making maps. | [api/maker-applications.md](../api/maker-applications.md) |
| xf_mic_asr_offline | The six-microphone array and the WonderEcho Pro: wake word, direction, and fixed spoken commands. | [hardware/sound.md](../hardware/sound.md) |
<!-- END GENERATED -->

Two of these, `competition` and `robot_moveit_config`, exist only in the maker's public code. The examined robot does not have them, although its [list of commands](scripts.md#scripts-to-leave-alone) names the
first one. How to start the others is on [maker applications](../api/maker-applications.md).

### Packages that serve the others

The remaining nine have no program of their own; the programs of the others use them. Seven hold only message and service types, the agreed forms of what programs send each other. The ending `_msgs` marks
six of these, and the rest of the name says which package they belong to. There are two exceptions: `kinematics_msgs` serves `controller`, and the seventh, `interfaces`, serves the phone app's programs and the
examples. All are described on [message types](../api/ros2-message-types.md). The last two, `kinematics` and `sdk`, are [Python libraries](../api/python-libraries.md) that you can import too.

Beside the packages, the workspace folder holds a few helper scripts, among them `.set_default_device.sh`, `.expand_rootfs.sh` and `.update.sh`. Do not run the last two, because they can
damage the running system (inferred); [scripts to leave alone](scripts.md#scripts-to-leave-alone) tells how.

How this is known: measured on 2026-12-29 (`evidence/2026-12-29-computer-and-container/workspace-packages.txt` and the list of running programs); the two packages that the robot lacks, from Hiwonder's code.

## Ask the robot which packages it has

All these packages were found on one robot, and yours may hold another version, so ask it before you change anything. These commands only read, and they were run on the examined robot:

| Question | Command, in the container |
|---|---|
| Which packages can ROS find? | `ros2 pkg list` |
| Which packages are in the maker's workspace? | `cd ~/ros2_ws && colcon list --base-paths src` |
| Which programs does each package have? | `ros2 pkg executables` |

The first list is long, because it also names the packages of ROS 2 itself. The second should show the 23 of this page. To see which copy of a package is in use,
`ros2 pkg prefix <package>` prints its folder (not tried on the robot).

The quickest comparison is the version of the whole workspace, which every new shell in the container prints. It is `V1.1.0`, dated 2026-02-06, on the examined robot. Compare the date too, because the
same `V1.1.0` appears with other dates in the maker's manual and downloads. The version stands in the settings file `.typerc` as the variable `VERSION`, explained on
[configuration](configuration.md#the-makers-switches).

How this is known: measured (run on 2026-12-29).

## Building the workspace

Once you know what is there, you may want to change it. A build turns changed source into packages that ROS 2 can find.

### When a build is needed

Many changes work without one, for two reasons. The maker's launch files take other launch files and settings straight from the folder `src`, as long as the switch `need_compile` is `False`, as
delivered. And the maker's build command, with its option `--symlink-install`, links to a Python program instead of copying it. So find your change in the first column:

| What you changed | Build? |
|---|---|
| A launch file or a settings file | No, with few exceptions |
| An existing Python program | Probably not (inferred) |
| A new package, a new program name, a changed message definition | Yes (inferred) |

The exceptions are files that are always looked up in the built copy. A change to one of the [files that the robot model includes](../rebuild/robot-description.md#the-package-and-its-files) works only after a
build. [Two settings files](../rebuild/settings-and-calibration.md#which-folder-is-read) do not need one, as long as the workspace is built with links. In every case, start the program again afterwards.

### The build command

If your change does need a build, keep a copy of the file as it was, because that copy is your way back. Then type this in the container, as the user `ubuntu`. It is the maker's own command, and it builds all packages (not tried on the robot):

```sh
cd ~/ros2_ws
colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
```

For one package, add `--packages-select <package>`. The build has worked if it ends without an error. How long it takes on the robot, and what its last lines look like, was not recorded. Do not delete the folder
`build` afterwards to save space, because the installed Python packages [point into it](../rebuild/ros-setup.md#the-environment-that-results).

One thing can go wrong unseen. The set-up file that a build writes also names the workspaces that were loaded in the shell at that time, and an ordinary shell has loaded them all. Such a build can therefore change the order in which
workspaces are searched. How to load only ROS 2 itself before a build is on [third-party software](../rebuild/third-party-software.md#building).

A running program does not change, so [start the robot's programs again](operations.md#start-the-robots-programs-again) after a build. That moves the joints: read the
[hazards](../overview/hazards.md) before you start a program that you built. To undo, bring back the source you had and build again.

How workspaces and builds work in general is in the [ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation).

### What keeps your changes

Once built, your change outlives a restart of the robot, which alters nothing in the workspace. But the workspace is not in a folder shared with the computer, so your changes are lost if the container is removed and
made again ([what survives](container.md#what-survives)). Keep a second copy of your work in one of the
[shared folders](container.md#folders-shared-with-the-computer), which outlive the container.

How this is known: Hiwonder's code, for the command (the maker's list of commands, `/home/ubuntu/ros2_ws/command` on the robot) and for the switch (`src/bringup/launch/bringup.launch.py` in
[Hiwonder's code](../overview/references.md#maker-code)); the rest is inferred and was not tried.

## The robot's copy is not the public copy

The source that you change and build can come from two places, the robot or the maker's public code, and the two do not agree. The public one is called [Hiwonder's code](../overview/references.md#maker-code) in this
spec. It is the later of the two, of June 2026, and has more functions, but some of them need software that the container lacks. The robot's copy was last changed by the maker in March 2026 and is fitted to the
Jetson Nano, the robot's computer. So the later one is not simply the better one for this robot.

**Do not copy the public `src` folder over the robot's**, because you would lose calibrations and get programs that cannot start. And read the file on the robot before you rely on a detail. This is how far the two are apart:

| Compared on 2026-12-29 | Files |
|---|---|
| The same in both | more than 600 |
| Different | more than 100, about a third of them only in line ends or comments |
| Only on the robot | some, most of them in the voice package `xf_mic_asr_offline` |
| Only in the public copy | the packages `competition` and `robot_moveit_config`, and single files of others |
| Same name and size, content not compared | 9 large files |

One part you can trust: the folders `driver` (walking, servos, control board) and `interfaces` are the same in both. So the public code is a safe guide to
everything that moves the robot at a low level.

Elsewhere you would notice the difference. The largest has a plain cause: programs in the container [cannot use the graphics processor](container.md#no-graphics-processor-as-shipped). For object detection the robot therefore runs OpenVINO, a
program that computes a trained model on the main processor. The public code needs NVIDIA's TensorRT, which the container lacks. Look for the subject that you want to take over:

| Subject | On the robot | In the public copy | If you mix them |
|---|---|---|---|
| Object detection (`example`) | OpenVINO models, on the main processor; the launch files take `model_name` and `model_size` | TensorRT models | The public detector cannot run: there is no TensorRT in the container |
| Language model programs (`large_models` and its two companions) | No offline mode | Offline mode and tool calling; other message definitions | The public programs stop at the start without the variable `ASR_MODE`, which the robot does not set |
| Motion sensor calibration, floor distances, maps, places | Values of the maker's unit | Other values | The calibration in use from power-on would be replaced |
| Depth camera | `aurora930_launch.py`, infrared picture off | `aurora930.launch.py`, infrared picture on | Take `depth_camera.launch.py` and that file together, or neither |
| Hand gestures (`app`) | The V sign is called `two` | It is called `yes` | `hand_trajectory.py` and `hand_gesture.py` must come from the same side |
| Navigation (`navigation`) | Coarser maps, slower rates | Finer maps, faster rates | More work for the processor |
| Start beep (`bringup`) | After 100 seconds | After 50 seconds | Harmless |
| Contest programs (`competition`), arm planning set-up (`robot_moveit_config`) | Missing | Present | New folders; they replace nothing |

The row about calibrations matters most, because a wrong calibration of the motion sensor would act from every power-on. The language model row hides a trap: a program built with the public message definitions cannot
talk to the robot's programs through the message type `SetModel`, although both sides have it, because the public one has two more fields. What differs in each package is in the [Reference](#every-package-of-the-makers).

How this is known: measured, by checksums of the source files on the robot (`evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt`; the larger
files by name and size, `workspace-file-sizes.txt` there), compared with the public copy at the version named in its reference entry. The second table is from Hiwonder's code on both sides; what would happen is
inferred from the files and was not tried.

## Third-party packages built from source

So far this page was about the maker's own packages, but they stand on the work of others. The drivers of the lidar and the camera, for example, come from the makers of these parts. The robot holds 25 such packages that were built
from source instead of being installed ready-made. They are in workspaces of their own under `/home/ubuntu/third_party_ros2`. Only a few matter to you, first of all the four that run after power-on:

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,made_by,purpose,page where=group:third-party,starts_at_boot:yes sort=package notes=no -->
| Package | Made by | Purpose | Described on |
|---|---|---|---|
| deptrum-ros-driver-aurora930 | Deptrum, the maker of the depth camera | Driver of the depth camera. | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| imu_calib | an independent public project; who rewrote it for ROS 2 is not established | Corrects the motion sensor's readings with a stored calibration, and measures such a calibration. | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| ldlidar_stl_ros2 | LDROBOT, the maker of the lidar | Driver of the lidar. | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| web_video_server | Robot Web Tools | Shows picture topics in a web browser and in the phone app. | [api/network-services.md](../api/network-services.md) |
<!-- END GENERATED -->

A fifth, `async_web_server_cpp`, is the library under the video server. Five more serve mapping and navigation, once you start them: `rf2o_laser_odometry` works out the robot's movement from the lidar, and
`teb_local_planner` follows a path, with `teb_msgs`, `costmap_converter` and `costmap_converter_msgs` to help it.

Nothing on the robot needs the other 15, so you can pass over them. Seven for the arm planner MoveIt are left over from the maker's development. Two find AprilTags, printed square marks, in a picture, for which the
maker's examples have a detector of their own. The last six belong to lidars and cameras of other makes (`sllidar_ros2`, `ydlidar_ros2_driver`, `ascamera_listener` and the three packages of the
Orbbec driver). Their presence does not mean that the robot has these parts.

### Which copy ROS 2 takes

When you want to change or replace a driver, it matters where you put the new copy. A shell in the container adds three workspaces to ROS 2 itself, and searches them in this order:

1. `/home/ubuntu/third_party_ros2/aurora_ws` -- the depth camera's driver
2. `/home/ubuntu/third_party_ros2/third_party_ws` -- the other packages from others
3. `/home/ubuntu/ros2_ws` -- the maker's workspace

A package that is in two of them is taken from the first. So a changed copy of a driver in the maker's workspace would have no effect while the old one stands in a workspace above it (inferred).
The Orbbec driver has a fourth workspace, `/home/ubuntu/third_party_ros2/orbbec_ws`, which is not added, so a shell does not find it.

### What the maker changed in them

Before you replace one of these packages by its public copy, you need to know whether the two are the same. Most are unchanged copies of their authors' public code.

One edit by the maker matters. In `rf2o_laser_odometry` one source file turns the sign of the place and of the forward speed, so with the public copy a step ahead would look like a step back
([why](../rebuild/mapping-and-navigation-setup.md#why-the-signs-of-the-lidar-odometry-are-turned); worked out from the code, not tried). The maker also edited one
settings file of `apriltag_ros` and the log settings of the Orbbec camera driver, but the robot uses neither.

Of the packages at work after power-on, the video server `web_video_server` and its library are unchanged. In the lidar's driver `ldlidar_stl_ros2` only the port name in one launch file differs, and the robot does not use
that file. The depth camera's driver shows no sign of a change by the maker. The motion sensor's `imu_calib` has no public copy: it is a rewrite for ROS 2 of [a ROS 1 package](../overview/references.md#dpkoch-imu-calib-source),
by an author who is not known.

The full commits, every edit with a command that repeats it, the build commands, and the other software that was built from source (neovim, YDLidar-SDK, ROS 1) are on [third-party software](../rebuild/third-party-software.md).

How this is known: measured on 2026-12-29, by the search path of a shell in the container and by checksums of the source files. That the first workspace wins is how the ROS 2 search path works.

### Packages installed ready-made

ROS 2 and most of its packages were not built here but installed from the package archive. The ones worth knowing are on
[software stack](software-stack.md#packages-in-the-container-worth-knowing); all of them are in the
[package list of the container](../evidence/2026-12-29-computer-and-container/container-packages.txt).

## Compiled libraries without source

Whichever copy you take, some files in these workspaces can be used but not read or corrected. They are of two kinds: compiled libraries, which are program code without its source, and trained models, which are
networks without the pictures or sounds they learned from. If you want to change what such a library does, you have to write it again. Four of them are the maker's own work, and this is what stops without each:

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,purpose,used_by,stops_working where=kind:compiled-library,made_by:Hiwonder sort=library notes=no -->
| Library | Purpose | Used by | What stops without it |
|---|---|---|---|
| forward_kinematics.so | Works out the gripper's place from the arm's joint angles. | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. |
| inverse_kinematics.so | Works out the arm's joint angles from a place and pitch of the gripper. | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. |
| kinematics.so | Works out leg joint angles from foot positions, and the foot positions of a step. | the walking program /controller and every program with a StepController of its own | Walking, body poses and single legs; so also most examples and the phone app's modes. |
| speech.so | Access to language, picture and speech models of outside companies, listening, speaking, and playing sounds. | the packages large_models and large_models_examples, and the demonstrations in /home/ubuntu/large_models | Every program with speech or a language model. |
<!-- END GENERATED -->

The one that matters most is `kinematics.so`: without it the robot does not walk. For the three calculation files, `kinematics.so`, `forward_kinematics.so` and `inverse_kinematics.so`, the maker's staff wrote that neither the source
nor versions for PCs will come. All compiled libraries that the robot uses are built for its own type of processor, 64-bit ARM. So the maker's walking and arm programs do not run on an ordinary PC (inferred).

Of the libraries from other companies, three have a use. `libdeptrum_stream_aurora900.so.1.1.22` talks to the depth camera, which gives no picture without it. `libmsc.so` and `liboffline_record_lib.so` recognize the fixed spoken
commands of the [six-microphone array](../hardware/sound.md), if your robot has one. For the remaining four no use was found on the robot.

<details>
<summary>Compiled libraries of every maker: purpose, user and what stops without each (11 entries)</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,purpose,made_by,used_by,stops_working where=kind:compiled-library sort=library notes=no -->
| Library | Purpose | Made by | Used by | What stops without it |
|---|---|---|---|---|
| detect_jetson_orin.so and seven others | Finds a spoken wake word in sound: the public hotword detector Snowboy. The file detect_ is the Python side, _detect_ the detector itself. | KITT.AI (Snowboy), built by Hiwonder (inferred) | nothing found (inferred) | Nothing in the maker's programs. (inferred) |
| forward_kinematics.so | Works out the gripper's place from the arm's joint angles. | Hiwonder | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. |
| inverse_kinematics.so | Works out the arm's joint angles from a place and pitch of the gripper. | Hiwonder | the program /arm_kinematics | All services of /arm_kinematics, and with them the examples that aim the arm. |
| kinematics.so | Works out leg joint angles from foot positions, and the foot positions of a step. | Hiwonder | the walking program /controller and every program with a StepController of its own | Walking, body poses and single legs; so also most examples and the phone app's modes. |
| libAngstrongCameraSdk.so and others | Talks to depth cameras of Angstrong. | Angstrong | the package ascamera_listener, which the robot does not use | Nothing on the ROSpider; its camera is of another make. |
| libOrbbecSDK.so.1.10.8 | Talks to depth cameras of Orbbec. | Orbbec | the package orbbec_camera, which the robot does not use | Nothing on the ROSpider; its camera is of another make. |
| libaiui.so | A library for 64-bit PCs that lies unused beside the others. | iFLYTEK (inferred) | nothing on the robot | nothing |
| libdeptrum_stream_aurora900.so.1.1.22 | Talks to the depth camera over USB and works out depth and color pictures. | Deptrum | the depth camera's driver, package deptrum-ros-driver-aurora930 | The depth camera. |
| libmsc.so | Speech recognition of fixed phrases. | iFLYTEK | liboffline_record_lib.so | Spoken commands with the six-microphone array without a language model. |
| liboffline_record_lib.so | Wraps libmsc.so in a few plain C calls: log in, build the grammar, take sound, hand back the recognized phrase. Its own recording functions are not used; voice_control records by itself. | WHEELTEC, from a sample program of iFLYTEK (inferred) | the program voice_control of the package xf_mic_asr_offline | Spoken commands with the six-microphone array without a language model. |
| speech.so | Access to language, picture and speech models of outside companies, listening, speaking, and playing sounds. | Hiwonder | the packages large_models and large_models_examples, and the demonstrations in /home/ubuntu/large_models | Every program with speech or a language model. |
<!-- END GENERATED -->

</details>

The trained models matter less, because each belongs to one function. Six recognize objects for the program `yolo_node`: everyday things, the maker's waste cards, or its traffic signs. One finds the joints of a hand for the phone app's gesture
mode, and one pair follows a marked object in two examples. The others serve speech, or nothing.

<details>
<summary>Trained models: what each one recognizes and what stops without it (15 entries)</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,purpose,made_by,used_by,stops_working where=kind:model-file sort=library notes=no -->
| Library | Purpose | Made by | Used by | What stops without it |
|---|---|---|---|---|
| FastSAM-x.pt | Outlines objects in a picture. | CASIA | nothing on the robot's copy; the public code uses it to outline an object before gripping | nothing |
| best_garbage_11_openvino_model | Recognizes the maker's printed waste cards, 12 classes in this order: BananaPeel, BrokenBones, CigaretteEnd, DisposableChopsticks, Ketchup, Marker, OralLiquidBottle, PlasticBottle, Plate, StorageBattery, Toothbrush, Umbrella. A YOLO11s detector for turned boxes. | Hiwonder | yolo_node of the package example, also for garbage_classification | The example garbage_classification with yolo:=yolo11. |
| best_garbage_26_openvino_model | Recognizes the maker's printed waste cards, 12 classes in this order: BananaPeel, BrokenBones, CigaretteEnd, DisposableChopsticks, Ketchup, Marker, OralLiquidBottle, PlasticBottle, Plate, StorageBattery, Toothbrush, Umbrella. A YOLO26n detector for turned boxes. | Hiwonder | yolo_node of the package example, also for garbage_classification | The example garbage_classification. |
| best_traffic_11_openvino_model | Recognizes the maker's traffic signs and lights, 6 classes in this order: go, right, park, red, green, crosswalk. A YOLO11s detector, straight boxes; the one for 640 pixels is another network, by its size and layers a YOLOv8s (inferred). | Hiwonder | yolo_node of the package example | Object detection with this model. |
| best_traffic_26_openvino_model | Recognizes the maker's traffic signs and lights, 6 classes in this order: go, right, park, red, green, crosswalk. A YOLO26s detector, straight boxes. | Hiwonder | yolo_node of the package example | Object detection with this model. |
| common.jet | Speech model for the fixed spoken commands. | iFLYTEK | libmsc.so | Spoken commands with the six-microphone array without a language model. |
| common.res | The general sound model of the hotword detector Snowboy; a wake word needs a second model file, which is not on the robot. | KITT.AI | detect_jetson_orin.so and its kin (inferred) | Nothing in the maker's programs. (inferred) |
| gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite | Models for hand signs, picture classes, objects and outlines, by their names. | Google | no program of the workspace names them | nothing |
| hand_landmarker.task | Finds the joints of a hand. | Google | hand_trajectory of the phone app's programs and the example hand_detect | The phone app's gesture mode and the example hand_detect. |
| nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine | The same tracker for NVIDIA's TensorRT. | the project SiamTrackers, converted by Hiwonder | nothing that can run on the robot | nothing |
| nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | Follow a marked object from picture to picture. | the project SiamTrackers | the examples kcf and vllm_track | The examples kcf and vllm_track. |
| palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx | Find a palm and the joints of a hand, by their names. | GitHub user PINTO0309, project hand-gesture-recognition-using-onnx | two Python files beside them, which none of the maker's programs imports | nothing |
| vad.jit | Says whether a short piece of sound holds speech: the public detector Silero VAD, as a TorchScript file. | Silero | speech.so (inferred) | The classes of speech.so that detect pauses with PyTorch. (inferred) |
| yolo26n_openvino_model | Recognizes everyday objects, the 80 classes of the picture set COCO. A YOLO26n detector, straight boxes. | Ultralytics | yolo_node of the package example | Object detection with this model. |
| yolov11n_openvino_model | Recognizes everyday objects, the 80 classes of the picture set COCO. A YOLO11n detector, straight boxes. | Ultralytics | yolo_node of the package example | Object detection with this model. |
<!-- END GENERATED -->

</details>

What a program can call in the maker's libraries, with arguments and units, is on [Python libraries](../api/python-libraries.md). What to use or write in place of each file is on
[software without source](../rebuild/software-without-source.md). Which programs use an outside company's online service is in the table of
[voice and AI programs](../api/maker-applications.md#voice-and-ai-programs).

How this is known: measured (the files on the robot, 2026-12-29), except where a cell says inferred. The purpose of the four models `gesture_recognizer.task`, `classifier.tflite`, `detector.tflite` and
`deeplabv3.tflite` is inferred from their names. The statement on source and PC versions is from [the maker's forum](../overview/references.md#maker-forum-topic-542).

## Limits and known problems

Not every program in the workspace works as delivered. The worst fault moves leg servos as if they were an arm, so a standing robot can fall:

<!-- BEGIN GENERATED hazards id=automatic-transport-moves-legs form=short -->
- HAZARD: The robot's copy of the example `automatic_transport` sends arm positions to leg servos as soon as it starts. ([full text](../api/maker-applications.md#examples))
<!-- END GENERATED -->

<!-- BEGIN GENERATED problems page=software/ros2-workspace.md -->
### Some supplied programs cannot start in the container

- **Affects:** `llm_control.py`, `tracker.py`, and `led.py` and `button.py` of the package sdk
- **What you see:** They should fail with an import error.
- **Why:** The first two import `pycuda` or `tensorrt`, the other two `Jetson.GPIO`; none of the three is installed in the container. `llm_control.py` also needs message types that the robot's workspace lacks.
- **What to do:** Use `Jetson.GPIO` on the computer itself, where it is installed. For tracking use the example `vllm_track`, which does not import these modules.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/tracker.py, imports; robot:/home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/function_calling/llm_control.py, imports; [maker-code](../overview/references.md#maker-code) src/driver/sdk/sdk/led.py, imports; [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) tensorrt; pycuda and Jetson.GPIO are not in the list

### The maker's public code differs from the code on the robot

- **Affects:** the ROS 2 workspace
- **What you see:** More than 100 files differ between the public code and the examined robot's workspace, among them object detection, navigation settings and the language model programs. The packages for the servos, walking, arm and control board are the same.
- **What to do:** Do not copy the public code over the robot's: the public object detection needs `tensorrt`, which the container lacks, and calibration files would be overwritten. Look at the robot's own file before you rely on a detail.
- **Known by:** measured
- **Evidence:** [evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt) compared with the public code at commit 0df6245; [maker-code](../overview/references.md#maker-code) src/example/example/yolo_detect/yolo_node.py; [evidence/2026-12-29-computer-and-container/container-python.txt](../evidence/2026-12-29-computer-and-container/container-python.txt) tensorrt
<!-- END GENERATED -->

### Known faults in the robot's copy

In three places the maker's public code is ahead of the robot's. The first two concern your trust in what the robot sees, so read them before you let it walk by itself:

| Fault | What it means | Public copy |
|---|---|---|
| In `navigation/config/nav2_params.yaml` the block `scan` of the local obstacle map stands beside `obstacle_layer`, not inside it ([in full](../api/maker-applications.md#the-local-map-of-the-navigation-may-show-no-obstacles)) | The local map probably sees no obstacles; the global map is written correctly. Do not rely on navigation to avoid something that was not on the map | Written correctly |
| `prevent_falling_node.py` and `cross_bridge_node.py` save their floor and bridge distances in another folder than the one their launch files read ([in full](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save)) | The new distance holds only until the program ends. The next start without `debug:=true` uses the old one, so the robot may misjudge an edge: do not rely on either program near a drop | Corrected |
| `llm_control.py`, started by `llm_agent_progress.launch.py` and through it by `llm_control_progress.launch.py`, asks for message types that the robot's `large_models_msgs` does not have | The program stops at its start | Has the types, but its programs also need `pycuda`, which the container lacks |

How this is known: Hiwonder's code on the robot (`/home/ubuntu/ros2_ws/src`), read and not run; the effects are inferred.

## Reference

The complete lists follow: first the maker's packages, then those of others, then the files without source. Where "Runs after power-on" says "does not apply", the package holds message types or a library, which other
programs use.

### Every package of the maker's

This table tells you which package does a job and where its interface is described. Hiwonder made all of them for its robots.

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,purpose,contents,starts_at_boot,page where=group:maker sort=package notes=no -->
| Package | Purpose | Holds | Runs after power-on | Described on |
|---|---|---|---|---|
| app | The programs behind the phone app: lidar modes, line following, ball kicking, hand signs, balancing, dances, and object tracking. | programs | partly | [api/maker-applications.md](../api/maker-applications.md) |
| arm_kinematics | Works out arm positions from a place of the gripper and back. | programs | yes | [api/manipulator.md](../api/manipulator.md) |
| arm_kinematics_msgs | Message and service types of arm_kinematics. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| bringup | Starts all of the robot's programs, and beeps and writes on the display when the time for that is over. | programs | yes | [software/startup.md](startup.md) |
| competition | Programs for a contest course: narrow gap, bridge, steps, picking up and putting down marked objects. | mixed | no | [api/maker-applications.md](../api/maker-applications.md) |
| controller | Walking, body poses, single legs and stored motions; the start pose; settings of the position filter. | programs | yes | [api/walking.md](../api/walking.md) |
| example | The maker's lessons: gaits, camera, hands and faces, depth camera, object detection, carrying objects. | programs | no | [api/maker-applications.md](../api/maker-applications.md) |
| interfaces | Message and service types shared by the phone app's programs and the examples. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| kinematics | Leg calculation, as a library for controller. | programs | does not apply | [api/python-libraries.md](../api/python-libraries.md) |
| kinematics_msgs | Message and service types for walking, legs and body poses. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| large_models | Speech in, language model, and speech out. | programs | no | [api/maker-applications.md](../api/maker-applications.md) |
| large_models_examples | Tasks by spoken command: walking, line following, tracking, navigation, carrying. | programs | no | [api/maker-applications.md](../api/maker-applications.md) |
| large_models_msgs | Message and service types for the language model programs. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| navigation | Settings, start files and views for Nav2. | settings-only | no | [api/maker-applications.md](../api/maker-applications.md) |
| peripherals | Start files and settings for lidar, camera and motion sensor; gamepad and keyboard control. | mixed | partly | [api/sensor-interfaces.md](../api/sensor-interfaces.md) |
| robot_moveit_config | Settings of MoveIt 2 for the arm, for use on another computer. | settings-only | no | [api/maker-applications.md](../api/maker-applications.md) |
| ros_robot_controller | Talks to the control board: servos, buzzer, light, display, battery, buttons, motion sensor, gamepad. | programs | yes | [api/servo-control.md](../api/servo-control.md) |
| ros_robot_controller_msgs | Message and service types for the control board. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| rospider_description | The robot model: shape, joints and masses. | robot-model | yes | [hardware/mechanical.md](../hardware/mechanical.md) |
| sdk | Small Python tools shared by the maker's programs. | programs | does not apply | [api/python-libraries.md](../api/python-libraries.md) |
| servo_controller | Turns joint and servo commands into orders for the control board, and plays stored motions. | programs | yes | [api/servo-control.md](../api/servo-control.md) |
| servo_controller_msgs | Message types for servo commands and states. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
| slam | Settings, start files, views and stored maps for making maps. | mixed | no | [api/maker-applications.md](../api/maker-applications.md) |
| xf_mic_asr_offline | The six-microphone array and the WonderEcho Pro: wake word, direction, and fixed spoken commands. | mixed | no | [hardware/sound.md](../hardware/sound.md) |
| xf_mic_asr_offline_msgs | Two service types for xf_mic_asr_offline. | interface-types | does not apply | [api/ros2-message-types.md](../api/ros2-message-types.md) |
<!-- END GENERATED -->

<details>
<summary>Folder, build type, license, and what differs from the public code: the maker's 25 packages</summary>

"License as declared" repeats what the package's own manifest says; what that allows is in [NOTICE](../NOTICE.md). Most manifests still hold the unfilled line `TODO: License declaration`.

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,location,build_type,source_public,license_declared,changed_from_public,starts_at_boot where=group:maker sort=package -->
| Package | Location | Build type | Source public | License as declared | Differs from the public copy | Runs after power-on |
|---|---|---|---|---|---|---|
| app | /home/ubuntu/ros2_ws/src/app | ament_python | yes | TODO: License declaration | 10 of its files, 5 of them only in blank lines or comments. The others change what a hand sign is called, when the robot stops, and how object tracking stops | partly |
| arm_kinematics | /home/ubuntu/ros2_ws/src/driver/arm_kinematics | ament_python | partly | TODO: License declaration | no | yes |
| arm_kinematics_msgs | /home/ubuntu/ros2_ws/src/driver/arm_kinematics_msgs | ament_cmake | yes | TODO: License declaration | no | does not apply |
| bringup | /home/ubuntu/ros2_ws/src/bringup | ament_python | yes | TODO: License declaration | one file, the program startup_check; see the note | yes |
| competition | not on the examined robot | ament_python | partly | TODO: License declaration | only in the public code | no |
| controller | /home/ubuntu/ros2_ws/src/driver/controller | ament_python | yes | TODO: License declaration | no | yes |
| example | /home/ubuntu/ros2_ws/src/example | ament_python | partly | TODO: License declaration | 41 of its files, 16 of them only in line ends or blank lines. The robot has its own object detection with OpenVINO models, where the public code needs TensorRT; grips and calibrations differ too | no |
| interfaces | /home/ubuntu/ros2_ws/src/interfaces | ament_cmake | yes | TODO: License declaration | no | does not apply |
| kinematics | /home/ubuntu/ros2_ws/src/driver/kinematics | ament_python | partly | TODO: License declaration | no | does not apply |
| kinematics_msgs | /home/ubuntu/ros2_ws/src/driver/kinematics_msgs | ament_cmake | yes | TODO: License declaration | no | does not apply |
| large_models | /home/ubuntu/ros2_ws/src/large_models/large_models | ament_python | partly | Apache-2.0 | Several of its files. The public code adds an offline mode, tool calling and web search, and needs one more setting, ASR_MODE | no |
| large_models_examples | /home/ubuntu/ros2_ws/src/large_models_examples | ament_python | partly | Apache-2.0 | 27 of its files, 8 of them only in blank lines. The robot tracks objects with OpenCV on the main processor, the public code needs CUDA | no |
| large_models_msgs | /home/ubuntu/ros2_ws/src/large_models/large_models_msgs | ament_cmake | yes | Apache-2.0 | 2 files; the public code has two more types, Tools and SetTools, and two more fields in SetModel | does not apply |
| navigation | /home/ubuntu/ros2_ws/src/navigation | ament_python | yes | TODO: License declaration | 6 files: settings of Nav2, made lighter for the Jetson Nano, and views | no |
| peripherals | /home/ubuntu/ros2_ws/src/peripherals | ament_python | yes | TODO: License declaration | Several of its files, about half of them without effect. Two hold calibrations; the public keyboard control walks faster (0.06 instead of 0.04 m/s); the camera start file has another name and other settings | partly |
| robot_moveit_config | not on the examined robot | ament_cmake | yes | BSD | only in the public code | no |
| ros_robot_controller | /home/ubuntu/ros2_ws/src/driver/ros_robot_controller | ament_python | yes | TODO: License declaration | no | yes |
| ros_robot_controller_msgs | /home/ubuntu/ros2_ws/src/driver/ros_robot_controller_msgs | ament_cmake | yes | TODO: License declaration | no | does not apply |
| rospider_description | /home/ubuntu/ros2_ws/src/simulations/rospider_description | ament_python | yes | TODO: License declaration | one file, only in its line ends | yes |
| sdk | /home/ubuntu/ros2_ws/src/driver/sdk | ament_python | yes | TODO: License declaration | no | does not apply |
| servo_controller | /home/ubuntu/ros2_ws/src/driver/servo_controller | ament_python | yes | TODO: License declaration | no | yes |
| servo_controller_msgs | /home/ubuntu/ros2_ws/src/driver/servo_controller_msgs | ament_cmake | yes | TODO: License declaration | no | does not apply |
| slam | /home/ubuntu/ros2_ws/src/slam | ament_python | yes | TODO: License declaration | 5 files: settings of slam_toolbox and RTAB-Map, a view, and the map stored as map_01 | no |
| xf_mic_asr_offline | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline | ament_cmake | partly | TODO: License declaration | a few files, hardly any with an effect; and the 162 files of the built grammar in config/msc/res/asr/GrmBuilld | no |
| xf_mic_asr_offline_msgs | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline_msgs | ament_cmake | yes | TODO: License declaration | no | does not apply |

- **app:** All but object_tracking run after a normal start.
- **arm_kinematics:** Two of its files are compiled, without source.
- **bringup:** On the robot startup_check waits 100 s before the beep, in the public copy 50 s. On the robot it takes the address for the display only from a network interface named wlan0, in the public copy from any whose name holds wl.
- **competition:** The robot's list of commands names it all the same.
- **example:** Do not copy the public folder over the robot's: its object detection needs software that the container lacks. Its trained models come without the pictures they were trained on. Some commands it registers have no program, among them intelligent_kick and selfbalancing.
- **kinematics:** One of its files is compiled, without source. It has no program of its own.
- **large_models:** It needs the compiled Python package speech, which is on the robot but not in the public code.
- **large_models_examples:** Its programs automatic_transport and vllm_transport_dietitianl are still written for another robot on the robot's copy; see the hazards.
- **large_models_msgs:** A program built with the public types cannot talk to the robot's programs through SetModel.
- **peripherals:** Copying the public folder over the robot's would replace the calibration of the motion sensor, which is in use from power-on.
- **robot_moveit_config:** The maker's download for the simulation holds it too, together with the package robot_gazebo, which is in no other place.
- **rospider_description:** Its model is read at every start by robot_state_publisher.
- **sdk:** It has no program of its own.
- **slam:** The folder maps holds map_01, map_011, map_03 and map_09.
- **xf_mic_asr_offline:** startup_check.py starts it after power-on if a voice module is connected. The speech library in it, of the company iFLYTEK, comes compiled.
<!-- END GENERATED -->

</details>

### Every third-party package

These two tables hold the 25 packages from others, used or not. The first says what each is for and leads to its authors' documents; the second says which version the robot has.

<details>
<summary>Purpose and documents: the 25 third-party packages</summary>

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,made_by,purpose,starts_at_boot,page,references where=group:third-party sort=package notes=no -->
| Package | Made by | Purpose | Runs after power-on | Described on | Documents |
|---|---|---|---|---|---|
| apriltag_msgs | an independent public project, see Documents | Message types of apriltag_ros. | does not apply | does not apply | [apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d) ([entry](../overview/references.md#christianrauch-apriltag-msgs-source)) |
| apriltag_ros | an independent public project, see Documents | Finds printed AprilTags in camera pictures. | no | does not apply | [apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196) ([entry](../overview/references.md#christianrauch-apriltag-ros-source)) |
| ascamera_listener | Angstrong, by its description and its libraries | Driver for depth cameras of another company. | no | does not apply | [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([entry](../overview/references.md#maker-rosorin-source)) |
| async_web_server_cpp | Fraunhofer FKIE | The library under web_video_server. | does not apply | [api/network-services.md](../api/network-services.md) | [async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7) ([entry](../overview/references.md#fkie-async-web-server-cpp-source)) |
| costmap_converter | TU Dortmund | Turns an obstacle map into simple shapes for teb_local_planner. | no | does not apply | [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([entry](../overview/references.md#tu-dortmund-costmap-converter-source)) |
| costmap_converter_msgs | TU Dortmund | Message types of costmap_converter. | does not apply | does not apply | [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([entry](../overview/references.md#tu-dortmund-costmap-converter-source)) |
| deptrum-ros-driver-aurora930 | Deptrum, the maker of the depth camera | Driver of the depth camera. | yes | [api/sensor-interfaces.md](../api/sensor-interfaces.md) | [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) |
| imu_calib | an independent public project; who rewrote it for ROS 2 is not established | Corrects the motion sensor's readings with a stored calibration, and measures such a calibration. | yes | [api/sensor-interfaces.md](../api/sensor-interfaces.md) | [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([entry](../overview/references.md#dpkoch-imu-calib-source)) |
| ldlidar_stl_ros2 | LDROBOT, the maker of the lidar | Driver of the lidar. | yes | [api/sensor-interfaces.md](../api/sensor-interfaces.md) | [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([entry](../overview/references.md#ldrobot-ldlidar-ros2-source)) |
| moveit2_tutorials | MoveIt | Example programs for MoveIt 2 with other robots' arms. | no | does not apply | [MoveIt 2 tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac) ([entry](../overview/references.md#moveit2-tutorials-source)) |
| moveit_task_constructor_capabilities | MoveIt | Lets MoveIt carry out the plans of the MoveIt Task Constructor. | no | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_core | MoveIt | The MoveIt Task Constructor: plans arm movements in several stages. | no | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_demo | MoveIt | Example programs of the MoveIt Task Constructor. | no | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_msgs | MoveIt | Message types of the MoveIt Task Constructor. | does not apply | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| moveit_task_constructor_visualization | MoveIt | Shows the plans of the MoveIt Task Constructor in a view (RViz). | no | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| orbbec_camera | Orbbec | Driver for depth cameras of another company. | no | does not apply | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| orbbec_camera_msgs | Orbbec | Message types of orbbec_camera. | does not apply | does not apply | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| orbbec_description | Orbbec | Models of Orbbec's cameras. | no | does not apply | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) |
| rf2o_laser_odometry | MAPIR group, University of Malaga | Works out the robot's movement from one lidar scan to the next, for mapping and navigation. | no | [api/sensor-interfaces.md](../api/sensor-interfaces.md) | [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([entry](../overview/references.md#mapir-rf2o-laser-odometry-source)) |
| rviz_marker_tools | MoveIt | Drawing helpers of the MoveIt Task Constructor. | no | does not apply | [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([entry](../overview/references.md#moveit-task-constructor-source)) |
| sllidar_ros2 | Slamtec | Driver for lidars of another company. | no | does not apply | [Slamtec lidar driver](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd) ([entry](../overview/references.md#slamtec-sllidar-ros2-source)) |
| teb_local_planner | TU Dortmund | Path follower that navigation uses unless it is told otherwise. | no | [api/maker-applications.md](../api/maker-applications.md) | [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([entry](../overview/references.md#tu-dortmund-teb-local-planner-source)) |
| teb_msgs | TU Dortmund | Message types of teb_local_planner. | does not apply | does not apply | [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([entry](../overview/references.md#tu-dortmund-teb-local-planner-source)) |
| web_video_server | Robot Web Tools | Shows picture topics in a web browser and in the phone app. | yes | [api/network-services.md](../api/network-services.md) | [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([entry](../overview/references.md#robotwebtools-web-video-server-source)) |
| ydlidar_ros2_driver | YDLIDAR | Driver for lidars of another company. | no | does not apply | [YDLIDAR driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6) ([entry](../overview/references.md#ydlidar-ros2-driver-source)); [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) ([entry](../overview/references.md#ydlidar-sdk-source)) |
<!-- END GENERATED -->

</details>

<details>
<summary>Folder, version, edits and license: the 25 third-party packages</summary>

<!-- BEGIN GENERATED table file=data/software/ros-packages.yaml columns=package,location,version,source_url,changed_from_public,license_declared,origin where=group:third-party sort=package -->
| Package | Location | Version | Public source | Differs from the public copy | License as declared | Origin |
|---|---|---|---|---|---|---|
| apriltag_msgs | /home/ubuntu/third_party_ros2/third_party_ws/src/apriltag_msgs | 2.0.1; its files are those of commit 84bd66c of 2022-12-28 | https://github.com/christianrauch/apriltag_msgs | no | MIT | off the shelf |
| apriltag_ros | /home/ubuntu/third_party_ros2/third_party_ws/src/apriltag_ros | 3.1.2; its files are those of the release 3.1.2 but for one | https://github.com/christianrauch/apriltag_ros | only a settings file, cfg/tags_36h11.yaml: the tag size 0.025 m instead of 0.173 m; the lists ids, frames and sizes stand directly under ros__parameters instead of under a key tag, so the program does not find them; indents of two instead of four | MIT | off the shelf |
| ascamera_listener | /home/ubuntu/third_party_ros2/third_party_ws/src/ascamera_listener | 1.0.0 | a near copy is in the maker's repository ROSOrin, see Documents | unknown (ask Hiwonder) | GPLv2 | unknown |
| async_web_server_cpp | /home/ubuntu/third_party_ros2/third_party_ws/src/async_web_server_cpp | 2.0.0; its files are those of commit a12cd9c of 2021-09-10 | https://github.com/fkie/async_web_server_cpp | no | BSD | off the shelf |
| costmap_converter | /home/ubuntu/third_party_ros2/third_party_ws/src/costmap_converter/costmap_converter | 0.1.2; its files are those of commit 9565858 of 2020-06-22 | https://github.com/rst-tu-dortmund/costmap_converter | no | BSD | off the shelf |
| costmap_converter_msgs | /home/ubuntu/third_party_ros2/third_party_ws/src/costmap_converter/costmap_converter_msgs | 0.1.2; its files are those of commit 9565858 of 2020-06-22 | https://github.com/rst-tu-dortmund/costmap_converter | no | BSD | off the shelf |
| deptrum-ros-driver-aurora930 | /home/ubuntu/third_party_ros2/aurora_ws/src/deptrum-ros-driver-aurora930-0.2.11 | 0.0.0 in its manifest; 0.2.11 by its folder, with the camera library 1.1.22 | an archive of version 0.2.1001 is in a public folder of Hiwonder, see Documents | against the public version 0.2.1001: version numbers, the package name, release notes, compiled samples and the camera library; every source file is equal | TODO: License declaration | unknown |
| imu_calib | /home/ubuntu/third_party_ros2/third_party_ws/src/imu_calib | 0.0.0 | https://github.com/dpkoch/imu_calib is the ROS 1 original | every file: it is the original rewritten for ROS 2; who did it is not established | TODO: License declaration | unknown |
| ldlidar_stl_ros2 | /home/ubuntu/third_party_ros2/third_party_ws/src/ldlidar_stl_ros2 | 3.0.0; its files are those of commit bf668a8 of 2023-05-08 | https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2 | only the serial port in its start file launch/ld19.launch.py, /dev/ttyTHS0 instead of /dev/ttyUSB0, and a line end at the end of that file; the robot does not use the file | MIT | off the shelf |
| moveit2_tutorials | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit2_tutorials | 0.1.0; its files are those of commit 20be397 of 2024-02-21 | https://github.com/moveit/moveit2_tutorials | no | BSD | off the shelf |
| moveit_task_constructor_capabilities | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/capabilities | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | no | BSD | off the shelf |
| moveit_task_constructor_core | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/core | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | one file, src/stages/connect.cpp, differs from that commit; it is the one of the project's commit 7393752 of 2024-03-09 | BSD | off the shelf |
| moveit_task_constructor_demo | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/demo | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | one file, config/mtc.rviz, differs from that commit; it is the one of the project's commit ab4bb40 of 2023-10-11 | BSD | off the shelf |
| moveit_task_constructor_msgs | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/msgs | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | no | BSD | off the shelf |
| moveit_task_constructor_visualization | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/visualization | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | no | BSD | off the shelf |
| orbbec_camera | /home/ubuntu/third_party_ros2/orbbec_ws/src/OrbbecSDK_ROS2/orbbec_camera | 1.5.7; its files are those of commit 4fdd46c of 2024-06-13 but for one | https://github.com/orbbec/OrbbecSDK_ROS2 | only a settings file, config/OrbbecSDKConfig_v1.0.xml: the levels LogLevel, FileLogLevel and ConsoleLogLevel are 5 (off) instead of 0, 0 and 1 | TODO: License declaration | off the shelf |
| orbbec_camera_msgs | /home/ubuntu/third_party_ros2/orbbec_ws/src/OrbbecSDK_ROS2/orbbec_camera_msgs | 1.2.2; its files are those of commit 4fdd46c of 2024-06-13 | https://github.com/orbbec/OrbbecSDK_ROS2 | no | all copyrights reserved | off the shelf |
| orbbec_description | /home/ubuntu/third_party_ros2/orbbec_ws/src/OrbbecSDK_ROS2/orbbec_description | 0.0.0; its files are those of commit 4fdd46c of 2024-06-13 | https://github.com/orbbec/OrbbecSDK_ROS2 | no | TODO: License declaration | off the shelf |
| rf2o_laser_odometry | /home/ubuntu/third_party_ros2/third_party_ws/src/rf2o_laser_odometry | 0.1.0; its files are those of commit b38c68e of 2023-04-28 but for one | https://github.com/MAPIRlab/rf2o_laser_odometry | one file, src/CLaserOdometry2DNode.cpp: the place (x and y) and the forward speed that it publishes have the opposite sign, and so has the place in the transform that it sends on /tf; the turning is unchanged | GPL v3 | off the shelf, modified |
| rviz_marker_tools | /home/ubuntu/third_party_ros2/third_party_ws/src/moveit_task_constructor/rviz_marker_tools | 0.1.3; nearly all files of the folder are those of commit 0857351 of 2024-04-14 | https://github.com/moveit/moveit_task_constructor | no | BSD | off the shelf |
| sllidar_ros2 | /home/ubuntu/third_party_ros2/third_party_ws/src/sllidar_ros2 | 1.0.1; its files are those of commit 32cf775 of 2023-10-31 | https://github.com/Slamtec/sllidar_ros2 | no | BSD | off the shelf |
| teb_local_planner | /home/ubuntu/third_party_ros2/third_party_ws/src/teb_local_planner/teb_local_planner | 0.9.1; its files are those of commit 630a22e of 2022-09-12 | https://github.com/rst-tu-dortmund/teb_local_planner | no | BSD | off the shelf |
| teb_msgs | /home/ubuntu/third_party_ros2/third_party_ws/src/teb_local_planner/teb_msgs | 0.0.1; its files are those of commit 630a22e of 2022-09-12 | https://github.com/rst-tu-dortmund/teb_local_planner | no | Apache License 2.0 | off the shelf |
| web_video_server | /home/ubuntu/third_party_ros2/third_party_ws/src/web_video_server | 1.0.0; its files are those of commit c23b907 of 2022-09-22 | https://github.com/RobotWebTools/web_video_server | no | BSD | off the shelf |
| ydlidar_ros2_driver | /home/ubuntu/third_party_ros2/third_party_ws/src/ydlidar_ros2_driver | 1.0.1; its files are those of commit 91e86db of 2024-01-15 | https://github.com/YDLIDAR/ydlidar_ros2_driver | no | MIT | off the shelf |

- **apriltag_ros:** The maker's own examples do not use it; they have a detector of their own.
- **ascamera_listener:** Not needed by the robot as delivered: the ROSpider's camera is of another make. It contains compiled libraries. 51 of its 67 files are in the public copy in the maker's repository ROSOrin, compared by checksum; the 16 others are its build and package files, node and publisher source, launch files and the camera library for both processor types.
- **async_web_server_cpp:** It has no program of its own.
- **deptrum-ros-driver-aurora930:** It contains the camera library, which comes compiled. Compared by checksum on 2026-12-29: 117 of its 126 files equal those of version 0.2.1001. The nine others: CMakeLists.txt (revision 11 instead of 1001, library 1.1.22 instead of 1.1.19), package.xml (the name), the generated version_ros_aurora930.h, two release notes and four compiled samples.
- **imu_calib:** Its program apply_calib runs after power-on; do_calib makes a new calibration and is started by hand.
- **ldlidar_stl_ros2:** The other 29 files are the same as the public ones. The robot starts the driver with the maker's own file of the same name in the package peripherals.
- **moveit2_tutorials:** Not needed by the robot as delivered: left over from the maker's development. Its source folder also holds the small package mtc_pick_and_place_tutorial, which is not built.
- **moveit_task_constructor_capabilities, moveit_task_constructor_core, moveit_task_constructor_demo, moveit_task_constructor_msgs, moveit_task_constructor_visualization, rviz_marker_tools:** Not needed by the robot as delivered: left over from the maker's development.
- **orbbec_camera:** Not needed by the robot as delivered: the ROSpider's camera is of another make, and a shell does not find it, because its workspace is not on the search path. It contains the camera library compiled.
- **rf2o_laser_odometry:** The sideways speed and the turning are not changed. The maker does not say why the signs were turned. The likely reason is the scan: this program takes the first reading of a scan to lie straight behind, but the robot's lidar driver puts it straight ahead; rebuild/mapping-and-navigation-setup.md works it out. The lidar itself faces forward: in recorded walks the scan moved as it does with angle 0 ahead.
- **sllidar_ros2:** Not needed by the robot as delivered: the ROSpider's lidar is of another make.
- **ydlidar_ros2_driver:** Not needed by the robot as delivered: the ROSpider's lidar is of another make. The library it needs, YDLidar-SDK, lies in /home/ubuntu/third_party_ros2/YDLidar-SDK, commit b73fe49, unchanged.
<!-- END GENERATED -->

</details>

How this is known: measured, all 25, by their manifests and the checksums of their files.

### Every file without source

The purpose of each file stands [further up](#compiled-libraries-without-source). Here is where it lies, under which terms, and whether you can get the same file elsewhere.

<details>
<summary>Folder, processor, terms and documents: 26 libraries and models</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,location,built_for,license_declared,origin,references,known_by sort=library notes=no -->
| Library | Location | Built for | License as declared | Origin | Documents | Known by |
|---|---|---|---|---|---|---|
| FastSAM-x.pt | /home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/resources/models | PyTorch | none found | unknown | [FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM) ([entry](../overview/references.md#casia-fastsam-source)) | measured |
| best_garbage_11_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/v11, one folder for each picture size | OpenVINO, on the main processor; for pictures of 320 and 640 pixels | AGPL-3.0, in the file metadata.yaml of each model | custom (Hiwonder) | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
| best_garbage_26_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/26, one folder for each picture size | OpenVINO, on the main processor; for pictures of 320 and 640 pixels | AGPL-3.0, in the file metadata.yaml of each model | custom (Hiwonder) | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
| best_traffic_11_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/v11, one folder for each picture size | OpenVINO, on the main processor; for pictures of 320 and 640 pixels | AGPL-3.0, in the file metadata.yaml of each model | custom (Hiwonder) | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
| best_traffic_26_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/26, one folder for each picture size | OpenVINO, on the main processor; for pictures of 320 and 640 pixels | AGPL-3.0, in the file metadata.yaml of each model | custom (Hiwonder) | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
| common.jet | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/config/msc/res/asr | the library libmsc.so | none found | off the shelf | [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([entry](../overview/references.md#iflytek-msc-api-documentation)); [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([entry](../overview/references.md#maker-manual-chapter-9)) | measured |
| common.res | /home/ubuntu/large_models/speech_pkg/speech/resources | Snowboy | none found with it; the public file is under the Apache License 2.0 | off the shelf | [Snowboy](https://github.com/Kitt-AI/snowboy) ([entry](../overview/references.md#kitt-ai-snowboy-source)) | measured |
| detect_jetson_orin.so and seven others | /home/ubuntu/large_models/speech_pkg/speech/resources | 64-bit ARM (aarch64); one pair, detect_ and _detect_, for each of four computers: Jetson Nano, Jetson Orin, Raspberry Pi 5, and Raspberry Pi 5 with Docker on Ubuntu 20.04 | none found with it; Snowboy itself is under the Apache License 2.0 | unknown | [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([entry](../overview/references.md#maker-mentorpi-source)); [Snowboy](https://github.com/Kitt-AI/snowboy) ([entry](../overview/references.md#kitt-ai-snowboy-source)) | measured |
| forward_kinematics.so | /home/ubuntu/ros2_ws/src/driver/arm_kinematics/arm_kinematics | 64-bit ARM (aarch64); Python 3.10 | none of its own; the maker's public repository as a whole is under the MIT license | custom (Hiwonder) | [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([entry](../overview/references.md#maker-code)); [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([entry](../overview/references.md#maker-forum-topic-542)) | measured |
| gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite | /home/ubuntu/ros2_ws/src/example/example/mediapipe_example/include/model | MediaPipe or TensorFlow Lite | none found | unknown | [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([entry](../overview/references.md#google-mediapipe-source)) | inferred |
| hand_landmarker.task | /home/ubuntu/ros2_ws/src/example/example/mediapipe_example/include/model | MediaPipe, on the main processor | none found | unknown | [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([entry](../overview/references.md#google-mediapipe-source)); [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) ([entry](../overview/references.md#google-hand-landmarker-model)) | measured |
| inverse_kinematics.so | /home/ubuntu/ros2_ws/src/driver/arm_kinematics/arm_kinematics | 64-bit ARM (aarch64); Python 3.10 | none of its own; the maker's public repository as a whole is under the MIT license | custom (Hiwonder) | [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([entry](../overview/references.md#maker-code)); [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([entry](../overview/references.md#maker-forum-topic-542)) | measured |
| kinematics.so | /home/ubuntu/ros2_ws/src/driver/kinematics/kinematics | 64-bit ARM (aarch64); Python 3; the container has 3.10 | none of its own; the maker's public repository as a whole is under the MIT license | custom (Hiwonder) | [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([entry](../overview/references.md#maker-code)); [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([entry](../overview/references.md#maker-forum-topic-542)) | measured |
| libAngstrongCameraSdk.so and others | /home/ubuntu/third_party_ros2/third_party_ws/src/ascamera_listener/libs/lib/aarch64-linux-gnu | 64-bit ARM (aarch64); others beside it for 64-bit PCs | none found | off the shelf | [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([entry](../overview/references.md#maker-rosorin-source)) | measured |
| libOrbbecSDK.so.1.10.8 | /home/ubuntu/third_party_ros2/orbbec_ws/src/OrbbecSDK_ROS2/orbbec_camera/SDK/lib/arm64 | 64-bit ARM (aarch64); others beside it for 32-bit ARM and 64-bit PCs | none found | off the shelf | [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([entry](../overview/references.md#orbbec-sdk-ros2-source)) | measured |
| libaiui.so | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/lib/x64 | 64-bit PCs (x86-64) | none found | off the shelf | [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)) | measured |
| libdeptrum_stream_aurora900.so.1.1.22 | /home/ubuntu/third_party_ros2/aurora_ws/src/deptrum-ros-driver-aurora930-0.2.11/ext/deptrum-stream-aurora900-linux-aarch64-v1.1.22-18.04/lib | 64-bit ARM (aarch64); by its folder name built on Ubuntu 18.04 | none found | off the shelf | [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-ros2-driver-source)); [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) ([entry](../overview/references.md#deptrum-aurora-930-driver-x86-64)); [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([entry](../overview/references.md#deptrum-aurora-900-sdk-guide)) | measured |
| libmsc.so | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/lib/arm64 | 64-bit ARM (aarch64); a second file for 64-bit PCs (x86-64) lies in lib/x64 and is not used | none found | off the shelf | [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([entry](../overview/references.md#iflytek-msc-api-documentation)); [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)) | measured |
| liboffline_record_lib.so | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/lib/arm64 | 64-bit ARM (aarch64); a second file for 64-bit PCs (x86-64) lies in lib/x64 and is not used | none found | unknown | [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([entry](../overview/references.md#maker-ring-microphone-package)) | measured |
| nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine | /home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/resources/models | TensorRT, which the container lacks | none found | unknown | [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([entry](../overview/references.md#siamtrackers-nanotrack-source)); [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([entry](../overview/references.md#maker-forum-topic-542)) | measured |
| nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | /home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples/resources/models | OpenCV, on the main processor | none found | off the shelf | [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([entry](../overview/references.md#siamtrackers-nanotrack-source)) | measured |
| palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx | /home/ubuntu/ros2_ws/src/app/app/model | ONNX Runtime | none beside the files; the project they come from is under Apache-2.0 | off the shelf | [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([entry](../overview/references.md#pinto0309-hand-gesture-source)) | measured |
| speech.so | /home/ubuntu/large_models/speech_pkg/speech, installed as the Python package speech 1.1 | 64-bit ARM (aarch64); the file in use has the size of the one for Jetson Orin; other files beside it for Jetson Nano, Raspberry Pi 5, and Raspberry Pi 5 with Docker | none found | custom (Hiwonder) | [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([entry](../overview/references.md#maker-mentorpi-source)); [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([entry](../overview/references.md#maker-microros-source)) | measured |
| vad.jit | /home/ubuntu/large_models/speech_pkg/speech/resources | PyTorch, on the main processor | none found with it; the public file is under the MIT License | off the shelf | [Silero VAD](https://github.com/snakers4/silero-vad/tree/v5.1.2) ([entry](../overview/references.md#silero-vad-source)); [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([entry](../overview/references.md#maker-microros-source)) | inferred |
| yolo26n_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/26, one folder for each picture size | OpenVINO, on the main processor; for pictures of 320 and 640 pixels | AGPL-3.0, in the file metadata.yaml of each model | off the shelf | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
| yolov11n_openvino_model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/models/v11, one folder for each picture size | OpenVINO, on the main processor; for pictures of 640 pixels only | AGPL-3.0, in the file metadata.yaml of each model | off the shelf | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | measured |
<!-- END GENERATED -->

</details>

<details>
<summary>Public copies, and what the publishers say about the source: 26 libraries and models</summary>

<!-- BEGIN GENERATED table file=data/software/closed-libraries.yaml columns=library,public_copy,source_statement,known_by sort=library -->
| Library | Public copy | What its publisher says about the source | Known by |
|---|---|---|---|
| FastSAM-x.pt | in Hiwonder's public code, with the same size | does not apply | measured |
| best_garbage_11_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |
| best_garbage_26_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |
| best_traffic_11_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |
| best_traffic_26_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |
| common.jet | in Hiwonder's public code, with the same size | does not apply | measured |
| common.res | the same file is resources/common.res of the project Snowboy on GitHub | does not apply | measured |
| detect_jetson_orin.so and seven others | files of the same names and sizes are in Hiwonder's code of another robot, the MentorPi | none found | measured |
| forward_kinematics.so | the same file is in Hiwonder's code on GitHub, folder src/driver/arm_kinematics/arm_kinematics | On 2026-12-02 the maker's staff wrote in its forum that the source will not be released and that no versions for x86-64 will be made (see Documents). | measured |
| gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite | in Hiwonder's public code, with the same sizes | does not apply | inferred |
| hand_landmarker.task | in Hiwonder's public code, with the same size | does not apply | measured |
| inverse_kinematics.so | the same file is in Hiwonder's code on GitHub, folder src/driver/arm_kinematics/arm_kinematics | On 2026-12-02 the maker's staff wrote in its forum that the source will not be released and that no versions for x86-64 will be made (see Documents). | measured |
| kinematics.so | the same file is in Hiwonder's code on GitHub, folder src/driver/kinematics/kinematics | On 2026-12-02 the maker's staff wrote in its forum that the source will not be released and that no versions for x86-64 will be made (see Documents). | measured |
| libAngstrongCameraSdk.so and others | none found | none found | measured |
| libOrbbecSDK.so.1.10.8 | in Orbbec's public repository | none found | measured |
| libaiui.so | the same file is in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib/x64 | none found | measured |
| libdeptrum_stream_aurora900.so.1.1.22 | this version: none found from its publisher; version 1.1.19 is in a public folder of Hiwonder, for 64-bit ARM and for 64-bit PCs, see Documents | none found | measured |
| libmsc.so | the same files are in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib, and in its download for the array | none found | measured |
| liboffline_record_lib.so | the same files are in Hiwonder's code on GitHub, folder src/xf_mic_asr_offline/lib | none found | measured |
| nanotrack_backbone_exam.engine, nanotrack_backbone_temp.engine and nanotrack_head.engine | files of the same names but other sizes are in Hiwonder's public code | In the forum the maker's staff wrote that there are no other forms of its .engine files than those in the system (see Documents). | measured |
| nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx | the same files are in the project SiamTrackers on GitHub, folder NanoTrack/models/nanotrackv2 | does not apply | measured |
| palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx | in Hiwonder's public code, and in the public project they come from, folder model | none found | measured |
| speech.so | this build: none found; an older one of 3043936 bytes is in Hiwonder's code of the MentorPi, a later one of 6020184 bytes in that of the MicroROS, there also with a readable version in plain Python | none found | measured |
| vad.jit | src/silero_vad/data/silero_vad.jit of the project silero-vad at its tag v5.1.2 equals the copies in Hiwonder's public code | does not apply | inferred |
| yolo26n_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |
| yolov11n_openvino_model | not in Hiwonder's public code, which holds models for TensorRT instead | none found | measured |

- **FastSAM-x.pt:** By its name the public model; not compared.
- **best_garbage_11_openvino_model:** A YOLO11 model that the maker trained. A .pt file of the same name is in /home/ubuntu/third_party_ros2/yolo.
- **best_garbage_26_openvino_model:** A YOLO26 model that the maker trained. A .pt file of the same name is in /home/ubuntu/third_party_ros2/yolo.
- **best_traffic_11_openvino_model:** A YOLO11 model that the maker trained. No supplied example uses it unless you name it.
- **best_traffic_26_openvino_model:** A YOLO26 model that the maker trained. No supplied example uses it unless you name it.
- **common.jet:** By the manual you replace it with the file that belongs to your own application number.
- **common.res:** Compared with the public file by its checksum on 2026-12-29: equal.
- **forward_kinematics.so:** An older copy of the same name for Python 3.10 lies unused in /home/ubuntu/kinematics.
- **gesture_recognizer.task, classifier.tflite, detector.tflite, deeplabv3.tflite:** Reasoning: Purpose and maker follow from the file names; a search of the workspace's Python files found no use.
- **hand_landmarker.task:** The copy in Hiwonder's public code is byte for byte the file that Google publishes for MediaPipe (hand_landmarker, float16, version 1; compared on 2026-12-29). The robot's file has the same size; its checksum was not read.
- **kinematics.so:** It describes itself as version 0.2.1 of the kinematics for a JetSpider hexapod robot, written in Rust with PyO3.
- **libdeptrum_stream_aurora900.so.1.1.22:** Header files, sample programs and a guide come with it. The public version 1.1.19 for 64-bit PCs has 21599424 bytes and the SHA-256 1b2b90b5ca5a25444be9f2f026af80539d87148a9654c612dd9e633915b0bdda, the one for 64-bit ARM 15969224 bytes and fbeb115e1a34a5332f73de331d263941760dea26db8bf7690b8f2c6178447d01. A file in the public code of another robot, put there by someone other than the publisher, has the size and SHA-256 of the robot's 1.1.22 (compared on 2027-01-01). Nobody has given a license for that copy, so it is named only for the comparison; take the file from your own robot.
- **libmsc.so:** It works only with an application number and a speech model of your own from iFLYTEK, by the maker's manual.
- **nanotrack_backbone_sim.onnx and nanotrack_head_sim.onnx:** Compared with the public files by their checksums on 2026-12-29: equal.
- **palm_detection_full_inf_post_192x192.onnx and hand_landmark_sparse_Nx3x224x224.onnx:** Compared with the public files on 2026-12-29: the palm model has the same checksum, the hand model the same size. That no program uses them comes from a search of the workspace's Python files.
- **speech.so:** The file for Jetson Orin fits the Python 3.10 of the container. The library is not in the public code of the ROSpider, whose programs need it all the same.
- **vad.jit:** Reasoning: The robot's file is known by its name in the package's list of files only; the file of that name in the maker's public copies was compared with Silero's by checksum and is equal.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### Off the shelf or custom

Taken as a whole, the software of this page comes from three sources, and only ROS 2 itself is entirely public:

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,made_by,model,origin,public_design,known_by where=page:software/ros2-workspace.md -->
| Name | Made by | Model | Origin | Source or design public | Known by |
|---|---|---|---|---|---|
| ROS 2 Humble | Open Robotics | Humble | off the shelf | yes | measured |
| The maker's ROS 2 workspace | Hiwonder | V1.1.0, dated 2026-02-06 in the maker's settings file (measured) | custom (Hiwonder) | partly | Hiwonder's code |
| Workspaces with other people's ROS packages | several projects and part makers | does not apply | off the shelf, modified | partly | measured |

- **The maker's ROS 2 workspace:** Published on GitHub with an MIT license at the root; three of its packages state Apache-2.0. It also holds files without source (compiled motion and voice libraries, some from a third party, and trained models); whether the root license covers those is not established. The robot's copy differs from the public one in more than 100 files; all files that drive the control board, servos, gaits and arm are equal.
- **Workspaces with other people's ROS packages:** Most are unchanged copies of public code, compared file by file with their projects. The node that corrects the IMU is a rewrite for ROS 2 of a public ROS 1 package.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

**Next:** [the control board's firmware](control-board-firmware.md) carries out the orders that these programs send, and [maker applications](../api/maker-applications.md) shows how to start the ready-made programs.

## Open questions

No build was tried on the robot, so its time and its signs of success are not known, and what needs a build is partly inferred. Two gaps concern use: which examples run
without error, and whether navigation really misses obstacles. Until that is tested, treat both as unproven.

<!-- BEGIN GENERATED unknowns files=data/software/ros-packages.yaml,data/software/closed-libraries.yaml -->
**Ask Hiwonder** (1)

- `data/software/ros-packages.yaml` ascamera-listener, changed from public: no publication by the camera's maker was found to compare it with
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Off the shelf or custom:** enter a row in `data/components.yaml` for the group of third-party packages built from source, and rows for the compiled libraries without source, the motion libraries among them.
- TODO(ask-maker): **The maker's packages:** which license holds for the files that exist only on the robot or differ there; the maker's notice on the system image forbids passing them on.
- TODO(robot-on): **Compiled libraries without source:** list the names that the installed library `speech` offers, in the container. It may open the sound device. It shows whether the public language model programs could work with it.
- TODO(ask-maker): **Compiled libraries without source:** whether source or builds for other processor types will be released, and the maker's exact public statement on it.
- TODO(robot-on): **Building the workspace:** run the build of one unchanged package; enter the time it took and the last lines that show success.
- TODO(robot-on): **Building the workspace:** change a line of text that a Python program prints, start the program again without a build, and see whether the change shows.
- TODO(saved-files): **Building the workspace:** say how to add a package of your own in a workspace of its own, so that the maker's stays unchanged.
- TODO(robot-on): **Ask the robot which packages it has:** test `ros2 pkg prefix <package>`.
- TODO(ask-maker): how the workspace differs in the editions of the robot with another computer.
- TODO(robot-on): which of the example, mapping, navigation and voice packages run without error on the examined robot, tried on a stand by the order of [starting a launch file by hand](../api/ros2-launch-files.md#starting-a-launch-file-by-hand), without the three transport files that must not be started as delivered.
- TODO(robot-on): **The robot's copy is not the public copy:** with navigation started on a saved map and the robot standing still, put a box 0.5 m in front of the lidar and look at `/local_costmap/costmap` in RViz; also run `ros2 param get /local_costmap/local_costmap obstacle_layer.scan.max_obstacle_height`. No box in the map, or the value 0.0, confirms that the local map is blind.
- TODO(robot-on): **The robot's copy is not the public copy:** compare the checksums of the 9 large files that were compared by size only.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>38 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>42 places cited</summary>

  - src/bringup/package.xml
  - src/driver/arm_kinematics/package.xml
  - src/driver/controller/package.xml
  - src/driver/ros_robot_controller/package.xml
  - src/driver/servo_controller/package.xml
  - src/simulations/rospider_description/package.xml
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/example/package.xml
  - src/large_models/large_models/package.xml
  - src/large_models_examples/package.xml
  - src/navigation/package.xml
  - src/slam/package.xml
  - src/xf_mic_asr_offline/package.xml
  - src/competition/package.xml
  - src/simulations/robot_moveit_config/package.xml
  - src/driver/kinematics/kinematics/kinematics.so
  - src/driver/arm_kinematics/arm_kinematics/forward_kinematics.so
  - src/driver/arm_kinematics/arm_kinematics/inverse_kinematics.so
  - src/xf_mic_asr_offline/lib/arm64/libmsc.so
  - src/xf_mic_asr_offline/CMakeLists.txt
  - src/xf_mic_asr_offline/lib/arm64/liboffline_record_lib.so
  - src/xf_mic_asr_offline/src/voice_control.cpp
  - src/xf_mic_asr_offline/lib/x64/libaiui.so
  - src/example/example/mediapipe_example/include/hand_detect.py model_path
  - src/driver/servo_controller/config/servo_controller.yaml, servo IDs of the leg joints
  - src/driver/sdk/sdk/led.py, imports
  - src/example/example/yolo_detect/yolo_node.py
  - src/app/package.xml
  - src/driver/arm_kinematics_msgs/package.xml
  - src/driver/kinematics/package.xml
  - src/driver/kinematics_msgs/package.xml
  - src/driver/ros_robot_controller_msgs/package.xml
  - src/driver/sdk/package.xml
  - src/driver/servo_controller_msgs/package.xml
  - src/interfaces/package.xml
  - src/large_models/large_models_msgs/package.xml
  - src/peripherals/package.xml
  - src/xf_mic_asr_offline_msgs/package.xml
  - src

  </details>

- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9)): section 9.3.2
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package))
- [Hiwonder's six-microphone package](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#xf_mic.zip) ([details](../overview/references.md#maker-ring-microphone-package))
- [MentorPi code](https://github.com/Hiwonder/MentorPi-ROS/tree/MentorPi-M1) ([details](../overview/references.md#maker-mentorpi-source))
  - section "large_models/large_models/speech_pkg"
  - section "large_models/large_models/speech_pkg/speech/resources"
  - section "large_models/large_models/speech_pkg/speech/jetson_orin"
- [ROSOrin code](https://github.com/Hiwonder/ROSOrin/tree/ROS1) ([details](../overview/references.md#maker-rosorin-source))
- [Forum topic 542: closed libraries](https://forum.hiwonder.com/t/rospider-ros2-ultimate-kit-request-for-source-code-x86-64-builds-of-precompiled-modules/542) ([details](../overview/references.md#maker-forum-topic-542))
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [iFLYTEK speech library manual](https://www.xfyun.cn/doc/mscapi/Windows&Linux/wlapi.html) ([details](../overview/references.md#iflytek-msc-api-documentation))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 930 driver for PCs](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-x86_64-0.2.10-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-driver-x86-64))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) ([details](../overview/references.md#ros-rep-2000-standard))
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))
- [MoveIt Task Constructor](https://github.com/moveit/moveit_task_constructor/tree/humble) ([details](../overview/references.md#moveit-task-constructor-source))
- [teb_local_planner](https://github.com/rst-tu-dortmund/teb_local_planner/tree/humble-devel) ([details](../overview/references.md#tu-dortmund-teb-local-planner-source))
- [costmap_converter](https://github.com/rst-tu-dortmund/costmap_converter/tree/humble) ([details](../overview/references.md#tu-dortmund-costmap-converter-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source))
- [async_web_server_cpp](https://github.com/fkie/async_web_server_cpp/tree/a12cd9cec5e1906a6ba8142de73694c860c94ee7) ([details](../overview/references.md#fkie-async-web-server-cpp-source))
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source))
- [apriltag_ros](https://github.com/christianrauch/apriltag_ros/tree/e109dea361900bdb2fd36d7ce49088eecce04196) ([details](../overview/references.md#christianrauch-apriltag-ros-source))
- [apriltag_msgs](https://github.com/christianrauch/apriltag_msgs/tree/84bd66c0120f340365437929d564ef390513387d) ([details](../overview/references.md#christianrauch-apriltag-msgs-source))
- [MoveIt 2 tutorials](https://github.com/moveit/moveit2_tutorials/tree/20be39797b17e460fda48975a0a8ee25f8ad87ac) ([details](../overview/references.md#moveit2-tutorials-source))
- [Slamtec lidar driver](https://github.com/Slamtec/sllidar_ros2/tree/32cf77558433f746f77b34d30fecdb0dc4d0ccfd) ([details](../overview/references.md#slamtec-sllidar-ros2-source))
- [YDLIDAR driver](https://github.com/YDLIDAR/ydlidar_ros2_driver/tree/91e86db0d0197ffa6bd28f817b2b09756beff0a6) ([details](../overview/references.md#ydlidar-ros2-driver-source))
- [YDLIDAR library](https://github.com/YDLIDAR/YDLidar-SDK/tree/b73fe49eafde0b5e8e09c2c747db2d9e5f79c4f8) ([details](../overview/references.md#ydlidar-sdk-source))
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source))
- [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([details](../overview/references.md#ultralytics-documentation))
- [FastSAM](https://github.com/CASIA-LMC-Lab/FastSAM) ([details](../overview/references.md#casia-fastsam-source))
- [Hand gesture recognition with ONNX](https://github.com/PINTO0309/hand-gesture-recognition-using-onnx) ([details](../overview/references.md#pinto0309-hand-gesture-source)): section "model"
- [NanoTrack](https://github.com/HonglinChu/SiamTrackers/tree/master/NanoTrack) ([details](../overview/references.md#siamtrackers-nanotrack-source)): section "NanoTrack/models/nanotrackv2"
- [Orbbec camera driver](https://github.com/orbbec/OrbbecSDK_ROS2/tree/main) ([details](../overview/references.md#orbbec-sdk-ros2-source))
- [Community copy with the camera library 1.1.22](https://github.com/gitwangkai/Haier_robot_ws) ([details](../overview/references.md#gitwangkai-aurora-930-library-copy)): folder samples/bin
- [MicroROS code](https://github.com/Hiwonder/MicroROS/tree/main/large_models/speech_pkg) ([details](../overview/references.md#maker-microros-source))
  - section "large_models/speech_pkg/speech/jetson_orin"
  - section "large_models/speech_pkg/speech/x86"
  - section "large_models/speech_pkg/speech/resources"
- [Snowboy](https://github.com/Kitt-AI/snowboy) ([details](../overview/references.md#kitt-ai-snowboy-source))
  - section "resources/common.res"
  - section "resources"
- [Silero VAD](https://github.com/snakers4/silero-vad/tree/v5.1.2) ([details](../overview/references.md#silero-vad-source)): section "src/silero_vad/data/silero_vad.jit"
- [Hand landmarker model](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) ([details](../overview/references.md#google-hand-landmarker-model))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
