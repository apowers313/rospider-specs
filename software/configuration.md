<!--
title: Configuration
description: "The files, switches and variables that set the robot up -- how to change one and undo it, what each one changes, which copy wins when there are several, and the stable device names."
part: software
status: draft
order: 12
group: Run it and set it up
-->
# Configuration

The robot's settings tell its programs which camera and microphone are fitted, which language to speak, which programs on other computers they can see, and under which
name to find each device. They stand outside the programs, mostly in small text files. Nearly every program depends on them: if the line of one switch is missing, none of the
robot's programs starts. Two neighbors have pages of their own: [ROS 2 parameters](../api/ros2-parameters.md), the values inside single programs, and the
[network](network.md). Remember one thing: a program reads its settings only when it starts. So a change does nothing until you start the robot's programs again, and then
the joints move.

This page rests on the settings files as they were on the examined robot, and on the maker's programs that read them. No setting was changed on the robot, so what a change
does is known from the maker's code and documents, or inferred, but not tried.

Read first: [the container](container.md), because most of these files lie in it.

## How a setting reaches a program

A setting can take several ways into a program, and the drawing shows them. The longest one, from the switches at the top left down to the robot's programs, is the one to understand.
A launch file, near its end, is a list of programs to start together with their settings.

```mermaid
flowchart TD
  T[".typerc<br/>the maker's switches"] -->|read first by| R[".robotrc<br/>search paths, sound"]
  R -->|read by| W[".zshrc of the workspace<br/>comfort settings"]
  W -->|read by| H[".zshrc of the home folder"]
  H -->|read by| S["zsh shell in the container"]
  C["settings of the container itself<br/>DISPLAY, PULSE_SERVER"] -->|variables| S
  S -->|all variables| L["launch file"]
  Y["settings files in the workspace"] -->|chosen by| L
  L -->|starts, hands values to| P["the robot's programs"]
  B["lab_config.yaml<br/>color limits"] -->|read by| P
  U["device rules on the computer"] -->|"names such as /dev/lidar"| P
```

Follow one switch, `DEPTH_CAMERA_TYPE`, from its line to the camera. The line stands in `~/ros2_ws/.typerc`, the maker's file of switches. That file is in
[the container](container.md), the Docker container that holds all of the robot's ROS programs. ROS 2 is the software through which these programs find each other and
exchange messages. In the container `~` is `/home/ubuntu`, and `~/ros2_ws` is the maker's workspace, a folder of ROS packages.

The start script does not name the file of switches. It names only the first of four files, and each of them reads the next:

1. The start script opens a shell in the container, zsh, and has it read `~/.zshrc`. A zsh that you open by hand reads the same file by itself. Do not use bash there, because only zsh is set up for ROS.
2. `~/.zshrc` reads `~/ros2_ws/.zshrc`, which holds command completion and the shell's other comfort settings.
3. That file reads `~/ros2_ws/.robotrc`, which sets the search paths and the sound system.
4. `.robotrc` reads `~/ros2_ws/.typerc` before it does anything else, and `.typerc` also prints most of its switches. Then `.robotrc` sets up four workspaces in this
   order: ROS 2, the maker's, the one with third-party packages, and the camera driver's.

The switch is now an environment variable of the shell: a named value that every program started from this shell receives. The shell starts the launch files, and
`depth_camera.launch.py` asks for the variable. With `aurora` it starts the driver of this kit's depth camera. With any other word it starts the one for a USB camera.

This has three consequences. A shell opened by hand and the programs started at power-on should have the same settings, because both read the same files (inferred). A running program or an open shell
never notices a change. And because the workspace set up last is searched first, the camera driver's copy wins if two workspaces hold a package of the same name.

