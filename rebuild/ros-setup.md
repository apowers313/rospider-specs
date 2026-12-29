<!--
title: ROS 2 set-up
description: "The ROS 2 environment every program of the robot runs in -- versions, set-up files, messaging library, delivery settings, names, processes, and the complete graph at power-on."
part: rebuild
status: draft
order: 33
group: The computer and its software base
-->
# ROS 2 set-up

ROS 2 carries every message between the robot's programs: walking commands, servo positions, pictures and scans. These programs run in the container and take their ROS 2 settings from the shell that starts them. For a rebuild you install public packages and write four shell files. The rest is agreement on four things: the domain number (only programs with the same number find each other), message types, names and delivery settings. If yours match the original's, a rebuilt program and an original one can work side by side. Remember that a mistake is silent: if one of the four is wrong, the messages stay away and no error says so.

This page rests on readings of the examined robot of 2026-12-29 (its files, its environment and its running programs) and on the maker's code. No step of a rebuild on this page was tried. The control board had no battery power during the readings, so the motion sensor was silent, and what flows from it on the battery is still open.

Read first: [the container](../software/container.md), which this set-up goes into. The basic words of ROS 2 are explained with an example on [ROS 2 basics](../api/ros2-basics.md#how-a-reading-reaches-your-program).

The drawing follows the settings from the start script down to the running programs. The two boxes below `.robotrc` are the ones to get right: they hold the domain number and decide which packages are found.

```mermaid
flowchart TD
  S["Start script on the computer"] -->|"opens a zsh"| Z
  subgraph C ["The container"]
    Z[".zshrc of the home folder"] -->|reads| W[".zshrc of the workspace"]
    W -->|reads| R[".robotrc"]
    R -->|reads first| T[".typerc:<br>switches, domain number"]
    R -->|reads then| O["Four sets of packages:<br>ROS 2, maker's, third-party, camera"]
    T -->|variables| L["Launch file<br>bringup.launch.py"]
    O -->|search paths| L
    L -->|starts| N["The robot's programs:<br>26 processes, 44 nodes"]
    N <-->|"messages,<br>domain 14"| D["Fast DDS,<br>the messaging library"]
  end
```

## How a program gets its ROS 2 set-up

Follow the settings of one program at power-on. A start script on the computer runs one line in the container, as the user `ubuntu` in `/home/ubuntu`: a shell, `zsh`, that reads `~/.zshrc` and then starts `ros2 launch bringup bringup.launch.py`.

The file `~/.zshrc` hands over to the `.zshrc` of the maker's workspace, the folder with the maker's programs. That file hands over to `.robotrc`, which first reads the maker's switches from `.typerc`, among them the domain number. Then it makes four sets of packages known, one after the other: ROS 2 itself, the maker's workspace, the third-party workspace, and the camera driver's.

The launch file, a list of programs to start together, starts its programs with this environment. Each program opens Fast DDS, the library that carries the messages, on the domain number it finds in `ROS_DOMAIN_ID`. There it announces its *nodes* (its named members of the network), the *topics* (named channels) on which they send and listen, and the *services* (requests with a reply) that they answer. The others find it without any central program.

This has three consequences:

- A program started in a shell that did not read these files, such as `bash`, has no ROS at all.
- A change in `.typerc` reaches a program only when that program is started again.
- The set of packages read last wins, so a package in the camera workspace hides one of the same name in the others.

How this is known: measured (the files, and the environment of a shell opened as the start script opens it). That the running programs hold the same environment is inferred.

## What you need

Before the shell files can set anything up, ROS 2 has to be installed, and its version matters if you want the robot's behavior. The container runs Ubuntu 22.04 on arm64 with 493 packages whose names begin with `ros-humble-`. All are public; Humble is the name of this edition of ROS 2. Their exact versions are in [container-packages.txt](../evidence/2026-12-29-computer-and-container/container-packages.txt). These decide how programs are built, started and connected:

| Package | Version | What it does |
|---|---|---|
| `ros-humble-ros-base` | 0.10.0 | the core of ROS 2 Humble |
| `ros-humble-rmw-fastrtps-cpp` | 6.2.6 | connects ROS 2 to Fast DDS; in use |
| `ros-humble-fastrtps` | 2.6.8 | the messaging library Fast DDS; in use |
| `ros-humble-rmw-cyclonedds-cpp` | 1.3.4 | connects ROS 2 to Cyclone DDS; installed, not used |
| `ros-humble-rclpy` | 3.3.13 | the Python library under nearly all of the maker's programs |
| `ros-humble-launch-ros` | 0.19.7 | starts the programs |
| `python3-colcon-common-extensions` | 0.3.0, with `python3-colcon-core` 0.16.1 and `python3-colcon-ros` 0.4.1 | the program `colcon`, which builds the workspaces |

The maker's workspace is built from [the maker's packages](../software/ros2-workspace.md), and the third-party and camera workspaces as told on [third-party software](third-party-software.md#building).

### Where the old versions can still be had

An ordinary installation gives you other versions than the robot's, because the ordinary ROS package archive keeps only the newest of each package. The [archive of old ROS packages](../overview/references.md#ros-snapshots-humble-archive) keeps the state of chosen days, called snapshots. No single day has the whole set. The table says which snapshot holds which of the 493 packages; the names leave out `ros-humble-`:

| Packages | Where they are |
|---|---|
| 467 | the snapshot of 2024-05-23, in exactly these versions |
| 12: `apriltag-msgs`, `aruco-msgs`, `aruco-opencv-msgs`, and of RTAB-Map `demos`, `examples`, `launch`, `odom`, `ros`, `rviz-plugins`, `slam`, `util` and `viz` | the snapshot of 2026-01-07, in exactly these versions |
| 13: `rosbridge-suite`, `rosbridge-server`, `rosbridge-library`, `rosbridge-msgs`, `rosapi`, `rosapi-msgs`, `camera-calibration`, `diagnostic-msgs`, `diagnostic-updater`, `usb-cam`, `rtabmap`, `rtabmap-conversions`, `rtabmap-sync` | no snapshot holds this build. The snapshot of 2025-08-15 has the same version numbers of all 13, built some weeks earlier |
| 1: `librealsense2` 2.54.1 of 2024-02-17 | the snapshots of 2024-02-22 to 2024-04-18; later ones have 2.55.1 |

The mixture has a history. The packages of May 2024 came with an upgrade on 2024-06-03. Later the maker added single packages: the rosbridge suite on 2025-10-10, `usb-cam` and `camera-calibration` on 2025-11-13 and 14, the diagnostic packages and `sync` of RTAB-Map (a map-making program) on 2025-12-22 and 23, and the rest of RTAB-Map on 2026-02-04. The messages of RTAB-Map stayed at the older version, 0.21.4, beside programs of 0.22.1.

A rebuild can come very close to this set in six steps (not tried on the robot or in a fresh container):

1. Make a list of the wanted versions from the package file above.
2. Add the snapshot of 2024-05-23 as the only ROS source, with the line `deb http://snapshots.ros.org/humble/2024-05-23/ubuntu jammy main`. For another day change only the date in it. The archive signs with a public key of its own, not that of the ordinary ROS archive, and `apt` refuses the archive without it. Fetch the key from `keyserver.ubuntu.com` by its fingerprint, `4B63 CF8F DE49 746E 98FA 01DD AD19 BAB3 CBF1 25EA`, as the [page of the snapshots](../overview/references.md#ros-snapshot-repository-documentation) says. It is valid until 2027-06-01. The commands stand in the [recipe for the container](commissioning-container.md#steps-1-to-6-as-one-recipe).
3. Take `librealsense2` from the snapshot of 2024-04-18 first, and hold it, because later snapshots have a newer one. Then install the 467 packages with their versions from that of 2024-05-23. In the same step install `colcon`: the 23 packages of the package file whose names begin with `python3-colcon-`, and hold them. The two later snapshots have a newer `colcon` (core 0.20), which may lay out the workspaces in another way.
4. Change the source to the snapshot of 2025-08-15 and install the 13 by name and version number, without the date at the end. For `diagnostic-msgs` and `diagnostic-updater` this is an upgrade: `robot-localization` and others needed them, so step 3 brought them along as 4.2.3 and 3.1.2. The robot has 4.9.0 and 4.0.6.
5. Change it to 2026-01-07 and install the 12. Do not let the installer upgrade anything else.
6. Only now hold all packages at their versions, so that a later upgrade does not mix them. `dpkg` then marks them `hi` in place of `ii`, so a script that counts installed packages has to accept both.

The set fits together on paper: with the 13 replaced as in step 4, every dependency that the 493 packages declare in these lists is met by the packages of the robot's container.

How this is known: versions and install dates measured in the container; the comparison was made for this spec on 2026-12-29 with the archive's arm64 package lists for the 19 snapshots from 2024-02-22 to 2024-08-28 and from 2025-08-15 on. For `colcon` the four snapshots of the steps were compared: those of 2024-04-18 and 2024-05-23 hold all 23 in the robot's versions. The signatures of the snapshots of 2024-05-23 and 2026-01-07 were checked with the key of this fingerprint, and they are good.

## The four shell files

With the packages in place, four files make them known to every shell. They belong to the user and group `ubuntu` in the container and have mode 644, and each of the first three reads the next. The mode matters for `.typerc`: the maker's settings program rewrites it in place, as the user `ubuntu`, so that user must be able to write it. The robot depends on two of them: `.robotrc` loads ROS 2 and the workspaces, and `.typerc` holds the switches. The other two mostly lead there and make typing easier.

Write the files anew with the content below, which is all that the robot needs; each section says which steps are only comfort. Anything else that you like to have in a shell in which you type is your own choice. All four are written for zsh. "To read" a file means that the shell runs its lines, so that the variables stay set. Keep the order of the steps, because a later one can override an earlier one. "Set" a variable always means export it (`export NAME=value`), because only exported variables reach the programs. The original exports every variable named below.

The image also has an entry script, `/ros_entrypoint.sh`, from the official ROS image. You can ignore it: the maker switched off its line that loads ROS 2, so it only starts the command it is given, and the container does not use it.

### `/home/ubuntu/.zshrc`

This is the file that the start script names; a zsh in which a person types reads it by itself. Its one necessary step is the third; the others help that person.

1. Set the shell option `no_nomatch`, so that a word with `*` or brackets that fits no file is passed on unchanged. ROS 2 arguments with brackets need this.
2. If the prompt theme powerlevel10k has stored a quick prompt, read it. Its file is `p10k-instant-prompt-<account>.zsh` in `~/.cache`, or in `XDG_CACHE_HOME` if that variable is set.
3. Read `/home/ubuntu/ros2_ws/.zshrc`.
4. Read `/usr/share/colcon_cd/function/colcon_cd.sh` and set `_colcon_cd_root` to `/opt/ros/humble/`. This gives the command `colcon_cd`, which changes to the folder of a package.
5. Switch on command completion for `colcon` and `ros2`: read `/usr/share/colcon_argcomplete/hook/colcon-argcomplete.zsh`, then run `register-python-argcomplete3` for each of the two names and carry out what it prints.

### `/home/ubuntu/ros2_ws/.zshrc`

The second file belongs to the workspace. Only step 2 matters to the robot; the rest is comfort for a person at the shell.

1. Set `no_nomatch`.
2. Read `/home/ubuntu/ros2_ws/.robotrc`.
3. Repeat steps 2, 4 and 5 of the file above.
4. Set `ZSH` to `~/.zsh`. The prompt theme of the next step lies below this folder.
5. Read the prompt theme `~/.zsh/plugins/powerlevel10k/powerlevel10k.zsh-theme`, then `/usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh` and `/usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh`, then `~/.p10k.zsh`, the theme's settings, if it exists. A rebuild may choose its own looks. The first is a [source folder](third-party-software-tools.md#how-to-use-the-list), the next two are Ubuntu packages of those names (0.7.1 and 0.7.0), and [the recipe for the container](commissioning-container.md#steps-1-to-6-as-one-recipe) installs none of them. The original reads the three without looking whether they are there, and a missing one gives an error line at every start of a shell. So in your copy read each file only if it exists.
6. If `dircolors` is there, set the colors and let `ls`, `grep`, `fgrep` and `egrep` show them (`--color=auto`).
7. Make short commands: `ll` is `ls -alF`, `la` is `ls -A`, `l` is `ls -CF`, `vi` and `vim` are `nvim`.
8. Set the Chinese text input: `XMODIFIERS` to `@im=fcitx`, `GTK_IM_MODULE` and `QT_IM_MODULE` to `fcitx`.

### `/home/ubuntu/ros2_ws/.robotrc`

The third file makes ROS 2 and all packages known. The first and the last step are its heart.

1. Read `/home/ubuntu/ros2_ws/.typerc`.
2. Set `AUDIODRIVER` to `alsa`.
3. Put `/home/ubuntu/.local/bin` before `PATH`; set `CUDA_HOME` to `/usr/local/cuda`; put its `bin` before `PATH` and its `lib64` before `LD_LIBRARY_PATH`. The folder `/usr/local/cuda` does not exist on the robot, so the CUDA part may be left out. (The original joins the two with a colon although `LD_LIBRARY_PATH` is still empty then, so the finished path ends with a colon. The loader takes such an empty entry as the current folder; a rebuild should leave it out.)
4. Set `ROSDISTRO_INDEX_URL` to `https://mirrors.tuna.tsinghua.edu.cn/rosdistro/index-v4.yaml`, a copy of ROS's package index in China. Without it the official index is used, which serves as well.
5. Set `working_space` to `/home/ubuntu` and `RCUTILS_COLORIZED_OUTPUT` to 1. The second makes ROS programs color their messages even when they write to a file.
6. Set `_colcon_cd_root` to `/home/ubuntu/ros2_ws` and read the `colcon_cd` function; step 4 of the first file overrides the value later.
7. Set `NVM_DIR` to `/home/ubuntu/.nvm` (the original takes `nvm` below `XDG_CONFIG_HOME` instead if that variable is set, which it is not). The Node version manager itself is not loaded.
8. Read these four set-up files, in this order. All four are `local_setup.zsh`, not `setup.zsh`: `/opt/ros/humble/local_setup.zsh`, `/home/ubuntu/ros2_ws/install/local_setup.zsh`, `/home/ubuntu/third_party_ros2/third_party_ws/install/local_setup.zsh` and `/home/ubuntu/third_party_ros2/aurora_ws/install/local_setup.zsh`.

### `/home/ubuntu/ros2_ws/.typerc`

The fourth file holds the maker's switches: lines that say which devices are fitted, which language the robot speaks and which domain number it uses. What each one does is on [configuration](../software/configuration.md#the-makers-switches). The shell runs the file, and the maker's settings program searches it as plain text and writes it, so its form is an interface:

- Each switch stands on a line of its own, `export NAME=value`: `export`, one space, the name, `=`, the value, end of line.
- No spaces stand around the `=`. No quotes and no remark stand behind the values of `LIDAR_TYPE`, `DEPTH_CAMERA_TYPE`, `MACHINE_TYPE`, `ASR_LANGUAGE` and `MIC_TYPE`, because the settings program takes everything between the `=` and the end of the line as the value.
- `VERSION` stands in double quotes, `"|V1.1.0|App_ROS2_1.0|2026-02-06|"`, and has three parts, each between two strokes `|`. The settings program shows the first and the third, which are the version and the date.
- The settings program changes a value by replacing `=old` by `=new` everywhere in the file. So no two of these five may have the same value, and no other line may hold one of these values after a `=`.
- The first text `export NAME` in the file counts for the settings program, also in a remark. So no remark above a switch may hold it, such as an example line `export LIDAR_TYPE...`.

Write these eleven lines, in the order of the original. The domain number is the one that the robot's programs must share:

| Name | Value |
|---|---|
| `VERSION` | `"\|V1.1.0\|App_ROS2_1.0\|2026-02-06\|"` |
| `LIDAR_TYPE` | `LD19` |
| `DEPTH_CAMERA_TYPE` | `aurora` |
| `MACHINE_TYPE` | `ROSpider` |
| `HOST` | `/`, then a blank and the remark `#robot_1`, an example of a name |
| `MASTER` | `/`, with the same remark |
| `ASR_LANGUAGE` | `English` |
| `MIC_TYPE` | `xf` |
| `need_compile` | `False` |
| `ROS_DOMAIN_ID` | `14` |
| `CYCLONEDDS_URI` | `file:///etc/cyclonedds/config.xml` |

The remark behind `HOST` and `MASTER` does no harm, because no program reads these two from the text. Three more lines are switched off with a `#` directly before `export`: `RMW_IMPLEMENTATION` with `rmw_cyclonedds_cpp` stands after `need_compile`, and `ROS_DOMAIN_ID` with 42 and `ROS_LOCALHOST_ONLY=1` stand in this order directly after the line with 14, before `CYCLONEDDS_URI`.

Save the file in UTF-8, and write Chinese characters as such, not as codes that the shell has to translate. The container sets [no language](../software/container.md#reference) (`LANG` and `LC_ALL` do not exist), so a shell there may refuse to turn a code such as `\u5F53` into a character, but it passes on finished UTF-8 bytes unchanged.

The rest of the file is for people, and a rebuild may word it freely. The first line is `#!/bin/bash`, although zsh reads the file. A remark in Chinese stands above `VERSION`, each of the four types, `HOST` and `ASR_LANGUAGE`; it says what the switch is and names its choices: `/LD19/MS200`, `aurora/usb_cam`, `ROSpider`, `robot_xxx`, `Chinese/English`, `WonderEchoPro/xf`.

At its end the file prints nine lines that name most of the switches, whenever a shell reads it. No program of the robot reads this output, so its wording is free. But it heads what every `docker exec` command with `source ~/.zshrc` prints, so a script of yours must skip nine lines.

<details>
<summary>The nine lines that .typerc prints</summary>

Green begins with the code ESC `[32m` and ends with ESC `[0m`.

- **Lines 1 and 3:** 46 hyphens. Green begins before line 1 and ends after line 3.
- **Line 2:** five Chinese characters for "the current environment is" (U+5F53 U+524D U+73AF U+5883 U+662F), then `ROS2|The current environment is ROS2`, the same statement in English after a stroke, all without a blank before the word `The`.
- **Line 4:** `|LIDAR|CAMERA|MIC|: ` and in green `|LD19|aurora|xf|`. From here on only the value is green.
- **Lines 5 to 9:** `MACHINE: `, `HOST: `, `MASTER: `, `ROS_DOMAIN_ID: ` and `VERSION: `, each with its value. `HOST:` has four blanks and `MASTER:` two, so that these two values stand below that of `MACHINE:`.

</details>

How this is known: measured (the files as they are on the examined robot). The rules for the form are from the code of the settings program `/home/ubuntu/software/tool/main.py`, read and not run.

## The environment that results

You write only the four files; the rest of the environment follows from them. Use this section to check yours, or to find out why a package is not found. A shell that has read the files holds these values besides the switches. The [start-up chain](start-up-chain.md#shell-environment-at-the-start) lists all variables of the start in one table; what those of the desktop, the sound and the container are for is on [configuration](../software/configuration.md#environment-variables).

| Variable | Value |
|---|---|
| `ROS_DISTRO`, `ROS_VERSION`, `ROS_PYTHON_VERSION` | `humble`, 2, 3 (set by ROS 2) |
| `ROS_LOCALHOST_ONLY` | 0 (set by ROS 2) |
| `RMW_IMPLEMENTATION` | not set |
| `COLCON_PREFIX_PATH` | `/home/ubuntu/third_party_ros2/aurora_ws/install:/home/ubuntu/third_party_ros2/third_party_ws/install:/home/ubuntu/ros2_ws/install` |
| `AMENT_PREFIX_PATH` | 45 entries: first the one package of the camera workspace, then 20 of the third-party workspace, then the maker's 23, last `/opt/ros/humble` |
| `PATH` | `/home/ubuntu/third_party_ros2/third_party_ws/install/costmap_converter/bin`, `/opt/ros/humble/bin`, `/usr/local/cuda/bin`, `/home/ubuntu/.local/bin`, then `/usr/local/sbin`, `/usr/local/bin`, `/usr/sbin`, `/usr/bin`, `/sbin`, `/bin` from the container's settings |

Four of the variables are search paths for packages: `AMENT_PREFIX_PATH`, `PYTHONPATH`, `LD_LIBRARY_PATH` and `CMAKE_PREFIX_PATH`. The set-up files that `colcon`, the build tool of ROS 2, makes write them by themselves. So a rebuild that reads the four set-up files in the right order gets them. The pattern is the same in all: the workspace read last stands first. To check `AMENT_PREFIX_PATH`, compare the names and their order, front to back:

1. In `/home/ubuntu/third_party_ros2/aurora_ws/install/`: `deptrum-ros-driver-aurora930`.
2. In `/home/ubuntu/third_party_ros2/third_party_ws/install/`: `ydlidar_ros2_driver`, `web_video_server`, `teb_local_planner`, `teb_msgs`, `sllidar_ros2`, `moveit_task_constructor_visualization`, `moveit_task_constructor_demo`, `moveit_task_constructor_capabilities`, `moveit2_tutorials`, `moveit_task_constructor_core`, `rviz_marker_tools`, `rf2o_laser_odometry`, `moveit_task_constructor_msgs`, `ldlidar_stl_ros2`, `imu_calib`, `costmap_converter`, `costmap_converter_msgs`, `ascamera_listener`, `apriltag_ros`, `apriltag_msgs`.
3. In `/home/ubuntu/ros2_ws/install/`: `xf_mic_asr_offline`, `xf_mic_asr_offline_msgs`, `slam`, `servo_controller_msgs`, `servo_controller`, `sdk`, `rospider_description`, `ros_robot_controller_msgs`, `ros_robot_controller`, `peripherals`, `navigation`, `large_models_msgs`, `large_models_examples`, `large_models`, `kinematics_msgs`, `kinematics`, `interfaces`, `example`, `controller`, `bringup`, `arm_kinematics_msgs`, `arm_kinematics`, `app`.
4. `/opt/ros/humble`.

This order is `colcon`'s own. It reads the packages of a workspace in the order of the alphabet, but each one only after those that its `package.xml` names, and the last one read stands first. Of the maker's packages only `xf_mic_asr_offline` names others: `ros_robot_controller_msgs` and `xf_mic_asr_offline_msgs`. So if your order differs, look at the dependencies in your `package.xml` files. It will differ if you name the run-time needs that the maker left out, as the pages about the single programs advise; then compare only the names. With the fuller manifest of `bringup` that [the start-up chain](start-up-chain.md#the-package-bringup) proposes, for example, `bringup` stands 8th of the 23 and not 20th. Within one workspace the order changes nothing for the robot's programs, because no two packages of it have the same name (inferred).

The other three name only the packages that have something to give:

- **`PYTHONPATH`** has 44 entries. Of the third-party workspace come `teb_msgs`, `moveit_task_constructor_msgs`, `costmap_converter_msgs` and `apriltag_msgs`, each as `<install>/<package>/local/lib/python3.10/dist-packages`. The seven interface packages of the maker and `xf_mic_asr_offline` have that one folder too. The maker's 15 Python packages have two each: `/home/ubuntu/ros2_ws/build/<package>`, then `/home/ubuntu/ros2_ws/install/<package>/lib/python3.10/site-packages`. Last stand `/opt/ros/humble/lib/python3.10/site-packages` and `/opt/ros/humble/local/lib/python3.10/dist-packages`.
- **`LD_LIBRARY_PATH`** holds `<install>/<package>/lib` of the camera driver, of 13 third-party packages and of the seven interface packages, then `/opt/ros/humble/opt/rviz_ogre_vendor/lib`, `/opt/ros/humble/lib/aarch64-linux-gnu`, `/opt/ros/humble/lib` and `/usr/local/cuda/lib64`: 25 in all, and on the original an empty entry at the end. The 13 are `teb_local_planner`, `teb_msgs`, `moveit_task_constructor_visualization`, `moveit_task_constructor_demo`, `moveit_task_constructor_capabilities`, `moveit_task_constructor_core`, `rviz_marker_tools`, `moveit_task_constructor_msgs`, `costmap_converter`, `costmap_converter_msgs`, `async_web_server_cpp`, `apriltag_ros` and `apriltag_msgs`.
- **`CMAKE_PREFIX_PATH`** has 30 entries. It holds the camera driver, the third-party packages, and of the maker's only the eight that CMake builds: the interface packages and `xf_mic_asr_offline`.

Two more variables come from the library `async_web_server_cpp` alone. `PKG_CONFIG_PATH` holds `lib/aarch64-linux-gnu/pkgconfig` and `lib/pkgconfig` of its install folder, and `ROS_PACKAGE_PATH` holds the folder `share` there.

Do not delete the folder `build`, because `PYTHONPATH` points into it. The maker builds with the option `--symlink-install`, and then the installed Python package is only a pointer to the source. This also has a good side: an edited Python file is used at the next start of its program without a new build.

Build the interface packages, those that define message types, with this option too, as the maker does with [one command for the whole workspace](../software/ros2-workspace.md#building-the-workspace). It changes nothing in the messages. But if a package was once built without the option, delete it from `build` and `install` before you build it with the option (inferred).

One package of the third-party workspace, `async_web_server_cpp`, is missing in `AMENT_PREFIX_PATH`, and yours should lack it too. Its `package.xml` names no build type, so `colcon` [treats it as a package of ROS 1](third-party-software.md#check-your-copy). In the other lists it stands between `costmap_converter_msgs` and `ascamera_listener`.

How this is known: measured (the environment of a shell on 2026-12-29); that `--symlink-install` causes the `build` entries is inferred from the maker's build command and the folders. The rule for the order of the packages gives exactly the robot's list for the maker's 23, with the dependencies in [workspace-package-manifests.txt](../evidence/2026-12-29-computer-and-container/workspace-package-manifests.txt).

## The messaging library

The environment also decides which library carries the messages. ROS 2 uses Fast DDS here because `RMW_IMPLEMENTATION`, the variable that would choose another, is not set and Fast DDS is the default of Humble. It runs with its built-in settings: there is no profile file (a file with settings for Fast DDS) and no discovery server. So a rebuild has nothing to set up. The programs share the computer's network, so the same settings reach another computer in the network ([from another computer](../api/ros2-basics.md#from-another-computer)).

One built-in value troubles the robot: the shared memory of each program is smaller than one color picture, and [camera pictures can stop arriving](../overview/known-problems.md#camera-pictures-stop-arriving-after-some-minutes). A rebuild can do better with [one settings file for the camera program](ros-setup-delivery.md#more-shared-memory-for-the-pictures).

### The unused file for Cyclone DDS

The container also holds a settings file for another messaging library, Cyclone DDS. Nothing uses it, so a rebuild may leave it out. It would limit Cyclone DDS to the computer itself. It is written in the older form of that library's settings, with names such as `NetworkInterfaceAddress` and `MinimumSocketReceiveBufferSize`, so if you write it anew for use, take the form of the version you install.

If you want the original's file `/etc/cyclonedds/config.xml` too, its root element is `CycloneDDS` with the default name space `https://cdds.io/config`, and in it stands one `Domain` with the `id` `any`. It sets `General/NetworkInterfaceAddress` to `lo`, `General/AllowMulticast` to `false`, `Internal/MinimumSocketReceiveBufferSize` to `16MB`, `Discovery/ParticipantIndex` to `auto` and `Discovery/MaxAutoParticipantIndex` to 30. The only entry `Discovery/Peers/Peer` has `localhost` in its attribute `address`.

How this is known: measured (environment, file, and the library that ROS 2's own helper program names on its command line, `rmw_fastrtps_cpp`).

## Delivery settings

Even over the same library a message arrives only if both ends agree on how it is delivered. The sender, called publisher, offers a kind of delivery and the receiver, called subscriber, asks for one. A subscriber that asks for more than the publisher offers gets nothing.

The maker's programs follow one simple pattern: reliable, volatile, keep last 1. That means a lost message is sent again, a subscriber gets only what is sent after it came, and one message may wait. The programs write only the number 1, the *depth*, into the call that makes the publisher or subscriber, and ROS 2 fills in the rest.

About a dozen ends differ, and so do some public programs. They stand with the defaults of ROS 2 itself on [delivery settings](ros-setup-delivery.md), a page of its own.

How this is known: measured in the running graph; the depths are from the maker's code.

## Names and remappings

Two ends also meet only if they use the same name in the end. A name can change twice on its way: ROS 2 completes it by how the program wrote it, and a launch file can replace it, which is called a *remapping*. The first matters for the maker's own programs, the second mostly for the public ones.

### How the maker's programs write names

The way a name is written decides what happens when a robot gets a *name space*, a prefix such as `robot_1` that keeps several robots apart. After a normal start there is none, and the difference does not show. The maker's programs mix three forms:

| Form | Becomes | Used for |
|---|---|---|
| `~/enter` | the node's own name in front: `/line_following/enter` | nearly every service and topic that a node offers itself |
| `servo_controller` | the name space in front; without one `/servo_controller` | the helper classes for walking and servos, most publishers of `/servo_controller`, the heartbeat services |
| `/controller/cmd_vel` | never changes | the app programs' walking commands, camera and lidar topics, most calls to other programs |

The exact form of each end is in the tables under [the graph at power-on](#every-end-of-the-graph). Because of the third form **a name space breaks the original's programs apart**: with `robot_1`, the walking program (`/controller`) listens on `/robot_1/controller/cmd_vel`, but the app programs go on sending to `/controller/cmd_vel`. Some programs even mix the forms in one node: the walking program publishes `action_complete` but listens to `/action_complete`.

The launch files for mapping, navigation and carrying take a name space from the switch `HOST`. If the value is `/`, they use none, no frame prefix, and `use_namespace` false. (A frame prefix stands before the names of coordinate frames.) With any other value they are meant to put all their nodes under it, and set the frame prefix to the name and a slash. That [should not work](mapping-and-navigation-setup.md#several-robots-under-names), because every program that starts after a wait loses the name, so leave the switch at `/`.

Programs that are not started at power-on mix the forms in the same way. The language model programs write all names of each other without a slash (`agent_process/result`, `vocal_detect/wakeup`, `tts_node/tts_text`), and also those of the app modes they call (`line_following/enter`, `object_tracking/enter`). Others with a name that follows the name space are `path_point` (three navigation helpers), `controller/cmd_vel` (`teleop_control`, `odom_publisher`), `odom_raw`, `set_pose`, `set_odom` and `controller/load_calibrate_param` (`odom_publisher`), and `depth_cam/rgb/image_raw` (the arm programs of the language model examples).

### Remappings at power-on

The public programs have names of their own, which the launch files change so that the output of one becomes the input of the next. The lidar driver's `scan`, for example, becomes `scan_raw`. The scan filter reads that name and publishes its result as `scan`. A rebuild must apply each of these, because without them the chains from the sensors are cut. An empty first cell belongs to the program above it:

| Program, with the node name it gets | Its own name | Becomes |
|---|---|---|
| `apply_calib`, node `imu_calib` | `raw` | `ros_robot_controller/imu_raw` |
| | `corrected` | `imu_corrected` |
| `imu_filter_madgwick_node`, node `imu_filter` | `/imu/data_raw` | `imu_corrected` |
| | `imu/data` | `imu` |
| | `/tf` | `tf` |
| `ekf_node`, node `ekf_filter_node` | `odometry/filtered` | `odom` |
| | `cmd_vel` | `controller/cmd_vel` |
| | `/tf`, `/tf_static` | `tf`, `tf_static` |
| `robot_state_publisher` | `/tf`, `/tf_static` | `tf`, `tf_static` |
| `ldlidar_stl_ros2_node`, node `LD19` | `scan` | `scan_raw` |
| `scan_to_scan_filter_chain` | `scan` | `scan_raw` |
| | `scan_filtered` | `scan` |
| `aurora930_node`, name space `/aurora` | `/aurora/rgb/image_raw`, `/aurora/rgb/camera_info` | `/depth_cam/rgb/image_raw`, `/depth_cam/rgb/camera_info` |
| | `/aurora/depth/image_raw` | `/depth_cam/depth/image_raw` |
| | `/aurora/ir/camera_info` | `/depth_cam/depth/camera_info` |
| | `/aurora/ir/image_raw` | `/depth_cam/ir/image` |
| | `/aurora/points2` | `/depth_cam/points2` |
| `joystick_control` | `controller/cmd_vel` | the same name; map making gives another through `remap_cmd_vel` |

Two things in the table are easy to take for mistakes. The camera's infrared calibration becomes the calibration of the depth picture. (The infrared picture itself is switched off as shipped, so `/depth_cam/ir/image` is not in the graph.) And `/tf`, the topic for coordinate frames, loses its slash. Without the slash it follows the name space, which is how each robot of a group gets its own frames. All other power-on programs are started without a remapping.

How this is known: the command lines of the running programs, measured on 2026-12-29, and the maker's launch files, which agree.

## The complete graph at power-on

The *graph* is the sum of all this: every node with every topic, service and action it uses. It is what your finished copy has to reproduce. After a normal start 44 nodes run, with 59 topics, 276 services and 3 actions. Six of the topics are hidden parts of the actions.

The 44 nodes live in only 26 processes, because one program can hold several nodes. Some of them are helpers that never answer a request. Which program holds which nodes is on [processes and start order](ros-setup-processes.md).

An *end* is one connection of one node, for example one publisher on one topic. Most of the services are the same six at nearly every node, so these come first and the special ones after.

### What every node has

These ends are the same everywhere. The tables below leave them out:

- Every node publishes `/rosout` (`rcl_interfaces/msg/Log`, reliable, transient local).
- Every node but `/transform_listener_impl_<random>` publishes `/parameter_events` (`rcl_interfaces/msg/ParameterEvent`, reliable, volatile). Each C++ node also subscribes to it once; `/imu_filter` and `/robot_state_publisher` do so twice. The other ten C++ nodes are `/aurora/aurora`, `/LD19`, `/scan_to_scan_filter_chain`, `/imu_calib`, `/ekf_filter_node`, `/transform_listener_impl_<random>`, the two `/static_transform_publisher_<random>`, `/web_video_server` and `/_web_video_server`. That makes 14 subscribers and, without the helpers of a reading, 43 publishers. No Python node subscribes, and all the maker's programs of the power-on are Python.
- Every node but `/transform_listener_impl_<random>` and `/rosapi_params` serves six parameter services under its own name: `describe_parameters`, `get_parameter_types`, `get_parameters`, `list_parameters`, `set_parameters` and `set_parameters_atomically`, each of the type in `rcl_interfaces/srv` with the same words. That makes 186 service names for 42 nodes, because nodes of one name share theirs. `/imu_filter` is also a client of its own six.
- An action adds two hidden topics and three hidden services below its name. ROS 2 makes them all from the one action server, and they belong to the node that offers the action. The three actions of this robot have the type `control_msgs/action/FollowJointTrajectory`, so the parts are:

| Below the action's name | Kind | Type |
|---|---|---|
| `_action/feedback` | topic | `control_msgs/action/FollowJointTrajectory_FeedbackMessage` |
| `_action/status` | topic | `action_msgs/msg/GoalStatusArray` |
| `_action/send_goal` | service | `control_msgs/action/FollowJointTrajectory_SendGoal` |
| `_action/get_result` | service | `control_msgs/action/FollowJointTrajectory_GetResult` |
| `_action/cancel_goal` | service | `action_msgs/srv/CancelGoal` |

`/web_video_server`, `/_web_video_server` (a second node in the same program) and `/rosapi_params` have nothing else. The part `<random>` of a name is new at every start.

### Nodes that share a name

When you list the nodes, some names come up several times, and that is right. A rebuild that wants the same graph makes six nodes `/controller_client`, four `/step_controller` and four `/joint_control`, because each program brings its own helpers ([which program holds which](ros-setup-processes.md#how-a-program-serves-its-nodes)). ROS 2 warns about it. Two nodes have the same publisher twice: `/hand_gesture` for `/servo_controller` and `/rosbridge_websocket` for `/client_count`.

At power-on **no launch file may give one of the maker's programs a node name.** ROS 2 would give the name to every node of the process, so the helpers would vanish from the graph. With a name for `servo_controller` even `/controller_manager` would be gone. Only some public programs get a name there; the table of [the programs of a normal start](launch-tree.md#the-programs-of-a-normal-start) says which.

### Every end of the graph

Use these tables while you write a program: find its node in the first column, and make every end that stands there. The first three are for the maker's programs, the fourth for the public ones, which bring their ends with them. The columns mean:

- **Count:** how many ends of this kind the node name has. It is more than 1 where several nodes share the name, or one node makes the end twice.
- **Name as the program writes it:** the name in the code, in one of [the three forms](#how-the-makers-programs-write-names).
- **Depth:** how many messages may wait ([delivery settings](ros-setup-delivery.md)).
- **Callback group:** whether the functions that handle messages and requests may overlap; those in a "reentrant" group may ([threads](ros-setup-processes.md#how-a-program-serves-its-nodes)).
- **There:** when the end exists. "Always" means from the start of the program to its end.

<details>
<summary>Topics that the maker's programs publish and subscribe to</summary>

First the publishers. All are reliable and volatile.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,count,name_in_code,depth,exists where=written_by:maker,role:publishes notes=no -->
| Node | Topic or service | Type | Count | Name as the program writes it | Depth | There |
|---|---|---|---|---|---|---|
| /controller | /action_complete | std_msgs/msg/Bool | 1 | action_complete | 1 | always |
| /controller | /middle_tf | geometry_msgs/msg/TransformStamped | 1 | middle_tf | 1 | only if the parameter odom_enable is true; it is false as shipped |
| /controller | /odom/raw | nav_msgs/msg/Odometry | 1 | odom/raw | 1 | only if the parameter odom_enable is true; it is false as shipped |
| /controller | /perform_actions/actions | interfaces/msg/RunActionSet | 1 | /perform_actions/actions | 1 | always |
| /controller | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /controller_client | /controller/cmd_vel | geometry_msgs/msg/Twist | 6 | controller/cmd_vel | 1 | always |
| /controller_client | /controller/pose_transform_euler | kinematics_msgs/msg/TransformEuler | 6 | controller/pose_transform_euler | 1 | always |
| /controller_client | /controller/run_actionset | interfaces/msg/RunActionSet | 6 | controller/run_actionset | 1 | always |
| /controller_client | /controller/set_leg_absolute | kinematics_msgs/msg/LegPosition | 6 | controller/set_leg_absolute | 1 | always |
| /controller_client | /controller/set_leg_relatively | kinematics_msgs/msg/LegPosition | 6 | controller/set_leg_relatively | 1 | always |
| /controller_client | /controller/set_pose_euler | kinematics_msgs/msg/Pose | 6 | controller/set_pose_euler | 1 | always |
| /controller_client | /controller/traveling | kinematics_msgs/msg/Traveling | 6 | controller/traveling | 1 | always |
| /controller_manager | /controller_manager/joint_states | sensor_msgs/msg/JointState | 1 | ~/joint_states | 1 | always |
| /controller_manager | /controller_manager/servo_states | servo_controller_msgs/msg/ServoStateList | 1 | ~/servo_states | 1 | always |
| /hand_gesture | /controller/cmd_vel | geometry_msgs/msg/Twist | 1 | /controller/cmd_vel | 1 | always |
| /hand_gesture | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | 1 | /ros_robot_controller/set_buzzer | 1 | always |
| /hand_gesture | /servo_controller | servo_controller_msgs/msg/ServosPosition | 2 | servo_controller | 1 | always |
| /hand_trajectory | /hand_trajectory/gesture | std_msgs/msg/String | 1 | ~/gesture | 1 | always |
| /hand_trajectory | /hand_trajectory/image_result | sensor_msgs/msg/Image | 1 | ~/image_result | 1 | always |
| /hand_trajectory | /hand_trajectory/points | interfaces/msg/Points | 1 | ~/points | 1 | always |
| /hand_trajectory | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | 1 | /ros_robot_controller/set_buzzer | 1 | always |
| /init_pose | /joint_controller | sensor_msgs/msg/JointState | 1 | joint_controller | 1 | always |
| /init_pose | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /intelligent_kick | /controller/cmd_vel | geometry_msgs/msg/Twist | 1 | /controller/cmd_vel | 1 | always |
| /intelligent_kick | /intelligent_kick/image_result | sensor_msgs/msg/Image | 1 | ~/image_result | 1 | always |
| /intelligent_kick | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | /servo_controller | 1 | always |
| /joint_control | /servo_controller | servo_controller_msgs/msg/ServosPosition | 4 | servo_controller | 1 | always |
| /joystick_control | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | 1 | ros_robot_controller/set_buzzer | 1 | always |
| /joystick_control | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | /servo_controller | 1 | always |
| /joystick_control | /step_controller/cmd_param | interfaces/msg/CmdParam | 1 | /step_controller/cmd_param | 1 | always |
| /lidar_app | /controller/cmd_vel | geometry_msgs/msg/Twist | 1 | /controller/cmd_vel | 1 | always |
| /lidar_app | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /line_following | /controller/cmd_vel | geometry_msgs/msg/Twist | 1 | /controller/cmd_vel | 1 | always |
| /line_following | /line_following/image_result | sensor_msgs/msg/Image | 1 | ~/image_result | 1 | always |
| /line_following | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /oled_show | /ros_robot_controller/set_oled | ros_robot_controller_msgs/msg/OLEDState | 1 | /ros_robot_controller/set_oled | 1 | until the servo program is ready and two lines are sent; the program then ends |
| /perform_actions | /action_complete | std_msgs/msg/Bool | 1 | action_complete | 1 | always |
| /perform_actions | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | /servo_controller | 1 | always |
| /ros_robot_controller | /ros_robot_controller/battery | std_msgs/msg/UInt16 | 1 | ~/battery | 1 | always |
| /ros_robot_controller | /ros_robot_controller/button | ros_robot_controller_msgs/msg/ButtonState | 1 | ~/button | 1 | always |
| /ros_robot_controller | /ros_robot_controller/imu_raw | sensor_msgs/msg/Imu | 1 | ~/imu_raw | 1 | always |
| /ros_robot_controller | /ros_robot_controller/joy | sensor_msgs/msg/Joy | 1 | ~/joy | 1 | always |
| /ros_robot_controller | /ros_robot_controller/sbus | ros_robot_controller_msgs/msg/Sbus | 1 | ~/sbus | 1 | always |
| /self_balancing | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /servo_manager | /ros_robot_controller/bus_servo/set_position | ros_robot_controller_msgs/msg/ServosPosition | 1 | ros_robot_controller/bus_servo/set_position | 1 | always |
| /startup | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | 1 | /ros_robot_controller/set_buzzer | 1 | only for the first 100 seconds or so; the program then ends |
| /startup | /ros_robot_controller/set_oled | ros_robot_controller_msgs/msg/OLEDState | 1 | /ros_robot_controller/set_oled | 1 | only for the first 100 seconds or so; the program then ends |
| /step_controller | /servo_controller | servo_controller_msgs/msg/ServosPosition | 4 | servo_controller | 1 | always |
<!-- END GENERATED -->

The subscribers follow. All are reliable and volatile, except the two for `/scan`, which are best effort and volatile.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,count,name_in_code,depth,exists where=written_by:maker,role:subscribes notes=no -->
| Node | Topic or service | Type | Count | Name as the program writes it | Depth | There |
|---|---|---|---|---|---|---|
| /arm_kinematics | /controller_manager/servo_states | servo_controller_msgs/msg/ServoStateList | 1 | /controller_manager/servo_states | 1 | always |
| /controller | /action_complete | std_msgs/msg/Bool | 1 | /action_complete | 1 | always |
| /controller | /controller/cmd_vel | geometry_msgs/msg/Twist | 1 | ~/cmd_vel | 1 | always |
| /controller | /controller/pose_transform_euler | kinematics_msgs/msg/TransformEuler | 1 | ~/pose_transform_euler | 1 | always |
| /controller | /controller/run_actionset | interfaces/msg/RunActionSet | 1 | ~/run_actionset | 1 | always |
| /controller | /controller/set_leg_absolute | kinematics_msgs/msg/LegPosition | 1 | ~/set_leg_absolute | 1 | always |
| /controller | /controller/set_leg_relatively | kinematics_msgs/msg/LegPosition | 1 | ~/set_leg_relatively | 1 | always |
| /controller | /controller/set_pose_euler | kinematics_msgs/msg/Pose | 1 | ~/set_pose_euler | 1 | always |
| /controller | /controller/traveling | kinematics_msgs/msg/Traveling | 1 | ~/traveling | 1 | always |
| /controller_manager | /joint_controller | sensor_msgs/msg/JointState | 1 | joint_controller | 1 | always |
| /controller_manager | /servo_controller | servo_controller_msgs/msg/ServosPosition | 1 | servo_controller | 1 | always |
| /hand_gesture | /hand_trajectory/gesture | std_msgs/msg/String | 1 | /hand_trajectory/gesture | 1 | after its enter service was called; never removed, and each enter adds one more |
| /hand_gesture | /hand_trajectory/points | interfaces/msg/Points | 1 | /hand_trajectory/points | 1 | after its enter service was called, until exit |
| /hand_trajectory | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | 1 | /depth_cam/rgb/image_raw | 1 | after its enter service was called, until exit |
| /intelligent_kick | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | 1 | /depth_cam/rgb/image_raw | 1 | always |
| /joystick_control | /controller_manager/servo_states | servo_controller_msgs/msg/ServoStateList | 1 | /controller_manager/servo_states | 10 | always |
| /joystick_control | /ros_robot_controller/joy | sensor_msgs/msg/Joy | 1 | ros_robot_controller/joy | 1 | always |
| /lidar_app | /scan | sensor_msgs/msg/LaserScan | 1 | /scan | 1 | after its enter service was called, also after exit; one more with each enter |
| /line_following | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | 1 | /depth_cam/rgb/image_raw | 1 | after its enter service was called, until exit |
| /line_following | /scan | sensor_msgs/msg/LaserScan | 1 | /scan | 1 | after its enter service was called, until exit |
| /perform_actions | /perform_actions/actions | interfaces/msg/RunActionSet | 1 | ~/actions | 1 | always |
| /ros_robot_controller | /ros_robot_controller/bus_servo/set_position | ros_robot_controller_msgs/msg/ServosPosition | 1 | ~/bus_servo/set_position | 10 | always |
| /ros_robot_controller | /ros_robot_controller/bus_servo/set_state | ros_robot_controller_msgs/msg/SetBusServoState | 1 | ~/bus_servo/set_state | 10 | always |
| /ros_robot_controller | /ros_robot_controller/enable_reception | std_msgs/msg/Bool | 1 | ~/enable_reception | 1 | always |
| /ros_robot_controller | /ros_robot_controller/pwm_servo/set_state | ros_robot_controller_msgs/msg/SetPWMServoState | 1 | ~/pwm_servo/set_state | 10 | always |
| /ros_robot_controller | /ros_robot_controller/set_buzzer | ros_robot_controller_msgs/msg/BuzzerState | 1 | ~/set_buzzer | 5 | always |
| /ros_robot_controller | /ros_robot_controller/set_led | ros_robot_controller_msgs/msg/LedState | 1 | ~/set_led | 5 | always |
| /ros_robot_controller | /ros_robot_controller/set_motor | ros_robot_controller_msgs/msg/MotorsState | 1 | ~/set_motor | 10 | always |
| /ros_robot_controller | /ros_robot_controller/set_oled | ros_robot_controller_msgs/msg/OLEDState | 1 | ~/set_oled | 5 | always |
| /self_balancing | /ros_robot_controller/imu_raw | sensor_msgs/msg/Imu | 1 | /ros_robot_controller/imu_raw | 1 | always |
| /step_controller | /step_controller/cmd_param | interfaces/msg/CmdParam | 4 | /step_controller/cmd_param | 1 | always |
<!-- END GENERATED -->

</details>

<details>
<summary>Services and actions that the maker's programs offer</summary>

First the services. All of them exist as long as their program runs.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,name_in_code,callback_group where=written_by:maker,role:serves notes=no -->
| Node | Topic or service | Type | Name as the program writes it | Callback group |
|---|---|---|---|---|
| /arm_kinematics | /arm_kinematics/get_current_pose | arm_kinematics_msgs/srv/GetRobotPose | ~/get_current_pose | default |
| /arm_kinematics | /arm_kinematics/get_joint_range | arm_kinematics_msgs/srv/GetJointRange | ~/get_joint_range | default |
| /arm_kinematics | /arm_kinematics/get_link | arm_kinematics_msgs/srv/GetLink | ~/get_link | default |
| /arm_kinematics | /arm_kinematics/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /arm_kinematics | /arm_kinematics/set_joint_range | arm_kinematics_msgs/srv/SetJointRange | ~/set_joint_range | default |
| /arm_kinematics | /arm_kinematics/set_joint_value_target | arm_kinematics_msgs/srv/SetJointValue | ~/set_joint_value_target | default |
| /arm_kinematics | /arm_kinematics/set_link | arm_kinematics_msgs/srv/SetLink | ~/set_link | default |
| /arm_kinematics | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | ~/set_pose_target | default |
| /controller | /controller/set_pose_1 | kinematics_msgs/srv/SetPose1 | ~/set_pose_1 | reentrant |
| /controller_manager | /controller_manager/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /hand_gesture | /hand_gesture/enter | std_srvs/srv/Trigger | ~/enter | reentrant |
| /hand_gesture | /hand_gesture/exit | std_srvs/srv/Trigger | ~/exit | reentrant |
| /hand_gesture | /hand_gesture/heartbeat | std_srvs/srv/SetBool | hand_gesture/heartbeat | default |
| /hand_gesture | /hand_gesture/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /hand_gesture | /hand_gesture/set_running | std_srvs/srv/SetBool | ~/set_running | default |
| /hand_trajectory | /hand_trajectory/enter | std_srvs/srv/Trigger | ~/enter | default |
| /hand_trajectory | /hand_trajectory/exit | std_srvs/srv/Trigger | ~/exit | default |
| /hand_trajectory | /hand_trajectory/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /hand_trajectory | /hand_trajectory/start | std_srvs/srv/Trigger | ~/start | default |
| /hand_trajectory | /hand_trajectory/stop | std_srvs/srv/Trigger | ~/stop | default |
| /init_pose | /init_pose/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /intelligent_kick | /intelligent_kick/enter | std_srvs/srv/Trigger | ~/enter | default |
| /intelligent_kick | /intelligent_kick/exit | std_srvs/srv/Trigger | ~/exit | default |
| /intelligent_kick | /intelligent_kick/get_target_color | std_srvs/srv/Trigger | ~/get_target_color | default |
| /intelligent_kick | /intelligent_kick/heartbeat | std_srvs/srv/SetBool | intelligent_kick/heartbeat | default |
| /intelligent_kick | /intelligent_kick/set_color | interfaces/srv/SetString | ~/set_color | reentrant |
| /intelligent_kick | /intelligent_kick/set_running | std_srvs/srv/SetBool | ~/set_running | default |
| /intelligent_kick | /intelligent_kick/set_target_color | interfaces/srv/SetPoint | ~/set_target_color | reentrant |
| /intelligent_kick | /intelligent_kick/set_threshold | interfaces/srv/SetFloat64 | ~/set_threshold | default |
| /joystick_control | /joystick_control/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /lidar_app | /lidar_app/enter | std_srvs/srv/Trigger | ~/enter | default |
| /lidar_app | /lidar_app/exit | std_srvs/srv/Trigger | ~/exit | default |
| /lidar_app | /lidar_app/heartbeat | std_srvs/srv/SetBool | lidar_app/heartbeat | default |
| /lidar_app | /lidar_app/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /lidar_app | /lidar_app/set_param | interfaces/srv/SetFloat64List | ~/set_param | default |
| /lidar_app | /lidar_app/set_running | interfaces/srv/SetInt64 | ~/set_running | default |
| /line_following | /line_following/enter | std_srvs/srv/Trigger | ~/enter | default |
| /line_following | /line_following/exit | std_srvs/srv/Trigger | ~/exit | default |
| /line_following | /line_following/get_target_color | std_srvs/srv/Trigger | ~/get_target_color | default |
| /line_following | /line_following/heartbeat | std_srvs/srv/SetBool | line_following/heartbeat | default |
| /line_following | /line_following/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /line_following | /line_following/set_color | interfaces/srv/SetString | ~/set_color | default |
| /line_following | /line_following/set_running | std_srvs/srv/SetBool | ~/set_running | default |
| /line_following | /line_following/set_target_color | interfaces/srv/SetPoint | ~/set_target_color | default |
| /line_following | /line_following/set_threshold | interfaces/srv/SetFloat64 | ~/set_threshold | default |
| /ros_robot_controller | /ros_robot_controller/bus_servo/get_state | ros_robot_controller_msgs/srv/GetBusServoState | ~/bus_servo/get_state | default |
| /ros_robot_controller | /ros_robot_controller/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /ros_robot_controller | /ros_robot_controller/pwm_servo/get_state | ros_robot_controller_msgs/srv/GetPWMServoState | ~/pwm_servo/get_state | default |
| /self_balancing | /self_balancing/enter | std_srvs/srv/Trigger | ~/enter | reentrant |
| /self_balancing | /self_balancing/exit | std_srvs/srv/Trigger | ~/exit | reentrant |
| /self_balancing | /self_balancing/heartbeat | std_srvs/srv/SetBool | self_balancing/heartbeat | default |
| /self_balancing | /self_balancing/init_finish | std_srvs/srv/Trigger | ~/init_finish | default |
| /self_balancing | /self_balancing/set_running | std_srvs/srv/SetBool | ~/set_running | default |
<!-- END GENERATED -->

All three actions belong to the servo program (`/controller_manager`):

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,name_in_code where=written_by:maker,role:offers notes=no -->
| Node | Topic or service | Type | Name as the program writes it |
|---|---|---|---|
| /controller_manager | /arm_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | arm_controller/follow_joint_trajectory |
| /controller_manager | /gripper_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | gripper_controller/follow_joint_trajectory |
| /controller_manager | /leg_controller/follow_joint_trajectory | control_msgs/action/FollowJointTrajectory | leg_controller/follow_joint_trajectory |
<!-- END GENERATED -->

</details>

<details>
<summary>Services that the maker's programs call</summary>

Most of these calls ask another program whether it is ready (`init_finish`) or have the arm's position calculated.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,count,name_in_code,callback_group,exists where=written_by:maker,role:calls notes=no -->
| Node | Topic or service | Type | Count | Name as the program writes it | Callback group | There |
|---|---|---|---|---|---|---|
| /arm_kinematics | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | /controller_manager/init_finish | default | always |
| /controller_client | /controller/set_pose_1 | kinematics_msgs/srv/SetPose1 | 6 | controller/set_pose_1 | default | always |
| /controller_manager | /ros_robot_controller/init_finish | std_srvs/srv/Trigger | 1 | &lt;name space>/ros_robot_controller/init_finish | default | always |
| /hand_gesture | /hand_trajectory/enter | std_srvs/srv/Trigger | 1 | /hand_trajectory/enter | reentrant | always |
| /hand_gesture | /hand_trajectory/exit | std_srvs/srv/Trigger | 1 | /hand_trajectory/exit | reentrant | always |
| /hand_gesture | /hand_trajectory/start | std_srvs/srv/Trigger | 1 | /hand_trajectory/start | reentrant | always |
| /hand_gesture | /hand_trajectory/stop | std_srvs/srv/Trigger | 1 | /hand_trajectory/stop | reentrant | always |
| /init_pose | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | &lt;name space>/controller_manager/init_finish | default | always |
| /intelligent_kick | /arm_kinematics/init_finish | std_srvs/srv/Trigger | 1 | /arm_kinematics/init_finish | default | always |
| /intelligent_kick | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | 1 | /arm_kinematics/set_pose_target | default | always |
| /intelligent_kick | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | /controller_manager/init_finish | default | always |
| /joystick_control | /arm_kinematics/get_current_pose | arm_kinematics_msgs/srv/GetRobotPose | 1 | /arm_kinematics/get_current_pose | reentrant | always |
| /joystick_control | /arm_kinematics/init_finish | std_srvs/srv/Trigger | 1 | /arm_kinematics/init_finish | reentrant | always |
| /joystick_control | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | 1 | /arm_kinematics/set_pose_target | reentrant | always |
| /joystick_control | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | /controller_manager/init_finish | reentrant | always |
| /oled_show | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | controller_manager/init_finish | default | until the servo program is ready and two lines are sent; the program then ends |
| /perform_actions | /arm_kinematics/set_pose_target | arm_kinematics_msgs/srv/SetRobotPose | 1 | /arm_kinematics/set_pose_target | default | always |
| /self_balancing | /controller_manager/init_finish | std_srvs/srv/Trigger | 1 | /controller_manager/init_finish | default | always |
| /servo_manager | /ros_robot_controller/bus_servo/get_state | ros_robot_controller_msgs/srv/GetBusServoState | 1 | ros_robot_controller/bus_servo/get_state | reentrant | always |
<!-- END GENERATED -->

</details>

<details>
<summary>Topics and services of the public programs</summary>

First the publishers. In the column for the written name, "does not apply" means that the program uses its own default name, which is the name in the graph.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,count,name_in_code,delivery where=written_by:public,role:publishes notes=no -->
| Node | Topic or service | Type | Count | Name as the program writes it | Delivery |
|---|---|---|---|---|---|
| /aurora/aurora | /depth_cam/depth/camera_info | sensor_msgs/msg/CameraInfo | 1 | /aurora/ir/camera_info | reliable, volatile |
| /aurora/aurora | /depth_cam/depth/image_raw | sensor_msgs/msg/Image | 1 | /aurora/depth/image_raw | reliable, volatile |
| /aurora/aurora | /depth_cam/points2 | sensor_msgs/msg/PointCloud2 | 1 | /aurora/points2 | reliable, volatile |
| /aurora/aurora | /depth_cam/rgb/camera_info | sensor_msgs/msg/CameraInfo | 1 | /aurora/rgb/camera_info | reliable, volatile |
| /aurora/aurora | /depth_cam/rgb/image_raw | sensor_msgs/msg/Image | 1 | /aurora/rgb/image_raw | reliable, volatile |
| /aurora/aurora | /tf_static | tf2_msgs/msg/TFMessage | 1 | does not apply | reliable, transient local |
| /ekf_filter_node | /diagnostics | diagnostic_msgs/msg/DiagnosticArray | 1 | does not apply | reliable, volatile |
| /ekf_filter_node | /odom | nav_msgs/msg/Odometry | 1 | odometry/filtered | reliable, volatile |
| /ekf_filter_node | /tf | tf2_msgs/msg/TFMessage | 1 | /tf | reliable, volatile |
| /imu_calib | /imu_corrected | sensor_msgs/msg/Imu | 1 | corrected | reliable, volatile |
| /imu_filter | /imu | sensor_msgs/msg/Imu | 1 | imu/data | reliable, volatile |
| /imu_filter | /tf | tf2_msgs/msg/TFMessage | 1 | /tf | reliable, volatile |
| /joint_state_publisher | /joint_states | sensor_msgs/msg/JointState | 1 | does not apply | reliable, volatile |
| /LD19 | /scan_raw | sensor_msgs/msg/LaserScan | 1 | scan | reliable, volatile |
| /robot_state_publisher | /robot_description | std_msgs/msg/String | 1 | does not apply | reliable, transient local |
| /robot_state_publisher | /tf | tf2_msgs/msg/TFMessage | 1 | /tf | reliable, volatile |
| /robot_state_publisher | /tf_static | tf2_msgs/msg/TFMessage | 1 | /tf_static | reliable, transient local |
| /rosbridge_websocket | /client_count | std_msgs/msg/Int32 | 2 | does not apply | reliable, transient local |
| /rosbridge_websocket | /connected_clients | rosbridge_msgs/msg/ConnectedClients | 1 | does not apply | reliable, transient local |
| /scan_to_scan_filter_chain | /scan | sensor_msgs/msg/LaserScan | 1 | scan_filtered | reliable, volatile |
| /static_transform_publisher_&lt;random> | /tf_static | tf2_msgs/msg/TFMessage | 2 | does not apply | reliable, transient local |
<!-- END GENERATED -->

The subscribers follow. Those that ask for best effort accept that a message is lost.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type,count,name_in_code,delivery where=written_by:public,role:subscribes notes=no -->
| Node | Topic or service | Type | Count | Name as the program writes it | Delivery |
|---|---|---|---|---|---|
| /ekf_filter_node | /imu | sensor_msgs/msg/Imu | 1 | does not apply | best effort, volatile |
| /ekf_filter_node | /odom_rf2o | nav_msgs/msg/Odometry | 1 | does not apply | best effort, volatile |
| /ekf_filter_node | /set_pose | geometry_msgs/msg/PoseWithCovarianceStamped | 1 | does not apply | reliable, volatile |
| /imu_calib | /ros_robot_controller/imu_raw | sensor_msgs/msg/Imu | 1 | raw | reliable, volatile |
| /imu_filter | /imu_corrected | sensor_msgs/msg/Imu | 1 | /imu/data_raw | best effort, volatile |
| /joint_state_publisher | /controller_manager/joint_states | sensor_msgs/msg/JointState | 1 | does not apply | reliable, volatile |
| /joint_state_publisher | /robot_description | std_msgs/msg/String | 1 | does not apply | reliable, transient local |
| /robot_state_publisher | /joint_states | sensor_msgs/msg/JointState | 1 | does not apply | best effort, volatile |
| /scan_to_scan_filter_chain | /scan_raw | sensor_msgs/msg/LaserScan | 1 | scan | best effort, volatile |
| /transform_listener_impl_&lt;random> | /tf | tf2_msgs/msg/TFMessage | 1 | does not apply | reliable, volatile |
| /transform_listener_impl_&lt;random> | /tf_static | tf2_msgs/msg/TFMessage | 1 | does not apply | reliable, transient local |
<!-- END GENERATED -->

Last the services. Nearly all are of `/rosapi`, which tells web clients about the graph.

<!-- BEGIN GENERATED table file=data/api/graph-ends.yaml columns=node,name,type where=written_by:public,role:serves notes=no -->
| Node | Topic or service | Type |
|---|---|---|
| /ekf_filter_node | /enable | std_srvs/srv/Empty |
| /ekf_filter_node | /set_pose | robot_localization/srv/SetPose |
| /ekf_filter_node | /toggle | robot_localization/srv/ToggleFilterProcessing |
| /rosapi | /rosapi/action_servers | rosapi_msgs/srv/GetActionServers |
| /rosapi | /rosapi/delete_param | rosapi_msgs/srv/DeleteParam |
| /rosapi | /rosapi/get_param | rosapi_msgs/srv/GetParam |
| /rosapi | /rosapi/get_param_names | rosapi_msgs/srv/GetParamNames |
| /rosapi | /rosapi/get_ros_version | rosapi_msgs/srv/GetROSVersion |
| /rosapi | /rosapi/get_time | rosapi_msgs/srv/GetTime |
| /rosapi | /rosapi/has_param | rosapi_msgs/srv/HasParam |
| /rosapi | /rosapi/interfaces | rosapi_msgs/srv/Interfaces |
| /rosapi | /rosapi/message_details | rosapi_msgs/srv/MessageDetails |
| /rosapi | /rosapi/node_details | rosapi_msgs/srv/NodeDetails |
| /rosapi | /rosapi/nodes | rosapi_msgs/srv/Nodes |
| /rosapi | /rosapi/publishers | rosapi_msgs/srv/Publishers |
| /rosapi | /rosapi/service_node | rosapi_msgs/srv/ServiceNode |
| /rosapi | /rosapi/service_providers | rosapi_msgs/srv/ServiceProviders |
| /rosapi | /rosapi/service_request_details | rosapi_msgs/srv/ServiceRequestDetails |
| /rosapi | /rosapi/service_response_details | rosapi_msgs/srv/ServiceResponseDetails |
| /rosapi | /rosapi/service_type | rosapi_msgs/srv/ServiceType |
| /rosapi | /rosapi/services | rosapi_msgs/srv/Services |
| /rosapi | /rosapi/services_for_type | rosapi_msgs/srv/ServicesForType |
| /rosapi | /rosapi/set_param | rosapi_msgs/srv/SetParam |
| /rosapi | /rosapi/subscribers | rosapi_msgs/srv/Subscribers |
| /rosapi | /rosapi/topic_type | rosapi_msgs/srv/TopicType |
| /rosapi | /rosapi/topics | rosapi_msgs/srv/Topics |
| /rosapi | /rosapi/topics_and_raw_types | rosapi_msgs/srv/TopicsAndRawTypes |
| /rosapi | /rosapi/topics_for_type | rosapi_msgs/srv/TopicsForType |
<!-- END GENERATED -->

</details>

Rates, frames and what the messages say are on [ROS 2 topics](../api/ros2-topics.md); what each node is for, and which process holds it, is on [ROS 2 nodes](../api/ros2-nodes.md).

How this is known: measured on 2026-12-29 ([ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json)). Names as written, depths and groups are from the code of the maker's programs on the robot. Every end in the code was compared with the graph, and all agree, except that the graph lacked twelve ends of the code. These are the ones whose "There" is not "always".

## Check your copy

These checks only read. Run them in a shell of the rebuilt container, from top to bottom: the first eight test the environment, the packages and the build, the last three the running graph. For those three the robot's programs must run. [Starting them](../software/operations.md#start-the-robots-programs-again) moves the joints.

The state of the robot matters for the last three and for the full comparison below. Wait four minutes after the start, because until then the short-lived programs `/startup` and `/oled_show` can add a node. Leave the voice unit unplugged from the start on, because [with one connected](voice-programs.md#at-power-on-startup_testlaunchpy) the start adds the voice programs with their nodes and topics. Enter no mode of the phone app before the reading: an entered mode adds subscribers, and some of them stay after it is left (the rows "after its enter service was called" in [the tables](#every-end-of-the-graph)). If a mode was entered, start the programs again first.

| Check | Expected |
|---|---|
| `echo $ROS_DISTRO $ROS_DOMAIN_ID $ROS_LOCALHOST_ONLY "[$RMW_IMPLEMENTATION]"` | `humble 14 0 []` |
| `echo $COLCON_PREFIX_PATH` | the three `install` folders of [the environment](#the-environment-that-results), camera workspace first |
| `echo $AMENT_PREFIX_PATH \| tr ':' '\n'` | 45 lines: the names listed under [the environment](#the-environment-that-results), the maker's 23 packages and the same 21 of others. The four groups stand in that order; within the maker's group the order may differ if your `package.xml` files name more than the original's |
| `echo $PYTHONPATH \| tr ':' '\n' \| grep -c ros2_ws/build` | 15; 0 means that the workspace was built without `--symlink-install` |
| `for v in PYTHONPATH CMAKE_PREFIX_PATH LD_LIBRARY_PATH; do echo ${(P)v} \| tr ':' '\n' \| grep -c .; done` | 44, 30 and 25; the last is 24 if you left out the CUDA folder. The form `${(P)v}` works only in zsh |
| `dpkg-query -W python3-colcon-core python3-colcon-ros` | 0.16.1-1 and 0.4.1-1 |
| `source ~/.zshrc \| wc -l` | 9, the lines that `.typerc` prints |
| `dpkg-query -W -f '${db:Status-Abbrev}\n' 'ros-humble-*' \| grep -c '^.i'` | 493, if you installed the original's list. The `grep` keeps the installed packages, whose second letter is `i`; without it names that other packages only mention would count too. The first letter is `h` for a package that you hold and `i` for the others |
| `ros2 node list` | 43 names, `/controller_client` six times, `/step_controller` and `/joint_control` four times. The 44th node, `/_web_video_server`, is hidden and shows with `-a` |
| `ros2 topic list --include-hidden-topics \| wc -l` | 59 |
| `ros2 topic info -v /servo_controller` | 18 publishers, 1 subscriber, all reliable and volatile |

The numbers above are for the full set of packages. If you built only the [smallest set](commissioning-container.md#the-eight-steps), expect fewer in the environment, because fewer packages stand in the lists (calculated by the rules of [the environment](#the-environment-that-results), not tried):

| Check | Expected for the smallest set |
|---|---|
| `AMENT_PREFIX_PATH` | 20 lines: the camera driver, `web_video_server`, `ldlidar_stl_ros2`, `imu_calib`, the maker's 15 and `/opt/ros/humble` |
| `PYTHONPATH`, lines with `ros2_ws/build` | 10 |
| `PYTHONPATH`, `CMAKE_PREFIX_PATH`, `LD_LIBRARY_PATH` | 27, 10 and 10; the last is 9 without the CUDA folder. It lacks the folder of `rviz_ogre_vendor`, because no viewer is installed |
| number of `ros-humble` packages | does not apply; compare the versions of those you have with [the robot's list](../evidence/2026-12-29-computer-and-container/container-packages.txt) |
| `colcon`, `.typerc` and the three checks of the graph | as in the first table, once all programs of the normal start run; `/hand_trajectory` needs MediaPipe, which the recipe leaves out |

For a full comparison read the graph of the rebuilt robot with `tools/read-robot/read_ros_graph.py` and compare it with [ros-graph.json](../evidence/2026-12-29-computer-and-container/ros-graph.json) by the [comparison program](acceptance-tests.md#programs-topics-and-services). It compares nodes and their number, topics with type, ends and delivery, and which node serves and calls each service. It replaces the random parts of names, and leaves out the reader's own node and the node `/_ros2cli_daemon_14_<random>`, a helper of the `ros2` command.

The graph shows no depths and no callback groups, because ROS 2 does not tell them to others. Hold your code against the columns "Depth" and "Callback group" of [the tables](#every-end-of-the-graph). A few depths of the public programs can be read [from their parameters](ros-setup-delivery.md#check-your-copy).

How this is known: the expected values are counted from the readings of 2026-12-29, and those for the smallest set are calculated (inferred). The place of `bringup` was calculated with the rule that gives the robot's order exactly. The commands themselves were not run on a rebuilt robot.

## What a rebuild must copy, and what not

Your programs may differ inside as long as they meet the others at the same points. To stay compatible, copy these:

- the domain number 14, or one number of your own in all places
- the messaging library Fast DDS on every computer that takes part
- all names in the graph, with their message types
- reliable and volatile delivery, with the exceptions on [delivery settings](ros-setup-delivery.md)
- the `init_finish` services, because other programs [wait for them](ros-setup-processes.md#how-one-program-comes-up)

In five places you may do better than the original:

- The set-up reads `colcon_cd` and the completions twice. Once is enough.
- `/hand_gesture` makes a new subscriber to `/hand_trajectory/gesture` each time its mode is entered and never removes the old one, so by the code [each gesture then counts several times](app-programs-kick-gestures-actions.md#each-entry-of-the-hand-mode-makes-hand-signs-act-sooner). Make it once.
- Give the pictures [more shared memory](ros-setup-delivery.md#more-shared-memory-for-the-pictures).
- Write all names without a leading slash, if you want several robots in one domain. Then change every program at once, because a half-changed set is worse than the original.
- Let programs that wait for a service say so in the log after some seconds.

**Next:** [processes and start order](ros-setup-processes.md), then [interface definitions](interface-definitions.md), which must be built before any program. The files that start the programs are on [the launch tree](launch-tree.md).

## Open questions

None of these gaps is known to keep a rebuild from working, but the installation by dated snapshots is still a plan on paper. The others concern a file that nothing uses, and readings of the running robot: on its battery, in its first 90 seconds, and of the environment that its programs hold.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The messaging library:** print `/etc/sysctl.d/10-cyclone-max.conf` in the container and the owner and mode of it and of `/etc/cyclonedds/config.xml`. The first is a small file of the unused Cyclone DDS set-up that by its name raises the largest receive buffer. Compare its values with `sysctl` on the computer.
- TODO(robot-on): **The complete graph at power-on:** read the graph again with `tools/read-robot/read_ros_graph.py` while the robot stands on its battery, and note rates and first messages of `/imu`, `/imu_corrected`, `/odom` and `/ros_robot_controller/imu_raw`.
- TODO(robot-on): **The complete graph at power-on:** read the graph within the first 90 seconds after the start, to see the nodes `/startup` and `/oled_show`.
- TODO(robot-on): **How a program gets its ROS 2 set-up:** compare the environment of the running `move_controller` with that of a new shell; publish only the names that differ.
- TODO(robot-on): **What you need:** install the package versions from the snapshot archive in a fresh arm64 container by the six steps, and compare the package list with the robot's.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>67 places cited</summary>

  - src/driver/controller/controller/move_controller.py, line 42
  - src/driver/controller/controller/move_controller.py, line 50
  - src/driver/controller/controller/move_controller.py, line 51
  - src/driver/controller/controller/move_controller.py, line 76
  - src/driver/controller/controller/move_controller.py, line 43
  - src/driver/controller/controller/controller_client.py, line 31
  - src/driver/controller/controller/controller_client.py, line 30
  - src/driver/controller/controller/controller_client.py, line 32
  - src/driver/controller/controller/controller_client.py, line 28
  - src/driver/controller/controller/controller_client.py, line 29
  - src/driver/controller/controller/controller_client.py, line 33
  - src/driver/controller/controller/controller_client.py, line 27
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 49
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 50
  - src/driver/controller/controller/init_pose.py, line 21
  - src/driver/controller/controller/init_pose.py, line 20
  - src/driver/kinematics/kinematics/x_joint_control.py, line 11
  - src/driver/controller/controller/oled_show.py, function main
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 37
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 36
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 33
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 34
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 35
  - src/driver/servo_controller/servo_controller/servo_controller.py, line 38
  - src/driver/controller/controller/step_controller.py, line 57
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 30
  - src/driver/controller/controller/move_controller.py, line 78
  - src/driver/controller/controller/move_controller.py, line 70
  - src/driver/controller/controller/move_controller.py, line 56
  - src/driver/controller/controller/move_controller.py, line 72
  - src/driver/controller/controller/move_controller.py, line 62
  - src/driver/controller/controller/move_controller.py, line 64
  - src/driver/controller/controller/move_controller.py, line 58
  - src/driver/controller/controller/move_controller.py, line 68
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 52
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 51
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 44
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 43
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 42
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 45
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 39
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 38
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 41
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 40
  - src/driver/controller/controller/step_controller.py, line 77
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 40
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 38
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 36
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 43
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 37
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 41
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 35
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 39
  - src/driver/controller/controller/move_controller.py, line 74
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 63
  - src/driver/controller/controller/init_pose.py, line 50
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 46
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 53
  - src/driver/ros_robot_controller/ros_robot_controller/ros_robot_controller_node.py, line 47
  - src/driver/servo_controller/servo_controller/joint_trajectory_action_controller.py, function __init__
  - src/driver/arm_kinematics/arm_kinematics/search_kinematics_solutions_node.py, line 32
  - src/driver/controller/controller/controller_client.py, line 19
  - src/driver/servo_controller/servo_controller/controller_manager.py, line 59
  - src/driver/controller/controller/init_pose.py, line 23
  - src/driver/servo_controller/servo_controller/servo_controller.py, line 39
  - src/driver/controller/config/ekf.yaml, imu0_queue_size
  - src/driver/controller/config/ekf.yaml, odom0_queue_size

  </details>

- [ROS snapshots](http://wiki.ros.org/SnapshotRepository) ([details](../overview/references.md#ros-snapshot-repository-documentation))
- [ROS 2 Humble snapshots](http://snapshots.ros.org/humble/) ([details](../overview/references.md#ros-snapshots-humble-archive))

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
