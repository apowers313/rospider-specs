<!--
title: Helper scripts
description: "How to write the maker's small scripts and set-up files again -- the call into the container, the stop script, the SLAM and Navigation starters, tool starters, device rules and desktop icons, each step by step."
part: rebuild
status: draft
order: 38
group: The computer and its software base
-->
# Helper scripts

The helper scripts connect a person at the robot's desktop with the programs in the Docker container. One of them ends the robot's programs, two start map making and navigation, and five open the maker's windows. The
device rules beside them give the control board and the lidar the names under which the robot's programs open them. Nothing here is bought: all of it is short text files that you write. They must fit the container and the maker's ROS 2 packages. Of all these files a walking robot needs only
the device rules and the [shell set-up files](ros-setup.md#the-four-shell-files) that nearly every script reads first; the rest starts what you can also start by hand.

This page rests on the files, read on the examined robot. Of the scripts only the stop script was run, so what the desktop icons do is known from the code alone. One set-up file was not read; a rebuild does not need it. The maker's files that no program calls, such as the list of commands and the USB sound script, are on [a page of their own](helper-scripts-spare-files.md).

Read first: [the container](../software/container.md), which most of these files lie in or reach into, and [ROS 2 set-up](ros-setup.md) for the shell set-up files. What starts each script on the original is on [scripts](../software/scripts.md), and the scripts that run at power-on are on [the start-up chain](start-up-chain.md).

Two hazards belong to the starters, and to every test that uses them:

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

The drawing follows the desktop icon SLAM, which makes a map. One tab of its terminal window ends the robot's programs. The others go through the shell set-up files and start new programs.

```mermaid
flowchart TB
  subgraph computer [Computer: Ubuntu 18.04]
    rules[device rules] -->|make| names["the names /dev/rrc<br/>and /dev/lidar"]
    icon[icon SLAM] -->|runs| slam[slam.sh]
    slam -->|opens| term[terminal window<br/>with six tabs]
  end
  subgraph container [Container with ROS 2]
    files[shell set-up<br/>files] -->|environment| new[mapping, view, map<br/>saver, keyboard]
    stop[.stop_ros.sh] -->|kills| robot[the robot's<br/>programs]
  end
  names -->|used by| new
  term -->|tabs 3 to 6| files
  term -->|tab 2| stop
```

## How the scripts work together

Follow a double click on the icon SLAM. The desktop runs `/home/ubuntu/software/slam.sh` on the computer. ROS 2 is not there but in the container `rospider`, a closed-off second Linux system. So the script opens one terminal window with six tabs, and each tab
runs `docker exec`, the command that starts something inside a container.

One tab calls the stop script, because the robot's own programs must make room. It lists all processes of the container and kills each one that has the letters `ros` in its line. Meanwhile four other tabs read `~/.zshrc`, wait for a fixed time and then start one program each. `~/.zshrc` leads through three more files. The last one
holds the maker's switches, settings such as the type of the lidar. The start at power-on reads the same files, so every tab gets the same settings as the robot's own programs.

The new programs then open the control board as `/dev/rrc` and the lidar as `/dev/lidar`. The device rules on the computer have made these names.

This has three consequences:

- Every start passes the shell set-up files, so write and test them first.
- No tab knows whether the stop has finished. The waits only leave time for it.
- The shells of the waiting tabs have the letters `ros` in their command lines too, so the stop script [can kill a tab that has just opened](../software/scripts.md#the-slam-and-navigation-icons-can-stop-their-own-programs) (inferred).

How this is known: the files read on the robot; the icon was not tried.

## What you need

Not every file on this page is needed. This table says which ones a rebuilt robot cannot do without; they are also the ones to write first.

| Files | Lie on | Needed? |
|---|---|---|
| [Shell set-up files](#shell-set-up-files) | container | yes: they make ROS 2 and the maker's packages known |
| [Device rules](#device-rules) | computer | yes, for the control board, the lidar and the depth camera |
| [Stop script](#the-stop-script) | container | for the two starters, and because the maker's manual calls it before nearly every example |
| [SLAM](#the-slam-starter) and [Navigation](#the-navigation-starter) starters, [starters of the windows](#the-starters-of-the-windows), [icons](#desktop-icons) | computer | for comfort: they start what you can also start by hand |
| [Installer of four units](#installer-of-the-network-and-button-units) | computer | no: it saves typing |
| [Sound script, command file and other spare files](helper-scripts-spare-files.md) | container | no |

The files call programs that others wrote. Nearly all come from the archives of Ubuntu and ROS; the versions are those of the examined robot.

| Program | Version | Used by |
|---|---|---|
| On the computer: `gnome-terminal`, `zsh`, `bash` | 3.28.2, 5.4.2, 4.4.18 | the two starters |
| On the computer: `docker.io`, `udev` | 20.10.21, 237 | every call into the container; the device rules |
| In the container: `zsh` | 5.8.1 | everything there |
| In the container: `python3-colcon-cd`, `python3-colcon-argcomplete`, `python3-argcomplete` | 0.2.1, 0.3.3, 1.8.1 | the shell files, for comfort |
| In the container: `zsh-syntax-highlighting`, `zsh-autosuggestions`, [powerlevel10k](third-party-software.md) | 0.7.1, 0.7.0, a fixed state of its source | the shell files, for looks |
| In the container: `ros-humble-slam-toolbox`, `ros-humble-nav2-map-server`, `ros-humble-rviz2` | 2.6.8, 1.1.14, 11.2.12 | the two starters |

You also need the maker's packages built in the container ([ROS 2 set-up](ros-setup.md)), and an open desktop session of the account `ubuntu` for the icons and windows.

A script without the right to be run does not start from a unit or by its bare name. In a copy, a script that needs administrator rights, such as an [installer](#installer-of-the-network-and-button-units) or the [partition script](start-up-chain-first-start.md), belongs to root and has mode 755. This table gives owner and mode of the other files. The first and the last row are the ones that belong to root:

| Files | Owner | Mode |
|---|---|---|
| Unit files in `/etc/systemd/system` | root | 644 |
| Starters, `start_node.sh`, `.display.sh`, `ui2py`, `qrc2py` | ubuntu | 775 |
| `.stop_ros.sh`, the scripts in the workspace (the folder with the maker's packages) | ubuntu | 755 |
| Icons on the desktop and their copies | ubuntu | 775; the two that do not work 664 |
| Autostart entry `bash.desktop`, `/home/ubuntu/software/.zshrc` | ubuntu | 664 |
| The four shell set-up files in the container, `.virtualrc`, `command` | ubuntu | 644 |
| Device rules in `/etc/udev/rules.d` | root | 644 |

None of the scripts takes arguments, except the [partition script](start-up-chain-first-start.md). None ends early when one of its commands fails.

How this is known: the files read on the robot; versions from the lists of packages of [the computer](../evidence/2026-12-29-computer-and-container/packages.txt) and [the container](../evidence/2026-12-29-computer-and-container/container-packages.txt), read on 2026-12-29.

## The call into the container

Every script that crosses from the computer into the container uses one of two calls. Take them exactly, because the account, the folder and the shell decide which settings a program sees. The rest of this page calls them the common call.

| Use | Call on the computer |
|---|---|
| Program without a terminal | `docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c "source ~/.zshrc; <command>"` |
| Tab of a terminal window | the same with `-it` after `exec` |

The double quotes are those of the maker's scripts, whose commands hold no `$`. If your command holds one, put single quotes around the whole text instead. Between double quotes the computer's own shell fills in the variable before the container sees it, and the result is usually empty. Keep the `;` after `~/.zshrc`; with `&&` an error in a set-up file would keep the program from starting.

Do not leave out `source ~/.zshrc`. A shell started in this way does not read that file by itself, and without it the program finds no ROS 2. Only the call of the stop script goes without it.

How this is known: the scripts read on the robot. The start at power-on uses the first form and was seen running on 2026-12-29.

## Shell set-up files

The common call first reads `~/.zshrc`, and with it a chain of four files in the container: `/home/ubuntu/.zshrc`, then `.zshrc`, `.robotrc` and `.typerc` in `/home/ubuntu/ros2_ws`. `.robotrc` makes ROS 2 and all packages known, and `.typerc` holds the maker's switches. What to write into each, line by line, is on [ROS 2 set-up](ros-setup.md#the-four-shell-files).

One effect of the chain matters to every script on this page. `.typerc` prints [nine lines](ros-setup.md#homeubunturos2_wstyperc) whenever a shell reads it. They stand at the top of every output of the common call, so a program that reads such output must skip them.

### Set-up files outside the chain

Four more files look as if they belonged to the chain, but the robot's programs do not need them.

- **`/home/ubuntu/ros2_ws/.virtualrc`** is for a simulation computer and is not read on the robot. It reads the `.typerc` that lies beside it, sets `working_space` to `/home/ubuntu`, `need_compile` to `False`, `_colcon_cd_root` to `/home/ubuntu/ros2_ws` and `RCUTILS_COLORIZED_OUTPUT` to `1`. Then it reads `colcon_cd.sh`, `/opt/ros/galactic/setup.sh` and
  the `local_setup` file of `ros2_ws/install` for zsh, bash or sh, whichever shell reads it.
- **The `.zshrc` of the home folder on the computer itself** is read by the starters of the windows. An empty file serves as well. The original was not read.
- **`/home/ubuntu/software/.zshrc`** is of the same kind and has nothing for ROS. Of the [workspace's `.zshrc`](ros-setup.md#homeubunturos2_wszshrc) it holds step 1, the quick prompt of step 3, step 4, step 5 without the suggestions, and steps 6 to 8.
- **`/etc/environment`** in the container holds `PATH` (twice; the second line counts: `/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin`), `PULSE_SERVER`, `XAUTHORITY` (empty), `LIBGL_ALWAYS_SOFTWARE` and `DISPLAY` with the values of the container's settings. It is read at a login, which the maker's scripts never make.

A fifth file belongs to a messaging library that the robot does not use: `/etc/cyclonedds/config.xml`, named by the switch `CYCLONEDDS_URI`. You can [leave it out](ros-setup.md#the-unused-file-for-cyclone-dds).

How this is known: the files read in the container on 2026-12-29, except the one said to be unread; the resulting variables were measured ([list](start-up-chain.md#shell-environment-at-the-start)). That an empty file serves on the computer is a conclusion from the scripts.

## The stop script

With the environment in place, the first script to write is the one that ends the robot's programs. You need it whenever another program is to use the same hardware. `/home/ubuntu/.stop_ros.sh` in the container is a single line, without a first line that names a shell. It does this:

1. List all processes of the container, of all accounts, in the long form of `ps aux`.
2. Keep each line that has the letters `ros` in lower case anywhere: in the command, its arguments, a path or the account's name.
3. Leave out lines with the word `grep`, so that the search does not find itself. This also spares any program with `grep` in its command line.
4. Send signal 9 (kill) to each process that is left, in the order of the list, one after the other.

The script kills itself as well, because its own file name holds the three letters. The caller therefore sees `Killed` or the result 137. The rest of the list is still worked off, because another process sends the signals. In your copy make sure that this process does not have `ros` in its command line.

The script runs as the caller, `ubuntu`, so processes of root live on, and so does the container's own shell. It starts nothing and changes no service. The servos keep their last position and their holding force.

Three letters are a coarse test. A program of yours with them in its path [is ended too](../software/operations.md#limits-and-known-problems). How to use the script safely is on [operations](../software/operations.md#stop-the-robots-programs).

How this is known: read on the robot and run on 2026-12-28 with the robot standing still.

## The SLAM starter

The SLAM starter uses the stop script and the common call together. SLAM means making a map while finding one's own place in it. `/home/ubuntu/software/slam.sh` runs on the computer in bash. It ends the robot's programs and starts mapping, a view, the program that saves the map and the control by keyboard.

The script opens one window of `gnome-terminal` with one tab for each row of the table, in this order. Each tab is one pair of options, `--tab -e "<command>"`, and the command is `zsh -c` with the common call for a tab. There is no other option, so titles, size and what happens at the end of a tab come from the terminal's profile. The table shows the original:

| Tab | Job | Reads `~/.zshrc` | Waits | Then runs in the container |
|---|---|---|---|---|
| 1 | none: its whole command is `source ~/.zshrc`, after which the shell ends; the tab closes, or stays, as the terminal's profile says | yes | -- | -- |
| 2 | end the robot's programs | no | -- | `./.stop_ros.sh` |
| 3 | mapping | yes | 3 s | `ros2 launch slam slam.launch.py enable_save:=false` |
| 4 | walk by keyboard | yes | 12 s | `ros2 launch peripherals teleop_key_control.launch.py` |
| 5 | view | yes | 9 s | `rviz2 rviz2 -d /home/ubuntu/ros2_ws/src/slam/rviz/slam_desktop.rviz` |
| 6 | save the map | yes | 9 s | `ros2 run slam map_save` |

The waits run inside the container and begin when the tab's shell has read its files. The second word `rviz2` in tab 5 is an argument that rviz2, the viewer of ROS 2, ignores.

Do not build your copy with all six tabs. Call the stop script first, alone, with `docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c "./.stop_ros.sh"`, and go on although that call ends with the result 137. Then open one window with the tabs 3 to 6 only. The waits between them still matter, because the view and the map saver need the mapping. But the stop script can no longer kill a waiting shell. The same holds for the Navigation starter, whose copy has the tabs 3 and 4.

The first line of the original's `slam.sh` names bash, but four blanks stand before it, so the system does not take it as such a line. The icon calls the file with `bash`, so nobody notices. Write yours without the blanks.

Tab 3 starts the robot's parts anew and moves the legs into another stance at once, so rest the robot on a support before you try your copy.

### Saving the map

A map must be saved while mapping still runs. The view in tab 5 has a panel of `slam_toolbox`, the mapping program, whose button "Save Map" calls the service `/slam_toolbox/save_map` of the type `slam_toolbox/srv/SaveMap`. (A service is a named request that a ROS 2 program answers.) The program `map_save` in tab 6, with the node name `map_save_node`, offers a service of that name.

On each call it runs Nav2's map saver with the parameter `map_subscribe_transient_local:=true`. The map is stored as `map_01`, whatever name was typed into the panel, and a failure is not reported. How it works, step by step, is on [maps and views](mapping-and-navigation-maps-and-views.md#the-program-map_save).

The argument `enable_save:=false` is meant to move slam_toolbox's own service of the same name out of the way. In the file on the robot the changed name is prepared but never handed to the node, so [two programs offer the same service](mapping-and-navigation-setup.md#two-programs-answer-the-button-save-map) (not tried on the robot). A copy should hand it over.

### Leaving it

Press Ctrl+C in every tab. The robot's own programs stay ended until their service is [started again](../software/operations.md#start-the-robots-programs-again).

How this is known: the maker's code, not tried.

## The Navigation starter

Navigation walks to a goal on a map that was saved before. `/home/ubuntu/software/navigation.sh` has the same form as the SLAM starter, but four tabs. It always uses the map `map_01`. The table shows the original; a copy needs only the tabs 3 and 4, and calls the stop script [before it opens the window](#the-slam-starter).

| Tab | Job | Reads `~/.zshrc` | Waits | Then runs in the container |
|---|---|---|---|---|
| 1 | none; ends with an error (inferred) | meant to | -- | -- |
| 2 | end the robot's programs | no | -- | `./.stop_ros.sh` |
| 3 | navigation | yes | 3 s | `ros2 launch navigation navigation.launch.py map:=map_01` |
| 4 | view, in which you set the goal | yes | 14 s | `rviz2 rviz2 -d /home/ubuntu/ros2_ws/src/navigation/rviz/navigation_desktop.rviz` |

Leave tab 1 out of your copy. The original's command is meant to be the same as that of tab 1 of the SLAM starter, but it lacks the closing quotation mark of the inner command. No other tab needs it.

### The two view files

The two views need their files, `slam_desktop.rviz` and `navigation_desktop.rviz`. If you do not take them from [Hiwonder's code](../overview/references.md#maker-code), make them by hand in rviz2. How each display looks is on [maps and views](mapping-and-navigation-maps-and-views.md#views).

<details>
<summary>What the two desktop view files show</summary>

| View file | Shows | Panels and tools |
|---|---|---|
| `slam_desktop.rviz` | grid, robot model, map `/map` with `/map_updates`, scan `/scan` | the slam_toolbox panel; the tools for a start position (`/initialpose`), a goal (`/goal_pose`) and a point (`/clicked_point`) |
| `navigation_desktop.rviz` | the same, but the robot model and the goal switched off, and `/global_costmap/costmap`, `/local_costmap/costmap`, the paths `/plan` and `/local_plan`, `/waypoints`, `/goal_pose`, `/odom` and the footprints of both cost maps | the panels of slam_toolbox and of Navigation 2; the same tools and Navigation 2's goal tool |

</details>

The workspace holds a second `slam.sh` and `navigation.sh`. Do not mix them up with these two: they are [for a robot without a container](helper-scripts-spare-files.md#the-starters-for-a-robot-without-a-container).

How this is known: the maker's code, not tried.

## The starters of the windows

Five more starters open the maker's windows, and each has only one job: start `main.py` of its folder with `python3`. Before that it reads `$HOME/.zshrc` of the system on which it is called. The programs themselves are on [desktop tools](desktop-tools.md).

The table shows which starters cross into the container by themselves, with the first form of the common call. The last two do not, and they need ROS 2, so the originals work only when they are started in a shell in the container.

| Script under `/home/ubuntu/software/` | Enters the container by itself | Program |
|---|---|---|
| `tool/tool.sh` | yes | `/home/ubuntu/software/tool/main.py` |
| `actionset_editor/actionset_editor.sh` | yes | `/home/ubuntu/software/actionset_editor/main.py` |
| `servo_tool/servo_tool.sh` | yes | `/home/ubuntu/software/servo_tool/main.py` |
| `lab_tool/lab_tool.sh` | no | `/home/ubuntu/software/lab_tool/main.py` |
| `collect_picture/collect_picture.sh` | no | `/home/ubuntu/software/collect_picture/main.py` |

In a copy let the last two enter the container as well; then they also work from the computer's desktop. The scripts have no first line that names a shell. Every path in them is written in full, so it does not matter from which folder you call them.

The reading of `.zshrc` on the computer can be left out. The icon Tool calls its starter with bash, although that file is written for zsh. bash prints a few errors (`setopt` not found, a bad substitution in the line of the quick prompt) and goes on, so the window opens all the same.

Beside each `main.py` lie two one-line scripts for whoever changes a window. `ui2py` turns the drawing of the window into Python (`pyuic5 -o ui.py ui.ui`; in `actionset_editor` with a capital U), and `qrc2py` packs its pictures (`pyrcc5 -o resource_rc.py resource.qrc`). Both write over the old file, so changes made there by hand are lost.

How this is known: the maker's code, not tried on the robot. The errors of bash were tried off the robot with `/home/ubuntu/software/.zshrc` and a newer bash.

## Desktop icons

Four icons on the desktop of the computer start four of the scripts above. They are ordinary desktop entries, small text files in `/home/ubuntu/Desktop`. All have mode 775, Type `Application`, Encoding `UTF-8`, MultipleArgs `false`, StartupNotify `true` and Categories `Application;Development;`. They differ in these settings:

| File | Name | Comment | Exec | Terminal |
|---|---|---|---|---|
| `SLAM.desktop` | SLAM | SLAM Program | `bash /home/ubuntu/software/slam.sh` | false |
| `Navigation.desktop` | Navigation | Navigation Program | `bash /home/ubuntu/software/navigation.sh` | true |
| `Tool.desktop` | Tool | Tool Program | `bash /home/ubuntu/software/tool/tool.sh` | false |
| `arm.desktop` | ROSpider | ROSpider Program | `zsh /home/ubuntu/software/actionset_editor/actionset_editor.sh` | true |

The first two have no Icon. That of Tool is `/home/ubuntu/software/tool/resources/app.png`, and that of ROSpider is `/home/ubuntu/software/actionset_editor/images/actionset_editor.png`. The other icons on the desktop come from NVIDIA, Chromium and LXTerminal. The entry that the desktop starts by itself is on [the start-up chain](start-up-chain.md#the-screen-script).

The first line of each file is `[Desktop Entry]`. Then follows one line `Key=value` for each setting, without blanks around the `=`. The desktop takes the lines in any order.

### Copies and icons that are not on the desktop

The software folder holds copies of these entries, which nothing needs. Those of the first two lie in `/home/ubuntu/software`. The third and the fourth lie in the tools' folders as `tool/tool.desktop` and `actionset_editor/jetspider.desktop`, each with a second name for the language `en_HK` (`tool.desktop` and `rospider.desktop`), and the last with the comment `JetSpider Program`.

Two more entries have the same form, call their starter with bash and have Terminal `false`:

| File | Name | Comment | Starter | Icon |
|---|---|---|---|---|
| `lab_tool/lab_tool.desktop` | `LAB TOOL` | `LAB TOOL Program` | `lab_tool.sh` | `resources/lab.ico` |
| `collect_picture/collect_picture.desktop` | `Collect Picture` | `Collect Picture Program` | `collect_picture.sh` | `resources/app.png` |

All paths in these two begin with `/home/hiwonder` instead of `/home/ubuntu`, so they would not work. If you want these icons, write the right folder, and let the starters enter the container.

How this is known: the files read on the robot.

## Device rules

Whichever script starts them, the robot's programs look for the control board, the lidar and the voice module under fixed names. Rules of udev, Ubuntu's device manager, make these names when a device appears. Write these four files on the computer in `/etc/udev/rules.d/`, owner root, mode 644. The first two are necessary; without `/dev/rrc` the board driver
(`/ros_robot_controller`) does not find the control board. The last two are only for [a voice module or a USB camera](computer-system-services-and-files.md#device-rules).

A rule acts on a device that fits everything under "Matches". The sign `:=` means that no later rule may change the value.

| File | Matches | Sets |
|---|---|---|
| `99-ttyACM0.rules`, line 1 | `KERNEL=="ttyACM*"`, `SUBSYSTEM=="tty"` | `GROUP="users"`, `MODE="0777"`, `SYMLINK+="rrc"` |
| `99-ttyACM0.rules`, line 2 | `ATTRS{idVendor}=="1a86"`, `ATTRS{idProduct}=="55d4"` | `ENV{ID_MM_PORT_IGNORE}` to `1`, meant to keep ModemManager away |
| `lidar.rules` | `KERNEL=="ttyTHS1"`, `SUBSYSTEM=="tty"` | `GROUP="dialout"`, `MODE="0666"`, `SYMLINK+="lidar"` |
| `xf_mic.rules`, line 1 | `SUBSYSTEM=="tty"`, `KERNELS=="1-2.4.*"` | `SYMLINK+="ring_mic"` |
| `xf_mic.rules`, line 2 | `SUBSYSTEM=="tty"`, `KERNELS=="1-2.3.*"` | `SYMLINK+="ring_mic"` |
| `xf_mic.rules`, line 3 | `KERNEL=="ttyUSB*"` | `MODE:="0666"`, `GROUP:="dialout"` |
| `99-usb-cam.rules` | `KERNEL=="video*"`, `KERNELS=="1-2.1:1.0"` | `MODE:="0777"`, `SYMLINK+="usb_cam"` |

`KERNELS` names a place on the USB. `1-2` is the computer's own USB hub, and the number behind the dot is its socket. The control board sits in socket 3 as `1-2.3:1.0`. It has a colon where the microphone rule wants a dot, so it does not become `ring_mic`. A camera has several video devices, and the camera rule names whichever comes last.

### Two repairs to the control board's rule

Do not copy `99-ttyACM0.rules` as it is, because it has two weak points:

- **Line 2 has [a typing error](../software/configuration.md#the-rule-that-should-keep-modemmanager-off-the-control-board-has-a-typing-error).** In the original it ends in a stray digit and quotation mark. So udev should refuse the line, and ModemManager, Ubuntu's program for mobile modems, is not kept away by it (inferred). Write it correctly.
- **Line 1 fits every `ttyACM` device.** Another one could take over the name `/dev/rrc`. Add the two USB identity matches of line 2 to line 1 as well.

### Rules for other devices

Three further files lie in the same folder. Only the first is needed, because the depth camera's driver uses it:

| File | Content |
|---|---|
| `99-deptrum-libusb.rules` | the depth camera: `SUBSYSTEM=="usb"`, `ATTRS{idVendor}=="3251"`; `MODE:="0666"`, tags `uaccess` and `udev-acl` |
| `91-odrive.rules` | not needed: USB devices `1209:0d30` to `0d39` (also hidden from ModemManager) and `0483:df11`, both mode 0666 |
| `99-obsensor-libusb.rules` | not needed: names for cameras of the company Orbbec, vendor `2bc5`, from [Orbbec's driver](third-party-software.md) |

At the end of the last file stand five lines that call a `video*` device with the product number `050f`, `0403`, `0501`, `0559` or `0659` `/dev/depth_cam`, mode 0777.

### The installer script and its two sets of rules

Copy your rules by hand; do not use the maker's `create_udev_rules.sh`, and do not run it on an original robot. There are two copies of it in the workspace, and neither installs the rules that this robot has. After one of them `/dev/lidar` would be missing, after the other `/dev/rrc`.

The script copies `*.rules` of the current folder to `/etc/udev/rules.d` with administrator rights. It prints that it restarts udev, runs `service udev reload` and `service udev restart`, and prints that it has finished.

The rules beside the copy in `src/peripherals/scripts` differ from the installed ones in this:

- `lidar.rules` is for a USB adapter in one of two places. It has two lines, `SUBSYSTEM=="tty"` with `KERNELS=="1-2.3.4:1.0"` and with `KERNELS=="1-2.1.4:1.0"`, each with `SYMLINK+="lidar"`.
- `xf_mic.rules` names two exact places, two hubs further along: `1-2.3` and `1-2.1`, each followed by `.1.1:1.0`. Before the line for `ttyUSB*` it has the same line for `ttyCH341USB*`.
- The other three files hold the rules of the robot, the fault in `99-ttyACM0.rules` included. The installed `99-usb-cam.rules` has two lines of remark more, which name the four USB places that a camera can have. But `99-obsensor-libusb.rules` lacks the first of the five lines for `/dev/depth_cam`.

Beside the copy in `src/driver/ros_robot_controller/scripts` lies only another `99-ttyACM0.rules`. Its line 1 matches `KERNEL=="ttyACM0"` with `SUBSYSTEM=="tty"`, sets the group `ubuntu` and mode 0777, makes no name, and has line 2 in its correct form. Above its two rules, as in every copy of `99-ttyACM0.rules`, stands one line of remark that says what line 2 is for; it accounts for 41 bytes of the published file size.

`src/xf_mic_asr_offline/xf_mic.rules` is a third rule for the voice module: USB identity `1a86:7523`, mode 0666, no name. No script installs it.

How this is known: the installed files read on the robot on 2026-12-29, the others in the workspace. The names `/dev/rrc` and `/dev/lidar` were seen; the rest found no device. The installer script was not run.

## Installer of the network and button units

The last file for the computer puts four units in place. A unit is a text file that tells systemd, Ubuntu's service manager, what to start. `/home/ubuntu/wifi_manager/install.sh` (bash) finds the unit files in its own folder under their final names. All steps need administrator rights:

1. Copy every `*.service` file of the current folder to `/etc/systemd/system/`.
2. Run `systemctl daemon-reload`, so that systemd reads its unit files again.
3. Enable `wifi`, `find_device`, `remote` and `button_scan` in one call.
4. Start the same four.

Call it from its own folder, because it copies from the folder in which it is called. The network connection is set up anew when it runs. It starts the units and does not restart them, so units that already run keep their old settings until the next power-on.

How this is known: the maker's code, not tried.

## Check your copy

The tests go from harmless to moving. These three need no robot, only your scripts on any computer:

| Test | Expected result |
|---|---|
| Give the filter of your stop script the lines `/bin/zsh`, `python3 my_node.py`, `/opt/ros/humble/bin/ros2 launch x`, `grep ros`, `/home/me/Across/run`, `python3 /home/me/ROS/run.py` | it picks the third and the fifth, and no other; the last one has the letters only as capitals |
| Put a script of your own named `docker` before the real one in `PATH`, one that only prints what it was given, and run each `-e` command of your SLAM and Navigation starters by hand | the last thing printed is one single argument, the whole command line for the container, with the waits of the tables: 3, 12, 9, 9 s and 3, 14 s |
| Run the two starters whole, with that `docker` and a stand-in for `gnome-terminal` that prints its arguments | `./.stop_ros.sh` is called once, before the window; the window gets four tabs for SLAM and two for Navigation, and none of them calls the stop script |

The next group runs on the rebuilt computer with its container, and moves nothing. In the settings program press only Save, because its button Apply asks to restart the robot's programs, and that start moves the joints. The first two commands hold a `$`, so they need [single quotes](#the-call-into-the-container); with double quotes even a correct copy prints an empty line after the nine lines of `.typerc`. The first one, written out, is `docker exec -u ubuntu -w /home/ubuntu rospider /bin/zsh -c 'source ~/.zshrc; echo $COLCON_PREFIX_PATH'`.

| Test | Expected result |
|---|---|
| Common call, single quotes, with `echo $COLCON_PREFIX_PATH` | the three install folders, `aurora_ws` first, `ros2_ws` last |
| Common call, single quotes, with `echo $_colcon_cd_root $ROS_DOMAIN_ID $need_compile` | `/opt/ros/humble/ 14 False` |
| Common call with `ros2 pkg prefix controller` | `/home/ubuntu/ros2_ws/install/controller` |
| Common call with `ros2 pkg prefix web_video_server` | `/home/ubuntu/third_party_ros2/third_party_ws/install/web_video_server` |
| Any common call | begins with the nine lines of `.typerc`; the fourth is `\|LIDAR\|CAMERA\|MIC\|: \|LD19\|aurora\|xf\|`, with color codes around the second part |
| Open the settings program and save without a change | `.typerc` is the same, byte for byte |
| In the settings program choose `usb_cam` and save, then compare | one line differs: `export DEPTH_CAMERA_TYPE=usb_cam`. To undo it, [close and reopen the program](desktop-tools.md#the-makers-settings-program-saves-the-same-switch-only-once) before you save `aurora` |
| `ls -l /dev/rrc /dev/lidar` | links to `ttyACM0` and `ttyTHS1` |
| `udevadm test` on the control board's port | no message about an invalid line in your rule files |

The last two tests end the robot's programs and start others that move the legs. Set the robot on a stand and support its arm first. Afterward [start the robot's programs again](../software/operations.md#start-the-robots-programs-again).

| Test | Expected result |
|---|---|
| Icon SLAM | after about 15 s the tabs show mapping, the view, the map saver and the keyboard help; `ros2 service list` holds `/map_save_node/init_finish` |
| Button "Save Map" in the view | `map_01.pgm` and `map_01.yaml` in `~/ros2_ws/src/slam/maps` are new. This replaces a map of that name |

Files in `ros2_ws/src` can also be compared with the published [SHA-256 sums](../evidence/2026-12-29-computer-and-container/workspace-file-hashes.txt); a file written anew will differ and still be right.

How this is known: worked out from the files; the environment values were measured. The tests of the icons were not run.

## What a rebuild should not copy, and what it must

A copy that passes these tests may still work better than the original inside. Do better in these points:

- **The hard stop.** The original stops by the letters `ros` with signal 9. A clean copy asks the launch process to end first (signal INT) and waits. It must still end programs that hang, because the starters rely on it.
- **The waits.** Let the starters wait for a finished stop, not for a time, and leave out the [broken first tab](../software/scripts.md#the-first-tab-of-the-navigation-icon-holds-a-broken-command) of Navigation.
- **The installers.** Make them independent of the folder in which they are called.

Keep the following, because other original parts or the manual rely on it:

- the path `~/.stop_ros.sh`, which the manual names before nearly every example, and the effect that nothing robot-related runs after it;
- the names and the reading order of the four shell files, and the exact form of `.typerc`;
- the names `/dev/rrc`, `/dev/lidar` and `/dev/ring_mic`;
- the map name `map_01`.

**Next:** [settings and calibration](settings-and-calibration.md), for the numbers that the finished software still needs. The windows that the starters open are on [desktop tools](desktop-tools.md), and the launch files behind the two icons on [mapping and navigation](mapping-and-navigation-setup.md).

## Open questions

Nothing here stops a rebuild. How often the stop script ends a tab of the original can be learned only at the robot, and a copy avoids the question.

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **The SLAM starter:** with the robot on a stand, open the SLAM icon ten times and note how often a tab is ended by the stop script; ask `ros2 service info /slam_toolbox/save_map` how many programs offer the service.
- TODO(robot-on): **The Navigation starter:** with the robot on a stand and the arm free, because the start moves both, open the icon and note what the first tab prints.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
