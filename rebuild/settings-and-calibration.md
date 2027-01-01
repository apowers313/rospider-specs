<!--
title: Settings and calibration
description: "Every stored setting and every calibration of the robot -- where each one lives, its form, who reads it and when, the values of the examined robot as an example, how to measure your own, and tests."
part: rebuild
status: draft
order: 40
group: Settings, files and tools
-->
# Settings and calibration

Settings and calibrations are the numbers that a rebuilt robot needs besides its programs. A setting, such as the name of the lidar's port, is the same on every robot of this kind, so you copy it. A calibration, such as the zero of a servo, is true for one robot only, so you measure it on yours. The robot's programs read most of these numbers once, when they start, and a missing file can keep all of them from starting. To walk, the robot needs only the settings and the servo zeros. The other calibrations decide how well single programs sense, see and grip, so they can wait.

This page rests on the settings files of the examined robot, on the programs that read and write them (read, not run), and on the parameters that the running robot printed. None of the calibrations was tried on a robot. Numbers that belong to the examined robot are examples to compare yours with.

Read first: [ROS 2 set-up](ros-setup.md), which sets up the shell in which all commands here are typed.

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->
<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

## How a stored number reaches a moving robot

The drawing shows the places in which the robot keeps numbers, and who takes them up. The longest way leads through a *launch file*, a script that starts programs and hands them their settings.

```mermaid
flowchart TB
  T["Switches<br/>.typerc"] -->|"choose folders<br/>and devices"| L["Launch file"]
  Y["Settings files<br/>in the workspace"] -->|"one file for<br/>one program"| L
  L -->|"parameters,<br/>at the start"| P["Robot program"]
  C["Color limits<br/>lab_config.yaml"] -->|"opened by the<br/>program itself"| P
  D["Lens values<br/>inside the depth camera"] -->|"when its<br/>driver starts"| P
  F["Ranges and filters<br/>in the control board"] -->|"shape the<br/>readings"| P
  P -->|"position"| S["Servo<br/>adds its stored offset"]
  S --> J["Joint"]
```

Follow the distance from the camera to the floor, which the example `prevent_falling` needs to notice an edge. The number, `0.32` meters, stands in the file `plane_distance.yaml`. The file lies in the *workspace*, the folder `/home/ubuntu/ros2_ws` that holds the maker's programs. The launch file `prevent_falling.launch.py` first looks at the switch `need_compile`, which says from which of two folders settings are taken. It then hands the file's path to the program. ROS 2 reads the file and gives the program a *parameter*, a named setting, `plane_distance`. The program reads the parameter once, at its start, and compares each depth picture with it.

Some numbers never pass a launch file. A few programs open a file of their own, as with the colors. A servo adds its offset, a small correction of its zero, inside itself.

This has four consequences:

