<!--
title: Computer system packages
description: "What is installed on the computer beyond NVIDIA's image -- how the two package lists differ, what the robot needs of it, which archive each package came from, and what to leave out."
part: rebuild
status: draft
order: 31
group: The computer and its software base
-->
# Computer system packages

The packages on the computer are the programs and libraries of its Ubuntu system, outside the container. NVIDIA's card image brings most of them, and the maker added about 1,300 more. The robot's own programs depend on very few of those, because they run in the
[container](../software/container.md) with libraries of its own. So most readers need only the short commands on [computer system image](computer-system-image.md#bring-the-packages-up-to-date), and this page is for two others. One wants a computer with the maker's whole set. The other wants to know whether a package that they
found on the robot matters.

What this page rests on: the package list of the examined robot of 2026-12-29, compared with NVIDIA's image and with the archives of the same day. Nobody has installed the whole set from this description.

Read first: [computer system image](computer-system-image.md), for the image and the update that come before.

## How the robot's packages differ from the image

Two things changed the list after the card was first written. The maker added packages, and an update brought all of them to the newest version. The table gives the result in numbers.

| Compared | Packages |
|---|---|
| In the image | 2351 |
| On the robot | 3501 |
| Added | 1285, of them 408 of ROS 1 Melodic |
| Removed | 135: LibreOffice's programs, Thunderbird, games, KDE's window manager, the music player, and the first set-up, which removes itself |
| Changed version | 339 |

The image already holds what the robot's start needs most: Docker with NVIDIA's runtime, NetworkManager, the SSH server, `gdisk` and `parted`. It also holds CUDA 10.2, cuDNN, TensorRT, VisionWorks, OpenCV 4.1.1, VPI and the Unity, LXDE and GNOME desktops.

**Of the 1285 added packages the robot needs only those in the [short commands](computer-system-image.md#bring-the-packages-up-to-date)** (inferred from what the maker's units and scripts call). ROS 1 is left over from another robot, and nothing uses it.

How this is known: measured, by comparing the robot's [package list](../evidence/2026-12-29-computer-and-container/packages.txt) with the package database inside the [card image](../overview/references.md#nvidia-jetpack-461-card-image).

## Install the whole set

If you want the maker's whole set all the same, you do not have to name 1285 packages. Install the 114 in the folded list and `gnome-alsamixer`; the others follow as their dependencies or come with the update (not tried on a computer). First enter the archives of ROS, Kitware and Yarn from [the next section](#where-the-packages-come-from), each with the key that its owner publishes.

<details>
<summary>The added packages that no other added package asks for, by purpose</summary>

ROS 1; put `ros-melodic-` before each name:

```text
ar-track-alvar bfl cartographer-ros depthimage-to-laserscan desktop-full fiducial-msgs gmapping hector-slam
imu-tools joint-state-publisher-gui joy kobuki-core libuvc-ros moveit multirobot-map-merge navigation
octomap-mapping opencv-apps plotjuggler-ros rgbd-launch robot-localization
roboticsgroup-upatras-gazebo-plugins ros-control ros-controllers rosbridge-server rqt-multiplot rtabmap-ros
slam-karto slam-toolbox teb-local-planner tf2-sensor-msgs trac-ik-kinematics-plugin turtlebot3-msgs usb-cam
web-video-server yocs-msgs
```

Library headers:

```text
libatlas-base-dev libc++-7-dev libc++abi-7-dev libc-ares-dev libcanberra-gtk-dev libcanberra-gtk3-dev
libdc1394-22-dev libfaac-dev libgstreamer-plugins-good1.0-dev liblapacke-dev libmp3lame-dev libnetpbm10-dev
libopenblas-dev libopencore-amrnb-dev libopencore-amrwb-dev libosmesa6-dev libpcap-dev libsdl2-dev libsfml-dev
libtesseract-dev libv4l-dev libvorbis-dev libx264-dev libxine2-dev libxvidcore-dev
```

All others:

| Purpose | Packages |
|---|---|
| Building ROS 1 packages | `python-catkin-tools python-rosdep python-rosinstall python-rosinstall-generator` |
| Python | `python-cffi-backend python-pip python-scikits-learn python-smbus python3-markdown python3-pip python3-pyaudio python3-pyqt5.qtsql python3-serial python3-venv pyqt5-dev-tools` |
| Building programs | `ccache clang-7 gfortran ninja-build exuberant-ctags xorg-dev` |
| Shell and system | `busybox colordiff gparted htop lsof stow terminator unrar xclip zsh-syntax-highlighting` |
| Network and time | `hostapd ntp ntpdate putty wavemon` |
| Remote desktop | `nomachine tigervnc-standalone-server tigervnc-viewer` |
| Sound, camera, serial | `espeak paprefs sox qv4l2 v4l2ucp cutecom picocom` |
| Desktop | `flameshot gir1.2-webkit-3.0 ibus-pinyin remarkable wkhtmltopdf` |
| Others | `kitware-archive-keyring yarn` |

</details>

Beside these, about 200 further Python packages were installed with pip, among them neural network builds for this computer and JupyterLab. Nothing that runs on the computer outside the container uses them beyond those in the short commands. An OpenCV 4.5.5 with CUDA, built from its source, is also there; `jtop` reports it.
From which index or file each of these Python packages was installed left no record, so this part of the maker's set cannot be made again exactly. The robot does not need it.
Names and versions of all are in the [list](../evidence/2026-12-29-computer-and-container/packages-other.txt), and those worth knowing on [operating system](../software/operating-system.md#packages-worth-knowing).

How this is known: measured, from the dependencies in the robot's package list of 2026-12-29. "Asks for" counts dependencies and recommendations.

## Where the packages come from

Almost all packages come from archives that the image already names. Ubuntu's are `bionic`, `bionic-updates`, `bionic-security` and `bionic-backports` of `ports.ubuntu.com/ubuntu-ports`. NVIDIA's are `common` and `t210` of `repo.download.nvidia.com/jetson`, release `r32.7`.

These archives are closed, so an update gives the robot's versions today and will go on doing so. On 2026-12-29 no package on the robot was older than theirs, with two exceptions:

- 17 packages have a newer edition only in the backports, which Ubuntu does not take by itself.
- `tensorrt`, an empty package that only names others, has the version 8.2.1.8 on the robot, as in the image. NVIDIA offers the version 8.2.1.9 with the same dependencies. Why it was not renewed is not known, and it does not matter.

The other packages came by one of these ways. Those in the first two rows, seven in all, are in no archive of this section.

| Package | Came from |
|---|---|
| `cuda-repo-l4t-10-2-local`, three `libvisionworks-...-repo`, `nvidia-container-csv-tensorrt` | inside the image; the first four are local archives |
| `nomachine` 7.17.1-3, `remarkable` 1.87 | single package files; from which address is not recorded. NoMachine's own is `www.nomachine.com`; its settings on the robot were not read |
| `cmake` 3.25.2 | Kitware's archive, `apt.kitware.com` |
| `yarn` 1.22.19 | Yarn's archive, `dl.yarnpkg.com` |
| ROS 1 and Gazebo 9 | the ROS archive, `packages.ros.org/ros/ubuntu` |

A copy with the short commands needs only Ubuntu's and NVIDIA's archives, and pip for four Python packages.

How this is known: measured, by comparing the robot's [package list](../evidence/2026-12-29-computer-and-container/packages.txt) with the archives' own lists of 2026-12-29.

## What a rebuild should not copy

Even a copy with the whole set should not take over the robot's list of sources as it is. It also names the unstable Neovim archive and NodeSource's `node_10.x`, but no installed package comes from them. NVIDIA's, ROS's, Neovim's and NodeSource's lines stand in it twice, and so do most lines of the local archives. Leave the repeated lines and the two unused archives out.

Two archives are not in the list: Kitware's and Yarn's, from which two of the packages came. If you want those two packages, enter the archives yourself.

How this is known: measured on 2026-12-29 ([package sources](../evidence/2026-12-29-computer-and-container/package-sources.txt)).

**Next:** back to [computer system image](computer-system-image.md#account-names-and-places) for the account and the settings, which follow the update; then the [start-up chain](start-up-chain.md).

## Open questions

Nobody has installed the 114 packages on a fresh card, so whether they bring in all others in today's versions is not proven. The [comparison of the lists](computer-system-image.md#check-your-copy) will show it.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Install the whole set:** install it on a second card and compare the result with the robot's package list.

</details>

## References

<!-- BEGIN GENERATED references -->
- [NVIDIA's card image for the Nano](https://developer.nvidia.com/jetson-nano-sd-card-image) ([details](../overview/references.md#nvidia-jetpack-461-card-image))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
