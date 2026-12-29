<!--
title: Fill the container
description: "The order in which the container gets its content -- base system, account, ROS and Python packages, three workspaces, shell files, the command that makes it, and the list of files that must be there before the robot's first start."
part: rebuild
status: draft
order: 4
group: Start here
-->
# Fill the container

The container is a closed-off Linux system on the robot's computer that holds ROS 2 and every program that moves the robot. No finished copy
of it is public, so a rebuild makes its own from public sources. That takes eight steps, from a plain Ubuntu to the last data file. At the end
you have a container in which the robot's normal start can run, and an image from which you can make it again.
Remember the data files: most of them are read only when the robot starts, so nothing warns you earlier. Without
the file of the start pose, for example, the robot simply does not stand up.

This page rests on Docker's record of the examined robot's container, its lists of packages, and the maker's code. **The steps were not carried out.** They
are not the maker's way either: the maker filled its container by hand while it was running, and never wrote the ROSpider's programs back into
an image ([how it came about](../software/container.md#how-it-came-about)).

Read first: [the container](../software/container.md), and [computer system image](computer-system-image.md) for the computer around it.

The drawing shows what goes into the image, the template you build, and what the finished container gets from the computer around it.

```mermaid
flowchart TB
  subgraph image ["Your image: steps 1 to 6"]
    A["1. Ubuntu 22.04, account ubuntu"] --> B["2. ROS and Ubuntu packages"]
    B --> C["3. Python packages"]
    C --> D["4. Third-party workspaces"]
    D --> E["5. The robot's workspace"]
    E --> F["6. Shell files"]
  end
  subgraph computer ["The robot's computer"]
    H["Shared folders"]
    V["Devices: control board,<br>lidar, camera"]
  end
  F --> G["7. The container rospider"]
  H --> G
  V --> G
  G --> I["8. Data files checked"]
  I --> S["First start of the robot"]
```

## How the pieces rest on each other

Follow the walking program (`/controller`) from its file to the first movement. It is a Python file in the maker's workspace `~/ros2_ws`. A
workspace is a folder in which ROS packages are built from source. ROS finds the program there because the shell files, which every new shell
reads, put the workspace on the search path.

The program then loads what it needs from three places. SciPy comes from Ubuntu, NumPy from the account's own folder, and the message
types, the agreed layouts of what programs send each other, from packages that were built in the workspace.

Now it can send leg positions on `/servo_controller`, a topic, which is a named channel between programs. The servo program
(`/controller_manager`) receives them. It knows its joints only from a settings file. Last, the small program `init_pose` plays a
stored motion that puts the robot on its feet. That file lies outside the container, in a folder shared with the computer.

So four things have to agree: packages, workspaces, shell files and data files. A wrong package can already stop the build, as a much newer
`setuptools` does. A gap in the search paths or the data files shows only at the start. That is why each step below ends with a test, and why the data files have a list of
their own.

How this is known: the maker's code; the places of the packages were measured in the container.

## What you need

Everything can be downloaded, except a few files that you write yourself. The scarce thing is room: the examined robot's memory card had only about [5 GB free](../software/container.md#making-a-copy).

| Item | What to take |
|---|---|
| A 64-bit ARM computer with Docker | the robot's own computer serves; a PC only with emulation, which is slow |
| Room on its drive | 30 GB. The maker's image has 14.7 GB and its container 5 GB more |
| Base system | the image `ubuntu:jammy-20240212`, which still has [its record](../overview/references.md#docker-hub-ubuntu-jammy-20240212) |
| ROS and Ubuntu packages of the right date | the [archive of old ROS packages](../overview/references.md#ros-snapshots-humble-archive) and [Ubuntu's own](../overview/references.md#canonical-ubuntu-snapshot-service) |
| The robot's programs | the [maker's public code](../overview/references.md#maker-code), corrected as the program pages say, or your own |

How this is known: sizes measured on 2026-12-29; what the archives and Docker Hub still offer was looked up on the same day.

## The eight steps

Write steps 1 to 6 into a recipe for `docker build`, not into a running container by hand. Then you can make the container again whenever you need it. Run the test of each step in a shell of the image as built so far.

Each step names the smallest set: what a normal start of the robot needs, with board, servos, walking, arm, sensors and the phone app's modes. It leaves
out mapping, navigation, examples and voice. A link leads to the full set.

### 1. Base system and account

Begin with the Ubuntu 22.04 image named above and install the shell `zsh`. Make the account `ubuntu` with number 1000, group 1000 and home folder `/home/ubuntu`, as in
[the original](../software/container.md#set-up).

**You can go on when** `id ubuntu` shows 1000 twice and `dpkg --print-architecture` prints `arm64`.

Do not begin with the image `ros:humble`, although the maker did. [Today's image of that name](../overview/references.md#docker-hub-ros-image) holds newer ROS packages than
the robot. The image of February 2024 could be fetched only by its digest, its exact number, and the robot does not tell it: the maker's image was imported as a file, and
Docker keeps no digest for such an image. A dated plain Ubuntu with ROS from the dated archive leads to the same packages. The arm64 image of 2024-02-12 begins with the digest `ca165754e2f9`.

### 2. ROS and Ubuntu packages

Install the packages at the robot's versions, then hold them, so that a later upgrade does not mix versions. [ROS 2 set-up](ros-setup.md#where-the-old-versions-can-still-be-had)
tells which dated archive has which version, and covers the full set.

The smallest set follows. Each ROS package name begins with `ros-humble-`, and what a package depends on comes along.

| From | Packages |
|---|---|
| ROS: core and robot model | `ros-base`, `xacro`, `robot-state-publisher`, `joint-state-publisher`, `control-msgs` |
| ROS: pictures | `cv-bridge`, `image-transport` |
| ROS: position, motion sensor, lidar | `robot-localization`, `imu-filter-madgwick`, `laser-filters` |
| ROS: phone app and other web clients | `rosbridge-server` |
| ROS: helper functions for launch files | `nav2-common` |
| ROS: the build tool; this name stands without `ros-humble-` | `python3-colcon-common-extensions` |
| Ubuntu: used when the robot runs | `python3-psutil`, `python3-scipy`, `python3-yaml` |
| Ubuntu: used by steps 3 to 5 | `python3-pip` for the Python packages; `git` to fetch sources; `build-essential` for `make`; `libboost-filesystem-dev`, `libboost-regex-dev` and `libboost-thread-dev` for `async_web_server_cpp` and `web_video_server` |

Do not leave out `nav2-common`, although it belongs to navigation. Two launch files, the files that start groups of programs, use its functions in the normal start. Without it nothing
starts.

The builds need still more, but all of it comes along as a dependency, also without the packages that `apt` only recommends: the C++ compiler, `cmake`, `pkg-config`, and the header files of OpenCV, FFmpeg, OpenSSL, Eigen and yaml-cpp (`libopencv-dev`, `libavcodec-dev`,
`libavformat-dev`, `libavutil-dev`, `libswscale-dev`, `libssl-dev`, `libeigen3-dev`, `ros-humble-yaml-cpp-vendor`). The camera driver's needs, `tf2-geometry-msgs` and `angles`, come with `robot-localization`. In all, the set makes 877 packages.

**You can go on when** `ros2 pkg list` works in a shell that read `/opt/ros/humble/setup.zsh`.

### 3. Python packages

Python packages go into two places, and the order matters. Install first into `/usr/local` as root, then into the account's own folder `~/.local`. Python looks in the account's folder first, so a
package there hides one of the same name in `/usr/local`. The smallest set, with the robot's versions:

| Where | Package | Needed by |
|---|---|---|
| `/usr/local`, installed as root | `opencv-contrib-python` version 4.12.0.88, which brings `numpy` 2.2.6 | the modes that look at pictures |
| the account's `~/.local` | `numpy` 1.24.4 | nearly all; it hides the newer one |
| the same | `pyserial` 3.5 | the board driver (`/ros_robot_controller`) |
| the same | `mediapipe` 0.10.9 with `protobuf` 3.20.3; see below | `hand_trajectory` |
| the same | `transforms3d` 0.4.1 | the shared module `sdk.common` |
| the same | `setuptools` 58.2.0 | the build: `--symlink-install` of Python packages does not work with much newer ones |

The full set is in the [list with versions](../evidence/2026-12-29-computer-and-container/container-python-added.txt). Three of these packages need care:

- **NumPy:** install 1.24.4 last in the account, because another package may bring a newer one.
- **OpenCV:** do not install it in the account, because it would hide the version in `/usr/local`. `pip list` on the robot names an older version there, but [its files are gone](../software/container.md#python-in-the-container-reports-one-opencv-version-and-loads-another).
- **MediaPipe:** version 0.10.9 is no longer offered for this processor. The [package index](../overview/references.md#mediapipe-package-record) has 0.10.15 and 0.10.18 for Python 3.10 on arm64,
  and 0.10.18 asks for `protobuf` 4.25.3 or later, below 5. Whether the robot's programs run with a newer version was not tried, but [what the examples call is unchanged in both](example-programs-hands-and-bodies.md#which-mediapipe-to-take). In the smallest set only the phone app's hand gestures need MediaPipe, so you can begin without it.

**You can go on when**, as `ubuntu`, `import cv2, numpy` gives the versions 4.12.0 and 1.24.4.

### 4. Third-party workspaces

Some drivers and helpers come from others and are built from source, in two workspaces under `~/third_party_ros2`. The smallest set in `third_party_ws` is
`async_web_server_cpp` and `web_video_server` (pictures for the phone app), `ldlidar_stl_ros2` (the lidar) and `imu_calib` (the motion sensor's correction). The camera driver is built in `aurora_ws`.
Sources, edits and build commands are on [third-party software](third-party-software.md#building).

**You can go on when** `ros2 pkg executables imu_calib` names `apply_calib`, in a shell that has read `~/third_party_ros2/third_party_ws/install/local_setup.zsh`.

### 5. The robot's workspace

The robot's own programs go into `~/ros2_ws/src`. They compile without the packages of step 4, but look for them when they run. The smallest set is 15 of the [packages of the workspace](../software/ros2-workspace.md):

| Job | Packages |
|---|---|
| Message types | `interfaces`, `kinematics_msgs`, `servo_controller_msgs`, `ros_robot_controller_msgs`, `arm_kinematics_msgs` |
| Shared modules | `sdk` |
| Board, servos, legs, arm | `ros_robot_controller`, `servo_controller`, `kinematics`, `controller`, `arm_kinematics` |
| Robot model | `rospider_description` |
| Sensors, phone app's modes, start | `peripherals`, `app`, `bringup` |

Build as `ubuntu`, with only ROS itself read into the shell (not tried on the robot):

```sh
source /opt/ros/humble/setup.zsh
cd ~/ros2_ws
colcon build --event-handlers console_direct+ --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
```

Keep the folder `build` afterwards, because the installed Python packages only [point into it](ros-setup.md#the-environment-that-results).

**You can go on when** the build ends without an error and `import kinematics.kinematics` works in Python, in a shell that has read `~/ros2_ws/install/local_setup.zsh`.

### 6. Shell files and stop script

Now make both kinds of workspace known to every new shell. Write all of the [four shell files](ros-setup.md#the-four-shell-files), and the [stop script](helper-scripts.md#the-stop-script), which ends the robot's programs.

**You can go on when** a new `zsh` prints `humble` and `14` for `echo $ROS_DISTRO $ROS_DOMAIN_ID`. The number 14 is the ROS domain; programs with another number do not see the robot's.

### 7. Make the container

The image is complete, so the rest happens on the computer. Make the folders `/home/ubuntu/software` and `/home/ubuntu/docker/tmp`, which the container will share. Then
make the container with [the command on the start-up chain](start-up-chain.md#the-containers-own-start).

Do this on a computer that has no container `rospider` yet. On a robot that has one, do not remove it to make room, because the robot's programs [are only in it](../software/container.md#what-survives).

**You can go on when** `docker inspect` agrees with the [table of settings](../software/container.md#set-up).

### 8. Put the data files in place

Last come the settings, the calibration and the start pose. [The next section](#what-must-be-there-before-the-first-start) lists the files, and
[settings and calibration](settings-and-calibration.md#every-settings-file) covers the full set. Files under `~/ros2_ws` belong in your recipe too, or they are lost when you make the container again. Those under `~/software`
lie on the computer.

**You can go on when** every line of the list is true.

How this is known: the smallest set was read from the launch files and import lines of the programs that ran on the robot on 2026-12-29. What the builds need is from the build files of the four public projects and of the robot's packages; what comes along was worked out with `apt` from the archives' own package lists, without installing anything. Versions, account and folders were measured in its container. What the package index
and Docker Hub still offer was looked up on 2026-12-29. The build command is in a file of the maker in the workspace. That `setuptools` must be old is common knowledge about this build tool; the robot has exactly that version.

## Steps 1 to 6 as one recipe

The six steps that make the image fit into one file for `docker build`. **It has not been run.** Only its two package steps were worked out against the archives' lists. They install 877 packages. Of these, 856 have exactly the robot's version, and the seven for web clients have the robot's version numbers after the second step.

Put these things into one folder, beside the recipe named `Dockerfile`:

| In the folder | What it holds |
|---|---|
| `dated.list` | the four package sources, printed below |
| `third_party_ros2/` | `third_party_ws/src` and `aurora_ws/src` with the sources of [step 4](#4-third-party-workspaces) |
| `ros2_ws/` | `src` with the packages of [step 5](#5-the-robots-workspace) and the settings files of the [list below](#what-must-be-there-before-the-first-start), and the workspace's `.zshrc`, `.robotrc` and `.typerc` |
| `home.zshrc`, `stop_ros.sh` | the first [shell file](ros-setup.md#the-four-shell-files) and the [stop script](helper-scripts.md#the-stop-script), which must have the right to be run |

The file `dated.list` takes everything from one day of each archive, so that no package of today gets in:

```text
deb http://ports.ubuntu.com/ubuntu-ports/ jammy main universe
deb [check-valid-until=no] https://snapshot.ubuntu.com/ubuntu/20240604T000000Z/ jammy-updates main universe
deb [check-valid-until=no] https://snapshot.ubuntu.com/ubuntu/20240604T000000Z/ jammy-security main universe
deb [check-valid-until=no signed-by=/usr/share/keyrings/ros-snapshots.gpg] http://snapshots.ros.org/humble/2024-05-23/ubuntu jammy main
```

The recipe begins with a helper stage that only fetches the key of the ROS archive and the certificates for `https`:

```dockerfile
FROM ubuntu:jammy-20240212 AS keys
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates gnupg dirmngr
RUN gpg --batch --keyserver hkp://keyserver.ubuntu.com:80 --recv-keys 4B63CF8FDE49746E98FA01DDAD19BAB3CBF125EA \
 && gpg --batch --export 4B63CF8FDE49746E98FA01DDAD19BAB3CBF125EA > /ros-snapshots.gpg

FROM ubuntu:jammy-20240212
ENV DEBIAN_FRONTEND=noninteractive
COPY --from=keys /ros-snapshots.gpg /usr/share/keyrings/
COPY --from=keys /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY dated.list /etc/apt/sources.list

# Step 2: everything from May and June 2024, then the seven packages for web clients that the maker renewed later
RUN apt-get update && apt-get install -y --no-install-recommends \
      zsh build-essential git python3-pip python3-psutil python3-scipy python3-yaml \
      libboost-filesystem-dev libboost-regex-dev libboost-thread-dev python3-colcon-common-extensions \
      ros-humble-ros-base ros-humble-xacro ros-humble-robot-state-publisher ros-humble-joint-state-publisher \
      ros-humble-control-msgs ros-humble-cv-bridge ros-humble-image-transport ros-humble-robot-localization \
      ros-humble-imu-filter-madgwick ros-humble-laser-filters ros-humble-rosbridge-server ros-humble-nav2-common
RUN sed -i 's/2024-05-23/2025-08-15/' /etc/apt/sources.list && apt-get update \
 && apt-get install -y --no-install-recommends ros-humble-rosbridge-server ros-humble-rosbridge-library \
      ros-humble-rosbridge-msgs ros-humble-rosapi ros-humble-rosapi-msgs \
      ros-humble-diagnostic-msgs ros-humble-diagnostic-updater \
 && apt-mark hold $(dpkg-query -W -f '${Package} ')

# Steps 1 and 3: the account, and the Python packages in their two places
RUN groupadd -g 1000 ubuntu && useradd -u 1000 -g 1000 -m -s /usr/bin/zsh ubuntu
RUN pip3 install --no-cache-dir 'opencv-contrib-python==4.12.0.*' numpy==2.2.6
USER ubuntu
RUN pip3 install --user --no-cache-dir --no-deps pyserial==3.5 transforms3d==0.4.1 setuptools==58.2.0 numpy==1.24.4

# Steps 4 and 5: each build reads only ROS itself into its shell
COPY --chown=1000:1000 third_party_ros2 /home/ubuntu/third_party_ros2
COPY --chown=1000:1000 ros2_ws /home/ubuntu/ros2_ws
RUN . /opt/ros/humble/setup.sh && cd ~/third_party_ros2/third_party_ws \
 && colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install
RUN . /opt/ros/humble/setup.sh && cd ~/third_party_ros2/aurora_ws \
 && colcon build --cmake-args -DSTREAM_SDK_TYPE=AURORA930
RUN . /opt/ros/humble/setup.sh && cd ~/ros2_ws \
 && colcon build --cmake-args -DCMAKE_BUILD_TYPE=Release --symlink-install

# Step 6: shell file and stop script; the container itself starts as root in /, like the original
COPY --chown=1000:1000 home.zshrc /home/ubuntu/.zshrc
COPY --chown=1000:1000 stop_ros.sh /home/ubuntu/.stop_ros.sh
USER root
WORKDIR /
CMD ["/bin/zsh"]
```

Build it on a 64-bit ARM computer with `docker build -t YOUR_IMAGE .`. If the archive of one of the days is gone, take the nearest later one and compare the versions with the [robot's list](../evidence/2026-12-29-computer-and-container/container-packages.txt).
MediaPipe is left out here, so `hand_trajectory` ends at its start; add it to the second `pip3` line [in a version that you choose](#3-python-packages).

How this is known: written for this spec from the steps above. The dates, the key and what each day of the archives holds are told on [ROS 2 set-up](ros-setup.md#where-the-old-versions-can-still-be-had).

## What must be there before the first start

A container that passes all seven tests can still fail at the first start, because no test opens the data files. So go through this list just before stage 10 of [from parts to a walking robot](commissioning.md#10-first-start-on-the-stand). The
last column also works backwards: find what you see, and the first column names the missing file. Paths are those in the container; `~` is `/home/ubuntu` and `src` is `~/ros2_ws/src`.

| File | Take or make | If it is missing (inferred) |
|---|---|---|
| `~/ros2_ws/.typerc` | [write it](ros-setup.md#homeubunturos2_wstyperc) | the first launch file asks for the variable `need_compile` and stops: no program starts |
| `src/driver/controller/config/ekf.yaml` and `init_pose.yaml` | maker's public code, or [write them](settings-and-calibration.md#every-settings-file) | the launch stops with an error: no program starts |
| `src/driver/servo_controller/config/servo_controller.yaml` | the same | the servo program has no joints, so no servo moves |
| `src/simulations/rospider_description`: `urdf/rospider.xacro` with the files it names, and `meshes` | the same; [robot description](robot-description.md) | the launch cannot make the robot model |
| `src/peripherals/config/imu_calib.yaml` | [a neutral one](commissioning.md#7-prepare-the-computer-outside-the-robot), later your own | `imu_calib` ends; `/imu_corrected`, `/imu` and `/odom` stay silent |
| `src/peripherals/config/lidar_filters_config.yaml` | the robot's values, [not the public file's](lidar-and-camera-integration.md) | the filter passes every scan on unchanged, so `/scan` also holds the readings nearer than 0.2 m |
| `~/software/actionset_editor/ActionGroups/init.d6a` | [make it](stored-motion-files.md#making-a-file); the public code has none | the robot does not stand up: `init_pose` prints a line and reports itself ready |
| `~/software/lab_tool/lab_config.yaml` | [write it](camera-calibrations.md#color-limits) | `line_following` and `intelligent_kick` end at their start |
| `src/example/example/mediapipe_example/include/model/hand_landmarker.task` | [fetch it](software-without-source.md#other-models-and-unused-files) | `hand_trajectory` ends at its start; the path is written into the program |
| `/dev/rrc`, `/dev/lidar`, the camera on USB | [device rules](helper-scripts.md#device-rules) on the computer | the board driver, the lidar or the camera program has nothing to talk to |

The start pose `init.d6a` is the one that catches people. `init_pose` waits for the servo program, looks for the motion, and says "ready" also when the file is not there. So watch the legs,
not the list of running programs.

How this is known: each effect was read from the program that opens the file, and none was tried (inferred).

## Check your copy

These tests compare the finished container with the original without moving anything. Run them before you start the robot's programs, because the restart in the last row ends every program in the container. None was run on a
rebuilt container. All but the last row are typed in a shell of the container.

| Test | Expected |
|---|---|
| `sha256sum` of each file under `src`, compared with [the robot's list](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt), if you took the maker's code | the files under `driver` agree without exception; the others that differ are named on [ROS 2 workspace](../software/ros2-workspace.md#the-robots-copy-is-not-the-public-copy) |
| `python3 -c "import cv2, numpy, mediapipe, serial, transforms3d, scipy; print(cv2.__version__, numpy.__version__)"` | `4.12.0 1.24.4`; leave out `mediapipe` if you did not install it |
| `ros2 pkg prefix controller` | `/home/ubuntu/ros2_ws/install/controller` |
| `sqlite3` or Python: the rows of `init.d6a` | [one row](stored-motion-files.md#the-start-pose): 1000 ms, then the 24 counts of the column "Count when standing" on [first movements](commissioning-joints.md#reference) |
| On the computer: `docker restart rospider`, then `docker exec rospider ls /home/ubuntu/software /dev/rrc` | the shared folder and the device are there again |

Then start the board driver alone, with the control board joined. By its code it moves nothing (not tried on a rebuild). The topic `/ros_robot_controller/battery` must carry a value once a second.

```sh
ros2 launch ros_robot_controller ros_robot_controller.launch.py
```

When all is well, make a copy: `docker save` of the image and a copy of `/home/ubuntu/software`. Files that you changed in the running container are not in the image, so bring them into your recipe first.

How this is known: checksums, versions and the start pose were read from the examined robot on 2026-12-29. The answer of `ros2 pkg prefix` follows from the folders there (inferred). The behavior of the board driver is from [its page](board-driver-program.md).

## What a rebuild must copy, and what not

A few names must stay as they are, because other parts are written for them. Keep the container's name `rospider`, by which every script calls it. Keep the account `ubuntu` with its home
folder, because programs hold paths below it.

Three things of the original are better left behind:

- **Programs that exist only in the container.** The robot's are gone if its container is removed. Put yours into the image, or into a folder of the computer that the container shares.
- **The unused rest:** ROS 1, a text editor, drivers of other cameras and lidars, about 2 GB ([list](third-party-software-tools.md#how-to-use-the-list)).
- **The unnamed volume**, an empty storage area of Docker that hangs on a folder named `:`. [Nothing needs it](../software/container.md#reference).

How this is known: Docker's record and the folder sizes, measured; the names from the scripts and programs of the maker.

**Next:** back to [stage 7 of the first start](commissioning.md#7-prepare-the-computer-outside-the-robot), where the container meets the control board, or on to [the start-up chain](start-up-chain.md), which starts the programs in it at power-on.

## Open questions

The recipe follows from readings of a finished container, so the first person who runs it will find what this page overlooks.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The eight steps:** carry out all steps on a second 64-bit ARM computer with the smallest set, and enter every package that was missing.
- TODO(robot-on): **What must be there before the first start:** in that second container, take away one file at a time and enter what the start then does.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
- [Official ROS image](https://hub.docker.com/_/ros) ([details](../overview/references.md#docker-hub-ros-image))
- [Ubuntu image of 2024-02-12](https://hub.docker.com/v2/repositories/library/ubuntu/tags/jammy-20240212) ([details](../overview/references.md#docker-hub-ubuntu-jammy-20240212))
- [Ubuntu snapshots](https://snapshot.ubuntu.com/) ([details](../overview/references.md#canonical-ubuntu-snapshot-service))
- [ROS 2 Humble snapshots](http://snapshots.ros.org/humble/) ([details](../overview/references.md#ros-snapshots-humble-archive))
- [MediaPipe package record](https://pypi.org/project/mediapipe/) ([details](../overview/references.md#mediapipe-package-record))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