- **A changed file does nothing until its program starts again.**
- **A number set in a running program is lost when the program ends.** This is what `ros2 param set` does.
- **A wrong path is hard to notice.** ROS 2 only prints a warning, and the program goes on without the number.
- **Measuring is not always storing.** Started with `debug:=true`, some examples measure their number anew, but three of them, `prevent_falling` among them, [save it where their launch file does not look](../api/maker-applications.md#three-depth-camera-examples-do-not-use-the-calibration-they-save).

How this is known: Hiwonder's code; the warning from the source of [launch_ros](../overview/references.md#ros2-launch-ros-source).

## What you need

To copy the settings you need only a computer. The other things are for the calibrations.

| Thing | For |
|---|---|
| the finished [ROS set-up](ros-setup.md), [launch tree](launch-tree.md) and programs | everything here |
| straightedge, square, plumb line | servo zeros |
| a level floor, and a wall or a box with a square | motion sensor |
| a second person | motion sensor |
| Python with `numpy` and `PyYAML`, both in the [container](../software/container.md) | the test programs below |

The light, the ground and the colored blocks for the camera are listed on [camera calibrations](camera-calibrations.md#what-you-need).

How this is known: from the procedures on this page and on the pages that it links to.

## Where every setting is kept

The robot has no single place for its numbers. This table sorts them into ten kinds: find the kind, then follow the link in the last column, which has it in full.

| Kind | Stored in | Read | Copy or measure | In full on |
|---|---|---|---|---|
| Switches (12, one of them not set) | `/home/ubuntu/ros2_ws/.typerc` in the container | when a shell opens | copy | [form](ros-setup.md#homeubunturos2_wstyperc), [meaning](../software/configuration.md#the-makers-switches) |
| Other variables | the shell files and the container's own settings | when a shell opens; when the container is made | copy | [shell files](ros-setup.md#the-four-shell-files), [variables](../software/configuration.md#environment-variables) |
| ROS parameters | launch files and YAML files in `/home/ubuntu/ros2_ws/src` | when a program starts | copy | [parameters](../api/ros2-parameters.md) |
| Servo number, limits, offset | each servo | at each move | copy numbers and limits; measure the offset | [servo set-up](servo-setup.md#what-each-servo-stores) |
| Ranges and filters of motion sensor, battery, gamepad | the control board's program | at power-on | copy | [firmware for the devices](control-board-firmware-devices.md#motion-sensor) |
| Lens values and depth correction of the depth camera | the camera | when its driver starts | comes with the camera; check it with a wall | [lenses](camera-calibrations.md#lenses) |
| Color limits | `/home/ubuntu/software/lab_tool/lab_config.yaml` | when a program starts | start from the examined robot's, then adjust | [colors](camera-calibrations.md#color-limits) |
| Distances, places in the picture, sensor correction | YAML files in the workspace | when a program starts | measure | [motion sensor](#motion-sensor), [camera calibrations](camera-calibrations.md) |
| Settings written as Python: servo, direction and center of each leg joint; names of the language models | two modules, both called `config.py`, in the packages `kinematics` and `large_models` | when a program imports them | copy; your own keys for the language models | [leg joints](walking-program-leg-geometry.md), [language models](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig) |
| Numbers inside programs: places on the map, corrections of the grip | the Python file of each program | when the program starts | enter your own places; correct the grip by measurement | [places](../software/configuration.md#single-entries-in-other-files), [corrections](camera-calibrations.md#corrections-written-into-programs) |

So four kinds hold something to measure: the servos' offsets, the color limits, the YAML files with distances, places and the sensor correction, and the numbers inside programs. The battery's voltage looks like a fifth, but the original [does not calibrate it](control-board-firmware-devices.md#battery). Network, device names, power mode, time zone and Docker belong to the computer and are on [computer system image](computer-system-image.md) and [device rules](helper-scripts.md#device-rules).

How this is known: measured, from the files and from readings of 2026-12-28 and 2026-12-29; the settings of the control board from the maker's firmware file.

## The form of a settings file

Most of the files in the workspace share one form, so you can write any of them from a table of keys and values. This is the file from the example above, whole:

```yaml
/**:
  ros__parameters:
    plane_distance: 0.32
```

At the top stands the name of the program's *node*, which is the program as ROS 2 knows it. `/**` means "any node", so the file fits whatever the node is called. Only the navigation files [name each node](mapping-and-navigation-setup.md). `imu_calib.yaml`, `lab_config.yaml` and `camera_info.yaml` have forms of their own, because ROS 2 does not hand them over as parameters.

### Keys and types

A program gets the wrong number, or none, if the key or the type differs. Two rules cover the files here; more are on [file formats](file-formats.md#rules-for-all-text-files).

- **A key with dots is written as nested levels.** `servo.id19` becomes `servo:` and below it `id19:`.
- **The type counts.** `1` is a whole number, `1.0` is not, `false` is a truth value, and `"01"` in quotation marks is text. A program written in C++ refuses the wrong type.

Write a very small number as `1.0e-9`, with point and sign. The original's `ekf.yaml` has `1e-9`, which ROS 2 reads as a number but PyYAML, Python's reader, as text. A program that loads that file and stores it again spoils it.

### Which value wins

A launch file gives a node a list: first the settings file, then single values. The later entry wins. So `debug`, which every example takes as a launch argument, is never read from the file.

What launch files hand to the programs that you start by hand is gathered on [settings of programs started by hand](settings-and-calibration-programs-by-hand.md).

For three files the launch file does more than hand on a path. It reads the file and passes on a changed copy, so the launch fails if the file is missing. In `ekf.yaml` it replaces the text `namespace/`, in `init_pose.yaml` the name of the motion, and in `slam.yaml` the names of the three frames, but not that of the scan topic.

### Which folder is read

The workspace holds each settings file twice: in its source folder and in the built workspace. The switch `need_compile` chooses between them.

| `need_compile` | Folder |
|---|---|
| `False`, as delivered | `/home/ubuntu/ros2_ws/src/<package>/config/`, with `driver/` before `controller` and `servo_controller` |
| `True` | the package's `share` folder in the built workspace, where each package's `setup.py` puts everything from `config` |

Two readers always take the built workspace: `automatic_pick.launch.py` of `large_models_examples` with its `automatic_pick_roi.yaml`, and the USB camera's driver with `camera_info.yaml`. The original does not notice, because it is [built with links](../software/ros2-workspace.md#building-the-workspace), which makes both places the same file. If you build without `--symlink-install`, a grip that this program measures is never read.

### When a program writes a file

The maker's programs write over the old file and make no copy of it. They use the function `save_yaml_data` of the maker's [library](maker-libraries.md), which is `yaml.dump` of PyYAML with its standard settings. So the keys come out in the order of the alphabet, a list has one `- number` a line, and remarks are lost.

Everything in the file is read first and written back. The files for distances and for the waste cards are the exception: they are made new with their one key.

The settings files under `/home/ubuntu` in the container belong to the user `ubuntu`, as whom the programs in the container run. `.typerc`, `.robotrc` and the `.zshrc` files have mode 0644, `lab_config.yaml` 0664. The mode does not matter as long as `ubuntu` may write.

How this is known: the files and Hiwonder's code; owner and mode measured.

## Every settings file

Use these lists to check that your robot has every file. They are sorted by where a file lies, because that decides what you must back up: files inside the container are lost when it is [made again](../software/container.md#what-survives).

### What happens without a file

A file that matters shows its absence in one of four ways. The effects below were read from the programs' code and not tried.

- **None of the robot's programs start.** This is so without `.typerc`, `ekf.yaml` or `init_pose.yaml`, because a launch file stops with an error. Without one of the other shell files, `.robotrc` and the two `.zshrc`, a shell has no ROS commands.
- **One part of the robot is dead.** Without `servo_controller.yaml` the servo program (`/controller_manager`) has no joints, so no servo moves. Without the `config.py` of the leg joints no leg moves. Without `imu_calib.yaml` the topics `/imu_corrected` and `/imu` stay silent.
- **One program ends at its start.** This happens to the programs that look for colors without `lab_config.yaml`, and to two examples without their regions of the picture.
- **The program starts and fails later.** The examples with a distance or a grip place do this, so watch for the warning that a path is not a file.

Navigation belongs to the third group. Its launch files load the programs into one shared process, and to do that the launch system opens `nav2_params.yaml` and the path follower's file itself. If one is missing, the whole launch stops with an error.

Two files are missed without any error message, only with the same warning. Without `lidar_filters_config.yaml` every scan is passed on unchanged, so `/scan` also holds readings nearer than 0.2 m. Without the two files of a USB camera its pictures still come, but all lens values are zero.

### Files in the container

Keep a copy of these files outside the container. The shell files lie at the top of the workspace and in the home folder, two files lie under `/etc`, and all others in the workspace's folder `src`.

<details>
<summary>34 settings files in the container: folder, reader, and what happens without the file</summary>

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,set_in,read_by,value_if_missing where=kind:settings-file,survives_new_container:no sort=name notes=no -->
| Setting | Set in | Read by | If it is missing |
|---|---|---|---|
| .robotrc | /home/ubuntu/ros2_ws/.robotrc in the container | the workspace's .zshrc | A shell has no ROS commands and none of the switches. |
| .typerc | /home/ubuntu/ros2_ws/.typerc in the container | the workspace's .robotrc, which every new zsh shell of the container reads; the maker's settings program, which also writes it | A new shell reports the missing file and has none of the switches, and the robot's programs do not start: the first launch file asks for need_compile and stops with an error. (Hiwonder's code) |
| .virtualrc | /home/ubuntu/ros2_ws/.virtualrc in the container | nothing that was found on the robot | Nothing changes on this robot. |
| .zshrc (home folder) | /home/ubuntu/.zshrc in the container | zsh, when a shell is opened; start_node.sh, before it starts the launch file | A shell has no ROS commands and none of the switches. |
| .zshrc (workspace) | /home/ubuntu/ros2_ws/.zshrc in the container | the .zshrc of the home folder | A shell has no ROS commands and none of the switches. |
| automatic_pick_roi.yaml | /home/ubuntu/ros2_ws/src/example/config/automatic_pick_roi.yaml in the container | automatic_pick.launch.py and intelligent_pick.launch.py of the package example; automatic_pick.launch.py and the program llm_control of the package large_models_examples, from that package's own file | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The order to pick or place then fails, because the program asks for the first of two missing numbers. llm_control uses 292, 370 and 305, 325 instead. (inferred) |
| automatic_transport_roi.yaml | /home/ubuntu/ros2_ws/src/large_models_examples/config/automatic_transport_roi.yaml in the container | automatic_transport.launch.py | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The order to pick or place then fails. (inferred) |
| bridge_plane_distance.yaml | /home/ubuntu/ros2_ws/src/example/config/bridge_plane_distance.yaml in the container | cross_bridge.launch.py | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The first comparison with the missing number then ends the thread that commands the walk, so the robot stands. (inferred) |
| calibrate_params.yaml | /home/ubuntu/ros2_ws/src/driver/controller/config/calibrate_params.yaml in the container | odom_publisher.launch.py names it for the program odom_publisher, which it does not start | Nothing changes, because the program that would read it is not started. (inferred) |
| call.bnf | /home/ubuntu/ros2_ws/src/xf_mic_asr_offline/config/call.bnf in the container | the offline speech recognition for the six-microphone array, in the package xf_mic_asr_offline | The program voice_control starts, but no order is ever recognized. (Hiwonder's code) |
| camera_info.yaml | /home/ubuntu/ros2_ws/src/peripherals/config/camera_info.yaml in the container | usb_cam, through camera_info_url, from the built workspace | The driver warns that it did not find the calibration file and sends pictures all the same. Its lens message then holds only the size of the picture, and all lens values are zero. (inferred) |
| color_sorting_roi.yaml | /home/ubuntu/ros2_ws/src/example/config/color_sorting_roi.yaml in the container | nothing | Nothing changes: nothing reads it. (inferred) |
| config.py (language models) | /home/ubuntu/ros2_ws/src/large_models/large_models/large_models/config.py in the container | the programs of the packages large_models and large_models_examples | Every program that uses a language model ends at its import. The normal start uses none of them. (inferred) |
| config.py (leg joints) | /home/ubuntu/ros2_ws/src/driver/kinematics/kinematics/config.py in the container | the package kinematics, and through it the walking program | The walking program ends at its import, so no leg moves. (inferred) |
| config.xml | /etc/cyclonedds/config.xml in the container | Cyclone DDS, through CYCLONEDDS_URI | Nothing changes on this robot. |
| custom_csrt.xml | /home/ubuntu/ros2_ws/src/example/example/opencv_example/include/custom_csrt.xml in the container | nothing | Nothing changes: nothing reads it. (inferred) |
| ekf.yaml | /home/ubuntu/ros2_ws/src/driver/controller/config/ekf.yaml in the container | controller.launch.py, for the node /ekf_filter_node | The launch file stops with an error when it makes its copy of the file, so the robot's programs do not start. (inferred) |
| garbage_classification_roi.yaml | /home/ubuntu/ros2_ws/src/example/config/garbage_classification_roi.yaml in the container | garbage_classification.launch.py | The program ends with an error at its start, because it asks for the region by name. (inferred) |
| imu_calib.yaml | /home/ubuntu/ros2_ws/src/peripherals/config/imu_calib.yaml in the container | imu_filter.launch.py, for the node /imu_calib | The node /imu_calib reports that the calibration could not be loaded and ends. Nothing arrives on /imu_corrected and /imu. (inferred) |
| init_pose.yaml | /home/ubuntu/ros2_ws/src/driver/controller/config/init_pose.yaml in the container | init_pose.launch.py | The launch file stops with an error when it makes its copy of the file, so the robot's programs do not start. (inferred) |
| lidar_filters_config.yaml | /home/ubuntu/ros2_ws/src/peripherals/config/lidar_filters_config.yaml in the container | lidar.launch.py, for the node /scan_to_scan_filter_chain | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The chain is then without a filter and passes every scan on unchanged, so /scan also holds the readings nearer than 0.2 m. (inferred) |
| line_follow_clean_roi.yaml | /home/ubuntu/ros2_ws/src/example/config/line_follow_clean_roi.yaml in the container | nothing | Nothing changes: nothing reads it. (inferred) |
| mapping_rules.yaml | /home/ubuntu/ros2_ws/src/interfaces/mapping_rules.yaml in the container | nothing on the robot; the ROS program ros1_bridge would, when it is built | The package interfaces does not build, because its CMakeLists.txt installs the file. Take that line and the one in package.xml out and nothing is missed. (inferred) |
| nav2_controller_dwb.yaml | /home/ubuntu/ros2_ws/src/navigation/config/nav2_controller_dwb.yaml in the container | navigation_base.launch.py, when its argument use_teb is anything but true | With use_teb:=false navigation does not start, as without nav2_params.yaml. Otherwise nothing changes. (inferred) |
| nav2_controller_teb.yaml | /home/ubuntu/ros2_ws/src/navigation/config/nav2_controller_teb.yaml in the container | navigation_base.launch.py, while its argument use_teb is true (the default) | Navigation does not start, as without nav2_params.yaml. (inferred) |
| nav2_params.yaml | /home/ubuntu/ros2_ws/src/navigation/config/nav2_params.yaml in the container | the launch files for navigation | Navigation does not start: the launch system opens the file itself when it loads the programs into their shared process, and stops with an error. Everything that the same launch file had started ends with it. (inferred) |
| object_classification_plane_distance.yaml | /home/ubuntu/ros2_ws/src/example/config/object_classification_plane_distance.yaml in the container | object_classification.launch.py and object_volume_measurement.launch.py | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The arm goes to its pose, and the first calculation with the missing number fails. (inferred) |
| object_volume_measurement_plane_distance.yaml | /home/ubuntu/ros2_ws/src/example/config/object_volume_measurement_plane_distance.yaml in the container | nothing; the volume example only writes it | Nothing changes: nothing reads it. (inferred) |
| plane_distance.yaml | /home/ubuntu/ros2_ws/src/example/config/plane_distance.yaml in the container | prevent_falling.launch.py | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The first comparison with the missing number then ends the thread that commands the walk, so the robot stands. (inferred) |
| roi.yaml | /home/ubuntu/ros2_ws/src/example/config/roi.yaml in the container | color_detect_node.launch.py | The program ends with an error at its start, because it asks for the regions by name. (inferred) |
| servo_controller.yaml | /home/ubuntu/ros2_ws/src/driver/servo_controller/config/servo_controller.yaml in the container | servo_controller.launch.py, for the nodes /controller_manager and /servo_manager | The program starts all the same: ROS prints a warning that the path is not a file and leaves the settings out. The servo program then has no joints and most likely ends with an error, so no servo moves. (inferred) |
| slam.yaml | /home/ubuntu/ros2_ws/src/slam/config/slam.yaml in the container | slam_base.launch.py, for slam_toolbox | The launch file stops with an error when it makes its copy of the file, so no map is made. (inferred) |
| sources.list | /etc/apt/sources.list in the container | the package tool apt in the container | apt finds no Ubuntu packages. |
| usb_cam_param.yaml | /home/ubuntu/ros2_ws/src/peripherals/config/usb_cam_param.yaml in the container | usb_cam.launch.py, which starts only when DEPTH_CAMERA_TYPE is not aurora | The program starts all the same: ROS prints a warning that the path is not a file and uses the driver's defaults. Device, size and rate are the same, so pictures still come. But the frame is called default_cam, the brightness is set to 50, and all lens values are zero. (inferred) |
<!-- END GENERATED -->

</details>

What each file does is on [configuration](../software/configuration.md#settings-files). The workspace also holds [views of `rviz2`](#views-of-rviz2), [four maps](mapping-and-navigation-setup.md) and the descriptions of the detection models, which come with the models.

Four more places of the container hold settings that no program of the normal start needs:

| File | What it is | Without it |
|---|---|---|
| `/etc/environment` | [search path, sound and screen](helper-scripts.md#set-up-files-outside-the-chain) for a login | nothing changes, because the maker's scripts never log in |
| `ros2.list` and `nodesource.list` in `/etc/apt/sources.list.d`, and one line for Gazebo, whose file name was not recorded | the [package sources](../evidence/2026-12-29-computer-and-container/container-package-sources.txt) besides Ubuntu's | `apt` finds no newer packages of ROS 2, Gazebo and Node.js |
| `/etc/sysctl.d/10-cyclone-max.conf` | came with the unused `config.xml`; its content was [not read](ros-setup.md#open-questions) | nothing changes, because the robot does not use Cyclone DDS (inferred) |
| `/home/ubuntu/large_models/config.py` | [addresses and keys](large-model-demonstrations.md#the-settings-file) for the demonstrations in that folder | the demonstrations that use an online service end at their import |

### Files in the shared folder

Two files lie in a folder that the computer shares with the container, so they survive a new container:

<!-- BEGIN GENERATED table file=data/software/settings.yaml columns=name,set_in,read_by where=kind:settings-file,survives_new_container:yes sort=name notes=no -->
| Setting | Set in | Read by |
|---|---|---|
| config.ini | /home/ubuntu/software/collect_picture/config.ini on the computer and, through the shared folder, in the container | the maker's picture collector, which also writes it |
| lab_config.yaml | /home/ubuntu/software/lab_tool/lab_config.yaml on the computer and, through the shared folder, in the container | the maker's programs that look for colors; lab_tool writes it |
<!-- END GENERATED -->

`lab_config.yaml` is the one that you need from the first day. The programs that look for colors end with an error at their start if it is missing, among them `/line_following` and `/intelligent_kick`, which start at power-on (inferred). The color tool `lab_tool` writes a new file when it does not find one, but with other limits and without yellow (inferred). The program `automatic_transport` uses limits of its own (inferred).

Without `config.ini` the three fields in the picture collector's window are empty at the start. The program writes a new file when you store (inferred).

A third file there, `/home/ubuntu/software/.zshrc`, only makes [typing in a shell easier](helper-scripts.md#set-up-files-outside-the-chain). No program that was read names it, so leave it out.

### Files of the computer

The last group belongs to the computer's own system, outside the container. Most come with the system or with a part's driver. The first two rows are the ones that you must write yourself, because without them the robot's programs find neither the control board nor the lidar. `udev` is the program that names devices and sets their access rights.

| File | Read by | If it is missing |
|---|---|---|
| `/etc/udev/rules.d/99-ttyACM0.rules` | `udev`, when the control board appears | no `/dev/rrc`, so the board driver does not find the control board |
| `/etc/udev/rules.d/lidar.rules` | `udev`, at the start | no `/dev/lidar`, so the lidar's driver has no port |
| `/etc/udev/rules.d/99-deptrum-libusb.rules` | `udev` | a program without administrator rights cannot open the camera (inferred) |
| `/etc/udev/rules.d/xf_mic.rules`, `99-usb-cam.rules` | `udev` | no `/dev/ring_mic` for a voice unit, no `/dev/usb_cam` for a USB camera; the robot runs without both |
| `/etc/udev/rules.d/91-odrive.rules`, `99-obsensor-libusb.rules` | `udev` | nothing changes on this robot |
| `/etc/docker/daemon.json` | Docker | Docker uses its built-in settings |
| `/boot/extlinux/extlinux.conf` in the **built-in memory** | the start-up program U-Boot | the computer most likely does not start from the card (inferred, not tried) |
| the same file on the card | nothing on this robot (inferred) | nothing changes: the computer [starts from a card without it](../software/storage-and-boot.md#what-starts-from-where) |
| `/etc/fstab` | `systemd`, at the start | no swap file; the system partition is named to the kernel already, so the computer most likely starts all the same (inferred, not tried) |
| `/etc/hostname`, `/etc/hosts`, `/etc/default/locale` | the system, at the start and at a login | the computer has another name, or programs speak English in its simplest form; the robot's programs do not mind (inferred) |
| `/etc/localtime` | every program on the computer | UTC is used |
| `/etc/nvpmodel.conf` | `nvpmodel.service`, and the command `nvpmodel` | not known; it comes with NVIDIA's system, so nobody has to write it |
| `/home/ubuntu/wifi_manager/wifi_conf.py` | `wifi.py` | the robot opens its hotspot |

### Where the keys of each file are

With the list of files complete, you need what stands in each. The small files with distances, grips and regions are on [camera calibrations](camera-calibrations.md). The others:

| File | Keys on |
|---|---|
| `servo_controller.yaml` | [servo program](servo-program.md#settings-file) |
| `init_pose.yaml` | [stored motions](stored-motion-files.md#the-start-pose) |
| `ekf.yaml` | [launch tree](launch-tree.md#the-position-filter) |
| `lidar_filters_config.yaml` | [range filter](lidar-and-camera-integration.md#settings-of-the-range-filter) |
| `usb_cam_param.yaml` | [sensors](../hardware/sensors.md#the-usb-cameras-driver) |
| `slam.yaml`, `nav2_params.yaml`, `nav2_controller_teb.yaml`, `nav2_controller_dwb.yaml` | [mapping and navigation](mapping-and-navigation-setup.md) |
| `imu_calib.yaml` | [small devices](small-devices-integration.md#the-correction-program-and-its-file) |
| `camera_info.yaml` | [camera calibrations](camera-calibrations.md#lenses) |
| `.typerc` and the three shell files | [ROS 2 set-up](ros-setup.md#the-four-shell-files) |
| `call.bnf` | [file formats](file-formats.md#grammar-of-the-spoken-commands) |
| `config.ini` | [file formats](file-formats.md#settings-of-the-picture-collector) |
| the two modules `config.py` | [leg joints](walking-program-leg-geometry.md#angles-to-servo-positions), [language models](maker-libraries-voice-helpers.md#shared-settings-large_modelsconfig) |
| `config.xml` | [ROS 2 set-up](ros-setup.md#the-unused-file-for-cyclone-dds) |
| device rules | [helper scripts](helper-scripts.md#device-rules) |
| `daemon.json`, `extlinux.conf`, `fstab`, name and language of the computer | [computer system image](computer-system-image.md) |
| `wifi_conf.py` | form on [file formats](file-formats.md), lines on [network](../software/network.md#network-settings), the hotspot's password on [accounts](../software/accounts-and-security.md#2-change-the-hotspots-password); all lines for joining your own network are named in the [manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.4.2.2 |

### Files that nothing uses

A rebuild may leave out four of the files above: `color_sorting_roi.yaml`, `line_follow_clean_roi.yaml`, `custom_csrt.xml` and `calibrate_params.yaml`. A fifth, `mapping_rules.yaml`, is not used either, but the package `interfaces` installs it. So take the line out of its `CMakeLists.txt` and `package.xml` together with the file, or the package does not build (inferred).

`calibrate_params.yaml` can mislead you, because its two factors look like a correction of the robot's estimate of its own movement, the topic `/odom`. They would serve the program `odom_publisher`, but the line that starts it is switched off in the launch file. `/odom` comes from the [position filter](launch-tree.md#the-position-filter) alone and has no such factors.

<details>
<summary>What stands in calibrate_params.yaml, custom_csrt.xml and mapping_rules.yaml</summary>

The two factors of `calibrate_params.yaml`, which no program reads or writes on the robot:

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,meaning where=group:odometry -->
| Key | Value on the examined robot | Meaning |
|---|---|---|
| linear_correction_factor | 1.5 | Meant to scale the distance that the program works out from the commands. |
| angular_correction_factor | 1.05 | Meant to scale the turning that the program works out from the commands. |
<!-- END GENERATED -->

`custom_csrt.xml` is in OpenCV's storage form, with one node `my_object`. In spite of its name its keys are those of the MedianFlow tracker: `pointsInGrid` 20, `winSize` 3 3, `maxLevel` 5, `termCriteria_maxCount` 20, `termCriteria_epsilon` 0.3, `winSizeNCC` 30 30 and `maxMedianLengthOfDisplacementDifference` 10. The 401 bytes have OpenCV's own layout: two blanks before each key, each of the two pairs on a line of its own after four blanks with its closing mark directly behind it, the last number written `10.`, the end of `my_object` on the line of the last key, and an empty line at the end.

`mapping_rules.yaml` is meant for `ros1_bridge`, a bridge to ROS 1 that the robot does not have. It pairs the messages `ObjectInfo`, `ObjectsInfo`, `Points`, `PixelPosition` and `Point2D`, in this order, with those of the same names in the maker's ROS 1 package `hiwonder_interfaces`. It is a list with one entry a message. Each entry has four keys: `ros1_package_name`, `ros1_message_name`, `ros2_package_name` (`interfaces`) and `ros2_message_name`, in this order. To reach the original's 729 bytes and its hash, write the `-` of each entry on a line of its own, the four keys below it after two blanks, and each value in single quotation marks.

</details>

### Views of rviz2

The files of the viewer `rviz2` are settings too, but only for a person at a screen. No robot program reads them, so make them last or not at all. Eight show maps and navigation and are on [maps and views](mapping-and-navigation-maps-and-views.md#views). Three show the robot model and the sensors and are on [views on a screen](launch-tree-views.md#the-view-files).

One detail is not there: where that page gives scan points of 3 pixels, the file also holds a size of 0.01 m. And do not search for `transport_dietitianl.rviz`, which a launch file for transport names, because [it does not exist](../api/ros2-launch-files.md).

How this is known: Hiwonder's code and the files, read; for "nothing uses", a search of the whole workspace for each file name. Effects of a missing file are inferred from the code, but that of `.typerc` stands in it directly.

## Parameters at power-on

Files can be complete and still hold a wrong number. The settings are right when your programs hold the same parameters as the original's. So print them all from the running robot, and compare them with the print of the examined robot, [ros-parameters.txt](../evidence/2026-12-29-computer-and-container/ros-parameters.txt).

### Compare yours with the original's

Save this program as `compare_parameters.py`. It reads two prints and shows each value of the first that the second lacks or has differently:

```python
import re, sys, yaml

def read(path):
    nodes = {}
    for block in re.split(r"^##### ", open(path).read(), flags=re.M)[1:]:
        name, _, text = block.partition("\n")
        if not text.lstrip().startswith("/"):
            continue                                    # this node gave nothing
        for node, inner in yaml.safe_load(text).items():
            nodes[node] = flat(inner["ros__parameters"])
    return nodes

def flat(tree, before=""):
    out = {}
    for key, value in tree.items():
        if isinstance(value, dict):
            out.update(flat(value, before + key + "."))
        else:
            out[before + key] = value
    return out

want, have = read(sys.argv[1]), read(sys.argv[2])
print(len(want), "nodes,", sum(map(len, want.values())), "values expected")
for node in sorted(want):
    if node not in have:
        print("no answer from", node)
        continue
    for key in sorted(want[node]):
        a, b = (side[node].get(key, "missing") for side in (want, have))
        if repr(a) != repr(b):
            print(node, key, "expected", str(a)[:60], "found", str(b)[:60])
```

Print yours in [a shell in the container](../api/ros2-basics.md#get-a-shell) while the robot's programs run. The commands only read, and nothing moves:

```sh
for n in $(ros2 node list | sort -u); do echo "##### $n"; timeout 20 ros2 param dump "$n" 2>&1; done > mine.txt
python3 compare_parameters.py ros-parameters.txt mine.txt
```

It first says `26 nodes, 387 values expected`. On a faithful copy only these lines may follow:

- `robot_description` of `/robot_state_publisher`, because the published print leaves the text of the robot model out;
- two names that begin with `/static_transform_publisher_` and end in random letters, because they are new at every start;
- names that begin with `qos_overrides.`, if you wrote a program in another language than the original. ROS 2 makes them, not a settings file, and on the examined robot only programs in C++ show them. They change nothing.

Any other line names the node and the parameter that are wrong. The file that sets it is on [parameters](../api/ros2-parameters.md#where-each-value-comes-from).

### Nodes that gave no print

Seven names are missing from the original's print, so the program cannot check them. Compare them by hand:

| Node | Parameters |
|---|---|
| `/LD19` | the nine that the launch file sets; `port_name` is `/dev/lidar` and `port_baudrate` 230400 ([start the lidar](lidar-and-camera-integration.md#start-the-lidar)). The original's scans prove port, speed, topic and frame, and the [empty middle third](lidar-and-camera-integration.md#check-your-copy) proves the three values of the cut (inferred), so test yours by a scan |
| `/servo_manager` | the same joint settings as `/controller_manager`, because it is in the same process and the file fits any node (inferred) |
| `/controller_client`, `/joint_control` | by their code only `use_sim_time`, which every node has |
| `/rosapi_params`, `/_web_video_server`, `/transform_listener_impl_<random>` | helpers of public programs; nothing sets a parameter for them |

How this is known: the values are measured. The program was run with the published print against itself and against a copy with one changed number, which it found. The nodes without a print are from Hiwonder's code.

## The order in which to calibrate

With the settings copied, the calibrations follow. A later step uses the result of an earlier one, so keep the order. The last column says when to do a step again.

| Step | What you get | Kept in | Again when |
|---|---|---|---|
| 1. [Servo zeros](servo-setup.md#trim-the-zero) | offset of each servo, within 3 counts (0.7 degrees) | the servo | a servo or a horn, the lever on its shaft, was changed |
| 2. [Motion sensor](#motion-sensor) | `imu_calib.yaml` | the workspace | the control board was changed |
| 3. [Lenses](camera-calibrations.md#lenses) | nothing to measure with the depth camera, which brings its own values; only a look at a wall | the camera | the camera was changed |
| 4. [Color limits](camera-calibrations.md#color-limits) | `lab_config.yaml` | the shared folder `software` | the light changes |
| 5. [Distances](camera-calibrations.md#distances-to-the-ground) | up to four numbers | the workspace | the zeros of arm or legs, the camera or the floor change |
| 6. [Grips](camera-calibrations.md#places-for-the-grip) | up to four pairs of pixels, two in each of two files | the workspace | as step 5 |
| 7. [Waste cards](camera-calibrations.md#place-for-the-waste-cards) | one square of pixels | the workspace | as step 5 |
| 8. [A map](mapping-and-navigation-setup.md) with its named places | the map's files | the workspace | the rooms change |

Only step 1 is needed to walk. For step 4 the examined robot's limits are a start, and steps 5 to 7 serve single examples, so leave them out until you want that example. Keep a copy of every file that you made in the workspace, because [it is lost with the container](../software/container.md#what-survives).

### A bad robot or a bad procedure

Nobody has carried out these steps on a ROSpider, and the limits for a good result are this spec's own. So a result outside its limit may be the fault of the robot, of your hands or of the procedure. Do the step twice from the beginning, and compare the two results before you look for a fault:

- **The two agree, but lie outside the limit.** Then the procedure works, and something real is off: a horn on the wrong tooth, a sensor that sits askew, a floor that is not level. Turn the robot by 180 degrees on the same spot and look again. What changes its sign comes from the floor, and what stays comes from the robot.
- **The two differ by more than the limit.** Then the measurement is too rough. Hold the positions better, wait longer after each movement, or take another ground or more light.
- **The two agree and lie inside the limit.** Keep the first one, and write both down, because their difference tells how exact your robot can be.

As a yardstick, two robots of this kind differ by [7 to 34 mm](camera-calibrations.md#the-files-and-who-reads-them) in their distances to the ground, by 22 to 50 pixels in the places for the pick, and by up to 77 pixels in the square for the waste cards. So a first result of yours that lies as far as that from the examples is no sign of a fault.

How this is known: the order follows from what each calibration uses, by Hiwonder's code; not tried as a whole. The yardstick compares the examined robot's files with those of the maker's public code.

## Motion sensor

The second step is the only one described on this page, because the others have pages of their own. The motion sensor on the control board measures acceleration, and from the pull of the earth the robot knows which way is down. The file `imu_calib.yaml` takes small errors of scale and direction out of that acceleration.

Start with the [neutral file](small-devices-integration.md#the-correction-program-and-its-file), which changes nothing, and calibrate when everything else works. The formula and both programs are described there too: `do_calib`, which measures, and `/imu_calib`, which corrects every reading.

### Measure the six positions

You hold the robot still in six positions, and `do_calib` works out the correction. The [commands and the six positions](../hardware/imu.md#calibrate-the-acceleration) are on the page of the sensor. Follow them there; the steps below add what can go wrong. The procedure was not tried on the robot.

HAZARD: in this calibration the robot is turned on its sides and upside down by hand. With its programs stopped the servos may still hold; if one lets go, the arm or a leg swings. One person holds the robot, another types.

1. Have the battery charged and switched on, and look first that `/ros_robot_controller/imu_raw` sends. In one reading with the board on USB supply alone the sensor was silent, and `do_calib` then waits without a word.
2. Copy the old file. Support body and arm, stop the robot's programs, and start only the board driver (`/ros_robot_controller`), the program that talks to the control board.
3. Start `do_calib` with its input renamed to `/ros_robot_controller/imu_raw` and its `output_file` set. Without `output_file` it writes `imu_calib.yaml` into the folder where you stand.
4. For each position: turn the robot, hold it still, **then** press Enter. The program may take one reading that arrived before you pressed. It takes 500 readings, which at the 36 to 45 readings a second seen on the robot are 11 to 14 seconds. It does not notice movement.
5. After the last position it says `Success!` twice, for computing and for saving. The second one proves nothing, because the program says it even when it could not write the file. So look now with `ls -l` whether the file has the time of this moment. Then set the robot on a support with hands clear, because legs and arm [move to the start pose](../software/operations.md#start-the-robots-programs-again) when you start the robot's programs again.
6. From then on do not touch the robot for 40 seconds, counted from the launch. At each start the correction program averages the first 100 readings of the turning rate, and it has no test for movement either. It [began that as late as 27 seconds](small-devices-integration.md#what-apply_calib-does) after the launch on the examined robot.

To undo it, copy the old file back and start the programs again.

### How exact the positions must be

An error of 1 degree in a position puts 9.81 x sin(1 degree) = 0.17 m/s2 on a wrong axis. So do not trust your hands alone: rest the robot against a wall or a box with a square, and stay within 2 degrees.

### When the result is good

Put the robot on a level floor and look at `/imu_corrected`, the corrected topic:

| Value | Good when |
|---|---|
| length of the acceleration | within 0.1 of 9.81 m/s2 |
| x and y of the acceleration | within 0.35 m/s2 of zero |
| turning rate | within 0.01 rad/s of zero |

These limits are this spec's own, from the error of a position above.

If the result is not good, the messages and the file tell you why:

- **A file that did not change** means that `do_calib` could not write `output_file`, although it said `Success!`. Look at the folder's name and rights, and measure again, because the numbers are lost.
- **A failure while computing** happens only if `measurements`, the number of readings for each position, was set below 2.
- **A mixed-up matrix** means that two positions were mixed up. You see it by a number on the diagonal far from 1, or one beside it above about 0.1.

The examined robot's own file shows the size to expect. `SM` is a matrix of three rows and three columns:

<!-- BEGIN GENERATED table file=data/software/stored-values.yaml columns=key,value,unit,meaning where=group:motion-sensor -->
| Key | Value on the examined robot | Unit | Meaning |
|---|---|---|---|
| SM | 1.00, 0.01, -0.06; -0.04, 1.00, 0.03; 0.03, -0.01, 1.00 | does not apply | Matrix that corrects the acceleration, row by row. |
| bias | -0.30, 0.40, -0.05 | m/s2 | Taken away after the matrix: x, y, z. |

- **SM:** Rounded, because the exact numbers belong to one unit. In the file the nine numbers form one list.
- **bias:** Rounded, because the exact numbers belong to one unit.
<!-- END GENERATED -->

Its diagonal lies close to 1 and all other numbers of the matrix are small. Do not copy it, because your sensor has errors of its own.

How this is known: the source of `do_calib` and `apply_calib` in the container; rates measured on 2026-12-28; the procedure is the maker's, [manual chapter 2](../overview/references.md#maker-manual-chapter-2) section 2.15.

## Check your copy

These tests tell a wrong copy from a right one. Most need no robot, so do them before the first start.

They have a page of their own, [settings and calibration: tests](settings-and-calibration-tests.md):

- hashes for the [files that a program writes](settings-and-calibration-tests.md#files-written-by-a-program);
- sums of all values for the [files that a person writes](settings-and-calibration-tests.md#files-written-by-a-person), and for the leg joints;
- made-up readings for the [calculation of the motion sensor](settings-and-calibration-tests.md#the-calculation-of-the-motion-sensor);
- three checks [on the robot](settings-and-calibration-tests.md#on-the-robot).

## What to copy and what not

**Copy** the form with `/**` and `ros__parameters`, the file names and paths, every key, and the values of the switches and parameters, because original programs read all of them.

**Do not copy** these two things:

- the examined robot's servo offsets or `imu_calib.yaml`, nor those of the maker's public code, because both robots differ from yours;
- writing straight over the old file. Write a new one beside it and rename it, so that a power cut leaves one of the two whole ([a function that does it](file-formats.md#write-a-file-without-leaving-half-of-one)).

**Next:** [file formats](file-formats.md) for the exact form of every file named here, then [camera calibrations](camera-calibrations.md) for colors, distances and grips.

## Open questions

What is missing here cannot stop a rebuild, because every calibration is made anew. It would tell how near the original's own numbers are to the truth.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Motion sensor:** with the robot at rest on a level floor, record ten seconds each of `/ros_robot_controller/imu_raw` and `/imu_corrected`, then turn the robot by 180 degrees on the same spot and record again. The mean of the two shows the error that the shipped file leaves.
- TODO(robot-on): **Parameters at power-on:** ask `/LD19` with `ros2 param get /LD19 port_baudrate` and a time limit of 60 seconds, and `/servo_manager` the same way; both gave no print within 20 seconds.
- TODO(robot-on): **Every settings file:** in a second container made from the same image, so that nothing on the robot changes, move one settings file away, start its launch file and note the message, to confirm the effects that were read from the code; first `nav2_params.yaml` and `lidar_filters_config.yaml`.
- TODO(ask-maker): whether `imu_calib.yaml` is made for each robot before delivery or is the same in all.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>7 places cited</summary>

  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/bringup/launch/bringup.launch.py, function launch_setup
  - src/example/example/rgbd_example/include/prevent_falling_node.py save_yaml_data
  - src/xf_mic_asr_offline/lib/x64/liboffline_record_lib.so, function build_grammar

  </details>

- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1)): section 1.4.2.2
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2)): section 2.15
- [Hiwonder's manual, chapter 8](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/8_Robotic_Arm_Vision_Applications.html) ([details](../overview/references.md#maker-manual-chapter-8))
  - page 26
  - page 30
  - page 24
- [Hiwonder's published .typerc](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#.typerc) ([details](../overview/references.md#maker-simulation-settings-file)): lines 4 to 33
- [launch_ros](https://github.com/ros2/launch_ros/tree/humble) ([details](../overview/references.md#ros2-launch-ros-source))
  - launch_ros/launch_ros/actions/node.py
  - launch_ros/launch_ros/utilities/to_parameters_list.py
- [filters](https://github.com/ros/filters/tree/2.1.0) ([details](../overview/references.md#ros-filters-source)): include/filters/filter_chain.hpp
- [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([details](../overview/references.md#ros-usb-cam-source)): src/ros2/usb_cam_node.cpp

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