How this is known: the files and their order were read on the examined robot on 2026-12-29; what the launch file does is from Hiwonder's code. What each file does step by step, and
the exact form of `.typerc`, is on [ROS 2 set-up](../rebuild/ros-setup.md#the-four-shell-files).

## How to change a setting

Because the switches are read only at a start, changing one takes an edit and a new start. You want this when you fit another camera or voice device, change the voice language, or give the robot another
domain number (only ROS programs with the same number see each other). The robot may be running while you edit. Before step 3, rest its body and arm on a support, because all joints then move to the start pose.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=voice-device-moves-robot form=short -->
- HAZARD: If the maker's voice device is plugged in, every start of the robot also starts a program that walks on spoken words. ([full text](../api/using-display-and-controls.md#spoken-orders))
<!-- END GENERATED -->

These steps were not tried on the examined robot. Work in [a shell in the container](container.md#getting-a-shell-with-ros-ready):

1. Keep a copy, because it is your way back: `cp ~/ros2_ws/.typerc ~/ros2_ws/.typerc.before`
2. Change the value in `~/ros2_ws/.typerc` with an editor. Keep the form of the line, with no space around the `=` and nothing after the value; the rules are on
   [ROS 2 set-up](../rebuild/ros-setup.md#homeubunturos2_wstyperc).
3. Leave the container and [start the robot's programs again](operations.md#start-the-robots-programs-again). This restarts Docker too, so every shell that is open in the container ends.
4. Open a new shell in the container. It prints most of the switches, among them the types of lidar, camera and microphone, the domain number and the version, so you see there whether your change was taken up.
   It does not print `ASR_LANGUAGE` and `need_compile`; for these two, look into the file.

To undo the change, put the copy back in the place of the file, rest the robot again and start the programs again.

Do not copy the maker's [published edition of the file](../overview/references.md#maker-simulation-settings-file) over the robot's, because it is meant for a simulation computer. It has the same `V1.1.0`
but an earlier date, the domain number 12 instead of 14, and Chinese as the voice language. It also spells the robot type in a way that the maker's own settings program does not know.

How this is known: the file and the lines that a shell prints are measured, and the published edition was read.

### With the maker's window

The maker also has a program with a window for the same file. It is the icon "Tool" on the computer's desktop;
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.7.1 calls it the robot version configuration tool. It shows five of the switches: the types of lidar, camera,
robot and microphone, and the voice language. For lidar and robot it offers one choice each, so only the other three can be changed there.

**"Save" writes the file, but do not count on "Apply".** Apply is meant to start the programs again. But the window runs in the container, from which it most likely cannot reach the computer's
services ([known problem](#the-apply-button-of-the-makers-settings-program-probably-does-nothing)). So press Save, close the window, and start the programs yourself as in step 3 above, with the robot on its support.
[Hiwonder's manual, chapter 9](../overview/references.md#maker-manual-chapter-9) section 9.2 has the robot restarted after Apply, which serves the same end. What the window does in detail is on
[desktop tools](../rebuild/desktop-tools.md#settings-program).

How this is known: Hiwonder's code (`/home/ubuntu/software/tool/main.py` on the robot); the window was not tried, and that Apply reaches nothing is inferred.

### What the maker's manual has you change

The switches are only one part of what the manual asks an owner to change. The table below sorts its instructions by aim, six in all. The fourth, correcting a grip or a floor distance, starts programs that walk or grip. Read these two hazards before you do that:

<!-- BEGIN GENERATED hazards id=edge-examples-old-floor-distance form=short -->
- HAZARD: The examples `prevent_falling` and `cross_bridge` walk as soon as they start, and may use an old floor distance. ([full text](../api/walking.md#examples-of-the-maker-that-walk-by-themselves))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=picking-examples-blind-grip form=short -->
- HAZARD: The examples that carry a block can push the arm against the body, or walk on, when the depth picture has gaps. ([full text](../rebuild/example-programs-transport-picking.md))
<!-- END GENERATED -->

| To | Change | Manual |
|---|---|---|
| Join your own network | `wifi_conf.py` on the computer; see [changing the network](network.md#changing-the-network) | [Chapter 5](../overview/references.md#maker-manual-chapter-5) section 5.2.2.4 |
| Let ROS programs on another computer see the robot's | `ROS_DOMAIN_ID` in `.typerc`, the same number on both. The manual's 10 is an example; the examined robot has 14 | [Chapter 10](../overview/references.md#maker-manual-chapter-10) section 10.2.3 |
| Have the robot recognize a color in your light | The color limits in `lab_config.yaml`, with the maker's program LAB_TOOL while the camera runs | [Chapter 6](../overview/references.md#maker-manual-chapter-6) section 6.1 |
| Correct a grip, or a program that measures the floor | Nothing by hand: start the program with `debug:=pick` (grip) or `debug:=true` (floor, bridge). The arm moves, and by the code the floor and bridge programs begin to walk as soon as they have measured | [Chapter 8](../overview/references.md#maker-manual-chapter-8) sections 8.4.2, 8.5.3 and 8.6.3 |
| Change the wake word or the voice language | The language in the Tool; for the voice module WonderEcho Pro, other firmware in the module | [Chapter 9](../overview/references.md#maker-manual-chapter-9) section 9.2 |
| Use the language model programs | Your own accounts at outside companies | [Chapter 11](../overview/references.md#maker-manual-chapter-11) section 11.2.1 |

Two of these corrections do not last on the robot as delivered. The distances that `prevent_falling` and `cross_bridge` measure hold only until the program ends, because they are stored in a file that the next start does
not read. An old distance can make the robot misjudge an edge (inferred). So start these two with `debug:=true` every time ([known faults](ros2-workspace.md#known-faults-in-the-robots-copy)).

How this is known: Hiwonder's document, and Hiwonder's code for the walking and for the two distances. None of these changes was tried on the examined robot.

## The maker's switches

The switches are the first settings to look at, because one line decides for many programs at once. All but `ASR_MODE` stand in the maker's own settings file, `/home/ubuntu/ros2_ws/.typerc` in the container.
Only a few of them matter to an owner of this kit:

- `ROS_DOMAIN_ID` decides which ROS programs see each other. A computer beside the robot needs the same number.
- `DEPTH_CAMERA_TYPE` chooses the camera driver. With `usb_cam` there are no depth and no infrared pictures.
- `need_compile` decides whether launch files and settings files are taken from their source folder or from the built workspace. As shipped it is the source folder, so what you edit there counts at the next start.
- `MIC_TYPE` and `ASR_LANGUAGE` matter once a voice device is connected, `HOST` and `MASTER` once several robots work together.

The table gives every switch with the values that you may write. Where the effect begins with "Nothing", you can leave the switch alone.

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,allowed_values,effect where=kind:switch sort=name notes=no -->
| Setting | Value as shipped | Allowed values | Effect |
|---|---|---|---|
| ASR_LANGUAGE | English | Chinese, English | The language of the wake words, the spoken commands and the answers. Most programs look for the word Chinese only, so any other word acts as English. (Hiwonder's code) |
| ASR_MODE | not set | online, offline (Hiwonder's code) | In the public code: whether speech is handled by services on the internet or on the robot. (Hiwonder's code) |
| CYCLONEDDS_URI | file:///etc/cyclonedds/config.xml | the address of a settings file | Nothing as shipped, because the robot's programs use the other library, Fast DDS. |
| DEPTH_CAMERA_TYPE | aurora | aurora: the depth camera of this kit. usb_cam, or any other word: a USB camera, started from /dev/video0 | Which camera program starts. (Hiwonder's code) |
| HOST | / | /; a name such as robot_1 was meant for several robots in one ROS domain, but should not work | A name was meant to become the prefix of map making and navigation. The launch files join the names wrongly, so with any value but / navigation should not start and mapping should not work. The start at power-on does not read it. (inferred) |
| LIDAR_TYPE | LD19 | LD19; the comment in the file also names MS200, but the settings program offers only LD19 | Nothing: the lidar's launch file always starts the LD19 driver, whatever this says. (Hiwonder's code) |
| MACHINE_TYPE | ROSpider | ROSpider | Little on this robot: the settings program offers no other value. (Hiwonder's code) |
| MASTER | / | /; the name of a leading robot was meant for several that work together, but changes nothing | It was meant to name the leading robot when several share a map. It only makes the name of one frame, which no program uses. (Hiwonder's code) |
| MIC_TYPE | xf | xf: the six-microphone ring. WonderEchoPro, or any other word: the maker's voice module WonderEcho Pro | Which program listens to the voice module. It has no effect while no voice module is connected. (Hiwonder's code) |
| ROS_DOMAIN_ID | 14 | 0 to 232; the documentation of ROS 2 advises 0 to 101 | Only programs with the same number see each other. A computer beside the robot needs 14 too. |
| VERSION | \|V1.1.0\|App_ROS2_1.0\|2026-02-06\| | does not apply | Nothing on the robot. It names the release of the maker's software: version, app version and date. (Hiwonder's code) |
| need_compile | False | True: launch files take other launch files and settings from the built workspace (install). Any other word: from its source folder (src) | With False a change to a launch file or a settings file under src is used at the next start, without building the workspace. (Hiwonder's code) |
<!-- END GENERATED -->

If your robot behaves differently from this spec, compare the line `VERSION` first, and compare its date too: `V1.1.0` alone does not name one release. `ASR_MODE` is not in the robot's file. Add it only if you copy
the large-model packages (programs that use language models) of Hiwonder's public code onto the robot, because those stop without it.

How this is known: the values are measured; the effects are Hiwonder's code where the table says so. What reads each switch and what happens without it is in the
[Reference](#more-about-each-switch).

## Environment variables

A second group of variables reaches the programs through the same shell, but stands outside the maker's switches. Most concern sound, windows and the messaging library, the software that carries ROS messages between programs.
Two such libraries are installed: the robot uses Fast DDS, and Cyclone DDS is the other.

The table says what each variable does. "Set in" tells you what a change costs. A line in `.robotrc` counts from the next shell on, and for the robot's programs from their next start. The three that belong to the container itself (`DISPLAY`, `LIBGL_ALWAYS_SOFTWARE` and `PULSE_SERVER`) were given when it was made and change only when it is made again,
which [loses the robot's programs](container.md#what-survives) unless you have a copy.

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,shipped_value,effect,set_in where=kind:environment-variable sort=name notes=no -->
| Setting | Value as shipped | Effect | Set in |
|---|---|---|---|
| AUDIODRIVER | alsa | Makes sox use the sound system ALSA. (inferred) | /home/ubuntu/ros2_ws/.robotrc in the container |
| CUDA_HOME | /usr/local/cuda | Nothing: the folder it names does not exist in the container, and no CUDA is installed there. The same file also puts that folder's bin at the front of the search path for programs and its lib64 at the front of the one for libraries, before the ROS workspaces are added in front of them. | /home/ubuntu/ros2_ws/.robotrc in the container |
| DISPLAY | :0 | Shows the windows of the container's programs on the computer's desktop. | the settings of the container itself, given when it was made; seen with docker inspect rospider |
| FASTRTPS_DEFAULT_PROFILES_FILE | not set | Lets you give the messaging library a settings file, for example with a larger shared-memory block for camera pictures. | not set |
| LIBGL_ALWAYS_SOFTWARE | 1 | rviz2 draws with the main processor, which takes time from the robot's programs. (inferred) | the settings of the container itself, given when it was made; seen with docker inspect rospider |
| PULSE_SERVER | unix:/run/user/1000/pulse/native | Sends the container's sound to the PulseAudio of the computer's desktop session. | the settings of the container itself, given when it was made; seen with docker inspect rospider |
| RMW_IMPLEMENTATION | not set | Which messaging library ROS 2 uses. Use the same one on both sides. | not set; the maker's file .typerc in the container has a line for it that is switched off |
| ROSDISTRO_INDEX_URL | https://mirrors.tuna.tsinghua.edu.cn/rosdistro/index-v4.yaml, a copy of ROS's package index at Tsinghua University | rosdep looks up package names in that copy instead of the official index. | /home/ubuntu/ros2_ws/.robotrc in the container |
| ROS_LOCALHOST_ONLY | 0 | With 1, ROS programs on another computer no longer see the robot's. | ROS 2's own set-up files under /opt/ros/humble in the container (inferred) |
<!-- END GENERATED -->

The one you are most likely to need is `FASTRTPS_DEFAULT_PROFILES_FILE`, because [the cure for camera pictures that stop arriving](operations.md#restart-the-camera-program-with-larger-shared-memory) uses it. Be careful with
`RMW_IMPLEMENTATION`: if you switch to Cyclone DDS and leave its settings file as it is, programs on other computers should no longer see the robot's (inferred). The container's sound needs the computer's desktop session, to
which `PULSE_SERVER` points (inferred).

How this is known: the values are measured, except where a cell says otherwise. What the messaging library reads is explained in the
[Fast DDS documentation](../overview/references.md#eprosima-fast-dds-documentation). Who reads each variable, and which copy wins, is in the [Reference](#more-about-each-environment-variable).

## Settings files

Switches and variables choose between programs; the numbers with which a program works stand in files. Most of the robot's settings files are in folders named `config` in the maker's workspace, `/home/ubuntu/ros2_ws/src` in the
container. A launch file hands each one to its program. Those under `src/example` serve single examples. The rest belong to the shell, to the computer's own system, or to the maker's window programs.

These are the ones that an owner most often has a reason to open:

| You want to | File | What to know | Every key is on |
|---|---|---|---|
| fit colors to your light | `lab_config.yaml` | Change the list Stereo on a robot with the depth camera | [camera calibrations](../rebuild/camera-calibrations.md#color-limits) |
| choose hotspot or your own network | `wifi_conf.py`, on the computer | A network chosen in the phone app comes first | [network](network.md#changing-the-network) |
| see which servo turns which joint, and in which direction | `servo_controller.yaml` | The servo program (`/controller_manager`) and `/servo_manager` read it | [servo program](../rebuild/servo-program.md#settings-file) |
| choose the pose at the start | `init_pose.yaml` | `bringup.launch.py` puts the motion `init` in place of the one in the file | [stored motions](../rebuild/stored-motion-files.md#the-start-pose) |
| correct the motion sensor | `imu_calib.yaml` | It corrects the acceleration | [small devices](../rebuild/small-devices-integration.md#the-correction-program-and-its-file) |
| change what the lidar leaves out | `lidar_filters_config.yaml` | One filter is active | [parameters](../api/ros2-parameters.md#lidar-and-its-filter) |
| set the distance that counts as flat floor | `plane_distance.yaml` | In meters; enter it by hand, because the program stores it elsewhere | [camera calibrations](../rebuild/camera-calibrations.md#distances-to-the-ground) |
| tune map making or navigation | `slam.yaml`, `nav2_params.yaml` | The path follower has a file of its own | [mapping and navigation](../rebuild/mapping-and-navigation-setup.md) |

Some files change nothing on the robot as delivered, so do not spend time on them: `calibrate_params.yaml`, `color_sorting_roi.yaml`, `line_follow_clean_roi.yaml`, `object_volume_measurement_plane_distance.yaml`, `custom_csrt.xml`, `config.xml` and
`.virtualrc`. The last one is for a simulation computer.

How this is known: the files are measured; who reads them is from Hiwonder's code. That `.virtualrc` is not used is inferred, since no other file names it. All files, with their folders and readers, are in the
[Reference](#every-settings-file).

### Single entries in other files

A few settings are one line inside a program rather than a file of their own. The two in this table matter only if you use the examples they belong to, and both ask you to edit Python:

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,effect,allowed_values,set_in where=kind:file-entry,subject:other sort=name notes=no -->
| Setting | Effect | Allowed values | Set in |
|---|---|---|---|
| CLASSES_NAMES_DEFAULT | The names shown for what your own detection model finds. It is used only if the name of the model holds none of the words yolo, best_garbage and best_traffic; for those the program has lists of its own. | a list of names, in the order of the classes in your model | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect_demo.py in the container |
| position_dict | Where the robot walks when a spoken order names a place. With the values as shipped it walks to places that mean nothing on your map. | a name, then five numbers: x and y in meters, roll, pitch and yaw in degrees, measured from the start point of the map | vllm_navigation.py, navigation_transport/vllm_navigation_transport.py, transport_dietitianl/vllm_transport_dietitianl.py and function_calling/llm_control.py, all under /home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples in the container |
<!-- END GENERATED -->

As shipped, the list of names is empty and the places are examples such as a kitchen and a zoo. So enter your own places before you give the robot a spoken order to go somewhere. The shipped lists stand in full on the pages of the four programs: [`vllm_navigation`](../rebuild/large-model-programs-places-and-carrying.md#the-table-of-places), [`vllm_navigation_transport`](../rebuild/large-model-programs-places-and-carrying.md#places-for-objects-and-boxes), [`vllm_transport_dietitianl`](../rebuild/large-model-programs-places-and-carrying.md#the-basket-programs-for-another-robot) and [`llm_control`](../rebuild/large-model-programs-functions-and-demonstrations.md#the-places). The example `intelligent_pick` has [three more places](../rebuild/example-programs-transport-picking.md#places-on-the-map-and-the-tag) of the same kind in its program. The other single entries all set up Wi-Fi and are on
[network](network.md#network-settings).

How this is known: Hiwonder's code, not tried. The Wi-Fi entries and the readers of all of them are also in the [Reference](#more-about-single-entries).

### Calibration and other stored values

Some numbers are measured for one robot and not chosen. They are told elsewhere, by the part that they belong to:

- [Settings and calibration](../rebuild/settings-and-calibration.md) lists every kind of stored number with its place, and the order in which to measure them on a new robot.
- [Camera calibrations](../rebuild/camera-calibrations.md) has the numbers for colors, distances and grips, and how to measure them.
- What a servo stores is on [servos](../hardware/servos.md), each sensor's calibration on the page of that sensor (see [sensors](../hardware/sensors.md)), and stances are on [walking](../api/walking.md).

## Stable device names

The last kind of setting tells programs where the hardware is. The number in a kernel name such as `/dev/ttyACM0` can change. So rules on the computer, read by its device manager udev,
add a fixed name to some devices. Use these names in your programs, not the numbered ones. The container shows the same ones, because it shares the computer's devices.
The table says which device each of the maker's names stands for and which programs open it.

<!-- BEGIN GENERATED table file=data/software/device-names.yaml columns=device_name,device,used_by,page where=origin:maker-custom sort=device_name notes=no -->
| Device name | Device | Used by | Described on |
|---|---|---|---|
| /dev/lidar | lidar | ldlidar_stl_ros2_node, started by lidar.launch.py | [hardware/lidar.md](../hardware/lidar.md) |
| /dev/ring_mic | voice module with its microphones, if one is connected | the voice programs awake_node.py, wonder_echo_pro_node.py and vocal_detect; startup_check looks whether it exists | [hardware/sound.md](../hardware/sound.md) |
| /dev/rrc | control board, its USB serial port | ros_robot_controller (the driver) in the container; button_scan.py on the computer; the maker's programs for servos and stored motions | [hardware/control-board.md](../hardware/control-board.md) |
| /dev/usb_cam | a USB camera in place of the depth camera, for the kit without one | nothing found: the maker's settings for a USB camera open /dev/video0 instead | [hardware/depth-camera.md](../hardware/depth-camera.md) |
<!-- END GENERATED -->

Two of these names exist on a robot with this kit's parts, and neither proves that the right device is behind it:

- `/dev/rrc` follows the kind of device and not the board itself. A second USB device that the kernel names ttyACM can take the name over, and the robot then loses its control board. So do not plug one in.
- `/dev/lidar` stands for a serial port of the computer, so it exists also when no lidar is connected.

`/dev/ring_mic` appears only with a voice device and `/dev/usb_cam` only with a USB camera. The depth camera of this kit has no such name. The names `/dev/depth_cam`, `/dev/astra` and many more belong to cameras of another
company, Orbbec, that are not in this kit.

Do not run the maker's script `create_udev_rules.sh` to repair a rule. It exists twice, and each copy would take a name away, one `/dev/lidar` and the other `/dev/rrc`
([scripts to leave alone](scripts.md#scripts-to-leave-alone)).

If you change or add a rule yourself, you need not switch the robot off. Type two commands on the computer. The first makes udev read the rule files again, the second applies them to the devices that are already plugged in:

```sh
sudo udevadm control --reload
sudo udevadm trigger
```

This was tried with a rule that lets the group `video` open the depth camera. Before it, a program of an ordinary user found no camera; directly after it the same program found the camera and received pictures, without a restart and without pulling the plug. The trial ran under another
system than the maker's and limited the second command to USB devices (`-s usb`). For a rule that gives a name, such as `/dev/rrc`, and on the maker's system the same should hold (inferred). Afterwards check with `ls -l` that the name points to the right device.

How this is known: the two commands [measured on 2026-12-30](../evidence/2026-12-30-system-device-rule/README.md) on one robot under Ubuntu 26.04; the rules and the names are measured; which programs open them, and what the script does, is from Hiwonder's code. That a second device takes over `/dev/rrc` is inferred from the rule. The USB IDs are on [buses and registers](../hardware/buses-and-registers.md), and what each rule looks at is in the
[Reference](#more-about-each-device-name).

## What survives a restart

Whatever you changed in these files is still there after a restart of the programs, of the container or of the robot. A network chosen in the phone app also stays, until the button `KEY1` is pressed.

A new container is another matter. If the container is removed and made again, your changes to the files in it are lost together with the ROSpider's own programs; see [the container](container.md#what-survives). Of the files on this page that the container's programs use, only `lab_config.yaml`
and `config.ini` stay, because they lie in a folder that the container shares with the computer. Files on the computer itself, such as `wifi_conf.py` and the device rules, are not touched. So copy the files that you have changed in the container to the computer.

How this is known: the shared folders are measured; the loss is inferred from them and was not tried.

## Limits and known problems

The worst one is that a second USB serial device can take the name `/dev/rrc` away from the control board, which drives every servo. The others cost you time rather than the robot: settings that do nothing, a button that
probably does nothing, and two faults in the maker's own files.

<!-- BEGIN GENERATED problems page=software/configuration.md -->
### Another USB serial device can take over the name /dev/rrc

- **Affects:** `/dev/rrc`
- **What you see:** With a second device of the kind ttyACM plugged in, `/dev/rrc` may point at that device, and the robot loses its control board.
- **Why:** The rule that makes the name fits every ttyACM device, not only the control board.
- **What to do:** Do not plug in a second device of this kind, or make the rule match the USB identity of the control board.
- **Known by:** inferred
- **Evidence:** robot:/etc/udev/rules.d/99-ttyACM0.rules

### Several settings are never read

- **Affects:** `LIDAR_TYPE`, the launch arguments `lidar_frame` and `init`, and `goal_time` and `min_velocity` of the trajectory controllers
- **What you see:** Changing them changes nothing.
- **Why:** The maker's programs declare or export them but use fixed values or no value. The lidar launch file always starts the LD19 driver with the frame `lidar_frame`.
- **What to do:** Edit the launch file or program instead.
- **Known by:** Hiwonder's code
- **Evidence:** robot:/home/ubuntu/ros2_ws/.typerc, LIDAR_TYPE; [maker-code](../overview/references.md#maker-code) src/peripherals/launch/lidar.launch.py; [maker-code](../overview/references.md#maker-code) src/peripherals/launch/include/ld19.launch.py; [maker-code](../overview/references.md#maker-code) src/peripherals/launch/joystick_control.launch.py, init; [maker-code](../overview/references.md#maker-code) src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py

### The Apply button of the maker's settings program probably does nothing

- **Affects:** the maker's settings program (Tool)
- **What you see:** After Apply the robot goes on with the old settings.
- **Why:** The program runs in the container but asks the service manager of the computer, which it cannot reach from there, to start the services again.
- **What to do:** Save, then restart the robot, or run `sudo systemctl restart start_app_node.service` on the computer with the robot supported.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/tool/main.py, class ResetServiceThread

### The rule that should keep ModemManager off the control board has a typing error

- **Affects:** `/etc/udev/rules.d/99-ttyACM0.rules`
- **What you see:** Nothing was noticed. ModemManager may try the control board's port when the board is found.
- **Why:** The line that sets ID_MM_PORT_IGNORE ends in a stray digit and quotation mark, so udev should refuse it. The copy in the driver's folder of the workspace is correct.
- **What to do:** Correct the end of the line to one quoted 1, then run `sudo udevadm control --reload` on the computer.
- **Known by:** inferred
- **Evidence:** robot:/etc/udev/rules.d/99-ttyACM0.rules; robot:/home/ubuntu/ros2_ws/src/driver/ros_robot_controller/scripts/99-ttyACM0.rules
<!-- END GENERATED -->

## Reference

Look up a single name here. The tables hold what the sections above leave out: who reads a setting, which copy wins, and what happens if it is missing.

### Every settings file

One row for each settings file on the computer or in the container, with its folder and its readers. The notes below the table hold the values of the examined robot and the traps of single files.

<details>
<summary>All settings files: effect, place, readers, and whether a change survives a new container</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,effect,set_in,read_by,survives_new_container,origin,known_by where=kind:settings-file sort=name -->
| Setting | Effect | Set in | Read by | Survives a new container | Origin | Known by |
|---|---|---|---|---|---|---|
| 91-odrive.rules | Gives all programs access to ODrive motor controllers and to STM32 chips in their USB bootloader. The robot has no ODrive. | /etc/udev/rules.d/91-odrive.rules on the computer | udev | does not apply | unknown | measured |
| 99-deptrum-libusb.rules | Lets programs without administrator rights open the depth camera on USB. It gives the camera no name. A file of this name comes with the camera maker's driver. | /etc/udev/rules.d/99-deptrum-libusb.rules on the computer | udev | does not apply | off the shelf | measured |
| .robotrc | Does the set-up for ROS, in this order: reads the switches in .typerc; sets AUDIODRIVER, CUDA_HOME and ROSDISTRO_INDEX_URL; then makes ROS 2, the maker's workspace, the workspace of third-party packages and the workspace of the camera driver known to the shell. If two of them hold a package of the same name, the one read later wins. | /home/ubuntu/ros2_ws/.robotrc in the container | the workspace's .zshrc | no | custom (Hiwonder) | measured |
| .typerc | Holds the maker's switches. A shell that reads it also prints them. | /home/ubuntu/ros2_ws/.typerc in the container | the workspace's .robotrc, which every new zsh shell of the container reads; the maker's settings program, which also writes it | no | custom (Hiwonder) | measured |
| .virtualrc | None on the robot. It would read .typerc, set need_compile to False and make ROS 2 Galactic and the maker's workspace known to a shell; the container has ROS 2 Humble and no Galactic. | /home/ubuntu/ros2_ws/.virtualrc in the container | nothing that was found on the robot | no | custom (Hiwonder) | measured |
| .zshrc (home folder) | Reads the workspace's .zshrc, then sets up the command completion of ros2 and colcon. | /home/ubuntu/.zshrc in the container | zsh, when a shell is opened; start_node.sh, before it starts the launch file | no | custom (Hiwonder) | measured |
| .zshrc (workspace) | Reads .robotrc, which does the set-up for ROS. For itself it sets the look of the prompt, command completion, a few short commands (vi and vim start neovim) and the Chinese text input. | /home/ubuntu/ros2_ws/.zshrc in the container | the .zshrc of the home folder | no | custom (Hiwonder) | measured |
| automatic_pick_roi.yaml | The place in the camera picture, in pixels, at which an object must lie before the arm takes it or puts it down. The program walks the robot until the object is there. | /home/ubuntu/ros2_ws/src/example/config/automatic_pick_roi.yaml in the container | automatic_pick.launch.py and intelligent_pick.launch.py of the package example; automatic_pick.launch.py and the program llm_control of the package large_models_examples, from that package's own file | no | custom (Hiwonder) | measured |
| automatic_transport_roi.yaml | The places in the picture for taking and putting down a basket. The program that reads it is written for the servo numbers of another robot; do not start it on a ROSpider. | /home/ubuntu/ros2_ws/src/large_models_examples/config/automatic_transport_roi.yaml in the container | automatic_transport.launch.py | no | custom (Hiwonder) | measured |
| bridge_plane_distance.yaml | The distance from the depth camera to the bridge, in meters, by which the bridge crossing program tells the bridge from the drop beside it. | /home/ubuntu/ros2_ws/src/example/config/bridge_plane_distance.yaml in the container | cross_bridge.launch.py | no | custom (Hiwonder) | measured |
| calibrate_params.yaml | None on this robot. Its two factors are meant to correct the distance and the turning that are worked out from the commands. | /home/ubuntu/ros2_ws/src/driver/controller/config/calibrate_params.yaml in the container | odom_publisher.launch.py names it for the program odom_publisher, which it does not start | no | custom (Hiwonder) | measured |
| call.bnf | Lists the spoken commands, in Chinese and English, that the offline recognition can understand. | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/config/call.bnf in the container | the offline speech recognition for the six-microphone array, in the package xf_mic_asr_offline | no | custom (Hiwonder) | measured |
| camera_info.yaml | Holds the lens values of a USB camera. The depth camera does not use it. | /home/ubuntu/ros2_ws/src/peripherals/config/camera_info.yaml in the container | usb_cam, through camera_info_url, from the built workspace | no | custom (Hiwonder) | measured |
| color_sorting_roi.yaml | None: no program of the workspace names it. | /home/ubuntu/ros2_ws/src/example/config/color_sorting_roi.yaml in the container | nothing | no | custom (Hiwonder) | measured |
| config.ini | Holds size and folder of the training pictures. The keys are on rebuild/file-formats.md. | /home/ubuntu/software/collect_picture/config.ini on the computer and, through the shared folder, in the container | the maker's picture collector, which also writes it | yes | custom (Hiwonder) | measured |
| config.py (language models) | A Python module, not a YAML file. Chooses, by ASR_LANGUAGE, the services, models and voices for language, pictures and speech, and holds the paths of the spoken replies. Every name is on rebuild/maker-libraries-voice-helpers.md. | /home/ubuntu/ros2_ws/src/large_models/large_models/large_models/config.py in the container | the programs of the packages large_models and large_models_examples | no | custom (Hiwonder) | measured |
| config.py (leg joints) | A Python module, not a YAML file. Says for each leg joint which servo turns it, its center, its counts and angle from end to end, its direction and a correction angle, which is 0 for all. Every value is on rebuild/walking-program-leg-geometry.md. | /home/ubuntu/ros2_ws/src/driver/kinematics/kinematics/config.py in the container | the package kinematics, and through it the walking program | no | custom (Hiwonder) | measured |
| config.xml | None as shipped, because the robot's programs do not use this messaging library. In use it would limit Cyclone DDS to the computer itself: only the network interface lo, no multicast, only localhost as a partner. It also allows up to 30 programs to be numbered by themselves and asks for a receive buffer of at least 16 MB. | /etc/cyclonedds/config.xml in the container | Cyclone DDS, through CYCLONEDDS_URI | no | custom (Hiwonder) | measured |
| custom_csrt.xml | None: no program of the workspace names it. Its seven settings are those of OpenCV's MedianFlow tracker, whatever the file name says. | /home/ubuntu/ros2_ws/src/example/example/opencv_example/include/custom_csrt.xml in the container | nothing | no | custom (Hiwonder) | measured |
| daemon.json | Makes NVIDIA's container runtime known to Docker under the name nvidia. The robot's container does not use it. | /etc/docker/daemon.json on the computer | Docker | does not apply | off the shelf | measured |
| ekf.yaml | Sets the filter that makes /odom from the lidar odometry and the motion sensor. Every key is on rebuild/launch-tree.md. | /home/ubuntu/ros2_ws/src/driver/controller/config/ekf.yaml in the container | controller.launch.py, for the node /ekf_filter_node | no | custom (Hiwonder) | measured |
| extlinux.conf | Names the kernel file and the kernel's options. The card's copy has NVIDIA's stock entry primary (/boot/Image, /boot/initrd, system partition /dev/mmcblk0p1, messages also to the serial port ttyS0, a wait of 3 s), which is not what the robot runs with; the line it runs with is on rebuild/computer-system-image.md. A second entry, made by NVIDIA's tool for the pins of the 40-pin header, is not the default. | /boot/extlinux/extlinux.conf on the computer | the start-up program U-Boot | does not apply | off the shelf | measured |
| fstab | Names the system partition and the swap file. The line for the swap file is there four times; the swap file is used once. | /etc/fstab on the computer | systemd, at the start | does not apply | off the shelf, modified | measured |
| garbage_classification_roi.yaml | The box in the picture, under roi: x_min, x_max, y_min and y_max. A waste card is gripped only if the middle of its box lies inside. | /home/ubuntu/ros2_ws/src/example/config/garbage_classification_roi.yaml in the container | garbage_classification.launch.py | no | custom (Hiwonder) | measured |
| imu_calib.yaml | Corrects the acceleration of the motion sensor. Layout and formula are on rebuild/small-devices-integration.md. | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml in the container | imu_filter.launch.py, for the node /imu_calib | no | custom (Hiwonder) | measured |
| init_pose.yaml | Chooses the pose that the robot takes once at the start. bringup.launch.py replaces the stored motion 01 in it by init. Every key is on rebuild/stored-motion-files.md. | /home/ubuntu/ros2_ws/src/driver/controller/config/init_pose.yaml in the container | init_pose.launch.py | no | custom (Hiwonder) | measured |
| lab_config.yaml | Holds, for each color name, the lowest and highest value of L, A and B (0 to 255) that count as that color. There are two lists: Stereo for the depth camera and Mono for a single camera. | /home/ubuntu/software/lab_tool/lab_config.yaml on the computer and, through the shared folder, in the container | the maker's programs that look for colors; lab_tool writes it | yes | custom (Hiwonder) | measured |
| lidar_filters_config.yaml | Holds one active filter, which replaces distances from 0.2 m downward by minus infinity and from 15 m upward by plus infinity. The keys are on api/ros2-parameters.md. | /home/ubuntu/ros2_ws/src/peripherals/config/lidar_filters_config.yaml in the container | lidar.launch.py, for the node /scan_to_scan_filter_chain | no | custom (Hiwonder) | measured |
| line_follow_clean_roi.yaml | None: no program of the workspace names it. | /home/ubuntu/ros2_ws/src/example/config/line_follow_clean_roi.yaml in the container | nothing | no | custom (Hiwonder) | measured |
| localtime | The time zone. It is Hong Kong on the examined unit (8 hours ahead of UTC), while the container uses UTC, so times in the logs of the two differ by 8 hours. | /etc/localtime on the computer | every program on the computer | does not apply | unknown | measured |
| mapping_rules.yaml | Pairs five message types with those of the same names in the ROS 1 package hiwonder_interfaces: ObjectInfo, ObjectsInfo, Points, PixelPosition and Point2D. | /home/ubuntu/ros2_ws/src/interfaces/mapping_rules.yaml in the container | nothing on the robot; the ROS program ros1_bridge would, when it is built | no | custom (Hiwonder) | measured |
| nav2_controller_dwb.yaml | Sets the path follower DWB. The keys are on rebuild/mapping-and-navigation-setup.md. | /home/ubuntu/ros2_ws/src/navigation/config/nav2_controller_dwb.yaml in the container | navigation_base.launch.py, when its argument use_teb is anything but true | no | custom (Hiwonder) | measured |
| nav2_controller_teb.yaml | Sets the path follower TEB. The keys are on rebuild/mapping-and-navigation-setup.md. | /home/ubuntu/ros2_ws/src/navigation/config/nav2_controller_teb.yaml in the container | navigation_base.launch.py, while its argument use_teb is true (the default) | no | custom (Hiwonder) | measured |
| nav2_params.yaml | Sets localization, the two cost maps, planner, behaviors and speed limits of the navigation programs. The keys are on rebuild/mapping-and-navigation-setup.md. | /home/ubuntu/ros2_ws/src/navigation/config/nav2_params.yaml in the container | the launch files for navigation | no | custom (Hiwonder) | measured |
| nvpmodel.conf | Defines the power modes MAXN (number 0) and 5W (number 1) and which of them is set at the start. | /etc/nvpmodel.conf on the computer | nvpmodel.service, and the command nvpmodel | does not apply | off the shelf | measured |
| object_classification_plane_distance.yaml | The distance from the depth camera to the ground under the objects, in millimeters. Whatever is nearer than this by more than 10 mm counts as an object. | /home/ubuntu/ros2_ws/src/example/config/object_classification_plane_distance.yaml in the container | object_classification.launch.py and object_volume_measurement.launch.py | no | custom (Hiwonder) | measured |
| object_volume_measurement_plane_distance.yaml | None as shipped. It is meant to hold the distance to the ground for the volume example, whose launch file names the file of the sorting example instead. | /home/ubuntu/ros2_ws/src/example/config/object_volume_measurement_plane_distance.yaml in the container | nothing; the volume example only writes it | no | custom (Hiwonder) | measured |
| plane_distance.yaml | The distance from the depth camera to the floor, in meters, that counts as flat ground. Where the measured distance differs from it by more than 0.04 m the robot turns away. | /home/ubuntu/ros2_ws/src/example/config/plane_distance.yaml in the container | prevent_falling.launch.py | no | custom (Hiwonder) | measured |
| roi.yaml | The parts of the picture in which color_detect looks for lines, round and angular things. | /home/ubuntu/ros2_ws/src/example/config/roi.yaml in the container | color_detect_node.launch.py | no | custom (Hiwonder) | measured |
| servo_controller.yaml | Says which servo turns which joint, in which direction, and which joints belong to the three trajectory actions. Every key is on rebuild/servo-program.md. | /home/ubuntu/ros2_ws/src/driver/servo_controller/config/servo_controller.yaml in the container | servo_controller.launch.py, for the nodes /controller_manager and /servo_manager | no | custom (Hiwonder) | measured |
| slam.yaml | Sets how a map is made from the scans. The keys are on rebuild/mapping-and-navigation-setup.md. | /home/ubuntu/ros2_ws/src/slam/config/slam.yaml in the container | slam_base.launch.py, for slam_toolbox | no | custom (Hiwonder) | measured |
| sources.list | Where the container gets Ubuntu's packages from. | /etc/apt/sources.list in the container | the package tool apt in the container | no | custom (Hiwonder) | measured |
| usb_cam_param.yaml | Sets device, size, rate and picture controls of a USB camera. The keys are on hardware/sensors.md. | /home/ubuntu/ros2_ws/src/peripherals/config/usb_cam_param.yaml in the container | usb_cam.launch.py, which starts only when DEPTH_CAMERA_TYPE is not aurora | no | custom (Hiwonder) | measured |
| wifi_conf.py | Holds the choice between hotspot and your network, and the names of both. | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | wifi.py | does not apply | custom (Hiwonder) | measured |

- **.robotrc:** It does not read the third-party workspace with the Orbbec camera driver (orbbec_ws), so ros2 run does not find those packages.
- **.typerc:** In the state as shipped it is dated 2026-03-11. Hiwonder's download folder offers a file of the same name for a simulation computer. It is older and differs in the date of the version, in MACHINE_TYPE (spelled ROSPider), ASR_LANGUAGE (Chinese) and ROS_DOMAIN_ID (12), and it has one switch more, ASR_MODE. Do not copy it over the robot's file. A simulation computer that uses it unchanged sees none of the robot's topics, because the domain numbers differ (inferred). An older file .bktyperc lies in the home folder of the computer; nothing was found that reads it.
- **.virtualrc:** By its name it is meant for a virtual machine (inferred). Hiwonder's manual does not mention it.
- **.zshrc (home folder):** Only zsh is set up for ROS. The container's .bashrc has no line for ROS, so a bash shell does not know the command ros2.
- **automatic_pick_roi.yaml:** Two files of this name: this one, and one in src/large_models_examples/config. Each package reads only its own; a calibration made with one program changes it for the other programs of the same package. Values on the examined robot (x, y): to take 332, 318 and to put down 352, 227 in this file; 329, 313 and 356, 204 in the other. If the grip still misses, the manual sends you to the program itself, automatic_pick.py, to change the X, Y and Z offsets there (chapter 8, page 24).
- **bridge_plane_distance.yaml:** On the examined robot it holds 0.412. Started with debug:=true the program measures the distance in the middle of the picture and uses it until it ends, but would store it in src/example/example/config, where nothing reads it. So start it with debug:=true every time, or enter the measured number here by hand (read from the code, not tried). Another source says: Hiwonder's manual says that later starts at the same place, without debug:=true, use the stored calibration.
- **call.bnf:** A phrase in it does something only if a program waits for it. The walking program voice_control_move acts on go forward, go backward, turn left, turn right, move left, move right, dance and come here, but not on stop, which is in the list too.
- **config.py (leg joints):** The file also holds two joints of a head, 19 and 20, which this robot does not have.
- **config.xml:** A companion file, /etc/sysctl.d/10-cyclone-max.conf in the container, was added with it. The settings use the old form of version 0.7 and before (NetworkInterfaceAddress, MinimumSocketReceiveBufferSize), while Cyclone DDS 0.10.4 is installed; whether that version still takes them was not tried.
- **ekf.yaml:** The four frame names in the file begin with namespace/. The launch file takes that text out, or puts the robot's name in its place.
- **extlinux.conf:** The copy in the built-in memory was never missing; without it, or with a mistake in it, the computer may not start (inferred, not tried).
- **garbage_classification_roi.yaml:** On the examined robot it holds x 367 to 397 and y 211 to 241. Started with debug:=true the program first shows with the arm where the block must lie, then writes the box anew, 15 pixels to each side of the card it sees.
- **lab_config.yaml:** Change the list Stereo on a robot with the depth camera: most of the maker's programs always read that one, and color_detect_node reads it when DEPTH_CAMERA_TYPE is aurora. The program lab_tool opens with the list Mono on this robot, so switch it with its camera button first (read from its code, not tried).
- **lidar_filters_config.yaml:** The file also holds three filters that are switched off with a #: one by angle, one that would bring every scan to 455 readings, and one that would cut out a box around the body. The maker's public file has only the last of them.
- **localtime:** This is the time zone as shipped.
- **object_classification_plane_distance.yaml:** On the examined robot it holds 227. Sorting by shape, started with debug:=true, writes it, but uses the new number only at its next start. The volume program writes its own measurement to another file, object_volume_measurement_plane_distance.yaml, which no launch file reads; so start that program with debug:=true every time.
- **plane_distance.yaml:** On the examined robot it holds 0.32. Started with debug:=true the program measures the distance and uses it until it ends, but stores it in another file, src/example/example/config/plane_distance.yaml, which nothing reads (one with 0.303 is there). So start it with debug:=true every time, or enter the measured number here by hand (read from the code, not tried). Hiwonder's public code stores it in the right place. Another source says: Hiwonder's manual says that later starts at the same place, without debug:=true, keep the calibration.
- **wifi_conf.py:** While a network chosen in the phone app is in use, a change in this file has no effect. After the first button of the expansion board (KEY1) was pressed this file decides: with WIFI_MODE 2 here, the robot joins your network again and does not open its hotspot (inferred from the code, not tried).
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

### More about each switch

This table adds who reads a switch and what happens if its line is missing. All switches are the maker's own, and none has a second copy in use, so there is never a question of which one wins.

<details>
<summary>The twelve switches: place, readers, other copies, and what happens without them</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,set_in,read_by,other_copies,value_if_missing,takes_effect,known_by where=kind:switch sort=name -->
| Setting | Set in | Read by | Other copies | If it is missing | Takes effect | Known by |
|---|---|---|---|---|---|---|
| ASR_LANGUAGE | /home/ubuntu/ros2_ws/.typerc in the container | the voice control and large-model programs, mic_init.launch.py, the maker's settings program | none | The program stops with an error at its start, because it asks for the variable without a fallback. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| ASR_MODE | not set on the examined robot; Hiwonder's newer public code expects it in /home/ubuntu/ros2_ws/.typerc in the container | nothing on the examined robot; the large-model packages of Hiwonder's public code | none | Nothing changes with the programs on the examined robot. The large-model programs of Hiwonder's public code stop with an error at their start. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| CYCLONEDDS_URI | /home/ubuntu/ros2_ws/.typerc in the container | the messaging library Cyclone DDS, if it is in use | none | Nothing changes on this robot. | start the robot's programs again; a shell that is already open keeps the old value | measured |
| DEPTH_CAMERA_TYPE | /home/ubuntu/ros2_ws/.typerc in the container | depth_camera.launch.py; among the programs intelligent_kick, automatic_pick, vllm_track and color_detect_node; the maker's settings program | none | The program stops with an error at its start, because it asks for the variable without a fallback. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| HOST | /home/ubuntu/ros2_ws/.typerc in the container | the launch files for map making and navigation, those of the examples that carry objects, and most of those of the large-model examples | none | The launch files that read it stop with an error. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| LIDAR_TYPE | /home/ubuntu/ros2_ws/.typerc in the container | the maker's settings program and the text that a new shell prints; no ROS 2 program or launch file | none | The maker's settings program does not open. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| MACHINE_TYPE | /home/ubuntu/ros2_ws/.typerc in the container | odom_publisher_node.py (not started by default), the robot's copy of automatic_transport.py of the package large_models_examples, color_track_node.launch.py, the maker's settings program | none | The programs that read it stop with an error at their start, except the launch file of the color tracking example; none of them runs after a normal start. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| MASTER | /home/ubuntu/ros2_ws/.typerc in the container | the same launch files as HOST | none | The launch files that read it stop with an error. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| MIC_TYPE | /home/ubuntu/ros2_ws/.typerc in the container | mic_init.launch.py, vocal_detect.launch.py, the maker's settings program | none | The program stops with an error at its start, because it asks for the variable without a fallback. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| ROS_DOMAIN_ID | /home/ubuntu/ros2_ws/.typerc in the container | every ROS 2 program, through its messaging library | none in use; the same file holds a line with 42 that is switched off | The domain number is 0. A program then sees none of the robot's topics, and no error is shown. (inferred) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| VERSION | /home/ubuntu/ros2_ws/.typerc in the container | the maker's settings program, which shows it; every new shell prints it | none | The maker's settings program does not open. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |
| need_compile | /home/ubuntu/ros2_ws/.typerc in the container | nearly every launch file of the maker | none | Nearly every launch file of the maker stops with an error, so nothing starts. (Hiwonder's code) | start the robot's programs again; a shell that is already open keeps the old value | measured |

- **ASR_MODE:** If you copy the public large-model packages onto the robot, add this switch too.
- **CYCLONEDDS_URI:** The line that would choose Cyclone DDS (RMW_IMPLEMENTATION) stands in the same file and is switched off.
- **DEPTH_CAMERA_TYPE:** With usb_cam there are no depth and no infrared pictures.
- **MACHINE_TYPE:** The spelling in Hiwonder's download has a capital P. The settings program knows only the spelling ROSpider and would stop with an error on the other one (inferred from its code, not tried).
- **MIC_TYPE:** No voice module was connected on 2026-12-29.
- **VERSION:** Compare this line first when your robot behaves differently from this spec, and compare the date in it: V1.1.0 alone does not name one release, because files of 2025-11-25 and of 2026-02-06 both say it.
- **need_compile:** The programs themselves come from the built workspace in both cases.
<!-- END GENERATED -->

</details>

### More about each environment variable

This table adds the readers and which place wins when a variable is set in two. `FASTRTPS_DEFAULT_PROFILES_FILE`, `RMW_IMPLEMENTATION` and `ROS_LOCALHOST_ONLY` belong to ROS 2 and its messaging library; the maker set the others.

<details>
<summary>The nine environment variables: readers, copies, and when a change counts</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,read_by,other_copies,which_copy_wins,value_if_missing,takes_effect,known_by where=kind:environment-variable sort=name -->
| Setting | Read by | Other copies | Which copy wins | If it is missing | Takes effect | Known by |
|---|---|---|---|---|---|---|
| AUDIODRIVER | the sound program sox (play, rec) | none | does not apply | unknown (read it from the robot while it is switched on) | opening a new shell | measured |
| CUDA_HOME | programs that use NVIDIA's CUDA | none | does not apply | Nothing changes. | opening a new shell | measured |
| DISPLAY | every program with a window in the container, such as rviz2 | the same line in /etc/environment in the container (measured) | The settings of the container. (inferred) | Programs with a window do not start in the container. (inferred) | making the container again | measured |
| FASTRTPS_DEFAULT_PROFILES_FILE | every ROS 2 program that uses Fast DDS | none | does not apply | Fast DDS uses its built-in values, among them a shared-memory block of about 0.5 MB. This is the state as shipped. | starting the program again | measured |
| LIBGL_ALWAYS_SOFTWARE | every program in the container that draws 3-D pictures, such as rviz2 | the same line in /etc/environment in the container (measured) | The settings of the container. (inferred) | unknown (read it from the robot while it is switched on) | making the container again | measured |
| PULSE_SERVER | every program in the container that plays or records through PulseAudio | the same line in /etc/environment in the container (measured) | The settings of the container. (inferred) | Programs in the container have no way to the loudspeaker through PulseAudio. (inferred) | making the container again | measured |
| RMW_IMPLEMENTATION | every ROS 2 program | none | does not apply | ROS 2 uses Fast DDS. This is the state as shipped. | starting the programs again | measured |
| ROSDISTRO_INDEX_URL | the tools rosdep and rosdistro | none | does not apply | The official index is used. | opening a new shell | measured |
| ROS_LOCALHOST_ONLY | every ROS 2 program | none | does not apply | The same as 0. (inferred) | starting the programs again | measured |

- **CUDA_HOME:** A folder /usr/local/cuda-10.2 exists in the container but holds nothing.
- **FASTRTPS_DEFAULT_PROFILES_FILE:** The cure for camera pictures that stop arriving uses it (software/operations.md).
- **PULSE_SERVER:** It works only while the computer's desktop session runs (inferred).
- **RMW_IMPLEMENTATION:** The settings file for Cyclone DDS that the robot holds limits it to the computer itself. If you switch to Cyclone DDS and leave that file as it is, programs on other computers should no longer see the robot's (inferred, not tried).
<!-- END GENERATED -->

</details>

### More about single entries

These tables hold every single entry, those for Wi-Fi included. All are the maker's own.

<details>
<summary>The nine single entries: effect, place and allowed values</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,effect,set_in,shipped_value,allowed_values,origin,known_by where=kind:file-entry sort=name -->
| Setting | Effect | Set in | Value as shipped | Allowed values | Origin | Known by |
|---|---|---|---|---|---|---|
| CLASSES_NAMES_DEFAULT | The names shown for what your own detection model finds. It is used only if the name of the model holds none of the words yolo, best_garbage and best_traffic; for those the program has lists of its own. | /home/ubuntu/ros2_ws/src/example/example/yolo_detect/yolo_detect_demo.py in the container | an empty list | a list of names, in the order of the classes in your model | custom (Hiwonder) | Hiwonder's code |
| WIFI_AP_GATEWAY | The robot's address in its own hotspot. | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | 192.168.149.1 | an IPv4 address; the network has 254 places (/24) | custom (Hiwonder) | Hiwonder's code |
| WIFI_AP_SSID | The name of the robot's hotspot. | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | WN- and 8 characters of the computer's serial number | text; keep the beginning WN-, by which the maker's manual names the hotspot | custom (Hiwonder) | Hiwonder's code |
| WIFI_CHANNEL and WIFI_FREQ_BAND | None. NetworkManager chooses the band and channel of the hotspot. | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | 36, and a (the 5 GHz band) | does not apply | custom (Hiwonder) | Hiwonder's code |
| WIFI_LED | With False the program leaves the blue network light alone. | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | True | True, False | custom (Hiwonder) | Hiwonder's code |
| WIFI_MODE | Whether the robot opens a hotspot or joins your network. | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | 1 | 1: the robot's own hotspot. 2: join your network. Any other number: an error in the log, then the hotspot | custom (Hiwonder) | Hiwonder's code |
| WIFI_STA_SSID | The network that mode 2 joins. | /home/ubuntu/wifi_manager/wifi_conf.py on the computer | does not apply | the name of your network | custom (Hiwonder) | Hiwonder's code |
| WIFI_TIMEOUT | How long mode 2 waits for the link after it asked to join, before the hotspot opens instead. | built into wifi.py; may be set in /home/ubuntu/wifi_manager/wifi_conf.py on the computer | 15 | whole seconds | custom (Hiwonder) | Hiwonder's code |
| position_dict | Where the robot walks when a spoken order names a place. With the values as shipped it walks to places that mean nothing on your map. | vllm_navigation.py, navigation_transport/vllm_navigation_transport.py, transport_dietitianl/vllm_transport_dietitianl.py and function_calling/llm_control.py, all under /home/ubuntu/ros2_ws/src/large_models_examples/large_models_examples in the container | example places such as kitchen, zoo and home, with places from the maker's own map | a name, then five numbers: x and y in meters, roll, pitch and yaw in degrees, measured from the start point of the map | custom (Hiwonder) | Hiwonder's code |

- **CLASSES_NAMES_DEFAULT:** Hiwonder's public code has another edition of this program without this list.
- **WIFI_AP_SSID:** The display on the robot shows the name formed from the serial number even if another one is set here.
- **WIFI_MODE:** A comment in the program also describes a mode 3, a hotspot that shares the wired connection; there is no code for it.
<!-- END GENERATED -->

</details>

<details>
<summary>The nine single entries: readers, copies, and when a change counts</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,read_by,other_copies,which_copy_wins,value_if_missing,takes_effect,known_by where=kind:file-entry sort=name notes=no -->
| Setting | Read by | Other copies | Which copy wins | If it is missing | Takes effect | Known by |
|---|---|---|---|---|---|---|
| CLASSES_NAMES_DEFAULT | yolo_detect_demo.py | none | does not apply | The program stops with an error. | starting the program again; the workspace need not be built (inferred) | Hiwonder's code |
| WIFI_AP_GATEWAY | wifi.py | none | does not apply | The value as shipped is used. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_AP_SSID | wifi.py | none | does not apply | The value as shipped is formed. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_CHANNEL and WIFI_FREQ_BAND | nothing: the line of wifi.py that would use them is switched off | none | does not apply | Nothing changes. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_LED | wifi.py | none | does not apply | The value as shipped is used. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_MODE | wifi.py | a network chosen in the phone app | A network chosen in the phone app takes precedence until KEY1 is pressed. (Hiwonder's code) | 1, the hotspot | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_STA_SSID | wifi.py | a network chosen in the phone app | A network chosen in the phone app takes precedence until KEY1 is pressed. (Hiwonder's code) | Joining fails, then the hotspot opens. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| WIFI_TIMEOUT | wifi.py | none | does not apply | The value as shipped is used. | sudo systemctl restart wifi.service; this ends a login over Wi-Fi | Hiwonder's code |
| position_dict | the four programs, which each have their own list | the first three programs have two lists each, one for ASR_LANGUAGE Chinese and one for any other language; llm_control has one list with names in both languages | The list for the language that is set; in llm_control the only list. | The program stops with an error. | starting the program again; the workspace need not be built (inferred) | Hiwonder's code |
<!-- END GENERATED -->

</details>

### More about each device name

The first table holds every name, those for cameras outside this kit included, and in its notes how the robot's rules differ from the maker's public ones. The second says what each rule looks at. The exact match and values of each rule are on
[helper scripts](../rebuild/helper-scripts.md#device-rules).

<details>
<summary>All device names: device, users and notes on each rule file</summary>

<!-- BEGIN GENERATED table file=data/software/device-names.yaml columns=device_name,device,used_by,in_container,page,origin,known_by sort=device_name -->
| Device name | Device | Used by | Visible in the container | Described on | Origin | Known by |
|---|---|---|---|---|---|---|
| /dev/astra, /dev/gemini, /dev/dabai_dcw2 and 88 more | cameras of the company Orbbec, one name for each model; none is in this kit | nothing on this robot | yes | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf | measured |
| /dev/depth_cam | depth cameras of the company Orbbec, which are not in this kit | nothing found | yes | [hardware/depth-camera.md](../hardware/depth-camera.md) | off the shelf, modified | measured |
| /dev/lidar | lidar | ldlidar_stl_ros2_node, started by lidar.launch.py | yes | [hardware/lidar.md](../hardware/lidar.md) | custom (Hiwonder) | measured |
| /dev/ring_mic | voice module with its microphones, if one is connected | the voice programs awake_node.py, wonder_echo_pro_node.py and vocal_detect; startup_check looks whether it exists | yes | [hardware/sound.md](../hardware/sound.md) | custom (Hiwonder) | measured |
| /dev/rrc | control board, its USB serial port | ros_robot_controller (the driver) in the container; button_scan.py on the computer; the maker's programs for servos and stored motions | yes | [hardware/control-board.md](../hardware/control-board.md) | custom (Hiwonder) | measured |
| /dev/usb_cam | a USB camera in place of the depth camera, for the kit without one | nothing found: the maker's settings for a USB camera open /dev/video0 instead | yes | [hardware/depth-camera.md](../hardware/depth-camera.md) | custom (Hiwonder) | measured |

- **/dev/astra, /dev/gemini, /dev/dabai_dcw2 and 88 more:** One record for all names of the file except /dev/depth_cam. A file of this name comes with Orbbec's own driver, which is also on the robot.
- **/dev/depth_cam:** The installed file has one camera more than the copy in Hiwonder's public code.
- **/dev/lidar:** The name exists also when no lidar is connected, because the port belongs to the computer. Another source says: The rule file in Hiwonder's public code (src/peripherals/scripts/lidar.rules) looks for a USB serial adapter in one of two sockets instead. With that file the name would not appear on this robot.
- **/dev/ring_mic:** The pattern in the rule asks for one more hub between the socket and the serial port. Whether the maker's voice modules have one was not tried. The kernel brings a driver for the serial chip of the six-microphone array (module ch341, ports named ttyUSB), so the CH341 driver in Hiwonder's download folder should not be needed (inferred); it would name the port ttyCH341USB instead, and the rule would then not set the access. Another source says: The rule file in Hiwonder's public code (src/peripherals/scripts/xf_mic.rules) names two exact places on the USB tree instead of two sockets.
- **/dev/rrc:** The kernel's own driver cdc_acm serves the port, so no driver has to be installed. The installed rule file is the same as the one in src/peripherals/scripts of Hiwonder's public code. A second file of that name there, in the driver's folder, does not make the name. A second line of the installed file is meant to keep the program ModemManager away from the port, but it has a stray character at its end.
<!-- END GENERATED -->

</details>

<details>
<summary>All device names: what each rule looks at, and what it can be confused with</summary>

<!-- BEGIN GENERATED table file=data/software/device-names.yaml columns=device_name,points_to,matched_by,rule_file,access,can_be_confused_with,known_by sort=device_name notes=no -->
| Device name | Points to | Matched by | Rule file | Access | Can be confused with | Known by |
|---|---|---|---|---|---|---|
| /dev/astra, /dev/gemini, /dev/dabai_dcw2 and 88 more | None was there on 2026-12-29. | vendor and product ID of each camera model | /etc/udev/rules.d/99-obsensor-libusb.rules on the computer | mode 0666, group video | none known | measured |
| /dev/depth_cam | Not there on 2026-12-29. | vendor and product ID of five Orbbec cameras | /etc/udev/rules.d/99-obsensor-libusb.rules on the computer | mode 0777 | The ROS topics that begin with /depth_cam, which come from the camera of this kit and have nothing to do with this name. | measured |
| /dev/lidar | /dev/ttyTHS1, a serial port of the computer itself (not USB); the number does not change | the kernel's name of the port, ttyTHS1 | /etc/udev/rules.d/lidar.rules on the computer | mode 0666, group dialout | none known | measured |
| /dev/ring_mic | Not there on 2026-12-29: no voice module was connected. By the rule, a serial port on USB. | the USB socket: a serial port behind socket 3 or 4 of the computer's USB hub | /etc/udev/rules.d/xf_mic.rules on the computer | mode 0666, group dialout, for ports the kernel names ttyUSB and a number | Any other USB serial device behind a further hub in socket 3 or 4. The control board, which is in socket 3 itself, does not match. | measured |
| /dev/rrc | /dev/ttyACM0 on 2026-12-29; the number can change | the kind of device only: any USB serial port that the kernel names ttyACM and a number | /etc/udev/rules.d/99-ttyACM0.rules on the computer | mode 0777, group users | Any other USB device that appears as ttyACM, for example a second controller board: the name then leads to the one that was found last (inferred). | measured |
| /dev/usb_cam | Not there on 2026-12-29: the depth camera is in this socket and is not a video device for the kernel. | the USB socket: a video device directly in socket 1 of the computer's USB hub | /etc/udev/rules.d/99-usb-cam.rules on the computer | mode 0777 | none known | measured |
<!-- END GENERATED -->

</details>

**Next:** [accounts and security](accounts-and-security.md) for the passwords, the last things to set up, or [ROS 2 parameters](../api/ros2-parameters.md) to change a value inside one program.

## Open questions

The gaps do not stop you from changing a setting. They mean that the effect of a change, and of a missing file, is mostly read from code, so keep a copy of each file before you touch it. Leave the two files with which the computer starts, `extlinux.conf`
and `fstab`, alone: what a mistake in them does was not tried. Only the card's copy of `extlinux.conf` is known to be harmless, because the computer starts without it.

<!-- BEGIN GENERATED unknowns files=data/software/settings.yaml,data/software/device-names.yaml -->
**Read it from the robot while it is switched on** (2)

- `data/software/settings.yaml` audiodriver, libgl-always-software, value if missing

**Look it up in the part maker's documents** (1)

- `data/software/settings.yaml` nvpmodel-conf, value if missing

**Cannot be found without special equipment** (1)

- `data/software/settings.yaml` fstab, value if missing: not tried
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Environment variables:** list the variables that a program started at power-on really has, and compare them with those of a shell opened by hand.
- TODO(robot-on): **Stable device names:** plug in the voice module and enter the device name it gets.
- TODO(robot-on): **Stable device names:** on the maker's system, change a rule that gives a name, apply it with the two `udevadm` commands, and record whether the name follows; only a rule for the rights of a USB device was tried.
- TODO(robot-on): **How to change a setting:** test the commands that show the value now in use, the settings files, and what each device name points to.
- TODO(ask-maker): which switches differ in the other kits and in the editions with another computer.
- TODO(robot-on): **How to change a setting:** with the body and the arm supported, note the start time of `start_app_node.service` (`systemctl status`), press Save and then Apply in the Tool without a change, and read the time again. It shows whether Apply does anything.
- TODO(robot-on): **What the maker's manual has you change:** from a second computer on the same network run `ros2 topic list` with `ROS_DOMAIN_ID` 14 and then 12; only 14 should show the robot's topics.
- TODO(robot-on): **How to change a setting:** change one switch, start the programs again with the body and the arm on a support, because the joints move, and enter what a new shell prints before and after.
- TODO(not-findable): **Settings files:** what the computer does when `extlinux.conf` is missing in the built-in memory. A trial can leave it unable to start, and writing that memory again was never tried.
- TODO(saved-files): **Settings files:** enter the maker's settings program (`/home/ubuntu/software/tool`) in `data/components.yaml`.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>15 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>17 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/large_models/large_models/large_models/agent_process.py ASR_LANGUAGE
  - src/large_models/large_models/large_models/tts_node.py ASR_MODE
  - src/large_models/large_models/launch/vocal_detect.launch.py ASR_MODE
  - src/example/example/yolo_detect/yolo_detect_demo.py (the list is missing)
  - src/peripherals/scripts/99-ttyACM0.rules
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, class Board
  - src/peripherals/launch/lidar.launch.py
  - src/peripherals/launch/include/ld19.launch.py
  - src/peripherals/launch/joystick_control.launch.py, init
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py
  - src/example/example/rgbd_example/include/prevent_falling_node.py save_yaml_data
  - src/large_models/large_models/large_models/agent_process.py ASR_MODE
  - src/peripherals/scripts/99-obsensor-libusb.rules

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.7.1
- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) ([details](../overview/references.md#maker-manual-chapter-5)): section 5.2.2.4
- [Hiwonder's manual, chapter 6](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/6_ROS+OpenCV_Course.html) ([details](../overview/references.md#maker-manual-chapter-6)): section 6.1
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8))
  - sections 8.4.2, 8.5.3 and 8.6.3
  - page 26
  - page 30
  - page 24
- [Hiwonder's manual, chapter 9](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/9_Voice_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-9)): section 9.2
- [Hiwonder's manual, chapter 10](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/10_Movelt_&_Gazebo_Simulation.html) ([details](../overview/references.md#maker-manual-chapter-10)): section 10.2.3
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11)): section 11.2.1
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) ([details](../overview/references.md#maker-simulation-settings-file))
  - line 22
  - lines 4 to 33
- [Hiwonder's six-microphone lesson](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#Voice%20Control%20Basic%20Lesson%20%28Ring%20Microphone%20Array%29.pdf) ([details](../overview/references.md#maker-ring-microphone-lesson)): page 26
- [CH341 Linux driver](https://drive.google.com/drive/folders/1Ib3wfkAgFY-vOEgbZ7Meo_GLffUSkEJT#CH341SER_LINUX.ZIP) ([details](../overview/references.md#wch-ch341ser-linux-source)): file ch341.c, the table of USB ids and the port name
- [WonderEcho Pro command words](https://drive.google.com/drive/folders/1uPCn1fHNMGI6yQcPxhgbKaGdD7EqH3RN#Command%20Word%20Broadcast%20Protocol%20English%20Template.xlsx) ([details](../overview/references.md#maker-wonderecho-pro-command-words))
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
  - topic "The ROS_DOMAIN_ID"
  - topic "The ROS_LOCALHOST_ONLY variable"
- [Fast DDS manual](https://fast-dds.docs.eprosima.com/en/2.6.x/) ([details](../overview/references.md#eprosima-fast-dds-documentation))
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](../overview/references.md#eprosima-fast-dds-shared-memory-documentation)): section "Shared Memory Transport", default of segment_size

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
