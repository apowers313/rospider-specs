<!--
title: Software stack
description: "All of the robot's software on one page -- the layers from start-up code to the maker's programs, which of the two systems each runs on, who made it, and where to read more."
part: software
status: draft
order: 1
group: From power-on to the last program
-->
# Software stack

The robot's software turns a request such as "walk five steps" into positions for the servos. It is a stack of layers, and a walk
needs all of them. Most run on the robot's computer, a Jetson Nano, on two Linux systems, one inside the other. The outer one is the
computer's own Ubuntu. The inner one is a container, a closed-off second system. In it run ROS 2, which carries messages between programs, and
the programs that move the robot. The last layer runs on the control board, which stands between the computer and the servos.
Each of the following pages of this chapter takes one layer. Remember the two systems: a command or a package that works in one is
often missing in the other.

This page rests on readings of the examined robot of 2026-12-29, on the maker's code and on the documents of each part's publisher. No
package was updated, removed or installed to see what happens.

Read the drawing from the bottom up: ROS 2 and everything that moves the robot sit in a container inside the computer's own Ubuntu, the
control board runs a separate program, and a thick border marks the maker's own software.

![The robot's software as nested boxes: start-up code, kernel and Ubuntu 18.04 on the computer, Docker with the container and ROS 2 inside it, and the control board with its own firmware beside it](../images/software-stack/layers.svg)

## How a walking command passes through the software

Follow the command "walk five steps". It starts in a program of yours, which is not in the drawing and which runs in the container. Your program
sends the command as a message of ROS 2 to the walking program (`/controller`), where the arrows of the drawing begin. The name in brackets is
its node name: a node is a running program of ROS 2. A library named Fast DDS, which ROS 2 uses, carries the messages.

The walking program works out the positions of the leg servos and passes them to the servo program (`/controller_manager`). That program limits
them and turns them into the unit of the servos, and passes them to the board driver (`/ros_robot_controller`). These three programs are the maker's.

The board driver writes to the serial port `/dev/rrc`, and here the command leaves the container. The kernel is the part of Linux that runs
the hardware, and the container has none of its own. So NVIDIA's kernel, which also serves the computer's own Ubuntu, sends the bytes over USB to
the control board. The firmware, the program inside that board, reads them and sends a packet to each servo.

None of this works until the lower layers have done their part. NVIDIA's start-up code loads the kernel, the kernel starts Ubuntu, and
Ubuntu starts Docker, the program that runs the container. Then a script of the maker starts the robot's programs in it
([start-up](startup.md)).

This has three consequences:

- **A layer that stops takes the ones above it along.** If Docker is restarted, the robot's programs end.
- **The two systems share a kernel, but no libraries.** What you install on the computer's Ubuntu is not there for a ROS 2 program.
- **Two places on the path are closed.** The walking program gets its leg angles from a compiled file, `kinematics.so`, and the firmware is
  published only as a finished file. You can use both, but not read or correct them ([more](#software-without-public-source)).

What each program checks on the way is told on [control layers](../api/control-layers.md), which also helps you choose where your own program enters.

How this is known: the programs, the port and the kernel were measured on 2026-12-29. What each program does with a command is the maker's code
and, for the firmware, the maker's published file; the examined board probably runs another version of it (inferred).

## Which system am I on?

The path above begins in the container, but your login ends in the other system, so check where you are before you type anything. This line only reads a
file and changes nothing. No run of the line itself is recorded, but the file was read on both systems of the examined robot:

```sh
grep PRETTY_NAME /etc/os-release
```

It prints `Ubuntu 18.04.6 LTS` on the computer and a name that begins with `Ubuntu 22.04` in the container. A login takes you to the
computer; [how to get a shell in the container](container.md#getting-a-shell-with-ros-ready) is one more command. The maker's manual names only
22.04, which is [a mistake](operating-system.md#the-manual-gives-the-wrong-operating-system-for-the-jetson-nano-version).

The table tells you on which side to look for a tool. The first row matters most, because both sides have something called ROS.

| What a programmer looks for | On the computer | In the container |
|---|---|---|
| ROS | ROS 1 Melodic, not used by the robot's programs | ROS 2 Humble |
| Python 3 | 3.6 | 3.10 |
| CUDA and TensorRT, for the graphics processor | CUDA 10.2 and TensorRT, not used by the robot's programs | none as shipped; [programs use the main processor](container.md#no-graphics-processor-as-shipped) |
| The library for the 40-pin header, Jetson.GPIO | yes | no |
| Docker | yes | no |
| systemd (`systemctl`), which manages services | yes | installed, but not running: the container's first program is a shell |
| The control board and the sensors through ROS | no | yes |

So start a program that uses ROS 2 in the container. A program for the 40-pin header or the graphics processor finds its libraries only on the computer.

How this is known: measured on 2026-12-29. That the robot's programs do not use ROS 1, CUDA and TensorRT on the computer is inferred. Versions
and origins are in the package tables of this page and of [operating system](operating-system.md#packages-worth-knowing).

### Why there are two systems

The two sides differ so much because they are different releases of Ubuntu. ROS 2 Humble is made for Ubuntu 22.04, not for the computer's 18.04
([REP 2000, ROS 2 releases](../overview/references.md#ros-rep-2000-standard)), and a container is one way to run it there. Whether this was the
maker's reason is not known.

If you plan to build on the robot for years, look up when support [ends for each part](accounts-and-security.md#end-of-support), because the two
systems have different dates.

## The layers

Each of the two systems is itself built in layers, and the table names the page to read for the layer you want to change. It goes from the bottom of
the drawing to the top, so a layer needs those that stand above it in the table. One row is different: the services on the computer stand beside
Docker, not under it. Docker does not need them, but one of them starts the robot's programs in the container.

| Layer | What it does | Runs on | Read more |
|---|---|---|---|
| Start-up code and kernel | Brings the computer from power-on to a running system | computer | [storage and boot](storage-and-boot.md) |
| Computer's operating system | Runs the devices, the network and Docker | computer | [operating system](operating-system.md) |
| Services on the computer | Start the container's programs, set up the Wi-Fi, watch the buttons | computer | [systemd services](systemd-services.md) |
| Docker | Runs the container | computer | [the container](container.md) |
| Container | A second, separate system that holds ROS 2 | computer | [the container](container.md) |
| ROS 2 | Lets programs exchange messages | container | [ROS 2 basics](../api/ros2-basics.md) |
| The maker's ROS 2 programs | Move the robot and read its sensors | container | [the maker's workspace](ros2-workspace.md) |

To change how the robot moves, begin with the last row, because the programs that move it are there. One layer is missing from the table, because it does not
run on the computer: the control board's own program. It drives the servo bus, the one wire that all servos share, and is described on
[the control board's firmware](control-board-firmware.md).

How this is known: measured on 2026-12-29, except the start-up code, of which only the version of its last part, U-Boot, was read.

## Who made which part

Whether you can look inside a layer, or get it again, depends on who made it. Most parts are software that exists apart from this robot,
such as Ubuntu, Docker and ROS 2. The next table holds the others, which the maker wrote or put together for this robot or its robot line.
Its third column tells whether the source is public, so whether you can read the part without the robot.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,public_design,page where=layer:software,origin:maker-custom notes=no -->
| Name | Role | Source or design public | Page |
|---|---|---|---|
| Docker container `rospider` | Holds Ubuntu 22.04, ROS 2 Humble and the maker's workspace; everything that moves the robot runs in it. | no | [software/container.md](container.md) |
| The maker's ROS 2 workspace | Walking, servo control, sensor start-up, the phone app's programs, examples and voice control. | partly | [software/ros2-workspace.md](ros2-workspace.md) |
| The maker's service programs on the computer | Start the container's programs at power-on, set up the Wi-Fi, support the phone program, and watch the buttons of the expansion board. | no | [software/startup.md](startup.md) |
| The maker's settings program | A window in which lidar, camera, voice device and language are chosen; it writes the maker's settings file. | no | [software/configuration.md](configuration.md) |
| The maker's window programs for servos, motions and colors | Set up servos one at a time, edit stored motions, choose color limits, and take pictures for training. | no | [api/maker-applications.md](../api/maker-applications.md) |
| Firmware of the control board | Runs on the control board: servo bus, motion sensor, display, buzzer, buttons, gamepad, battery voltage. | no | [software/control-board-firmware.md](control-board-firmware.md) |
| Serial protocol between computer and control board | Carries every command to the control board and every reading from it. | partly | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) |
| RoSpider Terminal, PC program | Drives walking and body posture from a Windows computer over the network. | no | [api/maker-applications.md](../api/maker-applications.md) |
<!-- END GENERATED -->

The first row matters most. The container's image, the template from which it was made, does not hold the ROSpider's own programs, so a removed container
[cannot simply be made again](container.md#what-survives).

A "no" means that the source is not published, not always that you cannot read it. The service programs, for example, are
[scripts](scripts.md) that lie readable on the robot. A "partly" needs care too. The workspace is on GitHub, but some of its files are compiled and have no
source. The maker's document of the serial protocol is written for a sister board with other functions, so the driver in the public code is the better source.

Three more parts come from the maker but count as off the shelf, because they exist apart from this robot. They are the servo bus protocol, which the maker's bus servos
have in common, and the two phone programs, which serve several of its robots. The whole list, with the drivers of the lidar and the depth camera, is under
[every software part](#every-software-part).

### Software without public source

Some parts are closed even on the robot itself: you can run them, but not read them, correct them or build them for another computer. You will meet three:

- compiled libraries that the robot's programs use, listed on [the maker's workspace](ros2-workspace.md#compiled-libraries-without-source);
- the control board's program, of which only a finished file is published: [the control board's firmware](control-board-firmware.md);
- the remote desktop program NoMachine on the computer ([packages](operating-system.md#packages-worth-knowing)).

What to use or write in their place is on [software without source](../rebuild/software-without-source.md).

How this is known: the container and the programs on the computer were measured on 2026-12-29. The workspace and the serial protocol are described from the maker's code, the
firmware from the maker's published file, and the PC program from the maker's documents.

## Packages in the container worth knowing

If you write a program for the robot, you build on the container's packages, not only on the maker's parts. They come in three groups:
those whose version matters to a programmer, those that the maker added as tools, and those that are installed but used by nothing.

The next table holds the first group. Look up a version there before you write or build a program, because your program has to fit it. ROS 2, Python
and the build tools come first; below them stand libraries for single jobs, such as pictures, detection or speech.

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,purpose,version where=runs_on:container,why_listed:version-matters notes=no -->
| Package | Purpose | Version |
|---|---|---|
| ros-humble-ros-base | ROS 2 Humble: messaging, command line tools and the libraries for programs. | 0.10.0-1jammy.20240522.175210 |
| ros-humble-rmw-fastrtps-cpp | Connects ROS 2 to the messaging library Fast DDS, the one in use on the robot. | 6.2.6-1jammy.20240517.162411 |
| ros-humble-fastrtps | The messaging library Fast DDS itself. | 2.6.8-1jammy.20240516.153503 |
| python3.10 | Python in the container; most of the maker's programs are written in it. | 3.10.12-1~22.04.3 |
| python3-colcon-common-extensions | The tool colcon, which builds the maker's workspace. | 0.3.0-1 |
| setuptools | Python's packaging tool; the build of Python ROS packages uses it. | 58.2.0 |
| numpy | Number arrays, used by most of the maker's programs. | 1.24.4 |
| opencv-contrib-python | The computer vision library OpenCV, used by the maker's camera programs. | version 4.9.0.80 (for the account ubuntu) and version 4.12.0.88 (for all accounts) |
| mediapipe | Finds hands, faces and bodies in pictures; the maker's examples use it. | 0.10.9 |
| onnxruntime | Runs the two hand detection models beside the phone app's programs, which none of the maker's programs loads: the app's hand mode uses MediaPipe. | 1.17.1 |
| ultralytics | Runs the YOLO detection models of the maker's examples. | 8.4.10 |
| openvino | Runs the YOLO models that are stored in OpenVINO's format, through ultralytics. (inferred) | 2025.4.1 |
| torch and torchvision | The neural network library PyTorch, under ultralytics and a tracking example. | 2.2.1 and 0.17.1 |
| python3-scipy | Mathematics library; the maker's walking and motion programs use it. | 1.8.0-1exp2ubuntu1 |
| transforms3d | Turns between forms of a rotation; the maker's helper library sdk uses it. | 0.4.1 |
| pyserial | Python library for serial ports; the driver of the control board uses it. | 3.5 |
| python3-pyqt5 | Windows and buttons of the maker's programs with a window. | 5.15.6+dfsg-1ubuntu3 |
| ros-humble-apriltag | Finds AprilTag markers in pictures; the maker's marker examples use it. | 3.4.2-1jammy.20240516.153626 |
| dashscope | Client for Alibaba Cloud's language, speech and picture services; the maker's large-model programs use it. | 1.24.3 |
| openai | Client for OpenAI and for services that speak the same language; the maker's large-model demonstrations use it. | 1.106.1 |
<!-- END GENERATED -->

Four rows can surprise you:

- **`numpy`** is installed three times, and a program started by the account `ubuntu` gets 1.24.4. Give that version, `numpy==1.24.4`, when you
  install other Python packages with pip, because programs may stop with another one (inferred).
- **`opencv-contrib-python`** is listed by pip as version 4.9.0.80, but a program of the account `ubuntu` loads 4.12.0
  ([why](container.md#python-in-the-container-reports-one-opencv-version-and-loads-another)). Print `cv2.__version__` before you rely on one.
- **`torch and torchvision`** compute on the main processor, because the container has no CUDA.
- **`ros-humble-fastrtps`**, the library Fast DDS, passes messages through a block of shared memory of about 0.5 MB. That is too small for the camera's
  pictures, which can stop arriving after some minutes. [Restart the camera program](operations.md#restart-the-camera-program-with-larger-shared-memory) with a larger block.

The second group holds what you can call on without installing anything: Nav2 and slam_toolbox for maps and navigation, rviz2 and rqt, which show in windows what the robot's programs know,
and programs for sound.

The third group is the trap, because being installed does not mean being used. For example, `ros-humble-ros2-control`, ROS's standard framework for motor
controllers, is there. But the robot's `/controller_manager` is the maker's servo program and not the one of that framework, so a guide to the framework does not fit it.
Do not program against a package of the third group, because none of the maker's programs works with it. Both groups are under [Reference](#every-listed-package-of-the-container).

For packages of the computer's own system, see [operating system](operating-system.md#packages-worth-knowing). Libraries that you call from
Python are explained on [Python libraries](../api/python-libraries.md), and ROS 2 itself in the
[ROS 2 Humble documentation](../overview/references.md#ros2-humble-documentation). All packages are in the readings of 2026-12-29:
[system and ROS packages](../evidence/2026-12-29-computer-and-container/container-packages.txt) and
[Python packages](../evidence/2026-12-29-computer-and-container/container-python.txt).

How this is known: measured on 2026-12-29. That a package is used by nothing is mostly inferred; the rows say where. The cause of the missing pictures is inferred too.

## Reference

These tables are for looking up an exact name: first the parts of the software, then the packages of the container.

### Every software part

Who made a part, in which version, and does it exist apart from this robot? The table has one row for each of the 23 parts, and the last column leads to the page that explains it.

<!-- BEGIN GENERATED table file=data/components.yaml columns=name,role,made_by,model,origin,public_design,page where=layer:software notes=no -->
| Name | Role | Made by | Model | Origin | Source or design public | Page |
|---|---|---|---|---|---|---|
| Start-up code of the computer | Starts the module from its built-in memory and loads the kernel. | NVIDIA | its last part: U-Boot 2020.04-g4335beb692, built 2024-06-11 (measured) | off the shelf | partly | [software/storage-and-boot.md](storage-and-boot.md) |
| Linux kernel of the computer | Runs the hardware for the computer's system and for the container, which has no kernel of its own. | NVIDIA | 4.9.337-tegra | off the shelf | yes | [software/operating-system.md](operating-system.md) |
| Operating system of the computer | Starts the computer, the network and Docker. ROS 2 does not run here. | Canonical and NVIDIA | Ubuntu 18.04.6 with NVIDIA L4T R32.7.6 | off the shelf | partly | [software/operating-system.md](operating-system.md) |
| Docker | Runs the container that holds ROS 2. | Docker, packaged by Canonical | 20.10.21 | off the shelf | yes | [software/container.md](container.md) |
| Docker container `rospider` | Holds Ubuntu 22.04, ROS 2 Humble and the maker's workspace; everything that moves the robot runs in it. | Hiwonder | image tagged `ros:humble`, created 2024-04-17 | custom (Hiwonder) | no | [software/container.md](container.md) |
| ROS 2 Humble | The messaging and tooling that the robot's programs are built on. | Open Robotics | Humble | off the shelf | yes | [software/ros2-workspace.md](ros2-workspace.md) |
| The maker's ROS 2 workspace | Walking, servo control, sensor start-up, the phone app's programs, examples and voice control. | Hiwonder | V1.1.0, dated 2026-02-06 in the maker's settings file (measured) | custom (Hiwonder) | partly | [software/ros2-workspace.md](ros2-workspace.md) |
| Workspaces with other people's ROS packages | Drivers of the lidar and the depth camera, the camera page for browsers, IMU correction, and many packages that nothing starts. | several projects and part makers | does not apply | off the shelf, modified | partly | [software/ros2-workspace.md](ros2-workspace.md) |
| Lidar driver | Reads the lidar's serial line and publishes its scans. | LDROBOT | ldlidar_stl_ros2 | off the shelf | yes | [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md) |
| Depth camera driver | Starts the depth camera and publishes its pictures. | Deptrum | deptrum-ros-driver-aurora930, version 0.2.11 | off the shelf | partly | [hardware/depth-camera.md](../hardware/depth-camera.md) |
| The maker's service programs on the computer | Start the container's programs at power-on, set up the Wi-Fi, support the phone program, and watch the buttons of the expansion board. | Hiwonder | does not apply | custom (Hiwonder) | no | [software/startup.md](startup.md) |
| The maker's settings program | A window in which lidar, camera, voice device and language are chosen; it writes the maker's settings file. | Hiwonder | Tool, in /home/ubuntu/software/tool | custom (Hiwonder) | no | [software/configuration.md](configuration.md) |
| The maker's window programs for servos, motions and colors | Set up servos one at a time, edit stored motions, choose color limits, and take pictures for training. | Hiwonder | servo_tool, actionset_editor, lab_tool, collect_picture | custom (Hiwonder) | no | [api/maker-applications.md](../api/maker-applications.md) |
| jtop (jetson-stats) | Shows load, temperatures and power of the computer. | Raffaello Bonghi | 4.2.7 on the computer, 4.3.2 in the container | off the shelf | yes | [software/operating-system.md](operating-system.md) |
| NoMachine | Shows the desktop of the robot on another computer. | NoMachine | 7.17.1-3 | off the shelf | no | [software/operating-system.md](operating-system.md) |
| rosbridge | Lets programs that are not ROS programs, such as the phone program, use topics and services. | RobotWebTools | 2.0.1 | off the shelf | yes | [api/network-services.md](../api/network-services.md) |
| Firmware of the control board | Runs on the control board: servo bus, motion sensor, display, buzzer, buttons, gamepad, battery voltage. | Hiwonder | unknown (ask Hiwonder) | custom (Hiwonder) | no | [software/control-board-firmware.md](control-board-firmware.md) |
| Serial protocol between computer and control board | Carries every command to the control board and every reading from it. | Hiwonder | called RRC by the maker | custom (Hiwonder) | partly | [api/control-board-serial-protocol.md](../api/control-board-serial-protocol.md) |
| Servo bus protocol | Carries commands and readings on the one wire that all servos share. | Hiwonder | does not apply | off the shelf | yes | [api/servo-bus-protocol.md](../api/servo-bus-protocol.md) |
| Lidar serial protocol | Carries the distance readings from the lidar to the computer. | LDROBOT | does not apply | off the shelf | yes | [api/lidar-serial-protocol.md](../api/lidar-serial-protocol.md) |
| WonderNex, phone program for Android | Drives the robot, starts the modes of the maker's phone app programs and shows the camera picture. | Hiwonder | 1.1.3 | off the shelf | no | [api/maker-applications.md](../api/maker-applications.md) |
| WonderNex, phone program for the iPhone | As the program for Android. | Hiwonder | 1.1.2 on 2026-12-29 | off the shelf | no | [api/maker-applications.md](../api/maker-applications.md) |
| RoSpider Terminal, PC program | Drives walking and body posture from a Windows computer over the network. | Hiwonder | 1.0.0 | custom (Hiwonder) | no | [api/maker-applications.md](../api/maker-applications.md) |
<!-- END GENERATED -->

Look at the origin before you search for help. A part that is off the shelf exists apart from this robot, so what others write about it can apply. A custom part was made for this robot
or its robot line, so begin with its page here.

### Every listed package of the container

What is a package for, and may you count on it? The first table holds all three groups, with the manuals of each package and what to watch out for. "Not-used" marks the ones to leave alone.

<details>
<summary>All listed packages of the container in 44 rows, with documents and notes</summary>

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,purpose,version,why_listed,references,origin,known_by where=runs_on:container -->
| Package | Purpose | Version | Why listed | Documents | Origin | Known by |
|---|---|---|---|---|---|---|
| ros-humble-ros-base | ROS 2 Humble: messaging, command line tools and the libraries for programs. | 0.10.0-1jammy.20240522.175210 | version-matters | [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([entry](../overview/references.md#ros2-humble-documentation)); [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) ([entry](../overview/references.md#ros-rep-2000-standard)) | off the shelf | measured |
| ros-humble-rmw-fastrtps-cpp | Connects ROS 2 to the messaging library Fast DDS, the one in use on the robot. | 6.2.6-1jammy.20240517.162411 | version-matters | [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([entry](../overview/references.md#ros2-rmw-fastrtps-source)); [ROS 2 Fast DDS tutorial](https://github.com/ros2/ros2_documentation/blob/humble/source/Tutorials/Advanced/FastDDS-Configuration.rst) ([entry](../overview/references.md#ros2-fast-dds-tutorial)) | off the shelf | measured |
| ros-humble-fastrtps | The messaging library Fast DDS itself. | 2.6.8-1jammy.20240516.153503 | version-matters | [Fast DDS manual](https://fast-dds.docs.eprosima.com/en/2.6.x/) ([entry](../overview/references.md#eprosima-fast-dds-documentation)); [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([entry](../overview/references.md#eprosima-fast-dds-shared-memory-documentation)) | off the shelf | measured |
| ros-humble-rmw-cyclonedds-cpp | Connects ROS 2 to another messaging library, Cyclone DDS. | 1.3.4-1jammy.20240517.160536 | not-used | not recorded | off the shelf | measured |
| ros-humble-navigation2 and ros-humble-nav2-bringup | Nav2: walks the robot to goals on a map and around obstacles. | 1.1.14-1jammy.20240518 | maker-added | [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([entry](../overview/references.md#nav2-source)); [Nav2 manual](https://docs.nav2.org/rolling/index.html) ([entry](../overview/references.md#nav2-documentation)) | off the shelf | measured |
| ros-humble-slam-toolbox | Makes a flat map from the lidar's readings. | 2.6.8-1jammy.20240517.214256 | maker-added | [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([entry](../overview/references.md#slam-toolbox-source)) | off the shelf | measured |
| ros-humble-rtabmap-ros | RTAB-Map: makes a 3-D map from the depth camera and the lidar. | 0.22.1-1jammy.20251229.230010 | maker-added | [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([entry](../overview/references.md#introlab-rtabmap-ros-source)) | off the shelf | measured |
| ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools | Three filters that run from power-on: one estimates the robot's position, one cleans the lidar's scan, one works out the tilt from the motion sensor. | 3.5.3, 2.0.7 and 2.1.4 | maker-added | [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([entry](../overview/references.md#cra-robot-localization-source)); [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([entry](../overview/references.md#ros-laser-filters-source)); [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([entry](../overview/references.md#ccny-imu-tools-source)) | off the shelf | measured |
| ros-humble-rosbridge-suite | Offers ROS topics and services to programs without ROS, such as the maker's phone app; runs from power-on. | 2.0.1-1jammy.20250916.033825 | maker-added | [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([entry](../overview/references.md#robotwebtools-rosbridge-source)); [rosbridge protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md) ([entry](../overview/references.md#robotwebtools-rosbridge-protocol)) | off the shelf | measured |
| ros-humble-usb-cam and ros-humble-camera-calibration | The driver for a USB camera, for the kit without a depth camera, and ROS's program for measuring a camera's calibration. | 0.8.1 and 3.0.8 | maker-added | [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([entry](../overview/references.md#ros-usb-cam-source)) | off the shelf | measured |
| ros-humble-rviz2 and ros-humble-rqt-common-plugins | Programs with windows: rviz2 shows the robot, maps and pictures in 3-D; rqt shows and changes topics, nodes and parameters. | 11.2.12 and 1.2.0 | maker-added | not recorded | off the shelf | measured |
| ros-humble-moveit | MoveIt 2: plans movements of an arm. | 2.5.5-1jammy.20240518.002340 | not-used (inferred) | [MoveIt 2 manual](https://moveit.picknik.ai/humble/index.html) ([entry](../overview/references.md#moveit2-documentation)); [MoveIt 2](https://github.com/moveit/moveit2/tree/humble) ([entry](../overview/references.md#moveit2-source)) | off the shelf | measured |
| ros-humble-ros2-control and ros-humble-ros2-controllers | ROS's standard framework for motor controllers. | 2.41.0 and 2.34.0 | not-used (inferred) | [ros2_control manual](https://control.ros.org/humble/index.html) ([entry](../overview/references.md#ros2-control-humble-documentation)) | off the shelf | measured |
| ros-humble-realsense2-camera and ros-humble-velodyne | Drivers for Intel's RealSense cameras and for Velodyne's lidars. | 4.54.1 and 2.4.0 | not-used (inferred) | not recorded | off the shelf | measured |
| libopencv-dev, libpcl-dev and libvtk9-dev | Libraries for building programs in C++ that work with pictures, 3-D points and 3-D drawing. | 4.5.4, 1.12.1 and 9.1.0 | maker-added | [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([entry](../overview/references.md#opencv-source)) | off the shelf | measured |
| sox, ffmpeg, mpg123, pulseaudio and alsa-utils | Tools that play, record and convert sound. | 14.4.2, 4.4.2, 1.29.3, 15.99.1 and 1.2.6 | maker-added | not recorded | off the shelf | measured |
| sounddevice, soundfile, librosa and webrtcvad | Python libraries for recording, sound files, the analysis of sound, and telling speech from silence. | 0.4.6, 0.13.1, 0.11.0 and 2.0.10 | maker-added | not recorded | off the shelf | measured |
| onnx, scikit-learn, pandas, matplotlib and tensorboard | Python libraries for training and judging detection models, and for tables and plots. | 1.15.0, 1.7.2, 2.2.1, 3.8.3 and 2.16.2 | maker-added | not recorded | off the shelf | measured |
| aiohttp, httpx, requests and pydantic | Python libraries for talking to services on the internet; they stand under openai and dashscope. | 3.12.15, 0.28.1, 2.32.5 and 2.11.7 | maker-added | not recorded | off the shelf | measured |
| nodejs | Runs programs written in JavaScript outside a browser. | 22.20.0-1nodesource1 | not-used (inferred) | not recorded | off the shelf | measured |
| jupyter-notebook | Notebooks in a web browser. | 6.4.8-1ubuntu0.1 | not-used (inferred) | not recorded | off the shelf | measured |
| zsh, vim, gedit, htop, net-tools, v4l-utils and rsync | The shell that the maker's set-up is written for, two text editors, and tools to look at processes, the network, cameras and to copy files. | 5.8.1, 8.2.3995, 41.0, 3.0.5, 1.60, 1.22.1 and 3.2.7 | maker-added | not recorded | off the shelf | measured |
| neovim | A text editor; in the maker's shell the commands vi and vim start it. | unknown (read it from the robot while it is switched on) | maker-added | not recorded | off the shelf | measured |
| python3.10 | Python in the container; most of the maker's programs are written in it. | 3.10.12-1~22.04.3 | version-matters | [Ubuntu 22.04 release notes](https://documentation.ubuntu.com/release-notes/22.04/) ([entry](../overview/references.md#canonical-ubuntu-22-04-release-notes)) | off the shelf | measured |
| python3-colcon-common-extensions | The tool colcon, which builds the maker's workspace. | 0.3.0-1 | version-matters | not recorded | off the shelf | measured |
| setuptools | Python's packaging tool; the build of Python ROS packages uses it. | 58.2.0 | version-matters | not recorded | off the shelf | measured |
| numpy | Number arrays, used by most of the maker's programs. | 1.24.4 | version-matters | not recorded | off the shelf | measured |
| opencv-contrib-python | The computer vision library OpenCV, used by the maker's camera programs. | version 4.9.0.80 (for the account ubuntu) and version 4.12.0.88 (for all accounts) | version-matters | [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([entry](../overview/references.md#opencv-source)); [OpenCV package record](https://pypi.org/project/opencv-contrib-python/) ([entry](../overview/references.md#opencv-contrib-python-package-record)) | off the shelf | measured |
| mediapipe | Finds hands, faces and bodies in pictures; the maker's examples use it. | 0.10.9 | version-matters | [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([entry](../overview/references.md#google-mediapipe-source)) | off the shelf | measured |
| onnxruntime | Runs the two hand detection models beside the phone app's programs, which none of the maker's programs loads: the app's hand mode uses MediaPipe. | 1.17.1 | version-matters | [ONNX Runtime manual](https://onnxruntime.ai/docs/) ([entry](../overview/references.md#onnxruntime-documentation)) | off the shelf | measured |
| ultralytics | Runs the YOLO detection models of the maker's examples. | 8.4.10 | version-matters | [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([entry](../overview/references.md#ultralytics-documentation)) | off the shelf | measured |
| openvino | Runs the YOLO models that are stored in OpenVINO's format, through ultralytics. (inferred) | 2025.4.1 | version-matters | not recorded | off the shelf | measured |
| torch and torchvision | The neural network library PyTorch, under ultralytics and a tracking example. | 2.2.1 and 0.17.1 | version-matters | [PyTorch 2.2 manual](https://docs.pytorch.org/docs/2.2/) ([entry](../overview/references.md#pytorch-documentation)) | off the shelf | measured |
| python3-scipy | Mathematics library; the maker's walking and motion programs use it. | 1.8.0-1exp2ubuntu1 | version-matters | not recorded | off the shelf | measured |
| transforms3d | Turns between forms of a rotation; the maker's helper library sdk uses it. | 0.4.1 | version-matters | not recorded | off the shelf | measured |
| pyserial | Python library for serial ports; the driver of the control board uses it. | 3.5 | version-matters | [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([entry](../overview/references.md#pyserial-documentation)) | off the shelf | measured |
| python3-pyqt5 | Windows and buttons of the maker's programs with a window. | 5.15.6+dfsg-1ubuntu3 | version-matters | not recorded | off the shelf | measured |
| ros-humble-apriltag | Finds AprilTag markers in pictures; the maker's marker examples use it. | 3.4.2-1jammy.20240516.153626 | version-matters | not recorded | off the shelf | measured |
| dashscope | Client for Alibaba Cloud's language, speech and picture services; the maker's large-model programs use it. | 1.24.3 | version-matters | [DashScope for Python](https://github.com/dashscope/dashscope-sdk-python) ([entry](../overview/references.md#alibaba-dashscope-source)) | off the shelf | measured |
| openai | Client for OpenAI and for services that speak the same language; the maker's large-model demonstrations use it. | 1.106.1 | version-matters | not recorded | off the shelf | measured |
| speech | The maker's library for wake words, speech recognition, speech output and language models. | 1.1 | maker-added | not recorded | custom (Hiwonder) | measured |
| jetson-stats | The monitoring program jtop, for use in the container. | 4.3.2 | maker-added | not recorded | off the shelf | measured |
| open3d | Works with 3-D point clouds. | 0.18.0 | not-used (inferred) | not recorded | off the shelf | measured |
| gz-harmonic | The simulator Gazebo Harmonic. | 1.0.0-1~jammy | not-used (inferred) | not recorded | off the shelf | measured |

- **ros-humble-ros-base:** The container began as the official ROS image of February 2024 with 566 Debian packages; the maker added 1,786 more, 306 of them ROS packages (counted from the package tool's own log). The groups worth knowing have records here; the full list is among the readings. ROS packages built from source are on the page of the maker's workspace.
- **ros-humble-fastrtps:** Its shared-memory block of about 0.5 MB is too small for the camera's pictures; see known problems.
- **ros-humble-rmw-cyclonedds-cpp:** The maker's settings file has a switched-off line for it.
- **ros-humble-navigation2 and ros-humble-nav2-bringup:** Started only by the maker's navigation launch files, not at power-on. The maker uses launch files and settings of its own.
- **ros-humble-slam-toolbox:** Started only by the maker's mapping launch files, not at power-on.
- **ros-humble-rtabmap-ros:** Its parts have two ages: ros-humble-rtabmap-msgs and ros-humble-rtabmap-python are version 0.21.4 of May 2024, the rest 0.22.1. Whether that causes faults was not tried.
- **ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools:** Versions in the order of the names.
- **ros-humble-usb-cam and ros-humble-camera-calibration:** Versions in the order of the names. With the depth camera neither runs.
- **ros-humble-rviz2 and ros-humble-rqt-common-plugins:** Versions in the order of the names. By the maker's manual the computer can become very slow with rviz2 open; it advises running it on another computer.
- **ros-humble-ros2-control and ros-humble-ros2-controllers:** Versions in the order of the names. The node /controller_manager on the robot is the maker's own program, not the one of this framework.
- **ros-humble-realsense2-camera and ros-humble-velodyne:** Versions in the order of the names. That a driver is installed does not mean that the robot has the part: the first of them came with the installation of RTAB-Map on 2024-03-27.
- **libopencv-dev, libpcl-dev and libvtk9-dev:** Versions in the order of the names. A program in C++ gets this OpenCV, a program in Python another one (see opencv-contrib-python).
- **sox, ffmpeg, mpg123, pulseaudio and alsa-utils:** Versions in the order of the names. arecord and aplay, which the maker's manual uses to test a microphone and a loudspeaker, belong to alsa-utils.
- **sounddevice, soundfile, librosa and webrtcvad:** Versions in the order of the names. No program in the workspace loads them by name; the maker's library speech, which is partly compiled, may need them (inferred).
- **onnx, scikit-learn, pandas, matplotlib and tensorboard:** Versions in the order of the names. No program in the workspace loads them by name; other packages need some of them. Ubuntu's own python3-matplotlib 3.5.1 is installed as well.
- **aiohttp, httpx, requests and pydantic:** Versions in the order of the names. That they came with openai and dashscope is inferred.
- **zsh, vim, gedit, htop, net-tools, v4l-utils and rsync:** Versions in the order of the names. In the maker's shell the words vi and vim start neovim, not this vim.
- **numpy:** Three versions are installed: this one for the account ubuntu, 2.2.6 for all accounts, and 1.21.5 from Ubuntu. A program started by the account ubuntu got 1.24.4. The image from which the container was made held 1.26.4 in its place, so the maker went back to an older version on purpose or through another package (inferred). A program started as root should get 2.2.6 (inferred, not tried).
- **opencv-contrib-python:** The two are mixed: pip names version 4.9.0.80, but a program of the account ubuntu that loads the library got 4.12.0. The files of the older copy were deleted and only its entry in pip's list is left. By its own package record version 4.12.0.88 asks for numpy 2 or later, while the account ubuntu has 1.24.4; loading it worked all the same. Print cv2.__version__ in your program before you rely on one. Ubuntu's own python3-opencv 4.5.4 is installed as well. None of them can use the graphics processor: the copy that is loaded reports no CUDA device.
- **torch and torchvision:** It computes on the main processor: asked in the container, it says that no CUDA device is available.
- **speech:** What a program can call in it is on the page of Python libraries.
- **jetson-stats:** The computer has another version, 4.2.7. Whether the two work together was not tried.
- _This list is not complete yet; a missing row does not mean the robot lacks it._
<!-- END GENERATED -->

</details>

The second table tells where to get a package again. Of those installed with apt none is held back, which would block its updates, so an update
of the container can change them all. What an update does is given for `numpy` only, and there it is inferred. The licenses, and whether the maker changed a package, are not recorded.

<details>
<summary>Where these packages come from, and what an update does, in 44 rows</summary>

<!-- BEGIN GENERATED table file=data/software/system-packages.yaml columns=name,installed_with,source,held_back,update_effect,known_by where=runs_on:container notes=no -->
| Package | Installed with | Where it comes from | Held back | Effect of an update | Known by |
|---|---|---|---|---|---|
| ros-humble-ros-base | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-rmw-fastrtps-cpp | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-fastrtps | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-rmw-cyclonedds-cpp | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-navigation2 and ros-humble-nav2-bringup | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-slam-toolbox | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-rtabmap-ros | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-robot-localization, ros-humble-laser-filters and ros-humble-imu-tools | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-rosbridge-suite | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-usb-cam and ros-humble-camera-calibration | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-rviz2 and ros-humble-rqt-common-plugins | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-moveit | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-ros2-control and ros-humble-ros2-controllers | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| ros-humble-realsense2-camera and ros-humble-velodyne | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| libopencv-dev, libpcl-dev and libvtk9-dev | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| sox, ffmpeg, mpg123, pulseaudio and alsa-utils | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| sounddevice, soundfile, librosa and webrtcvad | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| onnx, scikit-learn, pandas, matplotlib and tensorboard | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| aiohttp, httpx, requests and pydantic | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| nodejs | apt | NodeSource's package archive (deb.nodesource.com, node_22.x) | no | not recorded | measured |
| jupyter-notebook | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| zsh, vim, gedit, htop, net-tools, v4l-utils and rsync | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| neovim | by-hand | built from source in /home/ubuntu/third_party_ros2/neovim, commit 17f3a3a | not recorded | not recorded | measured |
| python3.10 | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| python3-colcon-common-extensions | apt | ROS package archive; the snapshot of 2024-05-23 still has this version and the versions of all 23 colcon packages | no | not recorded | measured |
| setuptools | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | unknown (read it from the robot while it is switched on) | measured |
| numpy | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | Programs may stop. Give the version, numpy==1.24.4, when you install other Python packages with pip. (inferred) | measured |
| opencv-contrib-python | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| mediapipe | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| onnxruntime | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| ultralytics | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| openvino | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| torch and torchvision | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| python3-scipy | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| transforms3d | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| pyserial | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| python3-pyqt5 | apt | Ubuntu 22.04's package archive | no | not recorded | measured |
| ros-humble-apriltag | apt | the ROS 2 package archive (packages.ros.org/ros2/ubuntu) | no | not recorded | measured |
| dashscope | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| openai | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| speech | pip | the folder /home/ubuntu/large_models/speech_pkg in the container | not recorded | not recorded | measured |
| jetson-stats | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| open3d | pip | Python package, installed with pip; the package index it came from is not recorded | not recorded | not recorded | measured |
| gz-harmonic | apt | Gazebo's package archive (packages.osrfoundation.org) | no | not recorded | measured |
<!-- END GENERATED -->

</details>

**Next:** [storage and boot](storage-and-boot.md), for the lowest layer, from which every start begins, or [start-up](startup.md), to see the layers come up one after the other.

## Open questions

Little is known about what an update does to the container's packages, so make a [backup](operations.md#back-up) before you try one. How far this page fits robots with
another computer than the Jetson Nano is also open.

<!-- BEGIN GENERATED unknowns files=data/software/system-packages.yaml where=runs_on:container -->
**Read it from the robot while it is switched on** (2)

- `data/software/system-packages.yaml` neovim-container, version: nvim --version in the container
- `data/software/system-packages.yaml` setuptools, update effect: whether the workspace still builds with a newer version
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(saved-files): **Every software part:** add a row in `data/components.yaml` for every software part that is missing from this table; one that has no page of its own names this page.
- TODO(robot-on): **Packages in the container worth knowing:** enter how many updates are waiting for the container's packages, with the date counted and the command that counts them.
- TODO(ask-maker): which license covers those of the maker's programs on the robot, if any, that are not in its public repository.
- TODO(ask-maker): how the software of the other computer versions of the robot differs from this one.

</details>

## References

<!-- BEGIN GENERATED references -->
<details>
<summary>62 documents cited on this page</summary>

- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py
  - src/driver/controller/controller/step_controller.py, the lines that import scipy
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_sdk.py, the lines that import serial
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.7.1
  - section 1.6.2
- [Hiwonder's manual, chapter 2](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/2_Motion_Control_Course.html) ([details](../overview/references.md#maker-manual-chapter-2))
  - section 2.11
  - section 2.14
  - section 2.13
- [Hiwonder's manual, chapter 5](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/5_Mapping_and_Navigation_Course.html) ([details](../overview/references.md#maker-manual-chapter-5)): section 5.1
- [Hiwonder's manual, chapter 11](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/11_Large_AI_Model_Course.html) ([details](../overview/references.md#maker-manual-chapter-11))
  - section 11.1, the commands that install it
  - section 11.1, the command that installs it and the program openai_llm_demo.py
- [Hiwonder's firmware file](https://drive.google.com/drive/folders/1x2RcuUkIEQYc_9_RidU_1wyH5PczCoSn#ROSpiderControllerM4.hex) ([details](../overview/references.md#maker-control-board-firmware)): address 0x080113C0
- [Hiwonder's phone program (Android)](https://drive.google.com/drive/folders/1SzHDghipgb-eiQit991knCaPnlXYtHrh#WonderNex-V1.1.3.apk) ([details](../overview/references.md#maker-android-app)): the version in its manifest
- [Hiwonder's phone program (iPhone)](https://apps.apple.com/us/app/wondernex/id6474991135) ([details](../overview/references.md#maker-iphone-app))
- [Hiwonder's PC program](https://drive.google.com/drive/folders/1bSe7b36dKtH4FgoWORtREqIzb5oGVoOl#RoSpider%20Terminal%20Setup%201.0.0.exe) ([details](../overview/references.md#maker-pc-program))
- [Hiwonder's simulation package](https://drive.google.com/drive/folders/14vpqxGBRmrJOEMnqXS1iwp8ipDndMqwE#simulations.zip) ([details](../overview/references.md#maker-simulation-package)): the package robot_moveit_config
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol))
- [Sister board: serial protocol](https://drive.google.com/drive/folders/1TDHDD44xoh3kAHzFgRqx1OTWTaxcHP0t#Lesson%2014%20RRC%20Communication%20Protocol%20with%20the%20Host%20Computer%20Analysis.pdf) ([details](../overview/references.md#maker-rrc-host-protocol))
- [NVIDIA's kernel source for the Nano](https://github.com/OE4T/linux-tegra-4.9/tree/6944a5ce1dae5947ff24ada6b6592d9e3062d38c/nvidia/platform/t210/porg/kernel-dts) ([details](../overview/references.md#oe4t-linux-tegra-source))
- [jetson_stats](https://github.com/rbonghi/jetson_stats/tree/4.2.7) ([details](../overview/references.md#rbonghi-jetson-stats-source))
- [U8g2](https://github.com/olikraus/u8g2) ([details](../overview/references.md#olikraus-u8g2-source))
- [LD19 development manual](https://elecrow.com/download/product/SLD06360F/LD19_Development%20Manual_V2.3.pdf) ([details](../overview/references.md#ldrobot-ld19-development-manual)): section 3
- [LDROBOT lidar driver](https://github.com/ldrobotSensorTeam/ldlidar_stl_ros2) ([details](../overview/references.md#ldrobot-ldlidar-ros2-source))
- [Aurora 930 driver source](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz) ([details](../overview/references.md#deptrum-aurora-930-ros2-driver-source))
- [Aurora 900 SDK guide](https://drive.google.com/drive/folders/1rrcmmeSR_RMuhvtFnmy8zZQXzp5e3sA0#deptrum-ros-driver-aurora930-aarch64-0.2.1001-source.tar.gz%3A%20Aurora900%20Series%20SDK%20User%20Guide.pdf) ([details](../overview/references.md#deptrum-aurora-900-sdk-guide))
- [Ubuntu 18.04 release notes](https://documentation.ubuntu.com/release-notes/18.04/) ([details](../overview/references.md#canonical-ubuntu-18-04-release-notes))
- [Ubuntu 22.04 release notes](https://documentation.ubuntu.com/release-notes/22.04/) ([details](../overview/references.md#canonical-ubuntu-22-04-release-notes))
- [Jetson Linux R32.7.6 release notes](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/pdf/Jetson_Linux_Release_Notes_R32.7.6_GA.pdf) ([details](../overview/references.md#nvidia-jetson-linux-release-notes))
- [Jetson Linux developer guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/index.html) ([details](../overview/references.md#nvidia-jetson-linux-developer-guide)): topic "Jetson Nano Boot Flow"
- [Jetson Nano bring-up guide](https://docs.nvidia.com/jetson/archives/l4t-archived/l4t-3276/Tegra%20Linux%20Driver%20Package%20Development%20Guide/adaptation_and_bringup_nano.html) ([details](../overview/references.md#nvidia-jetson-nano-bring-up-guide))
- [Docker Engine 20.10 release notes](https://docs.docker.com/engine/release-notes/20.10/) ([details](../overview/references.md#docker-engine-release-notes))
- [Docker daemon manual](https://docs.docker.com/reference/cli/dockerd/) ([details](../overview/references.md#docker-daemon-documentation))
- [Official ROS image](https://hub.docker.com/_/ros) ([details](../overview/references.md#docker-hub-ros-image))
- [NoMachine support dates](https://kb.nomachine.com/AR06P00985) ([details](../overview/references.md#nomachine-product-lifecycle))
- [Recipe of the official ROS image, 2024](https://github.com/osrf/docker_images/tree/27cc0b68263bbbb10bb58dd814efc0a6b0a01ec7/ros/humble/ubuntu/jammy) ([details](../overview/references.md#osrf-ros-humble-dockerfile-2024))
- [ROS 2 Humble snapshots](http://snapshots.ros.org/humble/) ([details](../overview/references.md#ros-snapshots-humble-archive)): package list of 2024-05-23, arm64
- [ROS 2 Humble documentation](https://github.com/ros2/ros2_documentation/tree/humble) ([details](../overview/references.md#ros2-humble-documentation))
- [REP 2000, ROS 2 releases](https://github.com/ros-infrastructure/rep/blob/master/rep-2000.rst) ([details](../overview/references.md#ros-rep-2000-standard))
- [ROS 2 Fast DDS tutorial](https://github.com/ros2/ros2_documentation/blob/humble/source/Tutorials/Advanced/FastDDS-Configuration.rst) ([details](../overview/references.md#ros2-fast-dds-tutorial))
- [Fast DDS manual](https://fast-dds.docs.eprosima.com/en/2.6.x/) ([details](../overview/references.md#eprosima-fast-dds-documentation))
- [Fast DDS shared memory](https://fast-dds.docs.eprosima.com/en/v2.6.8/fastdds/transport/shared_memory/shared_memory.html) ([details](../overview/references.md#eprosima-fast-dds-shared-memory-documentation))
- [rmw_fastrtps](https://github.com/ros2/rmw_fastrtps/tree/humble) ([details](../overview/references.md#ros2-rmw-fastrtps-source))
- [ros2_control manual](https://control.ros.org/humble/index.html) ([details](../overview/references.md#ros2-control-humble-documentation))
- [rosbridge_suite](https://github.com/RobotWebTools/rosbridge_suite) ([details](../overview/references.md#robotwebtools-rosbridge-source))
- [rosbridge protocol](https://github.com/RobotWebTools/rosbridge_suite/blob/humble/ROSBRIDGE_PROTOCOL.md) ([details](../overview/references.md#robotwebtools-rosbridge-protocol))
- [web_video_server](https://github.com/RobotWebTools/web_video_server/tree/c23b9078b614abdde9270ddd5d9f13c1fc4ad172) ([details](../overview/references.md#robotwebtools-web-video-server-source))
- [robot_localization](https://github.com/cra-ros-pkg/robot_localization/tree/humble-devel) ([details](../overview/references.md#cra-robot-localization-source))
- [slam_toolbox](https://github.com/SteveMacenski/slam_toolbox/tree/2.6.8) ([details](../overview/references.md#slam-toolbox-source))
- [Nav2](https://github.com/ros-navigation/navigation2/tree/1.1.14) ([details](../overview/references.md#nav2-source))
- [Nav2 manual](https://docs.nav2.org/rolling/index.html) ([details](../overview/references.md#nav2-documentation))
- [rtabmap_ros](https://github.com/introlab/rtabmap_ros/tree/humble-devel) ([details](../overview/references.md#introlab-rtabmap-ros-source))
- [MoveIt 2 manual](https://moveit.picknik.ai/humble/index.html) ([details](../overview/references.md#moveit2-documentation))
- [MoveIt 2](https://github.com/moveit/moveit2/tree/humble) ([details](../overview/references.md#moveit2-source))
- [rf2o_laser_odometry](https://github.com/MAPIRlab/rf2o_laser_odometry/tree/ros2) ([details](../overview/references.md#mapir-rf2o-laser-odometry-source))
- [imu_tools](https://github.com/CCNYRoboticsLab/imu_tools/tree/humble) ([details](../overview/references.md#ccny-imu-tools-source))
- [laser_filters](https://github.com/ros-perception/laser_filters/tree/ros2) ([details](../overview/references.md#ros-laser-filters-source))
- [usb_cam](https://github.com/ros-drivers/usb_cam/tree/0.8.1) ([details](../overview/references.md#ros-usb-cam-source))
- [imu_calib (ROS 1 original)](https://github.com/dpkoch/imu_calib/tree/master) ([details](../overview/references.md#dpkoch-imu-calib-source))
- [pySerial manual](https://pyserial.readthedocs.io/en/latest/) ([details](../overview/references.md#pyserial-documentation))
- [OpenCV](https://github.com/opencv/opencv/tree/4.9.0) ([details](../overview/references.md#opencv-source))
- [MediaPipe](https://github.com/google-ai-edge/mediapipe/tree/v0.10.9) ([details](../overview/references.md#google-mediapipe-source))
- [Ultralytics YOLO manual](https://docs.ultralytics.com/) ([details](../overview/references.md#ultralytics-documentation))
- [ONNX Runtime manual](https://onnxruntime.ai/docs/) ([details](../overview/references.md#onnxruntime-documentation))
- [PyTorch 2.2 manual](https://docs.pytorch.org/docs/2.2/) ([details](../overview/references.md#pytorch-documentation))
- [DashScope for Python](https://github.com/dashscope/dashscope-sdk-python) ([details](../overview/references.md#alibaba-dashscope-source))
- [OpenCV package record](https://pypi.org/project/opencv-contrib-python/) ([details](../overview/references.md#opencv-contrib-python-package-record)): the list of requirements
- [Community copy of the maker's Mini firmware](https://github.com/JacksonW1025/JetAuto_RCM) ([details](../overview/references.md#jacksonw1025-rrc-mini-firmware-source))
- [Community copy of the camera driver](https://github.com/SaiOogcn/dev_ws_DanZhao) ([details](../overview/references.md#saioogcn-aurora-930-driver-copy))

</details>

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
