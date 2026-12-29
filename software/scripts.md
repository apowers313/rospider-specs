<!--
title: Scripts on the computer and in the container
description: "The scripts that run on the computer (Ubuntu) and in the container -- what starts each one, what it does, whether it can move the robot, where the file is, and where to read how to write it again."
part: software
status: draft
order: 7
group: From power-on to the last program
-->
# Scripts on the computer and in the container

About thirty small scripts start, stop and set up the robot's software. One of them runs at every power-on and starts all the programs that move the legs and the arm, so the robot depends on it.
Others bring up the network, watch the two buttons, or open one of the maker's windows when you click an icon. They live on two systems: the computer's own Ubuntu, and the Docker container, a second Linux system
in which ROS 2 and the robot's programs run. A script made for one system can fail on the other. Remember one thing before you click: the icons SLAM and Navigation end all the robot's programs, and these stay
ended until you start them again or switch the robot off and on.

This page rests on the script files, read on the examined robot. Three of them were not read, and what is said about those is inferred. Of the scripts for people, only the stop script was run. The scripts are
described here, not copied.

Read first: [the container](container.md), if you do not know yet why ROS 2 commands work only inside it.

In the drawing, every arrow from the upper box to the lower one is a script on the computer that reaches into the container. Look at the box at the bottom: one script starts the robot's programs, and two icons end them.

```mermaid
flowchart TB
  subgraph computer [Computer: Ubuntu 18.04]
    start[start_node.sh,<br/>at power-on]
    maps[icons SLAM<br/>and Navigation]
    tools[icons Tool<br/>and ROSpider]
  end
  subgraph container [Container: ROS 2]
    stop[.stop_ros.sh] -->|ends| robot[the robot's<br/>programs]
    mapping[mapping or<br/>navigation]
    windows[the maker's<br/>windows]
  end
  start -->|starts| robot
  maps -->|call| stop
  maps -->|"start after<br/>a few seconds"| mapping
  tools -->|open| windows
```

## How the scripts work together

Follow the robot's programs from their start to their end and back. At power-on systemd, the part of Ubuntu that starts background services, runs `start_node.sh` on the computer. That script restarts Docker and
the container with it. Then it uses `docker exec`, the command that runs something inside a container, to start one launch file there. A launch file is a list of programs that ROS 2, the software through which the
robot's programs exchange messages, starts together. Two short scripts are on this list: `oled_show.py` writes the robot's address on the display, and `startup_check.py` beeps when the start should be over.

Now you double-click the desktop icon SLAM, because you want to make a map. The icon runs `slam.sh` on the computer, which opens a terminal window with several tabs. Each tab reaches into the container with `docker exec` too. One calls
`.stop_ros.sh`, which ends the robot's programs, because they must make room. The others wait a few seconds and then start the mapping programs. The icon Navigation works in the same way, but its tabs start navigation on a stored map.

When you close the mapping window, the robot's programs do not return. They come back when `start_node.sh` runs again: at the next power-on, or when you restart its service, `start_app_node.service`.

Other scripts do not touch this path. The icons Tool and ROSpider open their windows beside the robot's programs and leave those running. systemd also starts four Python programs in `/home/ubuntu/wifi_manager` for the
network and the two buttons, and the desktop session starts `.display.sh`, which sets the size of the picture when no screen is connected.

This has three consequences:

- A stopped robot stays stopped until you [start its programs again](operations.md#start-the-robots-programs-again), and that start moves the joints.
- The stop script finds its targets by the letters `ros` in the command line. So it also ends [a program of yours](operations.md#limits-and-known-problems) in the container that has them anywhere, even in a folder name.
- `lab_tool.sh` and `collect_picture.sh` do not cross into the container by themselves. They need ROS 2, so start them in [a shell there](container.md#getting-a-shell-with-ros-ready).

How this is known: the files on the robot. `start_node.sh` and the programs it starts were also seen running on 2026-12-29, and the stop script was run on 2026-12-28. The icons were not tried.

## Scripts that run by themselves

Systemd, a launch file or, for `.display.sh`, the opening of a desktop session starts the scripts of this first group. You meet their effects: a light, a beep, a line on the display, a robot that moves into its start pose. Use the table to find which script stands behind an effect and
what starts it. The row to know is the first, because `start_node.sh` starts the last two along with the rest of the robot's programs.

<!-- BEGIN GENERATED table file=data/software/scripts.yaml columns=name,purpose,runs_on,started_by where=group:start-up notes=no -->
| Name | Purpose | Runs on | Started by |
|---|---|---|---|
| start_node.sh | Starts the robot's programs at power-on. | computer | start_app_node.service |
| wifi.py | Opens the robot's hotspot or joins your network, and drives the blue network light. | computer | wifi.service |
| button_scan.py | Watches the two buttons of the expansion board. | computer | button_scan.service |
| find_device.py | Lets the maker's phone app find the robot. | computer | find_device.service |
| remote.py | Lets the phone app choose the robot's network. | computer | remote.service |
| .expand_rootfs.sh | Makes the system partition fill the memory card. | computer | expand_rootfs.service, at the first start of a freshly written image |
| .display.sh | Gives the desktop a picture of 1920 x 1080 when no screen is connected. | computer | the desktop, when its session starts (/home/ubuntu/.config/autostart/bash.desktop) |
| startup_check.py | Beeps once when the start should be over, and starts voice control if a voice module is connected. | container | the launch file bringup.launch.py, as the program startup_check |
| oled_show.py | Writes the robot's hotspot name and address on the display. | container | the launch file controller.launch.py, as the program oled_show; bringup.launch.py includes that file at power-on |
<!-- END GENERATED -->

Only `start_node.sh` makes the robot move at every power-on. `startup_check.py` can lead to movement as well, but only with a voice device connected, because it then starts the voice control, which can make the robot
walk (inferred). Its beep follows a fixed wait of 100 s and tests nothing, so [check the start](startup.md#how-to-tell-that-the-robot-is-ready) by the programs that run, not by the beep.

`.expand_rootfs.sh` runs only once, because it switches its own service off when it is done. You meet it again only if you write the memory card anew, and then it restarts the computer by itself.

The order of the start, with measured times, is on [start-up](startup.md). The steps, waits and failures of each script are on [the start-up chain](../rebuild/start-up-chain.md), and those of `.expand_rootfs.sh` on [the first start of a memory card](../rebuild/start-up-chain-first-start.md).

How this is known: the scripts read on the robot, except `.display.sh`. That file was not read; its description comes from a script of the same name and size in the maker's code for another robot.

## Scripts you run

Eight other scripts wait for you. One stops the robot's programs, two make and use a map, and five open windows of the maker. Pick by the purpose, then look where the script runs: "computer" means a desktop icon or a
command on the computer, "container" means a shell in the container. The last column says which ones need a safe place for the robot first.

<!-- BEGIN GENERATED table file=data/software/scripts.yaml columns=name,purpose,runs_on,started_by,moves_robot where=group:helper,page:software/operations.md notes=no -->
| Name | Purpose | Runs on | Started by | Can move the robot |
|---|---|---|---|---|
| .stop_ros.sh | Ends the robot's programs. | container | by hand; also by slam.sh and navigation.sh | no (measured) |
| slam.sh | Starts map making with a view and keyboard control. | computer | the desktop icon SLAM | yes |
| navigation.sh | Starts navigation on the stored map map_01, with a view. | computer | the desktop icon Navigation | yes |
| actionset_editor.sh | Opens the maker's program for making, changing and playing stored motions. | computer | the desktop icon ROSpider | yes |
| servo_tool.sh | Opens the maker's program for setting up single servos. | computer | by hand | yes |
| lab_tool.sh | Opens the maker's program for setting the color limits that the color recognition uses. | container | by hand | no |
| collect_picture.sh | Opens the maker's program for saving camera pictures, for training a detector. | container | by hand | no |
<!-- END GENERATED -->

The eighth is `tool.sh`, behind the desktop icon Tool. It opens the maker's settings program, and how to use that is on [configuration](configuration.md#with-the-makers-window). Its button "Apply" is meant to start the
robot's programs again, which would move the joints, but it probably does nothing (inferred).

Before you start a script that can move the robot, rest the body and the arm on a support, or put the robot on the floor with nothing in reach of its legs and arm. Two hazards are the reason:

<!-- BEGIN GENERATED hazards id=launch-file-moves-robot form=short -->
- HAZARD: Starting one of the maker's launch files can move the legs and the arm at once. ([full text](../api/ros2-launch-files.md#starting-a-launch-file-by-hand))
<!-- END GENERATED -->

<!-- BEGIN GENERATED hazards id=servos-go-limp form=short -->
- HAZARD: A robot whose servos lose power or holding force drops to the floor. ([full text](../api/servo-control.md#holding-force))
<!-- END GENERATED -->

### The stop script

You want `.stop_ros.sh` before you run a program that uses the same hardware as the robot's own. The command, the check and the way back are on [operations](operations.md#stop-the-robots-programs). It ends programs at once,
without letting them close down, and it changes no file. The servos kept their holding force when it was run with the robot standing still. Running it while the robot walks was not tried.

### Mapping and navigation

Two scripts call the stop script by themselves: `slam.sh` makes a map, and `navigation.sh` walks to a goal on a stored one. They need the robot's desktop, because each opens a terminal window with several tabs. Starting to map moves the legs into another
stance at once (not tried on the robot). If a tab ends by itself, the stop script [may have ended it](#the-slam-and-navigation-icons-can-stop-their-own-programs).

To leave, press Ctrl+C in every tab. Then [start the robot's programs again](operations.md#start-the-robots-programs-again), because they do not come back by themselves.

Saving a map from the SLAM window writes `map_01` and replaces the map of that name, so copy an older map that you want to keep. Navigation always uses `map_01`.

### Windows that reach the servos

`actionset_editor.sh` (the icon ROSpider) edits and plays stored motions, and it can make every joint go limp. `servo_tool.sh` sets up single servos.

Both open the serial port of the control board, the maker's board that drives the servos. The board driver (`/ros_robot_controller`), the robot's own program for that board, has the same port open. So the window tells it to stop
receiving, and until you close the window and answer its question with Yes, ROS 2 gets no gamepad, button, motion sensor or battery messages. If the window crashes, that stays so until true is sent on the topic (a named channel for
messages) `/ros_robot_controller/enable_reception` ([ROS 2 topics](../api/ros2-topics.md)).

What you change in `servo_tool.sh` stays in the servo after power-off. Do not press its button "Default" while more than one servo is connected, because it writes to all of them at once:

<!-- BEGIN GENERATED hazards id=servo-id-write-reaches-all form=short -->
- HAZARD: Writing a servo ID to the broadcast address 254 gives every connected servo that ID. ([full text](../hardware/servos.md#replace-a-servo))
<!-- END GENERATED -->

### Windows with a camera picture

The last two windows show the camera's picture and cannot move the robot. `lab_tool.sh` sets the color limits for color recognition, and `collect_picture.sh` saves pictures for training a detector, a program that finds objects in
pictures. Start both in a shell in the container.

Close `collect_picture.sh` with its exit button. While it is open, other programs that show pictures with OpenCV may fail (inferred), and only that button undoes this. The repair is on [the color tool and the picture collector](../rebuild/desktop-tools-camera-programs.md#two-libraries-that-clash).

What each of the five windows shows and does is on [desktop tools](../rebuild/desktop-tools.md).

How this is known: the maker's code on the robot. Of all these only the stop script was run, on 2026-12-28, and the holding force was measured after it. The way to leave mapping is from
[Hiwonder's manual, chapter 1](../overview/references.md#maker-manual-chapter-1) section 1.5.1.2.

## Scripts to leave alone

The robot holds more scripts than you need, and some of them do harm. Do not run these; each line says what you would lose or set in motion:

- `.update.sh` upgrades every package in the container (inferred). ROS 2 and the maker's compiled packages there fit each other, and an upgrade of all packages can break that.
- `create_udev_rules.sh` exists twice, and each copy replaces rules of udev, Ubuntu's device manager, that give a device its fixed name. After the copy in `src/peripherals/scripts` the name `/dev/lidar` would be missing, because its lidar rule expects a USB adapter. After the one in the driver's folder `/dev/rrc` would be
  missing, and then the board driver does not find the control board at the next start.
- `.expand_rootfs.sh` rewrites the partition table of the memory card on which the system is running. A second copy in the workspace, the folder with the maker's programs, was not read, so treat it the same.
- `command` looks like a program but is a list of commands to copy from. Run as a script, it would start one program after the other, most of which move the robot.

The rest have no use in daily work. `install.sh` sets up the four network and button services, which is already done on the robot as shipped; running it again sets up the network connection anew. `.set_default_device.sh` chooses a USB sound device, and nothing starts it. `ui2py` and
`qrc2py` are for people who change the maker's windows. The editions of `slam.sh` and `navigation.sh` in `src/bringup/scripts` are for a robot without a container and do not work on this one.

How this is known: the files read on the robot, not run. `.update.sh` was not read. What it does is taken from a file of the same name and size in the maker's code for another robot.

## Limits and known problems

The worst one is that the SLAM and Navigation icons can end programs that they have just started, because their tabs open side by side with the stop script.

<!-- BEGIN GENERATED problems page=software/scripts.md -->
### The first tab of the Navigation icon holds a broken command

- **Affects:** `/home/ubuntu/software/navigation.sh`
- **What you see:** One of the four tabs should end at once with a message about an unmatched quotation mark.
- **Why:** The closing quotation mark of its inner command is missing. The other three tabs are written correctly and do not depend on it.
- **What to do:** Ignore the tab, or add the mark.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/navigation.sh

### The SLAM and Navigation icons can stop their own programs

- **Affects:** `slam.sh` and `navigation.sh` in `/home/ubuntu/software`
- **What you see:** Sometimes mapping, the view or another program does not start, and its tab ends.
- **Why:** All tabs open side by side. One runs the stop script, which kills every program of the container with the letters ros in its command line; the shells of the waiting tabs have them too.
- **What to do:** Run the stop script first, then start the programs by hand, or start the icon again.
- **Known by:** inferred
- **Evidence:** robot:/home/ubuntu/software/slam.sh; robot:/home/ubuntu/software/navigation.sh; robot:/home/ubuntu/.stop_ros.sh inside the container
<!-- END GENERATED -->

## Reference

### Where each script is

This table answers where a script is stored, what it is for and which page describes its use. Paths are those of the system on which the script runs; `/home/ubuntu/software` is the same folder on both.
All 28 are the maker's own work.

<!-- BEGIN GENERATED table file=data/software/scripts.yaml columns=name,path,purpose,known_by,page sort=path notes=no -->
| Name | Path | Purpose | Known by | Page |
|---|---|---|---|---|
| .display.sh | /home/ubuntu/.display.sh | Gives the desktop a picture of 1920 x 1080 when no screen is connected. | measured | [software/startup.md](startup.md) |
| .stop_ros.sh | /home/ubuntu/.stop_ros.sh | Ends the robot's programs. | measured | [software/operations.md](operations.md) |
| .expand_rootfs.sh | /home/ubuntu/ros2_ws/.expand_rootfs.sh | By its name the same as the script of that name in /home/ubuntu/software: it makes the system partition fill the memory card. (inferred) | measured | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| .set_default_device.sh | /home/ubuntu/ros2_ws/.set_default_device.sh | Meant to make a connected USB sound device the one that programs play to and record from. | measured | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| .update.sh | /home/ubuntu/ros2_ws/.update.sh | Upgrades every Ubuntu package and clears apt's store of downloads. (inferred) | measured | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| command | /home/ubuntu/ros2_ws/command | The maker's list of the commands that build the workspace and start each program, to copy from. | measured | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| startup_check.py | /home/ubuntu/ros2_ws/src/bringup/bringup/startup_check.py | Beeps once when the start should be over, and starts voice control if a voice module is connected. | Hiwonder's code | [software/startup.md](startup.md) |
| navigation.sh (edition without a container) | /home/ubuntu/ros2_ws/src/bringup/scripts/navigation.sh | Starts navigation on a robot whose ROS 2 runs without a container; it does not work on this one. | Hiwonder's code | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| slam.sh (edition without a container) | /home/ubuntu/ros2_ws/src/bringup/scripts/slam.sh | Starts map making on a robot whose ROS 2 runs without a container; it does not work on this one. | Hiwonder's code | [rebuild/helper-scripts-spare-files.md](../rebuild/helper-scripts-spare-files.md) |
| oled_show.py | /home/ubuntu/ros2_ws/src/driver/controller/controller/oled_show.py | Writes the robot's hotspot name and address on the display. | Hiwonder's code | [software/startup.md](startup.md) |
| create_udev_rules.sh (driver's folder) | /home/ubuntu/ros2_ws/src/driver/ros_robot_controller/scripts/create_udev_rules.sh | The same script as the one of that name in src/peripherals/scripts, beside another rule for the control board. | Hiwonder's code | [rebuild/helper-scripts.md](../rebuild/helper-scripts.md) |
| create_udev_rules.sh | /home/ubuntu/ros2_ws/src/peripherals/scripts/create_udev_rules.sh | Installs the maker's rules for stable device names. | Hiwonder's code | [software/configuration.md](configuration.md) |
| .expand_rootfs.sh | /home/ubuntu/software/.expand_rootfs.sh | Makes the system partition fill the memory card. | Hiwonder's code | [software/storage-and-boot.md](storage-and-boot.md) |
| qrc2py | /home/ubuntu/software/&lt;tool>/qrc2py, in the same five folders | Packs the pictures of a tool's window into Python. | Hiwonder's code | [rebuild/helper-scripts.md](../rebuild/helper-scripts.md) |
| ui2py | /home/ubuntu/software/&lt;tool>/ui2py, in actionset_editor, collect_picture, lab_tool, servo_tool and tool | Turns the drawing of a tool's window into Python. | Hiwonder's code | [rebuild/helper-scripts.md](../rebuild/helper-scripts.md) |
| actionset_editor.sh | /home/ubuntu/software/actionset_editor/actionset_editor.sh | Opens the maker's program for making, changing and playing stored motions. | Hiwonder's code | [software/operations.md](operations.md) |
| collect_picture.sh | /home/ubuntu/software/collect_picture/collect_picture.sh | Opens the maker's program for saving camera pictures, for training a detector. | Hiwonder's code | [software/operations.md](operations.md) |
| lab_tool.sh | /home/ubuntu/software/lab_tool/lab_tool.sh | Opens the maker's program for setting the color limits that the color recognition uses. | Hiwonder's code | [software/operations.md](operations.md) |
| navigation.sh | /home/ubuntu/software/navigation.sh | Starts navigation on the stored map map_01, with a view. | Hiwonder's code | [software/operations.md](operations.md) |
| servo_tool.sh | /home/ubuntu/software/servo_tool/servo_tool.sh | Opens the maker's program for setting up single servos. | Hiwonder's code | [software/operations.md](operations.md) |
| slam.sh | /home/ubuntu/software/slam.sh | Starts map making with a view and keyboard control. | Hiwonder's code | [software/operations.md](operations.md) |
| start_node.sh | /home/ubuntu/software/start_node.sh | Starts the robot's programs at power-on. | measured | [software/startup.md](startup.md) |
| tool.sh | /home/ubuntu/software/tool/tool.sh | Opens the maker's settings program, which edits the switches in .typerc. | Hiwonder's code | [software/configuration.md](configuration.md) |
| button_scan.py | /home/ubuntu/wifi_manager/button_scan.py | Watches the two buttons of the expansion board. | Hiwonder's code | [hardware/expansion-board.md](../hardware/expansion-board.md) |
| find_device.py | /home/ubuntu/wifi_manager/find_device.py | Lets the maker's phone app find the robot. | Hiwonder's code | [software/network.md](network.md) |
| install.sh | /home/ubuntu/wifi_manager/install.sh | Installs the maker's four network and button services. | Hiwonder's code | [software/systemd-services.md](systemd-services.md) |
| remote.py | /home/ubuntu/wifi_manager/remote.py | Lets the phone app choose the robot's network. | Hiwonder's code | [software/network.md](network.md) |
| wifi.py | /home/ubuntu/wifi_manager/wifi.py | Opens the robot's hotspot or joins your network, and drives the blue network light. | Hiwonder's code | [software/network.md](network.md) |
<!-- END GENERATED -->

### What each script does

Open the first folded table before you run a script, because its notes tell the waits, the order of the steps and the traps. The second says what a script leaves changed. In it, the short names under "Hazards" stand for
entries on the page [hazards](../overview/hazards.md).

<details>
<summary>What each of the 28 scripts does, what starts it, and whether it can move the robot, with notes on its exact behavior</summary>

<!-- BEGIN GENERATED table file=data/software/scripts.yaml columns=name,group,runs_on,started_by,what_it_does,moves_robot,known_by -->
| Name | Group | Runs on | Started by | What it does | Can move the robot | Known by |
|---|---|---|---|---|---|---|
| start_node.sh | start-up | computer | start_app_node.service | Restarts Docker and the container, then starts bringup.launch.py in the container. | yes | measured |
| wifi.py | start-up | computer | wifi.service | Reads the network settings, then makes the hotspot (mode 1) or joins your network (mode 2). | no | Hiwonder's code |
| button_scan.py | start-up | computer | button_scan.service | KEY1 sets the network up anew by the settings file, which as shipped gives the robot's own hotspot; KEY2 halts the computer. Each beeps once. | no | Hiwonder's code |
| find_device.py | start-up | computer | find_device.service | Its part of the maker's phone app support. | no | Hiwonder's code |
| remote.py | start-up | computer | remote.service | Its part of the maker's Wi-Fi set-up, beside wifi.py. | no | Hiwonder's code |
| .expand_rootfs.sh | start-up | computer | expand_rootfs.service, at the first start of a freshly written image | Makes the first partition as large as the card allows, disables its own service and restarts the computer. | no | Hiwonder's code |
| .display.sh | start-up | computer | the desktop, when its session starts (/home/ubuntu/.config/autostart/bash.desktop) | Counts the active monitors, waits 2 s, and only if there are none sets the frame buffer to 1920 x 1080 with xrandr --fb. (inferred) | no (inferred) | measured |
| startup_check.py | start-up | container | the launch file bringup.launch.py, as the program startup_check | Starts voice control if a voice module is there; after 100 s beeps once and writes the hotspot's name and the robot's address on the display. | yes (inferred) | Hiwonder's code |
| oled_show.py | start-up | container | the launch file controller.launch.py, as the program oled_show; bringup.launch.py includes that file at power-on | When the servo program is ready, writes SSID: and the hotspot's name on line 1 and IP: and the robot's address on line 2. | no | Hiwonder's code |
| .stop_ros.sh | helper | container | by hand; also by slam.sh and navigation.sh | Lists all programs in the container and ends, at once and without letting them close down, each one that has the letters ros anywhere in its command line. | no (measured) | measured |
| slam.sh | helper | computer | the desktop icon SLAM | Ends the robot's programs, then starts mapping, a view, the map saver and keyboard control, each in a tab of one window. | yes | Hiwonder's code |
| navigation.sh | helper | computer | the desktop icon Navigation | Ends the robot's programs, then starts navigation and a view, each in a tab of one window. | yes | Hiwonder's code |
| tool.sh | helper | computer | the desktop icon Tool | Starts /home/ubuntu/software/tool/main.py in the container. | yes (inferred) | Hiwonder's code |
| actionset_editor.sh | helper | computer | the desktop icon ROSpider | Starts the program /home/ubuntu/software/actionset_editor/main.py in the container. That program opens the control board's serial port itself. | yes | Hiwonder's code |
| servo_tool.sh | helper | computer | by hand | Starts the program /home/ubuntu/software/servo_tool/main.py in the container. That program opens the control board's serial port itself. | yes | Hiwonder's code |
| lab_tool.sh | helper | container | by hand | Starts /home/ubuntu/software/lab_tool/main.py. If the camera's picture topics are not there, that program starts the camera's launch file itself and ends it again when it closes. | no | Hiwonder's code |
| collect_picture.sh | helper | container | by hand | Starts /home/ubuntu/software/collect_picture/main.py. | no | Hiwonder's code |
| install.sh | helper | computer | by hand | Copies the unit files of its folder to /etc/systemd/system, enables wifi, find_device, remote and button_scan, and starts them. | no | Hiwonder's code |
| create_udev_rules.sh | helper | computer (inferred) | by hand | Copies all rule files of its folder to /etc/udev/rules.d and restarts udev. | no | Hiwonder's code |
| .set_default_device.sh | helper | container | nothing that was found; by hand | Chooses a USB sound device as PulseAudio's standard output, at 80 percent volume, and an input. | no | measured |
| .update.sh | helper | container | nothing that was found; by hand | Runs apt-get update, upgrade, autoremove, autoclean and clean, each with the option -y, which answers apt's questions with yes. (inferred) | no (inferred) | measured |
| .expand_rootfs.sh | helper | container | nothing on the robot: the unit expand_rootfs.service calls the copy in /home/ubuntu/software; the unit of that name in src/bringup/scripts, which is not installed, would call this one | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| command | helper | container | nothing; lines are copied from it by hand | Nothing by itself: it is a text file of 9577 bytes without the right to be run, with headings in Chinese. | yes | measured |
| slam.sh (edition without a container) | helper | computer (inferred) | nothing on this robot; by hand, or by slam.desktop in the same folder | Stops start_app_node.service, then starts mapping, and after 10 s the keyboard control, a view and the map saver, each in a tab. | yes | Hiwonder's code |
| navigation.sh (edition without a container) | helper | computer (inferred) | nothing on this robot; by hand, or by navigation.desktop in the same folder | Stops start_app_node.service and after 10 s opens a view; at the same time it starts navigation on the map map_01 in a second tab, without waiting for the stop. | yes | Hiwonder's code |
| create_udev_rules.sh (driver's folder) | helper | computer (inferred) | by hand | Copies the rule files of the folder in which it is called to /etc/udev/rules.d and restarts udev. | no | Hiwonder's code |
| ui2py | helper | container (inferred) | by hand, after a change to a tool's window | One command: pyuic5 writes ui.py from ui.ui; in actionset_editor Ui.py from Ui.ui. | no | Hiwonder's code |
| qrc2py | helper | container (inferred) | by hand, after a change to a tool's pictures | One command: pyrcc5 writes resource_rc.py from resource.qrc. | no | Hiwonder's code |

- **start_node.sh:** In order: it lets programs in the container draw on the desktop's screen; waits 5 s; restarts Docker, and the container with it; waits 10 s; then runs, in the container, a shell that reads ~/.zshrc and starts the launch file. It stays running as long as that launch does. Read on the robot and seen running. Not in Hiwonder's public code. The unit in the public code starts the launch file directly instead.
- **wifi.py:** Mode 1: a hotspot at the address 192.168.149.1. Mode 2: it removes the network connection in use, tries up to 4 times, 5 s apart, to join the network named in the settings, then waits up to 15 s for the link; if that fails it opens the hotspot. The light flashes slowly (0.5 s on, 0.5 s off) for the hotspot, fast (0.05 s) while joining, and is steady when joined. If the hotspot is not up after 20 s it restarts NetworkManager and begins again. The first line writes one hardware register of the computer (0x0243d010); what that is for on this computer is not established. Not in Hiwonder's public code.
- **button_scan.py:** It opens the serial port of the control board, then watches both buttons. KEY1 (GPIO 25), held for about 0.1 s: one beep (1900 Hz, 0.2 s), then it ends the choice of a network that was made in the phone app and sets the network up anew. KEY2 (GPIO 4), held for about 1.5 s: one beep (2500 Hz, 0.5 s), then it halts the computer; the control board and the servos should keep their power, because only the switch on the control board cuts it (inferred). Each acts once for each press, however long it is held. While KEY1 is down, KEY2 is not looked at. The GPIO numbers are those of the chip (BCM numbering), not the positions on the header. KEY1 leads back to the hotspot only if WIFI_MODE in /home/ubuntu/wifi_manager/wifi_conf.py is 1, as shipped; if you set 2 there, the robot joins your network again (inferred from the code). The program opens /dev/rrc for its beeps while the robot's driver has the same port open; it switches the lines RTS and DTR off first. If the control board is missing on USB, the program ends at its start and is started again every 5 s, so neither button works (inferred from the code). None of this was tried by pressing. Not in Hiwonder's public code. Another source says: Hiwonder's manual says to press and hold KEY1 until the blue light flashes; by the code a press of about 0.1 s is enough.
- **find_device.py, remote.py:** Not in Hiwonder's public code.
- **.expand_rootfs.sh:** It waits 5 s; picks the card's device name by the kind of computer module; deletes the first partition's entry and enters it again at the same start with the largest size, then enlarges the file system; repeats up to 20 times, with 2 s between, until df shows more than 29 GiB. It disables its unit and restarts the computer also when all 20 tries failed, as they do on a card whose file system comes out at 29 GiB or less, for example on some cards of 32 GB. Tools: gdisk, parted, fdisk, resize2fs. Do not run it by hand: it rewrites the partition table of the running system. It has already run on the examined robot (inferred: the service is disabled and the partition fills the card). Not in Hiwonder's public code.
- **startup_check.py:** At once: if the device /dev/ring_mic exists, it starts the launch file startup_test.launch.py of the package xf_mic_asr_offline. After a wait of 100 s: one beep (1900 Hz, 0.2 s); then on line 1 of the display SSID: and the name of the robot's hotspot, and 0.2 s later on line 2 IP: and the robot's wireless address, or 0.0.0.0 if it has none. Then it ends. The beep comes after a fixed time; it does not test whether the other programs run. The same two lines were already written by oled_show.py, so text of your own on the display is overwritten here. The name is always that of the robot's own hotspot, also when the robot has joined another network. A photograph of the display shows part of the computer's serial number and its address. Another source says: In Hiwonder's public code the same program waits 50 s, not 100 s.
- **oled_show.py:** It waits until the service /controller_manager/init_finish exists. The second line follows 0.2 s after the first and holds the robot's wireless address, or 0.0.0.0 if it has none. Then it ends. It writes once and does not follow a later change of the address; startup_check.py writes both lines again about 100 s after the start. Every launch file that includes controller.launch.py runs it again, and so overwrites the display. The hotspot's name is made from the computer's serial number. That it ran and ended was seen on 2026-12-28; the display itself was not looked at.
- **.stop_ros.sh:** Run on 2026-12-28 with the robot standing still: the servos kept their holding force. What happens when it is run while the robot walks was not tried. To bring the robot's programs back, type sudo systemctl restart start_app_node.service on the computer, or restart the robot. HAZARD: with either one the legs and the arm move to the start pose, so put the robot on the floor or on a support first. Not in Hiwonder's public code.
- **slam.sh:** The window is one of gnome-terminal with six tabs. In the container it runs .stop_ros.sh; after 3 s it starts the launch file slam.launch.py; after 9 s the viewer rviz2 and the program that saves the map; after 12 s the keyboard control. The waits run in the container and begin in each tab when its shell has read ~/.zshrc, not at the end of the stop script, so a waiting tab whose shell is already in the process list can be ended by the stop script too (inferred). The robot's own programs do not come back when the window is closed. Another source says: Hiwonder's public code has a script of the same name (src/bringup/scripts/slam.sh) that stops start_app_node.service instead and uses no container.
- **navigation.sh:** The window is one of gnome-terminal. In the container it runs .stop_ros.sh; after 3 s it starts the launch file navigation.launch.py with the map map_01; after 14 s the viewer rviz2, in which a goal can be set. The first of its four tabs is meant only to read ~/.zshrc and has no job; in the file as read, the closing escaped quotation mark of that tab's inner command is missing, so this tab should end at once with a message about an unmatched quotation mark, while the other three are written correctly (inferred). Whether the script works was not tried. Another source says: Hiwonder's public code has a script of the same name (src/bringup/scripts/navigation.sh) that stops start_app_node.service instead and uses no container.
- **tool.sh:** It runs the program as the account ubuntu, after ~/.zshrc. The window also shows the version of the maker's software, the operating system, free disk space and memory, the hotspot's name and the robot's addresses. Save writes the choices; Apply writes them if you have not saved yet, then asks to restart start_app_node.service and find_device.service. Apply calls systemctl, but the program runs in the container, which has no systemd of its own and does not share the computer's; so by the code the restart probably does not happen (inferred, not tried). If nothing restarts, run the restart command on the computer.
- **actionset_editor.sh:** If the robot's driver runs, the program tells it to stop receiving about 5 s before the window opens: until the window is closed with Yes, ROS gets no gamepad, button, motion sensor or battery messages. If the program is killed or crashes, reception stays off.
- **servo_tool.sh:** First a notice waits for OK. Then, if the robot's driver runs, the program tells it to stop receiving, about 5 s before the window opens: until the window is closed with Yes or its quit button, ROS gets no gamepad, button, motion sensor or battery messages. If the program is killed or crashes, reception stays off. A wrong ID or limit stays in the servo after power-off. The button Default writes to every connected servo at once.
- **lab_tool.sh:** It does not enter the container by itself, but needs ROS 2, so it has to be started in a shell in the container. Its own icon file names a folder that does not exist on this robot (/home/hiwonder).
- **collect_picture.sh:** The folder was set to /home/ubuntu/my_data on the examined robot. While the program is open, other programs that show pictures with OpenCV may fail; only its exit button undoes that. It does not enter the container by itself, but needs ROS 2, so it has to be started in a shell in the container. Its own icon file names a folder that does not exist on this robot (/home/hiwonder).
- **install.sh:** It copies with administrator rights, has systemd read its unit files again, enables the four units and starts them (start, not restart). It takes the unit files from the folder in which it is called, so change to its own folder first. Already done on the robot as shipped.
- **create_udev_rules.sh:** It copies from the folder in which it is called, not from its own, then calls sudo service udev reload and sudo service udev restart. Do not run it on this robot without need: the lidar rule and the microphone rule beside it differ from the installed ones. Its lidar rule expects a USB adapter, so /dev/lidar would be missing afterward. A second copy in src/driver/ros_robot_controller/scripts installs another control board rule, one that does not make /dev/rrc.
- **.set_default_device.sh:** It asks PulseAudio for its devices. Output: the first one in whose listing the word usb is followed by the words audio device. Input: a device with XFM-DP in its name (the six-microphone array) comes first, else the first input whose name holds the digit 0; the listening sides of outputs (names with .monitor) are left out. That second test is meant to find a USB audio device, but its pattern is written in a way that awk reads differently, so it can choose another input. It prints what it chose, or that it found none. That XFM-DP is the six-microphone array is inferred: the maker's recording program for the array asks for a sound card named XFMDPV0018. No USB sound device was connected on 2026-12-29.
- **.update.sh:** Do not run it: the versions of ROS 2 and of the maker's compiled packages in the container fit each other, and an upgrade of all packages can break that.
- **.expand_rootfs.sh:** By its name an older copy of the script of the same name in /home/ubuntu/software, which is the one the service uses. A rebuild does not need it.
- **command:** Never run it as a script: its lines would stop the robot's programs, build the workspace and then start one program after the other, most of which move the robot. Two of its lines name launch files that the robot does not have: competition.launch.py of the package competition, and intelligent_kick.launch.py of the package example.
- **create_udev_rules.sh (driver's folder):** Do not run it on this robot: without /dev/rrc the robot's driver does not find the control board at the next start.
<!-- END GENERATED -->

</details>

<details>
<summary>What each of the 28 scripts stops or changes, and its hazards</summary>

<!-- BEGIN GENERATED table file=data/software/scripts.yaml columns=name,stops_or_changes,hazards,known_by sort=name notes=no -->
| Name | What it stops or changes | Hazards | Known by |
|---|---|---|---|
| .display.sh | The size of the desktop's picture, until the desktop session ends. (inferred) | does not apply | measured |
| .expand_rootfs.sh | The partition table of the memory card, the service expand_rootfs.service, and a restart of the computer. | does not apply | Hiwonder's code |
| .expand_rootfs.sh | unknown (read it from the robot while it is switched on) | unknown (read it from the robot while it is switched on) | measured |
| .set_default_device.sh | PulseAudio's standard output, its volume and the standard input, for the desktop session. | does not apply | measured |
| .stop_ros.sh | All ROS 2 programs, and any other program that matches, itself included. The container goes on running. Changes no file. | servos-go-limp | measured |
| .update.sh | Every package of the container for which a newer version is offered. (inferred) | does not apply | measured |
| actionset_editor.sh | The robot's driver stops receiving while the window is open. Can move and release every servo, store servo offsets, and write or delete stored motions. | servos-go-limp; serial-port-reset-lines | Hiwonder's code |
| button_scan.py | KEY1: the network choice of the phone app, and the network connection. KEY2: ends the whole system of the computer. | serial-port-reset-lines | Hiwonder's code |
| collect_picture.sh | Writes, and on request deletes, pictures in the folder JPEGImages inside a folder that you choose. | does not apply | Hiwonder's code |
| command | nothing | launch-file-moves-robot | measured |
| create_udev_rules.sh | Rule files of the same names in /etc/udev/rules.d. | does not apply | Hiwonder's code |
| create_udev_rules.sh (driver's folder) | /etc/udev/rules.d/99-ttyACM0.rules: the installed rule would be replaced by one that does not make the name /dev/rrc. | does not apply | Hiwonder's code |
| find_device.py | nothing | does not apply | Hiwonder's code |
| install.sh | Those four units; the network connection is set up anew. | does not apply | Hiwonder's code |
| lab_tool.sh | /home/ubuntu/software/lab_tool/lab_config.yaml when saved. | does not apply | Hiwonder's code |
| navigation.sh | Ends the robot's programs first. | servos-go-limp; launch-file-moves-robot | Hiwonder's code |
| navigation.sh (edition without a container) | The service that starts the robot's programs. | servos-go-limp; launch-file-moves-robot | Hiwonder's code |
| oled_show.py | The two lines of text on the display. | does not apply | Hiwonder's code |
| qrc2py | resource_rc.py in the folder in which it is called. | does not apply | Hiwonder's code |
| remote.py | The network connection, when a network is chosen in the app. | does not apply | Hiwonder's code |
| servo_tool.sh | The robot's driver stops receiving while the window is open. Can move a servo and change its ID, offset, position limits, voltage limits and temperature limit. | servos-go-limp; serial-port-reset-lines; servo-id-write-reaches-all | Hiwonder's code |
| slam.sh | Ends the robot's programs first. Saving the map writes map_01 in the workspace and replaces the map of that name. | servos-go-limp; launch-file-moves-robot | Hiwonder's code |
| slam.sh (edition without a container) | The service that starts the robot's programs. | servos-go-limp; launch-file-moves-robot | Hiwonder's code |
| start_node.sh | Ends the container and everything in it, then starts it again. Changes no file. | launch-file-moves-robot | measured |
| startup_check.py | The two lines of text on the display. | does not apply | Hiwonder's code |
| tool.sh | When saved: the types of camera, lidar, robot and microphone and the voice language in /home/ubuntu/ros2_ws/.typerc. | launch-file-moves-robot | Hiwonder's code |
| ui2py | ui.py (Ui.py) in the folder in which it is called; changes made there by hand are lost. | does not apply | Hiwonder's code |
| wifi.py | In both modes deletes the network connections stored by NetworkManager and makes a new one. Writes /home/ubuntu/wifi_manager/wifi.log. | does not apply | Hiwonder's code |
<!-- END GENERATED -->

</details>

### Files that belong to the scripts

Scripts depend on files that are not scripts themselves. This table says where each kind is described.

| Kind of file | Where it is described |
|---|---|
| Units of systemd, which start scripts at power-on | [systemd services](systemd-services.md) |
| Shell set-up files (`.zshrc`, `.robotrc`, `.typerc`, `.virtualrc`) | [helper scripts](../rebuild/helper-scripts.md#shell-set-up-files) and [configuration](configuration.md) |
| Desktop icons (`.desktop` files) | [helper scripts](../rebuild/helper-scripts.md#desktop-icons) |
| Device rules of udev, which give devices their names | [helper scripts](../rebuild/helper-scripts.md#device-rules) |
| Launch files of ROS 2 | [ROS 2 launch files](../api/ros2-launch-files.md) |
| The programs with windows that the tool starters open | [desktop tools](../rebuild/desktop-tools.md) |
| The maker's ready-made programs | [the maker's applications](../api/maker-applications.md) |

### Scripts that are not in the tables

Two groups are left out. Programs that others wrote came with their own scripts, such as `/home/ubuntu/software/roLabelImg`, a public picture labeling program. And the container holds Python programs for training
data in `/home/ubuntu/third_party_ros2/data` and `/home/ubuntu/third_party_ros2/yolo`.

**Next:** [the maker's workspace](ros2-workspace.md) for the programs that `start_node.sh` starts, or [helper scripts](../rebuild/helper-scripts.md) to write the scripts again.

## Open questions

Some files were not read, and none of them takes part in starting the robot's programs. The unread copy of `.expand_rootfs.sh` in the workspace accounts for all of the first list; the second names what else is worth reading.

<!-- BEGIN GENERATED unknowns files=data/software/scripts.yaml -->
**Read it from the robot while it is switched on** (4)

- `data/software/scripts.yaml` workspace-expand-rootfs-sh, what it does: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, stops or changes: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, moves robot: print the file; it has 1652 bytes, 160 fewer than the one in use
- `data/software/scripts.yaml` workspace-expand-rootfs-sh, hazards: print the file; it has 1652 bytes, 160 fewer than the one in use
<!-- END GENERATED -->

<details>
<summary>Still to be entered on this page</summary>

- TODO(robot-on): **Scripts to leave alone:** print `/home/ubuntu/.display.sh` on the computer and `/home/ubuntu/ros2_ws/.update.sh` in the container, and compare them with the descriptions, which rest on files of the same name and size for another robot.

</details>

## References

<!-- BEGIN GENERATED references -->
- [Hiwonder's code](https://github.com/Hiwonder/ROSpider) ([details](../overview/references.md#maker-code))

  <details>
  <summary>11 places cited</summary>

  - src/driver/controller/controller/oled_show.py
  - src/driver/controller/launch/controller.launch.py oled_show_node
  - src/bringup/launch/bringup.launch.py, init_pose_launch
  - src/driver/controller/controller/init_pose.py
  - src/example/example/body_control/include/tripod_gait.py, function main
  - src/app/app/self_balancing.py, debug
  - src/peripherals/scripts/create_udev_rules.sh
  - src/xf_mic_asr_offline/include/record_param.h RECORD_DEVICE_NAME
  - src/bringup/scripts/slam.sh
  - src/bringup/scripts/navigation.sh
  - src/xf_mic_asr_offline/launch/startup_test.launch.py

  </details>

- [Hiwonder's schematic](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/Appendix.html) ([details](../overview/references.md#maker-schematic)): sheet 2, servo sockets
- [Hiwonder's manual, chapter 1](https://wiki.hiwonder.com/projects/ROSpider/en/jetson-nano-version/docs/1_ROSpider_User_Manual.html) ([details](../overview/references.md#maker-manual-chapter-1))
  - section 1.5.1.2
  - section 1.3.3.4
- [Servo bus protocol](https://drive.google.com/file/d/1wR6NWLr1TcPvh_012u4zjvfGjVVfKp0N/view) ([details](../overview/references.md#maker-servo-bus-protocol)): section 4, command 13
- [JetRover code, ROS 1](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros1) ([details](../overview/references.md#maker-jetrover-code-ros1)): ros_ws/.display.sh
- [JetRover code, ROS 2](https://github.com/Hiwonder/JetRover/tree/Jetson_nano_ros2) ([details](../overview/references.md#maker-jetrover-code-ros2)): ros2_ws/.update.sh

Unofficial reference, not affiliated with Hiwonder; see the [notice](../NOTICE.md).
<!-- END GENERATED -->
